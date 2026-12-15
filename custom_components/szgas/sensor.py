"""Sensors for Suzhou Gas."""

from __future__ import annotations

from datetime import date
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfVolume
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, VALVE_STATUS


def _to_float(value: Any) -> float | None:
    try:
        return float(str(value))
    except (TypeError, ValueError):
        return None


def _fmt_date(value: Any) -> str | None:
    """20261215 -> 2026-12-15."""
    s = str(value or "")
    if len(s) == 8 and s.isdigit():
        return f"{s[:4]}-{s[4:6]}-{s[6:8]}"
    return s or None


class SzgasSensor(CoordinatorEntity, SensorEntity):
    """Base: one device per config entry."""

    _attr_has_entity_name = True

    def __init__(self, coordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._entry = entry
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="苏州燃气",
            manufacturer="苏州燃气集团",
        )


class SzgasBalanceSensor(SzgasSensor):
    """余额（负数=欠费），取 NB 表最新上报。"""

    _attr_name = "燃气余额"
    _attr_device_class = SensorDeviceClass.MONETARY
    _attr_native_unit_of_measurement = "CNY"
    _attr_icon = "mdi:account-cash"

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_balance"

    @property
    def native_value(self) -> float | None:
        latest = self.coordinator.data.get("latest")
        if latest:
            return _to_float(latest.get("balance"))
        customer = (self.coordinator.data.get("cust") or {}).get("customer") or {}
        return _to_float(customer.get("balance"))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        latest = self.coordinator.data.get("latest") or {}
        return {"数据日期": _fmt_date(latest.get("upLoadTime"))}


class SzgasReadingSensor(SzgasSensor):
    """累计表读数 —— 可直接接入 HA 能源面板（燃气）。"""

    _attr_name = "表读数"
    _attr_device_class = SensorDeviceClass.GAS
    _attr_native_unit_of_measurement = UnitOfVolume.CUBIC_METERS
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_icon = "mdi:counter"

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_reading"

    @property
    def native_value(self) -> float | None:
        latest = self.coordinator.data.get("latest")
        if latest:
            return _to_float(latest.get("curRead"))
        customer = (self.coordinator.data.get("cust") or {}).get("customer") or {}
        return _to_float(customer.get("curread"))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        customer = ((self.coordinator.data or {}).get("cust") or {}).get("customer") or {}
        latest = (self.coordinator.data or {}).get("latest") or {}
        return {
            "户名": customer.get("custName"),
            "地址": customer.get("address"),
            "表类型": customer.get("mtrtype"),
            "表号": latest.get("mtrId"),
            "抄表日期": customer.get("readdate"),
            "阶梯年累计(m³)": _to_float(customer.get("stepAddUpTc")),
            "阶梯一档(m³)": _to_float(customer.get("step1stddtc")),
            "阶梯二档(m³)": _to_float(customer.get("step2stddtc")),
            "客户号": customer.get("custid"),
        }


class SzgasDailyUsageSensor(SzgasSensor):
    """当日用气量（NB 表每日上报的 tc）。"""

    _attr_name = "今日用量"
    _attr_native_unit_of_measurement = UnitOfVolume.CUBIC_METERS
    _attr_state_class = SensorStateClass.TOTAL
    _attr_icon = "mdi:fire"

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_daily_usage"

    @property
    def native_value(self) -> float | None:
        latest = self.coordinator.data.get("latest")
        if not latest:
            return None
        return _to_float(latest.get("tc"))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        yesterday = self.coordinator.data.get("yesterday") or {}
        latest = self.coordinator.data.get("latest") or {}
        return {
            "数据日期": _fmt_date(latest.get("upLoadTime")),
            "昨日用量": _to_float(yesterday.get("tc")),
        }


class SzgasValveSensor(SzgasSensor):
    """阀门状态（NB 表 valveStatus）。"""

    _attr_name = "阀门状态"
    _attr_icon = "mdi:valve"

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_valve"

    @property
    def native_value(self) -> str | None:
        latest = self.coordinator.data.get("latest")
        if not latest:
            return None
        raw = str(latest.get("valveStatus") or "")
        return VALVE_STATUS.get(raw, raw or None)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Create all szgas sensors."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            SzgasBalanceSensor(coordinator, entry),
            SzgasReadingSensor(coordinator, entry),
            SzgasDailyUsageSensor(coordinator, entry),
            SzgasValveSensor(coordinator, entry),
        ]
    )
