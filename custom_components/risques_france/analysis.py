"""What Géorisques answers, in the words of the sensors and of the card. Pure functions."""

from __future__ import annotations

import unicodedata
from datetime import date, datetime, timedelta
from typing import Any

from homeassistant.util.location import distance

from .const import CLAIM_DAYS

FLOOD = ("none", "commune", "address")
CLAY = ("none", "low", "medium", "high")
RADON = ("low", "medium", "high")
SEISMIC = ("very_low", "low", "moderate", "medium", "strong")

# The other risks of the report, told when they are there.
OTHERS = {
    "remonteeNappe": "groundwater",
    "risqueCotier": "coast",
    "mouvementTerrain": "ground",
    "reculTraitCote": "coastline",
    "avalanche": "avalanche",
    "feuForet": "forest_fire",
    "eruptionVolcanique": "volcano",
    "cyclone": "cyclone",
    "nucleaire": "nuclear",
    "canalisationsMatieresDangereuses": "pipelines",
    "pollutionSols": "polluted_ground",
    "ruptureBarrage": "dam",
    "risqueMinier": "mine",
}

# The words of an order → its kind; the first that fits.
KINDS = (
    ("drought", ("secheresse", "differentiel", "rehydratation")),
    ("sea", ("vague", "submersion", "maree")),
    ("flood", ("inondation", "coulee", "nappe", "crue")),
    ("storm", ("tempete", "vent", "cyclon", "ouragan", "grele")),
    ("snow", ("neige", "avalanche")),
    ("quake", ("seisme", "secousse")),
    ("volcano", ("volcan",)),
    ("ground", ("mouvement", "glissement", "eboulement", "effondrement", "affaissement", "chute")),
)


def _plain(text: Any) -> str:
    folded = unicodedata.normalize("NFD", str(text or "").lower())
    return "".join(c for c in folded if not unicodedata.combining(c))


def _there(status: Any) -> bool:
    """Whether a status of the report says the risk is there: « Risque Existant », « Risque Concerne »."""
    words = _plain(status).split()
    return bool(words) and not {"non", "pas", "inconnu", "inexistant"} & set(words)


def _number(value: Any) -> int | None:
    text = str(value if value is not None else "").strip()[:1]
    return int(text) if text.isdigit() else None


def commune_of(report: dict[str, Any]) -> tuple[str, str] | None:
    """The INSEE code and the name of the commune of a report; None when the place is not in France."""
    commune = report.get("commune")
    if not isinstance(commune, dict) or not commune.get("codeInsee"):
        return None
    return str(commune["codeInsee"]), str(commune.get("libelle") or commune["codeInsee"])


def _risks(report: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {
        key: risk
        for group in ("risquesNaturels", "risquesTechnologiques")
        for key, risk in (report.get(group) or {}).items()
        if isinstance(risk, dict)
    }


def flood_of(report: dict[str, Any]) -> str | None:
    """Whether the flood risk is at the address, elsewhere in the commune, or not known at all."""
    if (risk := _risks(report).get("inondation")) is None:
        return None
    if not risk.get("present"):
        return "none"
    return "address" if _there(risk.get("libelleStatutAdresse")) else "commune"


def others_of(report: dict[str, Any]) -> list[dict[str, Any]]:
    """The other risks that are there; `address`: at the very place, not only in the commune."""
    risks = _risks(report)
    return [
        {"kind": kind, "address": _there(risks[key].get("libelleStatutAdresse"))}
        for key, kind in OTHERS.items()
        if key in risks and risks[key].get("present")
    ]


def clay_of(answer: dict[str, Any]) -> str | None:
    """The exposure to the shrinking and swelling of clay. No answer for a place: it is not exposed."""
    if not answer:
        return "none"
    level = _number(answer.get("codeExposition"))
    return CLAY[level] if level is not None and level < len(CLAY) else None


def _scale(items: list[dict[str, Any]], key: str, words: tuple[str, ...]) -> str | None:
    # A commune cut by two zones has both: the higher one.
    level = max((_number(i.get(key)) or 0 for i in items), default=0)
    return words[level - 1] if 0 < level <= len(words) else None


def radon_of(items: list[dict[str, Any]]) -> str | None:
    """The radon potential."""
    return _scale(items, "classe_potentiel", RADON)


def seismic_of(items: list[dict[str, Any]]) -> str | None:
    """The seismic zone."""
    return _scale(items, "code_zone", SEISMIC)


def sites_of(items: list[dict[str, Any]], latitude: float, longitude: float) -> list[dict[str, Any]]:
    """The sites still at work, the nearest first; `seveso`: « low » or « high » threshold, or None."""
    sites = []
    for item in items:
        state, regime = _plain(item.get("etatActivite")), _plain(item.get("regime"))
        if regime == "non icpe" or "cessation" in state or "fin d" in state:
            continue
        where = item.get("latitude"), item.get("longitude")
        metres = distance(latitude, longitude, *where) if None not in where else None
        status = _plain(item.get("statutSeveso"))
        seveso = None if not status or "non" in status else "high" if "haut" in status else "low"
        sites.append(
            {
                "name": str(item.get("raisonSociale") or "?"),
                "commune": item.get("commune"),
                "distance": None if metres is None else round(metres / 1000, 1),
                "seveso": seveso,
            }
        )
    return sorted(sites, key=lambda s: (s["distance"] is None, s["distance"] or 0, s["name"]))


def _day(value: Any) -> date | None:
    try:
        return datetime.strptime(str(value), "%d/%m/%Y").date()
    except ValueError:
        return None


def orders_of(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The natural disaster orders, the latest event first."""
    orders = {}
    for item in items:
        start, published = _day(item.get("date_debut_evt")), _day(item.get("date_publication_jo"))
        if start is None:
            continue
        label = str(item.get("libelle_risque_jo") or "").strip()
        words = _plain(label)
        order = {
            "id": f"{item.get('code_national_catnat')}-{start.isoformat()}-{words}",
            "kind": next((kind for kind, tokens in KINDS if any(t in words for t in tokens)), "other"),
            "label": label,
            "start": start.isoformat(),
            "end": (_day(item.get("date_fin_evt")) or start).isoformat(),
            "published": published.isoformat() if published else None,
        }
        orders[order["id"]] = order
    return sorted(orders.values(), key=lambda o: (o["start"], o["published"] or ""), reverse=True)


def deadline_of(order: dict[str, Any]) -> date | None:
    """The last day to declare to the insurer what an order is about."""
    published = order["published"]
    return date.fromisoformat(published) + timedelta(days=CLAIM_DAYS) if published else None


def claims_of(orders: list[dict[str, Any]], done: set[str], today: date) -> list[dict[str, Any]]:
    """The orders that can still be declared and are not said done, the most urgent first."""
    claims = []
    for order in orders:
        deadline = deadline_of(order)
        if deadline is None or deadline < today or order["id"] in done:
            continue
        claims.append({**order, "deadline": deadline.isoformat(), "days_left": (deadline - today).days})
    return sorted(claims, key=lambda c: c["deadline"])
