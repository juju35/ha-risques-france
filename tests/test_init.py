"""What is read, what is declared, and what stays out of the log."""

from __future__ import annotations

import json
import traceback
from datetime import timedelta

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_fire_time_changed

from custom_components.risques_france.api import GeorisquesApi, GeorisquesError
from custom_components.risques_france.const import UPDATE_INTERVAL
from custom_components.risques_france.diagnostics import async_get_config_entry_diagnostics

from .common import entry_of, fr, order, setup

PLACE = "saint_exemple"


def state(hass: HomeAssistant, name: str, platform: str = "sensor"):
    return hass.states.get(f"{platform}.{PLACE}_{name}")


async def test_the_risks_of_a_place(hass: HomeAssistant, georisques) -> None:
    await setup(hass, entry_of())
    assert {n: state(hass, n).state for n in ("clay", "flood", "radon", "earthquakes")} == {
        "clay": "high",
        "flood": "address",
        "radon": "high",
        "earthquakes": "low",
    }
    others = state(hass, "other_risks")
    assert others.state == "3"
    assert others.attributes["risks"] == [
        {"kind": "forest_fire", "address": False},
        {"kind": "pipelines", "address": False},
        {"kind": "polluted_ground", "address": True},
    ]
    sites = state(hass, "industrial_sites")
    assert (sites.state, sites.attributes["seveso"], sites.attributes["radius"]) == ("3", 1, 5)
    assert [s["name"] for s in sites.attributes["sites"]] == ["Near works", "Depot", "Far works"]
    orders = state(hass, "natural_disaster_orders")
    assert orders.state == "3"
    assert [o["kind"] for o in orders.attributes["orders"]] == ["flood", "drought", "storm"]


async def test_a_claim_is_made_and_remembered(hass: HomeAssistant, georisques) -> None:
    entry = entry_of()
    await setup(hass, entry)
    claim = state(hass, "claim_to_make", "binary_sensor")
    assert (claim.state, claim.attributes["kind"], claim.attributes["days_left"]) == ("on", "flood", 24)
    await hass.services.async_call("button", "press", {"entity_id": f"button.{PLACE}_claim_made"}, blocking=True)
    assert state(hass, "claim_to_make", "binary_sensor").state == "off"
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert state(hass, "claim_to_make", "binary_sensor").state == "off"
    # Another order comes: it is told.
    day = fr(dt_util.now().date())
    georisques.lists["gaspar/catnat"].append(order("NEW2", "Tempête", day, day))
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert state(hass, "claim_to_make", "binary_sensor").attributes["kind"] == "storm"
    assert await hass.config_entries.async_remove(entry.entry_id)


async def test_a_claim_ends_by_itself(hass: HomeAssistant, georisques, freezer) -> None:
    await setup(hass, entry_of())
    georisques.status["*"] = 500
    freezer.tick(timedelta(days=25))
    freezer.move_to(freezer().replace(hour=10, minute=0))
    coordinator = hass.config_entries.async_entries("risques_france")[0].runtime_data
    assert not coordinator.claims
    async_fire_time_changed(hass)
    await hass.async_block_till_done()


async def test_a_part_that_fails_keeps_what_was_known(hass: HomeAssistant, georisques) -> None:
    georisques.status = {"radon": 500}
    coordinator = await setup(hass, entry_of())
    assert state(hass, "radon").state == "unknown"
    assert state(hass, "clay").state == "high"
    georisques.status = {"rga": 503, "gaspar/catnat": 500}
    await coordinator.async_refresh()
    await hass.async_block_till_done()
    assert (state(hass, "radon").state, state(hass, "clay").state) == ("high", "high")
    assert state(hass, "natural_disaster_orders").state == "3"
    # No clay map there.
    georisques.status = {"rga": 404}
    await coordinator.async_refresh()
    await hass.async_block_till_done()
    assert state(hass, "clay").state == "none"


async def test_what_was_known_stays_a_while(hass: HomeAssistant, georisques, freezer) -> None:
    coordinator = await setup(hass, entry_of())
    assert coordinator.update_interval == UPDATE_INTERVAL
    georisques.status["*"] = 503
    waits = []
    for _ in range(6):
        freezer.tick(coordinator.update_interval)
        await coordinator.async_refresh()
        waits.append(coordinator.update_interval / timedelta(minutes=30))
    await hass.async_block_till_done()
    assert waits == [1, 2, 4, 8, 16, 24]
    assert state(hass, "clay").state == "high"
    freezer.tick(timedelta(days=2))
    await coordinator.async_refresh()
    await hass.async_block_till_done()
    assert state(hass, "clay").state == "unavailable"
    georisques.status.clear()
    await coordinator.async_refresh()
    assert coordinator.update_interval == UPDATE_INTERVAL
    # A part that fails is asked again soon too, and a refusal is not « no clay ».
    georisques.status = {"rga": 403}
    await coordinator.async_refresh()
    await hass.async_block_till_done()
    assert (state(hass, "clay").state, state(hass, "flood").state) == ("high", "address")
    assert coordinator.update_interval < UPDATE_INTERVAL
    georisques.status.clear()
    await coordinator.async_refresh()
    assert coordinator.update_interval == UPDATE_INTERVAL


async def test_down_then_back(hass: HomeAssistant, georisques) -> None:
    entry = entry_of()
    georisques.status["*"] = 502
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.SETUP_RETRY
    georisques.status.clear()
    await hass.config_entries.async_reload(entry.entry_id)
    assert entry.state is ConfigEntryState.LOADED
    assert await hass.config_entries.async_unload(entry.entry_id)


async def test_the_place_is_not_logged(hass: HomeAssistant, caplog: pytest.LogCaptureFixture, socket_enabled) -> None:
    api = GeorisquesApi(async_get_clientsession(hass), "http://127.0.0.1:9")
    home = 47.123456, 1.654321
    with pytest.raises(GeorisquesError) as raised:
        await api.async_report(*home)
    told = "".join(traceback.format_exception(raised.value)) + caplog.text
    assert str(home[0]) not in told and "resultats_rapport_risque" in told


async def test_diagnostics_do_not_tell_where(hass: HomeAssistant, georisques) -> None:
    entry = entry_of()
    await setup(hass, entry)
    text = json.dumps(await async_get_config_entry_diagnostics(hass, entry))
    assert '"orders": ["flood", "drought", "storm"]' in text
    for secret in ("47.5", "Saint", "99001", "works", "NEW1"):
        assert secret not in text
