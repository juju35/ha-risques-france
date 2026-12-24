import assert from "node:assert/strict";
import { test } from "node:test";
import { mockHass, NOW } from "../scripts/screenshots/mock.mjs";
import { load } from "./load.mjs";

const mc = load(["placesOf", "readRisks", "yearsOf", "houseArt", "STRINGS", "ICONS", "sceneSvg", "sceneStyle", "RisquesCard", "RisquesMiniCard", "RisquesMiniCardEditor"]);
const plain = (x) => JSON.parse(JSON.stringify(x));

const card = (Cls, config = {}, hass = mockHass()) => {
  const el = new Cls();
  el._now = () => NOW;
  el._config = { type: "custom:x", ...config };
  el._hass = hass;
  el._update = () => {};
  return el;
};
const render = (el) => {
  el._collect();
  return el._render();
};
const text = (html) => html.replace(/<style>[\s\S]*?<\/style>/g, "").replace(/<[^>]+>/g, " ").replace(/\s+/g, " ");
const click = (el, action, arg = "") => el._click({ composedPath: () => [{ dataset: { action, arg } }], detail: 1 });
const has = (said, all) => {
  for (const s of all) assert.ok(said.includes(s), `${s} in ${said}`);
};

test("a place is its device; the entities of others are left out", () => {
  const hass = mockHass();
  hass.entities["sensor.other"] = { entity_id: "sensor.other", platform: "other", device_id: "x", translation_key: "clay" };
  const places = [...mc.placesOf(hass).values()];
  assert.deepEqual(plain(places.map((p) => [p.id, p.commune, Object.keys(p.ids).length])), [["place", "Saint-Exemple", 9]]);
  assert.match(text(render(card(mc.RisquesCard, {}, { ...hass, entities: {} }))), /No place found/);
  assert.match(text(render(card(mc.RisquesCard, { place: "gone" }))), /No place found/);
});

test("which risks are marked", () => {
  const read = (over) => {
    const hass = mockHass();
    for (const [k, v] of Object.entries(over)) hass.states[`sensor.saint_exemple_${k}`].state = v;
    return plain(mc.readRisks(hass, mc.placesOf(hass).get("place")).marked.map((r) => r.key));
  };
  assert.deepEqual(read({}), ["clay", "flood", "radon"]);
  assert.deepEqual(read({ clay: "low", flood: "commune", radon: "medium", seismic: "moderate" }), ["seismic"]);
  assert.deepEqual(read({ clay: "medium", flood: "none", radon: "unknown", seismic: "unavailable" }), ["clay"]);
});

test("the full card: the risks, what is around, the past", () => {
  const el = card(mc.RisquesCard);
  const said = text(render(el));
  has(said, ["3 risks marked", "Saint-Exemple", "State data", "Clay High exposure", "Cracks possible in dry summers", "Flood At the address", "Radon High potential", "2 / 5 · Low", "4 industrial sites within 5 km", "The nearest at 1.8 km · no Seveso", "8 natural disaster orders", "The last in 2023: Drought", "3 other risks"]);
  assert.equal(el._level(), "warn");
  click(el, "fold", "orders");
  has(text(el._render()), ["1987", "2003", "July 1, 2023 – September 30, 2023"]);
  click(el, "fold", "sites");
  has(text(el._render()), ["North sawmill", "4.7 km"]);
  click(el, "fold", "others");
  has(text(el._render()), ["Rising groundwater at the address", "Forest fire in the municipality"]);
});

test("a new order: what, until when, and its button", async () => {
  const calls = [];
  const el = card(mc.RisquesCard, {}, mockHass({ state: "new", calls }));
  const said = text(render(el));
  has(said, ["New order", "Flood · December 2", "Order published on December 18", "24 days left to declare", "To declare to the insurer by January 17, 2027", "9 natural disaster orders"]);
  assert.equal(el._level(), "alert");
  click(el, "done");
  assert.deepEqual(plain(calls), [["button", "press", { entity_id: "button.saint_exemple_claim_done" }]]);
  const refused = card(mc.RisquesCard, {}, mockHass({ state: "new", fail: true }));
  render(refused);
  click(refused, "done");
  await new Promise((r) => setImmediate(r));
  assert.match(text(refused._render()), /not allowed/);
});

test("nothing marked, answers missing, no answer at all", () => {
  const quiet = card(mc.RisquesCard, {}, mockHass({ state: "quiet" }));
  has(text(render(quiet)), ["No risk marked", "Not exposed", "No known risk", "0 industrial sites within 5 km", "0 natural disaster orders"]);
  assert.equal(quiet._level(), "ok");
  assert.doesNotMatch(quiet._render(), /data-arg="orders"|other risks/);
  const partial = text(render(card(mc.RisquesCard, {}, mockHass({ state: "partial" }))));
  assert.match(partial, /Radon Not known/);
  assert.doesNotMatch(partial, /industrial site/);
  has(text(render(card(mc.RisquesCard, {}, mockHass({ state: "off" })))), ["Offline", "Géorisques does not answer"]);
});

test("the house: a label on each risk, only what is there is drawn", () => {
  const said = render(card(mc.RisquesCard, { view: "house" }));
  assert.equal((said.match(/class="lab /g) || []).length, 5);
  assert.doesNotMatch(said, /class="tile risk/);
  const all = mc.houseArt(false, { clay: true, flood: true, radon: true, sites: true });
  const none = mc.houseArt(true, { clay: false, flood: false, radon: false, sites: false });
  assert.ok(none.length < all.length);
  for (const s of [all, none]) assert.doesNotMatch(s, /undefined|NaN| id="/);
});

test("the years: the last ones, told once each, oldest first", () => {
  const orders = ["2023-07-01", "2014-05-01", "2014-02-01", "1999-12-25", "1987-10-15"].map((start) => ({ start, kind: "flood" }));
  assert.deepEqual(plain(mc.yearsOf(orders, 3).map((y) => y.year)), ["1999", "2014", "2023"]);
});

test("the mini card: the order, else the risks marked, else nothing", () => {
  assert.match(text(render(card(mc.RisquesMiniCard, {}, mockHass({ state: "new" })))), /To declare to the insurer 24 days/);
  assert.match(text(render(card(mc.RisquesMiniCard))), /Clay, Flood, Radon 8 natural disaster orders/);
  assert.doesNotMatch(render(card(mc.RisquesMiniCard, {}, mockHass({ state: "quiet" }))), /class="row one/);
});

test("sections can be left out", () => {
  const said = text(render(card(mc.RisquesCard, { show_sites: false, show_orders: false, show_others: false })));
  assert.doesNotMatch(said, /industrial|disaster|other risks/);
});

test("what comes from outside is escaped", () => {
  const hass = mockHass({ state: "new" });
  const evil = "<img src=x>";
  hass.states["sensor.saint_exemple_industrial_sites"].attributes.sites[0] = { name: evil, commune: evil, distance: 1, seveso: "high" };
  hass.states["binary_sensor.saint_exemple_claim"].attributes.kind = evil;
  hass.devices.place.model = evil;
  const el = card(mc.RisquesCard, { title: evil }, hass);
  render(el);
  click(el, "fold", "sites");
  assert.doesNotMatch(el._render(), /<img/);
  assert.match(text(el._render()), /Seveso, upper tier/);
});

test("the scene: two states by day and by night, no id, no text", () => {
  const all = ["new", "ok"].flatMap((s) => [mc.sceneSvg(s, false), mc.sceneSvg(s, true)]);
  assert.equal(new Set(all).size, 4);
  for (const s of all) assert.doesNotMatch(s, / id="|NaN|undefined|<text/);
  for (const state of ["new", "ok"])
    for (const night of [false, true]) {
      const images = [...mc.sceneStyle(state, night).matchAll(/url\("data:image\/svg\+xml,([^"]+)"\)/g)].map((m) => decodeURIComponent(m[1]));
      assert.equal(images.length, 3);
      for (const svg of images) {
        assert.doesNotMatch(svg, /undefined|\[object/);
        const ids = new Set([...svg.matchAll(/ id='(\w+)'/g)].map((m) => m[1]));
        for (const [, id] of svg.matchAll(/url\(#(\w+)\)/g)) assert.ok(ids.has(id), id);
      }
    }
});

test("every language has every text, with the same placeholders", () => {
  const en = mc.STRINGS.en;
  const base = (k) => k.replace(/_(zero|one|two|few|many|other)$/, "");
  const vars = (s) => [...s.matchAll(/\{\w+\}/g)].map((m) => m[0]).sort().join();
  assert.equal(Object.keys(mc.STRINGS).length, 22);
  for (const [l, table] of Object.entries(mc.STRINGS)) {
    for (const k of Object.keys(en)) assert.ok(k in table, `${l}.${k}`);
    for (const [k, v] of Object.entries(table)) assert.equal(vars(v), vars(en[k] ?? en[`${base(k)}_other`]), `${l}.${k}`);
  }
});

test("the editor names every field", () => {
  const ed = new mc.RisquesMiniCardEditor();
  ed.appendChild = () => {};
  ed._hass = mockHass();
  ed._config = { type: "custom:risques-mini-card", place: "place" };
  ed._render();
  const fields = ed._form.schema.flatMap((x) => x.schema ?? [x]);
  for (const name of ["zoom", "view", "show_orders"]) assert.ok(fields.some((s) => s.name === name), name);
  for (const s of fields) assert.notEqual(ed._form.computeLabel(s), s.name);
});
