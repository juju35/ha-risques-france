"""Adding and changing a place."""

import pytest
from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.risques_france.const import DOMAIN

from .common import HOME, entry_of, setup


def form(**more: float) -> dict:
    return {"location": {**HOME, **more}}


async def test_a_place_is_added(hass: HomeAssistant, georisques) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    suggested = next(iter(result["data_schema"].schema)).description["suggested_value"]
    assert suggested == {"latitude": hass.config.latitude, "longitude": hass.config.longitude}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], form())
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert (result["title"], result["data"]) == ("Saint-Exemple", HOME)
    # The longitude goes first.
    assert georisques.requests[0] == ("resultats_rapport_risque", {"latlon": "1.500000,47.500000"})
    again = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER}, data=form())
    assert again["reason"] == "already_configured"


@pytest.mark.parametrize(
    ("status", "errors"),
    [
        (404, {"location": "not_in_france"}),
        (400, {"location": "not_in_france"}),
        (403, {"base": "cannot_connect"}),
        (500, {"base": "cannot_connect"}),
    ],
)
async def test_what_is_wrong_is_told(hass: HomeAssistant, georisques, status: int, errors: dict) -> None:
    georisques.status["*"] = status
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER}, data=form())
    assert result["errors"] == errors
    georisques.status.clear()
    georisques.report = {"commune": None}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], form())
    assert result["errors"] == {"location": "not_in_france"}


async def test_another_place(hass: HomeAssistant, georisques) -> None:
    entry = entry_of()
    await setup(hass, entry)
    result = await entry.start_reconfigure_flow(hass)
    georisques.report["commune"]["libelle"] = "Autre-Exemple"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], form(latitude=48.0))
    await hass.async_block_till_done()
    assert result["reason"] == "reconfigure_successful"
    assert (entry.title, entry.data["latitude"]) == ("Autre-Exemple", 48.0)


async def test_the_radius(hass: HomeAssistant, georisques) -> None:
    entry = entry_of()
    await setup(hass, entry)
    assert dict(georisques.requests)["installations_classees"]["rayon"] == "5000"
    result = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(result["flow_id"], {"radius": 2.5})
    await hass.async_block_till_done()
    assert dict(georisques.requests)["installations_classees"]["rayon"] == "2500"
