from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.helpers.device_registry import DeviceInfo

class BackupEntity(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, entry, key, udid=None):
        super().__init__(coordinator)
        self.udid = udid
        self.key = key
        self._attr_translation_key = key
        self._attr_unique_id = f"{entry.entry_id}_{udid or 'server'}_{key}"
        server = ( "iosbackup", entry.entry_id )
        if udid is None:
            self._attr_device_info = DeviceInfo(identifiers={server}, name="iOS Backup", manufacturer="iOS Backup", configuration_url=entry.data["url"])
        else:
            d = self.device
            self._attr_device_info = DeviceInfo(identifiers={("iosbackup", f"{entry.entry_id}_{udid}")}, name=d.get("name") or "Apple device", manufacturer="Apple", model=d.get("device_type"), via_device=server)

    @property
    def device(self):
        return next((d for d in self.coordinator.data["devices"] if d["udid"] == self.udid), {})

    @property
    def available(self):
        return super().available and (self.udid is None or bool(self.device))

def discover(entry, add_entities, entity_class, server_keys, device_keys):
    coordinator = entry.runtime_data
    seen = set()
    add_entities([entity_class(coordinator, entry, key) for key in server_keys])
    def update():
        entities = []
        for device in coordinator.data["devices"]:
            udid = device["udid"]
            if udid not in seen:
                seen.add(udid)
                entities.extend(entity_class(coordinator, entry, key, udid) for key in device_keys)
        if entities:
            add_entities(entities)
    update()
    entry.async_on_unload(coordinator.async_add_listener(update))
