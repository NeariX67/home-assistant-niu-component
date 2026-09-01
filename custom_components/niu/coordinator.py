"""Data update coordinator for the Niu integration."""
from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import NiuApi, NiuApiError
from .const import CONF_UPDATE_INTERVAL, DEFAULT_UPDATE_INTERVAL

_LOGGER = logging.getLogger(__name__)


class NiuDataUpdateCoordinator(DataUpdateCoordinator[NiuApi]):
    """Fetches every Niu endpoint used by this integration in one polling pass.

    Entities read live values off `coordinator.api` (exposed via `NiuEntity.api`)
    rather than off `coordinator.data`, since the API client already holds the
    parsed response for each endpoint.
    """

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, api: NiuApi) -> None:
        self.api = api
        minutes = entry.options.get(CONF_UPDATE_INTERVAL, DEFAULT_UPDATE_INTERVAL)
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"niu-{api.sn}",
            update_interval=timedelta(minutes=minutes),
        )

    @property
    def update_interval_minutes(self) -> int:
        """The current polling interval in minutes."""
        if self.update_interval is None:
            return DEFAULT_UPDATE_INTERVAL
        return int(self.update_interval.total_seconds() // 60)

    def set_update_interval_minutes(self, minutes: int) -> None:
        """Change the polling interval and remember it across restarts.

        Home Assistant only reads `update_interval` when it schedules the poll
        *after* the one already pending, so a shorter interval wouldn't take
        effect for a whole old-length cycle. Callers therefore follow this with a
        refresh, which re-arms the timer at the new interval right away.
        """
        self.update_interval = timedelta(minutes=minutes)
        self.hass.config_entries.async_update_entry(
            self.config_entry,
            options={**self.config_entry.options, CONF_UPDATE_INTERVAL: minutes},
        )

    async def _async_update_data(self) -> NiuApi:
        try:
            await self.hass.async_add_executor_job(self.api.update_all)
        except NiuApiError as err:
            raise UpdateFailed(str(err)) from err
        return self.api
