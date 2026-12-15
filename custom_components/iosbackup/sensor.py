from homeassistant.components.sensor import SensorEntity, SensorDeviceClass
from homeassistant.util.dt import parse_datetime
from .entity import BackupEntity, discover

SERVER = ["backup_in_progress_count", "device_count", "usb_health", "wifi_health"]
DEVICE = ["battery", "last_backup_at", "backup_state", "conn", "pairing_state", "backup_check_state", "last_backup_error", "overall_percent", "current_file_percent", "current_bytes", "current_total_bytes", "progress_phase", "last_activity_at"]

async def async_setup_entry(hass, entry, async_add_entities):
    discover(entry, async_add_entities, BackupSensor, SERVER, DEVICE)

class BackupSensor(BackupEntity, SensorEntity):
    def __init__(self, coordinator, entry, key, udid=None):
        super().__init__(coordinator, entry, key, udid)
        if key == "battery":
            self._attr_device_class = SensorDeviceClass.BATTERY
            self._attr_native_unit_of_measurement = "%"
        elif key in ("overall_percent", "current_file_percent"):
            self._attr_native_unit_of_measurement = "%"
        elif key in ("current_bytes", "current_total_bytes"):
            self._attr_native_unit_of_measurement = "B"
            self._attr_device_class = SensorDeviceClass.DATA_SIZE
        elif key in ("last_backup_at", "last_activity_at"):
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
        if self.key in ("overall_percent", "current_file_percent", "current_bytes", "current_total_bytes", "progress_phase", "last_activity_at"):
            progress = d.get("backup_progress") or {}
            if not d.get("backup_job_active") or not isinstance(progress, dict):
                return None
            value = progress.get("phase" if self.key == "progress_phase" else self.key)
            if self.key == "last_activity_at":
                return parse_datetime(value) if isinstance(value, str) and value else None
            if self.key == "progress_phase":
                return value if isinstance(value, str) else None
            if type(value) not in (int, float) or not 0 <= value <= (100 if self.key.endswith("percent") else 2**63-1):
                return None
            return value
        value = d.get(self.key)
        if self.key == "last_backup_at":
            return parse_datetime(value) if isinstance(value, str) and value else None
        return value
