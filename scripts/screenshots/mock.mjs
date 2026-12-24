// A mock Risques France integration for the screenshots and the tests: an invented commune, on a fixed clock (NOW).
export const NOW = Date.parse("2026-12-24T10:22:00+01:00");

const ORDERS = [
  ["drought", "2023-07-01", "2023-09-30", "2024-06-18"],
  ["drought", "2018-07-01", "2018-09-30", "2019-06-18"],
  ["flood", "2014-02-06", "2014-02-08", "2014-05-13"],
  ["flood", "2010-02-27", "2010-03-01", "2010-03-02"],
  ["drought", "2003-07-01", "2003-09-30", "2005-05-27"],
  ["storm", "1999-12-25", "1999-12-29", "1999-12-30"],
  ["flood", "1995-01-17", "1995-01-31", "1995-02-08"],
  ["storm", "1987-10-15", "1987-10-16", "1987-10-24"],
].map(([kind, start, end, published]) => ({ kind, label: kind, start, end, published }));
const CLAIM = { kind: "flood", label: "flood", start: "2026-12-02", end: "2026-12-03", published: "2026-12-18" };
const SITES = [
  { name: "North sawmill", commune: "Saint-Exemple", distance: 1.8, seveso: null },
  { name: "Quarry of the hill", commune: "Saint-Exemple", distance: 2.6, seveso: null },
  { name: "Dairy of the valley", commune: "Autre-Exemple", distance: 3.9, seveso: null },
  { name: "Recycling yard", commune: "Autre-Exemple", distance: 4.7, seveso: null },
];
const OTHERS = [{ kind: "groundwater", address: true }, { kind: "forest_fire", address: false }, { kind: "pipelines", address: false }];

// `state`: "ok" (three risks marked), "new" (an order to declare), "quiet" (nothing marked, nothing around), "partial"
// (some answers missing) or "off".
export const mockHass = ({ dark = false, state = "ok", calls = [], fail = false } = {}) => {
  const states = {};
  const entities = {};
  const quiet = state === "quiet";
  const add = (platform, key, value, attributes = {}) => {
    const entity_id = `${platform}.saint_exemple_${key}`;
    states[entity_id] = { entity_id, state: state === "off" ? "unavailable" : String(value), attributes: state === "off" ? {} : attributes };
    entities[entity_id] = { entity_id, platform: "risques_france", device_id: "place", translation_key: key };
  };
  add("sensor", "clay", quiet ? "none" : "high");
  add("sensor", "flood", quiet ? "none" : "address");
  add("sensor", "radon", quiet ? "low" : state === "partial" ? "unknown" : "high");
  add("sensor", "seismic", quiet ? "very_low" : "low");
  const others = quiet ? [] : OTHERS;
  add("sensor", "other_risks", others.length, { risks: others });
  const sites = quiet ? [] : SITES;
  add("sensor", "industrial_sites", state === "partial" ? "unknown" : sites.length, { radius: 5, seveso: 0, sites });
  const orders = quiet ? [] : state === "new" ? [CLAIM, ...ORDERS] : ORDERS;
  add("sensor", "disaster_orders", orders.length, { orders });
  add("binary_sensor", "claim", state === "new" ? "on" : "off", state === "new" ? { count: 1, ...CLAIM, deadline: "2027-01-17", days_left: 24 } : { count: 0 });
  add("button", "claim_done", "unknown");
  return {
    language: "en",
    locale: { language: "en", number_format: "language", time_format: "24" },
    themes: { darkMode: dark },
    user: { is_admin: true, name: "Admin" },
    config: { components: ["risques_france"], time_zone: "Europe/Paris" },
    states,
    entities,
    devices: { place: { id: "place", name: "Saint-Exemple", model: "Saint-Exemple" } },
    calls,
    callService: async (...args) => {
      calls.push(args);
      if (fail) throw { message: "not allowed" };
    },
    callWS: async (msg) => {
      throw { code: "unknown_command", message: `${msg.type} unknown` };
    },
  };
};
