"""Manual refresh button for the Niu integration."""
from __future__ import annotations

import logging

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import NiuDataUpdateCoordinator
from .entity import NiuEntity

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: NiuDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([NiuRefreshButton(coordinator)])


class NiuRefreshButton(NiuEntity, ButtonEntity):
    """Polls the Niu cloud API right away instead of waiting for the next cycle.

    Handy in automations that change a setting (volume, sound theme, ...) or that
    know the scooter is about to be used, e.g. when the garage door closes.
    """

    _attr_name = "Refresh"
    _attr_icon = "mdi:refresh"

    def __init__(self, coordinator: NiuDataUpdateCoordinator) -> None:
        super().__init__(coordinator, "refresh")

    async def async_press(self) -> None:
        # Debounced rather than a straight async_refresh() so repeated presses
        # can't hammer the cloud API; the first press still goes out immediately.
        await self.coordinator.async_request_refresh()
