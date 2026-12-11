"""Helpers for config_flow"""

import logging
from typing import Any
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import async_get as async_device_registry_get
from homeassistant.helpers.device_registry import (
    DeviceEntry,
    DeviceRegistry,
    async_entries_for_config_entry,
)

from custom_components.ferroamp_operation_settings.helpers.api import FerroampApiClient

# pylint: disable=relative-beyond-top-level
from ..const import (
    CONF_LOGIN_EMAIL,
    CONF_LOGIN_PASSWORD,
    CONF_SYSTEM_ID,
    DOMAIN,
    NAME,
)

_LOGGER = logging.getLogger(__name__)


class FlowValidator:
    """Validator of flows"""

    @staticmethod
    async def validate_step_user(
        hass: HomeAssistant, user_input: dict[str, Any]
    ) -> list[str]:
        """Validate step_user"""

        session = async_get_clientsession(hass)
        client = FerroampApiClient(
            user_input[CONF_SYSTEM_ID],
            user_input[CONF_LOGIN_EMAIL],
            user_input[CONF_LOGIN_PASSWORD],
            session,
        )

        # Validate System ID, login email and password
        if await client.async_get_data() is None:
            _LOGGER.debug("Failed to get data!")
            return ("base", "login_failed")

        return None


class DeviceNameCreator:
    """Class that creates the name of the new device"""

    @staticmethod
    def create(hass: HomeAssistant) -> str:
        """Create device name"""
        device_registry: DeviceRegistry = async_device_registry_get(hass)
        # Find existing Ferroamp Operation Settings devices
        ev_devices: list[DeviceEntry] = []
        for entry in hass.config_entries.async_entries(DOMAIN):
            for device in async_entries_for_config_entry(
                device_registry, entry.entry_id
            ):
                if device not in ev_devices:
                    ev_devices.append(device)
        # If this is the first device. just return NAME
        if len(ev_devices) == 0:
            return NAME
        # Find the highest number at the end of the name
        higest = 1
        for device in ev_devices:
            device_name: str = device.name
            if device_name == NAME:
                pass
            else:
                try:
                    device_number = int(device_name[len(NAME) :])
                    if device_number > higest:
                        higest = device_number
                except ValueError:
                    pass
        # Add ONE to the highest value and append after NAME
        return f"{NAME} {higest+1}"
