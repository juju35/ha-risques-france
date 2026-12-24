# Risques France Integration — Agent Context

## Purpose
The natural and industrial risks of a place in France, and the natural disaster orders to declare to the insurer. Reads
Géorisques (API v1, no key), no dependency. Ships its own Lovelace cards, served by the integration.

## Architecture

```
custom_components/risques_france/
├── __init__.py        # Setup; serves the cards; forgets the claims made when a place is removed
├── api.py             # GeorisquesApi: the REST client, its errors, bounded answers and pages
├── analysis.py        # Pure functions: levels, sites, orders, claims
├── coordinator.py     # RisquesCoordinator (entry.runtime_data): reads every 12 hours, keeps the claims made (Store)
├── entity.py          # The device and the names the entities share
├── sensor.py          # Clay, flood, radon, earthquakes, other risks, industrial sites, orders
├── binary_sensor.py   # An order to declare; written again at midnight (days left)
├── button.py          # The most urgent claim is made
├── config_flow.py     # Place, reconfigure, radius (options)
├── diagnostics.py     # Levels and counts, no place
├── const.py           # Constants, VERSION
└── frontend/risques-card.js   # Assembled from src/risques-card/, not committed
```

## Géorisques, as observed
- `latlon` is `longitude,latitude`. Dates of the orders are `DD/MM/YYYY`.
- Lists: `data`, `page`, `total_pages`; `next` names an internal server, never follow it: ask the pages by number.
- `resultats_rapport_risque` gives the commune (INSEE code) and each risk, for the commune and for the address:
  « Risque Existant », « Risque Concerne », « Risque non Concerne ». `rga` is one object, not a list.
- `gaspar/pprn` ignores the commune: the prevention plans cannot be asked for a place, so the card does not tell them.

## Rules
- Errors of aiohttp hold the address asked, with the coordinates of the home: `api.py` replaces them (`from None`).
- 30 days to declare after the publication in the Journal officiel: article L125-2 of the Code des assurances (`CLAIM_DAYS`).
- The lists of the attributes are kept out of the recorder (`_unrecorded_attributes`).

## Release
The version is in `manifest.json`, `const.py` and `RISQUES_CARD_VERSION`; see `CLAUDE.md`.
