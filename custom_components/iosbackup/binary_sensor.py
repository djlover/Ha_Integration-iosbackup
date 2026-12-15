from homeassistant.components.binary_sensor import BinarySensorEntity, BinarySensorDeviceClass
from .entity import BackupEntity, discover

SERVER = ["encryption_key_configured", "backup_running"]
DEVICE = ["online", "charging", "backup_job_active", "backup_check_active"]

async def async_setup_entry(hass, entry, async_add_entities):
    discover(entry, async_add_entities, BackupBinarySensor, SERVER, DEVICE)

class BackupBinarySensor(BackupEntity, BinarySensorEntity):
    def __init__(self, coordinator, entry, key, udid=None):
        super().__init__(coordinator, entry, key, udid)
        self._attr_device_class = {"online": BinarySensorDeviceClass.CONNECTIVITY, "charging": BinarySensorDeviceClass.BATTERY_CHARGING, "backup_running": BinarySensorDeviceClass.RUNNING, "backup_job_active": BinarySensorDeviceClass.RUNNING, "backup_check_active": BinarySensorDeviceClass.RUNNING}.get(key)

    @property
    def is_on(self):
        if self.key == "backup_running":
            return self.coordinator.data["backup_in_progress_count"] > 0
        value = (self.device if self.udid else self.coordinator.data).get(self.key)
        return value if isinstance(value, bool) else None
