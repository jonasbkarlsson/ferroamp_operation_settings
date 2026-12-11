"""Test ferroamp_operation_settings setup process."""

from pytest_homeassistant_custom_component.common import MockConfigEntry

from homeassistant.helpers.device_registry import (
    async_entries_for_config_entry as async_entries_for_device_config_entry,
    async_get as async_device_registry_get,
)

from custom_components.ferroamp_operation_settings import (
    async_migrate_entry,
    async_setup_entry,
)
from custom_components.ferroamp_operation_settings.const import DOMAIN
from custom_components.ferroamp_operation_settings.coordinator import (
    FerroampOperationSettingsCoordinator,
)

from .const import (
    MOCK_CONFIG_ALL,
    MOCK_CONFIG_ALL_V1,
)

# We can pass fixtures as defined in conftest.py to tell pytest to use the fixture
# for a given test. We can also leverage fixtures and mocks that are available in
# Home Assistant using the pytest_homeassistant_custom_component plugin.
# Assertions allow you to verify that the return value of whatever is on the left
# side of the assertion matches with the right side.


# pylint: disable=unused-argument
# async def test_setup_unload_and_reload_entry(hass, bypass_get_data):
async def test_setup_unload_and_reload_entry(hass):
    """Test entry setup and unload."""
    # Create a mock entry so we don't have to go through config flow
    config_entry = MockConfigEntry(domain=DOMAIN, data=MOCK_CONFIG_ALL, entry_id="test")
    config_entry.add_to_hass(hass)

    # Set up the entry and assert that the values set during setup are where we expect
    # them to be.
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    assert DOMAIN in hass.data and config_entry.entry_id in hass.data[DOMAIN]
    assert isinstance(
        hass.data[DOMAIN][config_entry.entry_id], FerroampOperationSettingsCoordinator
    )

    # Reload the entry and assert that the data from above is still there
    assert await hass.config_entries.async_reload(config_entry.entry_id)
    await hass.async_block_till_done()
    assert DOMAIN in hass.data and config_entry.entry_id in hass.data[DOMAIN]
    assert isinstance(
        hass.data[DOMAIN][config_entry.entry_id], FerroampOperationSettingsCoordinator
    )

    # Unload the entry and verify that the data has been removed
    assert await hass.config_entries.async_unload(config_entry.entry_id)
    await hass.async_block_till_done()
    assert config_entry.entry_id not in hass.data[DOMAIN]


async def test_setup_entry_exception(hass):
    """Test ConfigEntryNotReady when validate_input_sensors returns an error message."""
    config_entry = MockConfigEntry(domain=DOMAIN, data=MOCK_CONFIG_ALL, entry_id="test")
    config_entry.add_to_hass(hass)

    # In this case we are testing the condition where async_setup_entry raises
    # ConfigEntryNotReady using the `error_on_get_data` fixture which simulates
    # an error.
    # TODO: with pytest.raises(ConfigEntryNotReady):
    # TODO:     assert await hass.config_entries.async_setup(config_entry.entry_id)¨


async def test_setup_with_migration_v1(hass):
    """Test entry migration."""
    # Create a mock entry so we don't have to go through config flow
    config_entry = MockConfigEntry(
        domain=DOMAIN, data=MOCK_CONFIG_ALL_V1, entry_id="test", version=1
    )
    config_entry.add_to_hass(hass)

    # Migrate from version 1. Will not be needed.
    assert await async_migrate_entry(hass, config_entry)
    # More asserts to be added later if there will be a migration.

    # Set up the entry and assert that the values set during setup are where we expect
    # them to be.
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    assert DOMAIN in hass.data and config_entry.entry_id in hass.data[DOMAIN]
    assert isinstance(
        hass.data[DOMAIN][config_entry.entry_id], FerroampOperationSettingsCoordinator
    )

    # Reload the entry and assert that the data from above is still there
    # As of v0.13.104 for pytest-homeassistant-custom-component, there seems to be a problem
    # with recreating Mocks for sensor, switch, button, number and select
    # Don't run the following lines for the time being
    # assert await hass.config_entries.async_reload(config_entry.entry_id)
    # assert DOMAIN in hass.data and config_entry.entry_id in hass.data[DOMAIN]
    # assert isinstance(
    #     hass.data[DOMAIN][config_entry.entry_id], FerroampOperationSettingsCoordinator
    # )

    # Unload the entry and verify that the data has been removed
    assert await hass.config_entries.async_unload(config_entry.entry_id)
    assert config_entry.entry_id not in hass.data[DOMAIN]


async def test_setup_with_migration_from_future(hass):
    """Test entry migration."""
    # Create a mock entry so we don't have to go through config flow
    config_entry = MockConfigEntry(
        domain=DOMAIN, data=MOCK_CONFIG_ALL, entry_id="test", version=9999
    )
    config_entry.add_to_hass(hass)

    # Migrate from version 9999
    assert not await async_migrate_entry(hass, config_entry)


async def test_setup_new_integration_name(hass):
    """Test entry setup with new integration name."""
    # Create a mock entry so we don't have to go through config flow
    config_entry = MockConfigEntry(domain=DOMAIN, data=MOCK_CONFIG_ALL, entry_id="test")
    config_entry.add_to_hass(hass)

    # Set up the entry and assert that the values set during setup are where we expect
    # them to be.
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    assert DOMAIN in hass.data and config_entry.entry_id in hass.data[DOMAIN]
    assert isinstance(
        hass.data[DOMAIN][config_entry.entry_id], FerroampOperationSettingsCoordinator
    )

    # Change title
    hass.config_entries.async_update_entry(config_entry, title="New title")

    # Reload the entry and assert that the data from above is still there
    assert await hass.config_entries.async_reload(config_entry.entry_id)
    await hass.async_block_till_done()
    assert DOMAIN in hass.data and config_entry.entry_id in hass.data[DOMAIN]
    assert isinstance(
        hass.data[DOMAIN][config_entry.entry_id], FerroampOperationSettingsCoordinator
    )

    device = async_entries_for_device_config_entry(
        async_device_registry_get(hass), config_entry.entry_id
    )[0]
    # The behvior of HA 2024.6 and older
    # and HA 2024.7 and newer (name is updated) is different.
    assert device.name_by_user == "New title" or device.name == "New title"

    # Change a changed title
    hass.config_entries.async_update_entry(config_entry, title="New title2")

    # Reload the entry and assert that the data from above is still there
    assert await hass.config_entries.async_reload(config_entry.entry_id)
    await hass.async_block_till_done()
    assert DOMAIN in hass.data and config_entry.entry_id in hass.data[DOMAIN]
    assert isinstance(
        hass.data[DOMAIN][config_entry.entry_id], FerroampOperationSettingsCoordinator
    )

    device = async_entries_for_device_config_entry(
        async_device_registry_get(hass), config_entry.entry_id
    )[0]
    # The behvior of HA 2024.6 and older
    # and HA 2024.7 and newer (name is updated) is different.
    assert device.name_by_user == "New title2" or device.name == "New title2"

    # Unload the entry and verify that the data has been removed
    assert await hass.config_entries.async_unload(config_entry.entry_id)
    await hass.async_block_till_done()
    assert config_entry.entry_id not in hass.data[DOMAIN]
