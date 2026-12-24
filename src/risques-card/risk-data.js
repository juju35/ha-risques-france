// ---------------------------------------------------------------------------
// The risks of a place, from the entities of the Risques France integration
// ---------------------------------------------------------------------------
import { num, unavailableState } from "./helpers.js";

// The steps of each scale, the words of each step, and from which one the risk is marked.
export const SCALES = {
  clay: { states: ["none", "low", "medium", "high"], texts: ["c0", "c1", "c2", "c3"], from: 2 },
  flood: { states: ["none", "commune", "address"], texts: ["f0", "f1", "f2"], from: 2 },
  radon: { states: [null, "low", "medium", "high"], texts: [null, "r1", "r2", "r3"], from: 3 },
  seismic: { states: [null, "very_low", "low", "moderate", "medium", "strong"], texts: [null, "s1", "s2", "s3", "s4", "s5"], from: 3 },
};
const HINTS = { clay: "h_clay", flood: "h_flood", radon: "h_radon", seismic: "h_seismic" };

// The places followed, by device: { id, name, commune, ids: { translation key → entity id } }.
export const placesOf = (hass) => {
  const places = new Map();
  for (const e of Object.values(hass?.entities ?? {})) {
    if (e.platform !== "risques_france" || !e.device_id) continue;
    if (!places.has(e.device_id)) {
      const d = hass.devices?.[e.device_id];
      places.set(e.device_id, { id: e.device_id, name: d?.name_by_user || d?.name || "", commune: d?.model || "", ids: {} });
    }
    places.get(e.device_id).ids[e.translation_key] = e.entity_id;
  }
  return places;
};

export const readRisks = (hass, place) => {
  const st = (key) => hass.states?.[place.ids[key]];
  const known = Object.keys(place.ids).filter((k) => k !== "claim_done");
  // `step`: how far on the scale, null when it is not known.
  const risks = Object.entries(SCALES)
    .filter(([key]) => place.ids[key])
    .map(([key, scale]) => {
      const i = scale.states.indexOf(st(key)?.state);
      const step = i < 0 ? null : i;
      const marked = step !== null && step >= scale.from;
      return { key, id: place.ids[key], step, steps: scale.states.length - 1, marked, text: step === null ? "unknown" : scale.texts[step], hint: marked || (key === "clay" && step === 2) ? HINTS[key] : "h_none" };
    });
  const claim = st("claim")?.state === "on" ? st("claim").attributes : null;
  const list = (key, name) => (Array.isArray(st(key)?.attributes?.[name]) ? st(key).attributes[name] : []);
  return {
    gone: known.every((k) => unavailableState(st(k))),
    risks,
    marked: risks.filter((r) => r.marked),
    claim,
    sites: { count: num(st("industrial_sites")?.state), seveso: num(st("industrial_sites")?.attributes?.seveso) ?? 0, radius: num(st("industrial_sites")?.attributes?.radius), list: list("industrial_sites", "sites") },
    orders: { count: num(st("disaster_orders")?.state), list: list("disaster_orders", "orders") },
    others: list("other_risks", "risks"),
  };
};

// The years of the orders, oldest first, the last `max` ones: { year, kind } of the last event of each.
export const yearsOf = (orders, max) => {
  const years = new Map();
  for (const o of orders) if (!years.has(o.start.slice(0, 4))) years.set(o.start.slice(0, 4), o.kind);
  return [...years]
    .map(([year, kind]) => ({ year, kind }))
    .sort((a, b) => a.year.localeCompare(b.year))
    .slice(-max);
};
