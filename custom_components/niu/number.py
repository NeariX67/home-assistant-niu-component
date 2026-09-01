"""Charging-power, volume and polling-interval numbers for the Niu integration."""
from __future__ import annotations

import logging

from homeassistant.components.number import NumberDeviceClass, NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory, UnitOfPower, UnitOfTime
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, MAX_UPDATE_INTERVAL, MIN_UPDATE_INTERVAL
from .coordinator import NiuDataUpdateCoordinator
from .entity import NiuEntity

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: NiuDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]
    entities: list[NiuEntity] = []
    if coordinator.api.supports_charge_power():
        entities.append(NiuChargePowerNumber(coordinator))
    if coordinator.api.sound_volume_max:
        entities.append(NiuVolumeNumber(coordinator))
    entities.append(NiuUpdateIntervalNumber(coordinator))
    async_add_entities(entities)


class NiuChargePowerNumber(NiuEntity, NumberEntity):
    """Sets the scooter's charging power to any value within its reported range."""

    _attr_name = "Charging Power"
    _attr_icon = "mdi:ev-station"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_device_class = NumberDeviceClass.POWER
    _attr_native_unit_of_measurement = UnitOfPower.WATT
    _attr_native_step = 1
    _attr_mode = NumberMode.BOX

    def __init__(self, coordinator: NiuDataUpdateCoordinator) -> None:
        super().__init__(coordinator, "charge_power")
        self._update_from_data()

    def _update_from_data(self) -> None:
        charge_power_range = self.api.charge_power_range
        # No range reported (e.g. not currently charging on some scooters): fall
        # back to 0/0 instead of leaving the entity without valid bounds.
        if charge_power_range:
            self._attr_native_min_value = float(charge_power_range[0])
            self._attr_native_max_value = float(charge_power_range[1])
        else:
            self._attr_native_min_value = 0
            self._attr_native_max_value = 0
        current = self.api.charge_power_current
        self._attr_native_value = float(current) if current else None

    @callback
    def _handle_coordinator_update(self) -> None:
        self._update_from_data()
        super()._handle_coordinator_update()

    async def async_set_native_value(self, value: float) -> None:
        await self.hass.async_add_executor_job(self.api.set_charge_power, int(value))
        self._attr_native_value = int(value)
        self.async_write_ha_state()
        await self.coordinator.async_request_refresh()


class NiuVolumeNumber(NiuEntity, NumberEntity):
    """Sets the scooter's horn/alert volume level."""

    _attr_name = "Volume"
    _attr_icon = "mdi:volume-high"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_native_min_value = 0
    _attr_native_step = 1

    def __init__(self, coordinator: NiuDataUpdateCoordinator) -> None:
        super().__init__(coordinator, "volume")
        self._update_from_data()

    def _update_from_data(self) -> None:
        self._attr_native_max_value = self.api.sound_volume_max
        self._attr_native_value = self.api.sound_volume_current

    @callback
    def _handle_coordinator_update(self) -> None:
        self._update_from_data()
        super()._handle_coordinator_update()

    async def async_set_native_value(self, value: float) -> None:
        await self.hass.async_add_executor_job(self.api.set_volume, int(value))
        self._attr_native_value = int(value)
        self.async_write_ha_state()
        await self.coordinator.async_request_refresh()


class NiuUpdateIntervalNumber(NiuEntity, NumberEntity):
    """Sets how often the Niu cloud API is polled, in minutes.

    Disabled by default: enable it only to deviate from the default interval, for
    instance to throttle requests overnight.
    """

    _attr_name = "Update Interval"
    _attr_icon = "mdi:timer-sync-outline"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_entity_registry_enabled_default = False
    _attr_device_class = NumberDeviceClass.DURATION
    _attr_native_unit_of_measurement = UnitOfTime.MINUTES
    _attr_native_min_value = MIN_UPDATE_INTERVAL
    _attr_native_max_value = MAX_UPDATE_INTERVAL
    _attr_native_step = 1
    _attr_mode = NumberMode.BOX

    def __init__(self, coordinator: NiuDataUpdateCoordinator) -> None:
        super().__init__(coordinator, "update_interval")

    @property
    def native_value(self) -> float:
        # Read straight off the coordinator rather than cached in _update_from_data:
        # this setting isn't part of the polled data.
        return self.coordinator.update_interval_minutes

    async def async_set_native_value(self, value: float) -> None:
        self.coordinator.set_update_interval_minutes(int(value))
        self.async_write_ha_state()
        # Not just to pick up fresh data: completing a refresh is what re-arms the
        # poll timer, so without this a shortened interval would only start
        # applying after the already-scheduled poll finally fires.
        await self.coordinator.async_request_refresh()
