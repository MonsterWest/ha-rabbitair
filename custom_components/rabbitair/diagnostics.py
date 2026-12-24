"""Diagnostics for Rabbit Air: every value the purifier reports, as sent."""

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from .coordinator import RabbitAirConfigEntry

TO_REDACT = {"tag_uid"}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: RabbitAirConfigEntry
) -> dict[str, Any]:
    """Return the purifier's last raw report. The access token isn't in it."""
    return {"state": async_redact_data(dict(entry.runtime_data.data.data), TO_REDACT)}
