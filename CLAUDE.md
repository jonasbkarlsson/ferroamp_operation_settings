# Ferroamp Operation Settings

Home Assistant custom integration (HACS) for reading and writing Ferroamp Portal
Operation Settings. Domain: `ferroamp_operation_settings`. The Portal API is
cloud-based and fragile; there is no local API.

## Compatibility

- Minimum Home Assistant: 2024.12.5 (`hacs.json`, `README.md`). Python 3.13+.
- Matrix: `bash scripts/pytest_all_ha_versions_python313` (HA 2024.12.5-2025.6.3).
- Do not adopt APIs newer than the minimum unconditionally; branch on
  `MAJOR_VERSION`/`MINOR_VERSION` or use an existing compatibility helper.
- CI: Black, hassfest, HACS validation, pytest, coverage.

## Layout notes

- Package: `custom_components/ferroamp_operation_settings/`
  (`helpers/api.py` is the OAuth/Portal client).
- `config/` is a local HA dev instance (`scripts/develop`), not source.

## Architecture

- One `FerroampOperationSettingsCoordinator` per config entry in
  `hass.data[DOMAIN][entry.entry_id]`.
- Polling is disabled; state refreshes only via the Get Data button or startup.
  Get Data reads the EMS config into entities; Update sends entity values to
  the Portal.
- Credentials are config-entry data. Never log passwords, tokens, or
  credential-bearing payloads.

## Conventions

- Constants (entity names, modes, statuses) go in `const.py`; no duplicated strings.
- Common entity behavior in `entity.py`; platform-specific in the platform file.
- Entity unique IDs: config-entry ID + entity name.
- Every platform must call `coordinator.platform_started(Platform)` after setup.
- On unload, call the unsubscribers in `coordinator.listeners`.
- Reload via `hass.config_entries.async_reload(entry.entry_id)`; never call
  `async_setup_entry` directly on a loaded entry.

## Testing

- `pytest tests/` (or a single file). API calls are mocked in `tests/conftest.py`;
  keep tests offline and free of pycares cleanup issues.
- Use `MockConfigEntry` and the real lifecycle: `hass.config_entries.async_setup`,
  `async_unload`, `async_reload`. Do not use `mock_state` with direct
  `async_setup_entry` calls; recent HA rejects it.
- Entity changes: test setup plus `get_data`/update behavior.
- Format with Black (88 columns), pinned in `requirements_style.txt`; CI runs
  `black --check --diff .`. Use `python3 -m black` so the pinned version is used.
