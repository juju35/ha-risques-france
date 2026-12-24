"""Constants for the Risques France integration."""

from __future__ import annotations

from datetime import timedelta
from typing import Final

DOMAIN: Final = "risques_france"
VERSION: Final = "1.0.0"

# How far around the home the industrial sites are looked for, in kilometres.
CONF_RADIUS: Final = "radius"
DEFAULT_RADIUS: Final = 5

UPDATE_INTERVAL: Final = timedelta(hours=12)
# After a failure: asked again sooner, then less and less often.
RETRY_INTERVAL: Final = timedelta(minutes=30)
# How long what was read stays shown while Géorisques does not answer.
KEPT: Final = timedelta(days=2)
# What was damaged is declared to the insurer within 30 days of the publication of the order in the Journal officiel
# (article L125-2 of the Code des assurances).
CLAIM_DAYS: Final = 30
# How many industrial sites, the nearest ones, and orders, the latest ones, the sensors list.
MAX_SITES: Final = 10
MAX_ORDERS: Final = 40

FRONTEND_URL: Final = "/risques_france_static"
CARD_FILENAME: Final = "risques-card.js"
