import aiohttp

async def fetch_status(session, config):
    async with session.get(config["url"].rstrip("/") + "/api/status", auth=aiohttp.BasicAuth(config["username"], config["password"]), timeout=aiohttp.ClientTimeout(total=10), allow_redirects=False) as response:
        if response.status != 200:
            raise aiohttp.ClientResponseError(response.request_info, response.history, status=response.status)
        data = await response.json()
    if not isinstance(data, dict) or not isinstance(data.get("devices"), list) or type(data.get("backup_in_progress_count")) is not int:
        raise ValueError("Invalid status response")
    if any(not isinstance(d, dict) or not isinstance(d.get("udid"), str) or not d["udid"] for d in data["devices"]):
        raise ValueError("Invalid device response")
    return data

from html.parser import HTMLParser
from urllib.parse import quote

class TokenParser(HTMLParser):
    token = None
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta" and attrs.get("name") == "iosbk-csrf":
            self.token = attrs.get("content")

async def command(session, config, action, udid=None, identity=None):
    base = config["url"].rstrip("/")
    auth = aiohttp.BasicAuth(config["username"], config["password"])
    timeout = aiohttp.ClientTimeout(total=30)
    parser = TokenParser()
    async with session.get(base + "/", auth=auth, timeout=timeout, allow_redirects=False) as response:
        if response.status != 200:
            raise ValueError("Cannot obtain CSRF token")
        parser.feed(await response.text())
    if not parser.token:
        raise ValueError("Missing CSRF token")
    routes = {"start_backup": ("backup", {"mode": "auto"}), "stop_backup": ("backup-stop", {"job_id": identity}), "check_backup": ("backup-check", {"action": "start"}), "resume_backup": ("backup-resume", {"hold_version": identity}), "refresh_devices": ("refresh", {})}
    route, payload = routes[action]
    if action in ("stop_backup", "resume_backup") and not identity:
        raise ValueError("Missing operation identity")
    path = "/api/" + route
    if action != "refresh_devices":
        if not udid:
            raise ValueError("Missing device identity")
        path += "/" + quote(udid, safe="")
    async with session.post(base + path, auth=auth, timeout=timeout, allow_redirects=False, json=payload, headers={"X-IOSBK-CSRF": parser.token}) as response:
        if response.status not in (200, 202):
            detail = f"Server rejected operation (HTTP {response.status})"
            try:
                payload = await response.json()
            except (ValueError, aiohttp.ClientError):
                payload = {}
            if isinstance(payload, dict):
                code = payload.get("error_code")
                if isinstance(code, str) and 0 < len(code) <= 64 and code.isascii() and all(c.islower() or c.isdigit() or c == "_" for c in code):
                    detail += f" [{code}]"
                for key in ("battery", "min_battery"):
                    value = payload.get(key)
                    if type(value) is int and 0 <= value <= 100:
                        detail += f" {key}={value}%"
            raise ValueError(detail)
