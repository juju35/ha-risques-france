// Every capture of screenshots/: the stills (stills.mjs) and the GIFs (animations.mjs), each with its dark twin. The
// screenshots test reads it to flag a file of screenshots/ that no script produces any more.
// A light shot and its dark twin, both in English.
const pair = (file, extra = {}) => [
  { file, theme: "light", ...extra },
  { file: `${file}-dark`, theme: "dark", ...extra },
];

export const FULL = 480;
export const MINI = 400;
const NEW = { state: "new" };
export const SHOTS = [
  // Three risks are marked, no new order.
  ...pair("card", { tag: "risques-card", config: {} }),
  // An order to declare to the insurer.
  ...pair("card-order", { tag: "risques-card", config: {}, hass: NEW }),
  // The past orders unfolded.
  ...pair("card-orders", { tag: "risques-card", config: { show_others: false, show_sites: false }, clicks: ['[data-arg="orders"]'] }),
  // The house over its ground.
  ...pair("card-house", { tag: "risques-card", config: { view: "house" } }),
  // Without the illustration.
  ...pair("card-classic", { tag: "risques-card", config: { illustration: false } }),
  // The mini card: the risks marked, an order, and unfolded by its detail button.
  ...pair("mini-card", { tag: "risques-mini-card", config: {}, width: MINI }),
  ...pair("mini-card-order", { tag: "risques-mini-card", config: {}, hass: NEW, width: MINI }),
  ...pair("mini-card-zoom", { tag: "risques-mini-card", config: {}, clicks: ['[data-action="zoom"]'] }),
];

export const GIFS = [
  // No new order.
  { name: "banner", tag: "risques-card", width: 480, banner: true, config: {} },
  // A new order hangs over the river.
  { name: "banner-order", tag: "risques-card", width: 480, banner: true, config: {}, hass: NEW },
];
