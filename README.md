# ha-risques-france

<!-- ha-marketplace:exclude-start -->
[![Marketplace](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg)](https://www.home-assistant.io/integrations/marketplace/)
[![HACS Validation](https://github.com/juju35/ha-risques-france/actions/workflows/hacs.yml/badge.svg)](https://github.com/juju35/ha-risques-france/actions/workflows/hacs.yml)
[![Validate](https://github.com/juju35/ha-risques-france/actions/workflows/validate.yml/badge.svg)](https://github.com/juju35/ha-risques-france/actions/workflows/validate.yml)
[![Lint](https://github.com/juju35/ha-risques-france/actions/workflows/lint.yml/badge.svg)](https://github.com/juju35/ha-risques-france/actions/workflows/lint.yml)
[![Release](https://img.shields.io/github/v/release/juju35/ha-risques-france)](https://github.com/juju35/ha-risques-france/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/juju35/ha-risques-france/blob/main/LICENSE)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/julienstep9)
<!-- ha-marketplace:exclude-end -->

<p align="center"><img src="https://raw.githubusercontent.com/juju35/ha-risques-france/main/custom_components/risques_france/brand/icon.png" alt="Risques France" width="120"></p>

<p align="center">💛 <b>Free and open source.</b> Support my work with a coffee or a <a href="https://github.com/juju35/ha-risques-france">star on GitHub ⭐</a><br>
<a href="https://buymeacoffee.com/julienstep9"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" height="36"></a></p>

Home Assistant integration that follows **what can happen to a home in France**, from the public data of the State ([Géorisques](https://www.georisques.gouv.fr)), with Lovelace cards included: clay, floods, radon, earthquakes, industrial sites, and above all the **natural disaster orders** of your municipality, with the **days left to declare** a new one to your insurer.

[![Open your Home Assistant instance and open a repository inside the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=juju35&repository=ha-risques-france&category=integration)

| Card | Type | What it shows |
|---|---|---|
| [Risques](#card) | `custom:risques-card` | An order to declare first, then the risks, what is around and the past orders |
| [Risques mini](#mini-card) | `custom:risques-mini-card` | The order to declare or the risks marked, on one line, with a zoom to the full card |

| The risks | A new order |
|---|---|
| <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/juju35/ha-risques-france/main/screenshots/card-dark.png"><img src="https://raw.githubusercontent.com/juju35/ha-risques-france/main/screenshots/card.png" alt="The risks of a home" width="400"></picture> | <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/juju35/ha-risques-france/main/screenshots/card-order-dark.png"><img src="https://raw.githubusercontent.com/juju35/ha-risques-france/main/screenshots/card-order.png" alt="An order to declare" width="400"></picture> |

## Features

- **A new order is told**: when a natural disaster order is published for your municipality, a sensor turns on with the days left: damage is declared to the insurer within 30 days of the publication. The *Done* button takes it away
- **Four risks of the place**, each on its scale: the shrinking and swelling of clay, floods (at the address or elsewhere in the municipality), radon, earthquakes
- **The other risks** of the official report: rising groundwater, forest fire, polluted ground, pipelines, dam, old mines…
- **Industrial sites** within the distance you choose, the nearest first, those under the Seveso directive marked
- **Past orders** on a line of years, one by one below
- Two views: **tiles**, or **the house over its ground** with a label on each risk
- `custom:risques-card` and `custom:risques-mini-card`, **shipped with the integration** and loaded automatically, with a visual editor
- **Sensors** for your automations, one per risk
- **Illustrated header**: a village over its ground cut open, the order hanging over the river when there is one; night with a dark theme
- **No account, no key**. Several places can be followed
- English, French, German, Spanish, Serbian (Cyrillic and Latin), Italian, Dutch, Portuguese, Polish, Romanian, Danish, Swedish, Bulgarian, Russian, Ukrainian, Hungarian, Slovak, Czech, Slovenian, Latvian and Greek

> [!IMPORTANT]
> The card repeats public data; it does not replace the official report for a sale or a rental, the map at the town hall, nor your insurance contract. The date of an order is the one Géorisques gives, which can be late on the *Journal officiel*.

## Prerequisites

- Home Assistant 2025.8 or later
- A place in France, overseas included where Géorisques has data
- An Internet connection: the data is read twice a day

<!-- ha-marketplace:exclude-start -->
## Installation

### Via the Marketplace (recommended)

Click the button below to add the repository directly:

[![Add to the Marketplace](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=juju35&repository=ha-risques-france&category=integration)

Then click **Install** and restart Home Assistant.

Or manually:

1. Open **Settings → Marketplace → Add from link** (top right; this needs a GitHub account connected)
2. Add `https://github.com/juju35/ha-risques-france` — Type: **Integration**
3. Open **Risques France** and click **Install**
4. Restart Home Assistant

The cards are **part of the integration**: at startup they are added to the dashboard resources (`/risques_france_static/risques-card.js`, module). After an install or an update, restart Home Assistant and refresh the browser (clear the companion app cache if needed).

If your dashboards are in YAML mode, the cards are loaded on every page without going through the resources.

### Manual

1. Download `risques_france.zip` from the [latest release](https://github.com/juju35/ha-risques-france/releases/latest) (the repository alone does not hold the built cards)
2. Unzip it into `/config/custom_components/risques_france/`
3. Restart Home Assistant
<!-- ha-marketplace:exclude-end -->

## Configuration

### Integration

[![Add integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=risques_france)

1. **Settings → Devices & services → Add integration → Risques France**: the place, your home by default. The integration takes the name of its municipality.
2. **Configure** changes how far around the industrial sites are looked for: 5 km by default, from 1 to 10.
3. **Reconfigure** changes the place.

The coordinates of the place are sent to Géorisques (`georisques.gouv.fr`, over HTTPS), which needs them to answer. Nothing else is sent, and to nobody else.

### Card

Add the **Risques** card from the card picker: every option is in the visual editor. In YAML:

```yaml
type: custom:risques-card
```

```yaml
type: custom:risques-mini-card
```

Every option, at its default:

```yaml
type: custom:risques-card
title: Risks
view: tiles
show_title: true
show_subtitle: true
show_others: true
show_sites: true
show_orders: true
illustration: true
illustration_theme: auto
```

| Option | Type | Default | Description |
|---|---|---|---|
| `place` | string | the first one | Both: the place to show, when several are followed (the id of its device, chosen by name in the editor) |
| `view` | string | `tiles` | Both: `tiles`, or `house`, the house over its ground |
| `title` | string | Risks (translated) | Both: title of the card |
| `show_title` | boolean | `true` | Both: show the title |
| `show_subtitle` | boolean | `true` | Both: the line under the title |
| `show_others` | boolean | `true` | Both: the other risks |
| `show_sites` | boolean | `true` | Both: the industrial sites |
| `show_orders` | boolean | `true` | Both: the past orders |
| `illustration` | boolean | `true` | Both: the illustrated header |
| `animations` | boolean | `true` | Both: the animations and the transitions: `false` stops everything that moves in this card, as the reduced motion setting of the system does for all of them |
| `illustration_theme` | string | `auto` | Both: `auto` (Home Assistant's theme), `day` or `night` |
| `zoom` | boolean | `true` | Mini card: the detail button |
| `language` | string | Home Assistant's | Both: force a language of the card |

### Entities

The names below are for a municipality called *Saint-Exemple*, in English; the ids follow the language of Home Assistant.

| Entity | What it gives |
|---|---|
| `binary_sensor.saint_exemple_claim_to_make` | On while an order can be declared; its attributes: `kind`, `label`, `start`, `end`, `published`, `deadline`, `days_left` |
| `button.saint_exemple_claim_made` | Takes that order away |
| `sensor.saint_exemple_clay` | `none`, `low`, `medium`, `high` |
| `sensor.saint_exemple_flood` | `none`, `commune`, `address` |
| `sensor.saint_exemple_radon` | `low`, `medium`, `high` (potential 1 to 3) |
| `sensor.saint_exemple_earthquakes` | `very_low`, `low`, `moderate`, `medium`, `strong` (zones 1 to 5) |
| `sensor.saint_exemple_other_risks` | Their number, and the list |
| `sensor.saint_exemple_industrial_sites` | Their number, how many are Seveso, and the ten nearest |
| `sensor.saint_exemple_natural_disaster_orders` | Their number, and the list |

```yaml
automation:
  - alias: A natural disaster order is published
    triggers:
      - trigger: state
        entity_id: binary_sensor.saint_exemple_claim_to_make
        to: "on"
    actions:
      - action: notify.mobile_app_phone
        data:
          title: Natural disaster order
          message: >
            {{ state_attr('binary_sensor.saint_exemple_claim_to_make', 'label') }}:
            to declare before {{ state_attr('binary_sensor.saint_exemple_claim_to_make', 'deadline') }}
```

### Diagnostics

**Settings → Devices & services → Risques France → ⋮ → Download diagnostics** gives the levels and the counts. The coordinates, the municipality, the sites and the orders are left out: the file can be attached to an issue.

## Screenshots

### Animations

A 6-second loop. With `prefers-reduced-motion`, everything stays still.

No new order:

| Light | Dark |
|---|---|
| <img src="https://raw.githubusercontent.com/juju35/ha-risques-france/main/screenshots/banner.gif" alt="header animation" width="400"> | <img src="https://raw.githubusercontent.com/juju35/ha-risques-france/main/screenshots/banner-dark.gif" alt="header animation, dark theme" width="400"> |

A new order:

| Light | Dark |
|---|---|
| <img src="https://raw.githubusercontent.com/juju35/ha-risques-france/main/screenshots/banner-order.gif" alt="header animation, a new order" width="400"> | <img src="https://raw.githubusercontent.com/juju35/ha-risques-france/main/screenshots/banner-order-dark.gif" alt="header animation, a new order, dark theme" width="400"> |

### Card

| Light | Dark |
|---|---|
| <img src="https://raw.githubusercontent.com/juju35/ha-risques-france/main/screenshots/card.png" alt="the card" width="400"> | <img src="https://raw.githubusercontent.com/juju35/ha-risques-france/main/screenshots/card-dark.png" alt="the card, dark theme" width="400"> |

An order to declare:

| Light | Dark |
|---|---|
| <img src="https://raw.githubusercontent.com/juju35/ha-risques-france/main/screenshots/card-order.png" alt="an order to declare" width="400"> | <img src="https://raw.githubusercontent.com/juju35/ha-risques-france/main/screenshots/card-order-dark.png" alt="an order to declare, dark theme" width="400"> |

The past orders unfolded:

| Light | Dark |
|---|---|
| <img src="https://raw.githubusercontent.com/juju35/ha-risques-france/main/screenshots/card-orders.png" alt="the past orders" width="400"> | <img src="https://raw.githubusercontent.com/juju35/ha-risques-france/main/screenshots/card-orders-dark.png" alt="the past orders, dark theme" width="400"> |

The house over its ground (`view: house`):

| Light | Dark |
|---|---|
| <img src="https://raw.githubusercontent.com/juju35/ha-risques-france/main/screenshots/card-house.png" alt="the house over its ground" width="400"> | <img src="https://raw.githubusercontent.com/juju35/ha-risques-france/main/screenshots/card-house-dark.png" alt="the house over its ground, dark theme" width="400"> |

Classic header (`illustration: false`):

| Light | Dark |
|---|---|
| <img src="https://raw.githubusercontent.com/juju35/ha-risques-france/main/screenshots/card-classic.png" alt="classic header" width="400"> | <img src="https://raw.githubusercontent.com/juju35/ha-risques-france/main/screenshots/card-classic-dark.png" alt="classic header, dark theme" width="400"> |

### Mini card

| Light | Dark |
|---|---|
| <img src="https://raw.githubusercontent.com/juju35/ha-risques-france/main/screenshots/mini-card.png" alt="mini card" width="380"> | <img src="https://raw.githubusercontent.com/juju35/ha-risques-france/main/screenshots/mini-card-dark.png" alt="mini card, dark theme" width="380"> |

An order to declare:

| Light | Dark |
|---|---|
| <img src="https://raw.githubusercontent.com/juju35/ha-risques-france/main/screenshots/mini-card-order.png" alt="mini card, an order" width="380"> | <img src="https://raw.githubusercontent.com/juju35/ha-risques-france/main/screenshots/mini-card-order-dark.png" alt="mini card, an order, dark theme" width="380"> |

Unfolded with its detail button (top right; click it again or anywhere outside the card to go back):

| Light | Dark |
|---|---|
| <img src="https://raw.githubusercontent.com/juju35/ha-risques-france/main/screenshots/mini-card-zoom.png" alt="mini card unfolded" width="400"> | <img src="https://raw.githubusercontent.com/juju35/ha-risques-france/main/screenshots/mini-card-zoom-dark.png" alt="mini card unfolded, dark theme" width="400"> |

## How it works

- **Marked** are: clay from a medium exposure, a flood risk at the address, a high radon potential, an earthquake zone from 3.
- A risk is what Géorisques says of the place or of the municipality, not of your house: its foundations, its floor or its ventilation change everything.
- **Industrial sites**: the classified sites (ICPE) at work; those closed or no longer classified are left out.
- When a part of the answers fails, what was known stays; the rest is updated.

To debug:

```yaml
logger:
  default: warning
  logs:
    custom_components.risques_france: debug
```

## Development

The cards' source is split into ES modules under `src/risques-card/` (entry `src/risques-card/index.js`). `npm run build` assembles them into `custom_components/risques_france/frontend/risques-card.js`, which is not committed: build it before the tests, the screenshots and the release (modules share one scope once assembled, so top-level names stay unique; a new module must be listed in `index.js`).

```bash
npm ci && npm run build
pip install -r requirements_test.txt && pytest
node --test test/*.test.mjs
npm run screenshots   # the stills and the GIFs, light and dark (needs ffmpeg), into screenshots/
```

Python tests live in `tests/` (pytest); the cards' JavaScript tests live in `test/`. The screenshots are rendered by the **Screenshots** workflow on each pull request and committed to its branch by the screenshots bot.

### Releasing

1. Bump the version in `custom_components/risques_france/manifest.json`, `VERSION` in `custom_components/risques_france/const.py` and `RISQUES_CARD_VERSION` in `src/risques-card/core.js`
2. Add a `## <version> - <date>` section at the top of [CHANGELOG.md](https://github.com/juju35/ha-risques-france/blob/main/CHANGELOG.md)
3. Merge to `main`, then run the **Release** workflow by hand (`gh workflow run release.yml`): it creates the tag and the GitHub release with the changelog sections as notes

## Translations

The integration and the cards follow the language of Home Assistant (the cards' `language` option can force another one). Currently supported:

| Language | Code |
|---|---|
| English | `en` |
| Français | `fr` |
| Deutsch | `de` |
| Español | `es` |
| Српски | `sr` |
| Srpski (latinica) | `sr-Latn` |
| Italiano | `it` |
| Nederlands | `nl` |
| Português (Portugal) | `pt` |
| Polski | `pl` |
| Română | `ro` |
| Dansk | `da` |
| Svenska | `sv` |
| Български | `bg` |
| Русский | `ru` |
| Українська | `uk` |
| Magyar | `hu` |
| Slovenčina | `sk` |
| Čeština | `cs` |
| Slovenščina | `sl` |
| Latviešu | `lv` |
| Ελληνικά | `el` |

Brazilian Portuguese (`pt-BR`): the integration has its own texts; the cards use the European Portuguese ones.

Contributions for additional languages are welcome!

## License

[MIT](https://github.com/juju35/ha-risques-france/blob/main/LICENSE)

## Support

If you find this project useful, you can support its development:

<a href="https://buymeacoffee.com/julienstep9"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" height="50"></a>
