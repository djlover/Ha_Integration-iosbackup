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
