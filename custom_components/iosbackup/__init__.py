from datetime import timedelta
import aiohttp
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
import logging
from .api import fetch_status

DOMAIN = "iosbackup"
PLATFORMS = ["sensor", "binary_sensor", "button"]

async def async_setup_entry(hass, entry):
    async def update():
        try:
            return await fetch_status(async_get_clientsession(hass), entry.data)
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise UpdateFailed("Unable to retrieve iOS Backup status") from err
    coordinator = DataUpdateCoordinator(hass, logging.getLogger(__name__), name=DOMAIN, update_method=update, update_interval=timedelta(seconds=30))
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True

async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
