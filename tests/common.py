"""A small Géorisques, served over HTTP, shared by the tests. The commune is invented."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from aiohttp import web
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.risques_france.const import DOMAIN

HOME = {"latitude": 47.5, "longitude": 1.5}


def fr(day: date) -> str:
    return day.strftime("%d/%m/%Y")


def risk(present: bool, commune: str | None = None, address: str | None = None) -> dict[str, Any]:
    return {
        "present": present,
        "libelle": "x",
        "libelleStatutCommune": commune,
        "libelleStatutAdresse": address,
        "specifique": None,
    }


def order(code: str, label: str, start: str, published: str) -> dict[str, Any]:
    return {
        "code_national_catnat": code,
        "date_debut_evt": start,
        "date_fin_evt": start,
        "date_publication_arrete": published,
        "date_publication_jo": published,
        "libelle_risque_jo": label,
        "code_insee": "99001",
        "libelle_commune": "Saint-Exemple",
    }


def site(name: str, north: float, **more: Any) -> dict[str, Any]:
    return {
        "raisonSociale": name,
        "commune": "Saint-Exemple",
        "latitude": HOME["latitude"] + north,
        "longitude": HOME["longitude"],
        "statutSeveso": "Non Seveso",
        "etatActivite": "En exploitation avec titre",
        "regime": "Enregistrement",
        **more,
    }


class Georisques:
    """What the service answers, and what it was asked."""

    def __init__(self) -> None:
        today = dt_util.now().date()
        self.report: dict[str, Any] = {
            "adresse": {"libelle": "1 rue de l'Exemple"},
            "commune": {"libelle": "Saint-Exemple", "codePostal": "99000", "codeInsee": "99001"},
            "risquesNaturels": {
                "inondation": risk(True, "Risque Existant", "Risque Existant"),
                "seisme": risk(True, "Risque Existant - faible", "Risque Existant - faible"),
                "avalanche": risk(False),
                "feuForet": risk(True, "Risque Existant", None),
            },
            "risquesTechnologiques": {
                "icpe": risk(True, "Risque Concerne", "Risque non Concerne"),
                "canalisationsMatieresDangereuses": risk(True, "Risque Concerne", "Risque non Concerne"),
                "pollutionSols": risk(True, "Risque Concerne", "Risque Concerne"),
            },
        }
        self.clay: dict[str, Any] = {"codeExposition": "3", "exposition": "Exposition forte"}
        self.lists: dict[str, list[dict[str, Any]]] = {
            "radon": [{"classe_potentiel": "3"}],
            "zonage_sismique": [{"code_zone": "2", "zone_sismicite": "2 - FAIBLE"}],
            "gaspar/catnat": [
                order("OLD1", "Tempête", "25/12/1999", "30/12/1999"),
                order("NEW1", "Inondations et/ou Coulées de Boue", fr(today - timedelta(22)), fr(today - timedelta(6))),
                order("OLD2", "Mouvements de terrain différentiels (sécheresse)", "01/07/2018", "18/06/2019"),
            ],
            "installations_classees": [
                site("Far works", 0.03),
                site("Near works", 0.01),
                site("Depot", 0.02, statutSeveso="Seuil Haut"),
                site("Closed", 0.001, etatActivite="En cessation d'activité"),
                site("Not one", 0.001, regime="Non ICPE"),
            ],
        }
        # path → a status answered instead.
        self.status: dict[str, int] = {}
        self.requests: list[tuple[str, dict[str, str]]] = []

    def app(self) -> web.Application:
        app = web.Application()
        app.router.add_get("/api/v1/{path:.*}", self.handle)
        return app

    async def handle(self, request: web.Request) -> web.Response:
        path, query = request.match_info["path"], dict(request.query)
        self.requests.append((path, query))
        if status := self.status.get(path) or self.status.get("*"):
            return web.Response(status=status)
        if path == "resultats_rapport_risque":
            return web.json_response(self.report)
        if path == "rga":
            return web.json_response(self.clay)
        items, page = self.lists[path], int(query["page"])
        size = min(2, int(query["page_size"]))
        return web.json_response(
            {
                "results": len(items),
                "page": page,
                "total_pages": -(-len(items) // size),
                "data": items[(page - 1) * size : page * size],
                "next": "http://internal.example/page",
            }
        )


def entry_of(entry_id: str = "home", **options: Any) -> MockConfigEntry:
    """A place's entry."""
    return MockConfigEntry(domain=DOMAIN, title="Saint-Exemple", entry_id=entry_id, data=dict(HOME), options=options)


async def setup(hass: HomeAssistant, entry: MockConfigEntry) -> Any:
    """Add the entry and load it; returns its coordinator."""
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry.runtime_data
