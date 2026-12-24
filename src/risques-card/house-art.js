// ---------------------------------------------------------------------------
// The house over its ground, for `view: house`: a drawing of 494 × 330, the labels are laid over it by the card
// ---------------------------------------------------------------------------
const many = (list, draw) => list.map(draw).join("");
const range = (from, to, step) => Array.from({ length: Math.ceil((to - from) / step) }, (_, i) => from + i * step);
const stroke = (d, colour, w, extra = "") => `<path d="${d}" fill="none" stroke="${colour}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"${extra}/>`;
const fill = (d, colour) => `<path d="${d}" fill="${colour}"/>`;
const box = (x, y, w, h, colour, extra = "") => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${colour}"${extra}/>`;

// Only what is there is drawn: the cracks of the clay, the gas of the radon, the river, the factory.
export const houseArt = (night, { clay, flood, radon, sites }) => {
  const glass = night ? "#ffd98a" : "#8fc7e6";
  const ground = `${fill("M0 144H494V330H0Z", "#a8794c")}${fill("M0 144H494V156H0Z", night ? "#476b3c" : "#6f9f55")}${fill("M0 156H494V204Q380 214 250 204T0 208Z", "#b98a58")}${fill("M0 208Q120 214 250 204T494 204V262Q360 272 240 262T0 266Z", "#a86f45")}${fill("M0 266Q120 272 240 262T494 262V330H0Z", "#7d7480")}`;
  const stones = many([[26, 290], [96, 308], [168, 286], [262, 304], [338, 290], [412, 312], [462, 284]], ([x, y]) => fill(`M${x} ${y}l9-4 8 5-4 7-11-1z`, "#958b99"));
  const layers = many(range(20, 480, 58), (x) => stroke(`M${x} 222q8-4 16 0M${x + 8} 244q8-4 16 0`, "#8d5836", 2));
  const river = flood ? `${fill("M0 144Q46 132 96 144V166Q46 186 0 166Z", night ? "#2f6a92" : "#5aa9d6")}${stroke("M8 150q8-5 16 0t16 0 16 0 16 0", "#d6eefa", 2)}` : "";
  const factory = sites
    ? `<g transform="translate(404 144)">${box(44, -66, 10, 38, "#c9544a")}${box(44, -58, 10, 5, "#ffffff")}${fill("M0 0V-30L14-40V-30L28-40V-30L42-40V-30H58V0Z", "#8d9aa6")}${many([6, 21, 36], (x) => box(x, -20, 9, 9, "#f6e08f"))}</g>`
    : "";
  const pane = (x) => box(x, -44, 24, 22, glass, ' stroke="#ffffff" stroke-width="2.5"');
  const house = `<g transform="translate(196 144)">${box(80, -100, 12, 24, "#a4573f")}${box(0, -58, 108, 58, night ? "#cfc6b4" : "#fbf3e2")}${fill("M-10-58L54-98 118-58Z", "#c4583f")}${pane(12)}${pane(72)}${box(45, -32, 18, 32, "#7a5436")}${fill("M8 0H100V30H8Z", "#d8cdb8")}${fill("M14 0H94V25H14Z", "#8e8272")}${clay ? stroke("M98-52l-5 9 6 6-6 10 4 8", "#6b3f28", 2) : ""}</g>`;
  const cracks = clay ? stroke("M150 158l6 12-5 10 7 14M340 158l-6 14 6 10-5 12", "#4a2f1c", 3) : "";
  const gas = radon ? many([226, 250, 274], (x) => stroke(`M${x} 262q-6-14 0-26t0-24`, "#f0c84a", 2.5, ' stroke-dasharray="4 5"')) : "";
  const quake = many([[10, 8], [17, 20], [24, 34], [31, 16], [38, 40], [45, 22], [52, 10]], ([x, h]) => stroke(`M${x} 318q3.5-${h} 7 0`, "#e8e2ec", 2));
  return `<svg class="cut" viewBox="0 0 494 330" aria-hidden="true" focusable="false">${box(0, 0, 494, 330, night ? "#1b2636" : "#dcecf5")}${fill("M0 128Q90 84 200 104T494 92V160H0Z", night ? "#2f4a3a" : "#a9cf9f")}${ground}${stones}${layers}${river}${factory}${house}${gas}${cracks}${quake}</svg>`;
};
