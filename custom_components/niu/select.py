"""Charging-limit and sound-theme select entities for the Niu integration."""
from __future__ import annotations

import logging

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import NiuDataUpdateCoordinator
from .entity import NiuEntity

_LOGGER = logging.getLogger(__name__)


# Confirmed from the Niu app's own UI; the align endpoint doesn't enumerate these.
CHARGE_LIMIT_VALUES = ("80", "85", "90", "95", "100")


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: NiuDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]
    entities: list[NiuEntity] = []
    if coordinator.api.supports_charging_limit():
        entities.append(NiuChargeLimitSelect(coordinator))
    if coordinator.api.supports_sound_theme():
        entities.append(NiuSoundThemeSelect(coordinator))
    async_add_entities(entities)


class NiuChargeLimitSelect(NiuEntity, SelectEntity):
    """Caps how full the scooter is allowed to charge its battery, as a percentage."""

    _attr_name = "Charging Limit"
    _attr_icon = "mdi:battery-charging-high"
    _attr_entity_category = EntityCategory.CONFIG
    # SelectEntity has no native_unit_of_measurement; fold the "%" into the options themselves.
    _attr_options = [f"{value}%" for value in CHARGE_LIMIT_VALUES]

    def __init__(self, coordinator: NiuDataUpdateCoordinator) -> None:
        super().__init__(coordinator, "charging_limit")
        self._update_from_data()

    def _update_from_data(self) -> None:
        current = self.api.charging_limit_current
        self._attr_current_option = f"{current}%" if current else None

    @callback
    def _handle_coordinator_update(self) -> None:
        self._update_from_data()
        super()._handle_coordinator_update()

    async def async_select_option(self, option: str) -> None:
        value = option.removesuffix("%")
        await self.hass.async_add_executor_job(self.api.set_charging_limit, value)
        self._attr_current_option = option
        self.async_write_ha_state()
        await self.coordinator.async_request_refresh()


class NiuSoundThemeSelect(NiuEntity, SelectEntity):
    """Picks the scooter's sound-effect theme, the same setting the Niu app offers."""

    _attr_name = "Sound Theme"
    _attr_icon = "mdi:music-box-multiple"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator: NiuDataUpdateCoordinator) -> None:
        super().__init__(coordinator, "sound_theme")
        self._update_from_data()

    def _update_from_data(self) -> None:
        # The API names the themes itself (Standard/Techno/Gaming), so offer those
        # names and map the picked one back to the raw value it expects.
        themes = self.api.sound_theme_options
        current = self.api.sound_theme_current
        # Never leave a current option that isn't among the offered ones; Home
        # Assistant logs that as an error and the entity looks broken.
        if current and current not in themes:
            themes = {**themes, current: current}
        self._values_by_name = {name: value for value, name in themes.items()}
        self._attr_options = list(self._values_by_name)
        self._attr_current_option = themes.get(current) if current else None

    @callback
    def _handle_coordinator_update(self) -> None:
        self._update_from_data()
        super()._handle_coordinator_update()

    async def async_select_option(self, option: str) -> None:
        value = self._values_by_name[option]
        await self.hass.async_add_executor_job(self.api.set_sound_theme, value)
        self._attr_current_option = option
        self.async_write_ha_state()
        await self.coordinator.async_request_refresh()
