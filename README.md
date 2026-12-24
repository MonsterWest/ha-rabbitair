# Rabbit Air (with filter life)

A copy of Home Assistant's built-in [Rabbit Air integration](https://www.home-assistant.io/integrations/rabbitair) from Home Assistant 2026.12.3, with these additions:

- **Filter life** sensor: the filter's remaining life as a percentage of its full life, rounded down like in the Rabbit Air app.
- **PM1, PM2.5 and PM10** sensors, in µg/m³.
- **Diagnostics**: the purifier's last report, exactly as sent. The access token isn't included.

Each sensor appears only if the purifier reports it.

While it's installed, it replaces the built-in integration. Your existing setup, entities and history are kept. Remove it and restart Home Assistant to go back to the built-in one.

This is a stopgap until filter life is part of Home Assistant itself.

Based on code from [Home Assistant](https://github.com/home-assistant/core), used and modified under the Apache License 2.0 (see `LICENSE.md`). Changed files: `sensor.py`, `strings.json`, `icons.json`, `manifest.json`. Added files: `diagnostics.py`, `translations/en.json`.
