async def async_get_config_entry_diagnostics(hass, entry):
    coordinator = entry.runtime_data
    data = coordinator.data or {}
    return {"available": coordinator.last_update_success, "device_count": len(data.get("devices", [])), "active_backups": data.get("backup_in_progress_count")}
