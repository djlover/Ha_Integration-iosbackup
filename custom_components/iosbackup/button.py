import logging
import aiohttp
from homeassistant.components.button import ButtonEntity
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from .entity import BackupEntity, discover
from .api import command

_LOGGER = logging.getLogger(__name__)

async def async_setup_entry(hass, entry, async_add_entities):
    discover(entry, async_add_entities, BackupButton, ["refresh_devices"], ["start_backup", "stop_backup", "check_backup", "resume_backup"])

class BackupButton(BackupEntity, ButtonEntity):
    def __init__(self, coordinator, entry, key, udid=None):
        super().__init__(coordinator, entry, key, udid)
        self.entry = entry

    @property
    def available(self):
        if not super().available:
            return False
        d = self.device
        if self.key == "refresh_devices":
            return self.coordinator.data.get("can_refresh") is True
        if self.key == "stop_backup":
            return bool(d.get("backup_job_active") and d.get("backup_job_id"))
        if self.key == "resume_backup":
            return bool(d.get("auto_backup_hold") and d.get("auto_backup_hold_version"))
        if self.key == "start_backup":
            return bool(d.get("online") and d.get("operations_available") and not d.get("backup_job_active") and not d.get("backup_check_active"))
        return bool(d.get("last_backup_at") and not d.get("backup_job_active") and not d.get("backup_check_active") and not d.get("active_operation"))

    async def async_press(self):
        await self.coordinator.async_refresh()
        if not self.available:
            raise HomeAssistantError("Operation currently unavailable")
        d = self.device
        identity = d.get("backup_job_id") if self.key == "stop_backup" else d.get("auto_backup_hold_version")
        try:
            await command(async_get_clientsession(self.hass), self.entry.data, self.key, self.udid, identity)
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            detail = str(err) if type(err) is ValueError and str(err).startswith(('Cannot obtain CSRF token', 'Missing CSRF token', 'Missing operation identity', 'Missing device identity', 'Server rejected operation (HTTP ')) else (f"HTTP {err.status}" if isinstance(err, aiohttp.ClientResponseError) else type(err).__name__)
            _LOGGER.warning("iOS Backup command %s failed: %s", self.key, detail)
            raise HomeAssistantError(f"iOS Backup command failed ({detail}); check the server console before retrying") from err
        finally:
            await self.coordinator.async_request_refresh()
