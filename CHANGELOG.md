# Changelog

## 1.1.0 - 2027-01-01

### Features
- **`animations: false`**: stops everything that moves in one card, its animations and its transitions, and keeps its states and its buttons. In YAML and in the visual editor, for the full card and the mini card. Nothing changes without it, and the reduced motion setting of the system still stops them everywhere.

## 1.0.3 - 2027-01-01

### Fixes
- **Integration icon**: a flooded house with a warning badge, in the common style of the integrations.

### Performance
- The JavaScript files of the release are minified: they are about a quarter smaller, so dashboards download and read them faster. Nothing else changes.
- The card shows faster the first time after an update, away from home above all: Home Assistant now sends the files of the integration compressed, 40 KB instead of 180 KB

## 1.0.2 - 2026-12-27

### Fixes
- With the classic header (`illustration: false`), a page scrolled to its end no longer moves up when the card is drawn again.

## 1.0.1 - 2026-12-24

### Fixes

- When Géorisques does not answer, the sensors keep what was known for two days, and it is asked again after 30 minutes, then less and less often; they were unavailable for 12 hours
- An answer refused by Géorisques is no longer taken for a place without clay
- Cards: the header is easier to read over the hills

## 1.0.0 - 2026-12-24

### Features

- First version: the risks of a place in France from the public data of Géorisques, without any account
- Natural disaster orders of the municipality, with the days left to declare a new one to the insurer
- Clay, floods, radon and earthquakes on their scale, and the other risks of the official report
- Industrial sites around, the nearest first
- `custom:risques-card` and `custom:risques-mini-card`, shipped with the integration, in tiles or as a house over its ground
- Illustrated village header, by day and by night
