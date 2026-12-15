"""Config flow for Suzhou Gas."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    TextSelector,
)

from .api import SzgasApiClient, SzgasError
from .const import CONF_CUSTID, CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL, DOMAIN

STEP_USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_CUSTID): str,
        vol.Optional(
            CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL
        ): NumberSelector(
            NumberSelectorConfig(
                min=3600, max=86400, step=60, mode=NumberSelectorMode.BOX
            )
        ),
    }
)


async def _validate(hass: HomeAssistant, custid: str) -> dict[str, str]:
    """Probe the custid; return {field: error} or {}."""
    client = SzgasApiClient(async_get_clientsession(hass), custid)
    try:
        snapshot = await client.async_get_snapshot()
    except SzgasError as err:
        return {CONF_CUSTID: f"验证失败: {err}"}
    latest = snapshot.get("latest")
    if latest is None and not (snapshot.get("cust", {}).get("customer")):
        return {CONF_CUSTID: "客户号存在但无数据"}
    return {}


class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle the szgas config flow."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Enter the customer number (客户号)."""
        errors: dict[str, str] = {}
        if user_input is not None:
            custid = user_input[CONF_CUSTID].strip()
            errors = await _validate(self.hass, custid)
            if not errors:
                return self.async_create_entry(
                    title=f"苏州燃气 {custid}", data={**user_input, CONF_CUSTID: custid}
                )
        return self.async_show_form(
            step_id="user", data_schema=STEP_USER_SCHEMA, errors=errors
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> OptionsFlowHandler:
        """Return the options flow."""
        return OptionsFlowHandler()


class OptionsFlowHandler(config_entries.OptionsFlow):
    """Adjust the polling interval."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Manage the options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        current = self.config_entry.options or self.config_entry.data
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_SCAN_INTERVAL,
                        default=current.get(
                            CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL
                        ),
                    ): NumberSelector(
                        NumberSelectorConfig(
                            min=3600, max=86400, step=60, mode=NumberSelectorMode.BOX
                        )
                    ),
                }
            ),
        )
