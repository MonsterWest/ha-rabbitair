"""Test the copy replaces the built-in integration and reads real reports."""

from unittest.mock import patch

import pytest
from pytest_homeassistant.common import MockConfigEntry
from rabbitair.response import State

from homeassistant.helpers import entity_registry as er
from homeassistant.loader import async_get_integration

MAC = "d4:8a:fc:00:00:01"
BASE = {"model": 3, "firmware": [1, 0, 0, 7], "power": True, "mode": 0, "speed": 1,
        "quality": 4, "v": "2.4.4", "tag_uid": [1, 2, 3], "pm_sensor": [3, 5, 8]}
pytestmark = pytest.mark.usefixtures("mock_async_zeroconf", "enable_custom_integrations")


def _entry(hass):
    entry = MockConfigEntry(domain="rabbitair", title="Rabbit Air", unique_id=MAC,
        data={"host": "1.1.1.1", "access_token": "0" * 32, "mac": MAC.upper()})
    entry.add_to_hass(hass)
    return entry


@pytest.mark.parametrize(("extra", "expected"), [
    ({"filter_life": 394200, "filter_timer": 525600}, "75"),
    ({"filter_life": 0, "filter_timer": 525600}, "0"),
    ({"filter_life": 87703, "filter_timer": 525600}, "16"),
    ({}, None),
    ({"filter_life": 100}, None),
])
async def test_copy(hass, extra, expected) -> None:
    """The copy loads, keeps entity IDs and unique IDs, and adds filter life."""
    integration = await async_get_integration(hass, "rabbitair")
    assert not integration.is_built_in
    entry = _entry(hass)
    with patch("rabbitair.client.Client.get_state", return_value=State({**BASE, **extra})) as get_state:
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        assert hass.states.get("fan.rabbit_air").state == "on"
        assert hass.states.get("sensor.rabbit_air_air_quality").state == "highest"
        reg = er.async_get(hass)
        assert reg.async_get("fan.rabbit_air").unique_id == MAC
        assert reg.async_get("sensor.rabbit_air_air_quality").unique_id == f"{MAC}_air_quality"
        state = hass.states.get("sensor.rabbit_air_filter_life")
        assert (state.state if state else None) == expected
        assert [hass.states.get(f"sensor.rabbit_air_{k}").state for k in ("pm1", "pm2_5", "pm10")] == ["3", "5", "8"]

        from custom_components.rabbitair.diagnostics import async_get_config_entry_diagnostics
        diag = await async_get_config_entry_diagnostics(hass, entry)
        assert diag["state"]["pm_sensor"] == [3, 5, 8]
        assert diag["state"]["tag_uid"] == "**REDACTED**"
        assert "0" * 32 not in str(diag)

        if expected:  # power cut: goes unavailable, then returns with its value
            get_state.side_effect = TimeoutError
            await entry.runtime_data.async_refresh()
            await hass.async_block_till_done()
            assert hass.states.get("sensor.rabbit_air_filter_life").state == "unavailable"
            get_state.side_effect = None
            await entry.runtime_data.async_refresh()
            await hass.async_block_till_done()
            assert hass.states.get("sensor.rabbit_air_filter_life").state == expected
        assert await hass.config_entries.async_unload(entry.entry_id)
