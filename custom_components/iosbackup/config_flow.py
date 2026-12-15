import aiohttp
import voluptuous as vol
from urllib.parse import urlsplit
from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from .api import fetch_status

class IOSBackupConfigFlow(config_entries.ConfigFlow, domain="iosbackup"):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            try:
                url = user_input["url"].strip().rstrip("/")
                parsed = urlsplit(url)
                if parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
                    raise ValueError("Invalid URL")
                user_input["url"] = url
                await fetch_status(async_get_clientsession(self.hass), user_input)
            except aiohttp.ClientResponseError as err:
                errors["base"] = "invalid_auth" if err.status in (401, 403) else "cannot_connect"
            except (aiohttp.ClientError, TimeoutError, ValueError):
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(url)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title="iOS Backup", data=user_input)
        return self.async_show_form(step_id="user", data_schema=vol.Schema({
            vol.Required("url", default="http://"): str,
            vol.Required("username", default="iosbackup"): str,
            vol.Required("password"): str,
        }), errors=errors)
