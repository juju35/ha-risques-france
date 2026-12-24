"""Reading the answers of Géorisques."""

from datetime import date

import pytest

from custom_components.risques_france import analysis

from .common import HOME, order, risk, site


@pytest.mark.parametrize(
    ("label", "kind"),
    [
        ("Inondations et/ou Coulées de Boue", "flood"),
        ("Inondations Remontée Nappe", "flood"),
        ("Mouvements de terrain différentiels consécutifs à la sécheresse et à la réhydratation des sols", "drought"),
        ("Sécheresse", "drought"),
        ("Tempête", "storm"),
        ("Chocs Mécaniques liés à l'action des Vagues", "sea"),
        ("Inondations, coulées de boue, glissements et chocs mécaniques liés à l'action des vagues", "sea"),
        ("Poids de la Neige", "snow"),
        ("Secousse Sismique", "quake"),
        ("Eboulement et/ou Chute de Blocs", "ground"),
        ("Glissement de Terrain", "ground"),
        ("Un événement inconnu", "other"),
    ],
)
def test_the_kind_of_an_order(label: str, kind: str) -> None:
    assert analysis.orders_of([order("A", label, "01/02/2020", "03/04/2020")])[0]["kind"] == kind


def test_orders_are_sorted_and_told_once() -> None:
    items = [
        order("A", "Tempête", "25/12/1999", "30/12/1999"),
        order("A", "Tempête", "25/12/1999", "30/12/1999"),
        order("B", "Sécheresse", "01/07/2018", "nothing"),
        order("C", "Sécheresse", "", "18/06/2019"),
    ]
    orders = analysis.orders_of(items)
    assert [(o["start"], o["published"]) for o in orders] == [("2018-07-01", None), ("1999-12-25", "1999-12-30")]


def test_thirty_days_to_declare() -> None:
    orders = analysis.orders_of([order("A", "Tempête", "02/12/2026", "18/12/2026")])
    claim = analysis.claims_of(orders, set(), date(2026, 12, 24))[0]
    assert (claim["deadline"], claim["days_left"]) == ("2027-01-17", 24)
    assert analysis.claims_of(orders, set(), date(2027, 1, 17))[0]["days_left"] == 0
    assert not analysis.claims_of(orders, set(), date(2027, 1, 18))
    assert not analysis.claims_of(orders, {orders[0]["id"]}, date(2026, 12, 24))


def test_the_flood() -> None:
    def report(*args) -> dict:
        return {"risquesNaturels": {"inondation": risk(*args)}}

    assert analysis.flood_of(report(True, "Risque Existant", "Risque Existant")) == "address"
    assert analysis.flood_of(report(True, "Risque Existant", "Risque non Concerne")) == "commune"
    assert analysis.flood_of(report(True, "Risque Existant", None)) == "commune"
    assert analysis.flood_of(report(False)) == "none"
    assert analysis.flood_of({}) is None


def test_the_scales() -> None:
    assert [analysis.clay_of({"codeExposition": c}) for c in ("0", "1", "2", "3", "9", None)] == [
        "none",
        "low",
        "medium",
        "high",
        None,
        None,
    ]
    assert analysis.clay_of({}) == "none"
    # A commune cut by two zones: the higher one.
    assert analysis.seismic_of([{"code_zone": "2"}, {"code_zone": "3"}]) == "moderate"
    assert analysis.seismic_of([{"zone_sismicite": "x"}]) is None
    assert analysis.radon_of([]) is None


def test_the_sites() -> None:
    sites = analysis.sites_of(
        [
            site("B", 0.02, statutSeveso="Seveso seuil bas"),
            site("A", 0.01, statutSeveso=None, etatActivite=None, regime=None),
            site("Nowhere", 0, latitude=None),
            site("Ending", 0, etatActivite="En fin d'exploitation"),
        ],
        *HOME.values(),
    )
    assert [(s["name"], s["distance"], s["seveso"]) for s in sites] == [
        ("A", 1.1, None),
        ("B", 2.2, "low"),
        ("Nowhere", None, None),
    ]
