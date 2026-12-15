from homeassistant.components.sensor import SensorEntity, SensorDeviceClass
from homeassistant.util.dt import parse_datetime
from .entity import BackupEntity, discover

SERVER = ["backup_in_progress_count", "device_count", "usb_health", "wifi_health"]
DEVICE = ["battery", "last_backup_at", "backup_state", "conn", "pairing_state", "backup_check_state", "last_backup_error"]

async def async_setup_entry(hass, entry, async_add_entities):
    discover(entry, async_add_entities, BackupSensor, SERVER, DEVICE)

class BackupSensor(BackupEntity, SensorEntity):
    def __init__(self, coordinator, entry, key, udid=None):
        super().__init__(coordinator, entry, key, udid)
        if key == "battery":
            self._attr_device_class = SensorDeviceClass.BATTERY
            self._attr_native_unit_of_measurement = "%"
        elif key == "last_backup_at":
            self._attr_device_class = SensorDeviceClass.TIMESTAMP

    @property
    def native_value(self):
        data = self.coordinator.data
        if self.udid is None:
            if self.key == "device_count":
                return len(data["devices"])
            if self.key in ("usb_health", "wifi_health"):
                return next((s.get("health") for s in data.get("connection_services", []) if s.get("connection") == self.key.split("_")[0]), None)
            return data.get(self.key)
        d = self.device
        if self.key == "backup_check_state":
            return (d.get("backup_check") or {}).get("state")
        value = d.get(self.key)
        if self.key == "last_backup_at":
            return parse_datetime(value) if isinstance(value, str) and value else None
        return value
