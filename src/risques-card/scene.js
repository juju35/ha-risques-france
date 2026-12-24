// ---------------------------------------------------------------------------
// The header's scene: a village over its ground cut open: a house on cracked clay, radon under its cellar, a river and
// its gauge, a factory; a new order hangs over the river
// ---------------------------------------------------------------------------
import { BACKDROP, GRADIENTS, GROUND_TILE, OBJECTS, ORDER, WALL_TILE } from "./scene-art.js";

// Drawn by day in a 520 × 90 box, whose right half holds the scene and whose 10 px ground is at its bottom. What never
// moves (scene-art.js) ships as images set in the style sheet: the wall and the ground repeat over any width, the
// objects are anchored to the right edge. What moves or tells the state is drawn over them in a light inline SVG, without
// ids: several cards share a page safely. Every animation lasts a divisor of 6 s, so that a 6 s recording loops.
export const SCENE_W = 520;

// A colour by night: the wall (`back`) and the skies go deep blue, the objects are only dimmed, their whites a bit more.
export const nightColour = (hex, back) => {
  const rgb = [1, 3, 5].map((i) => Number.parseInt(hex.slice(i, i + 2), 16));
  const light = (rgb[0] + rgb[1] + rgb[2]) / 3;
  const sky = rgb[2] - rgb[0] > 22 && light > 172;
  const [keep, to, mix] = back || sky ? [0.3, [22, 36, 70], 0.42] : [light > 205 ? 0.62 : 0.7, [26, 36, 62], 0.13];
  return `#${rgb.map((v, i) => Math.round(v * keep * (1 - mix) + to[i] * mix).toString(16).padStart(2, "0")).join("")}`;
};
const tone = (svg, night, back = false) => (night ? svg.replace(/#[0-9a-f]{6}\b/gi, (hex) => nightColour(hex, back)) : svg);

// The text and line settings every drawing shares.
const PEN = 'stroke-linecap="round" stroke-linejoin="round" font-family="Roboto,Arial,sans-serif" font-weight="700" text-anchor="middle"';
const image = (width, height, body) => {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}"><g ${PEN}>${body}</g></svg>`;
  return `url("data:image/svg+xml,${svg.replace(/"/g, "'").replace(/[%#<>]/g, encodeURIComponent)}")`;
};
const tile = ({ width, back, front }, height, night) => `${image(width, height, tone(back, night, true) + tone(front, night))} right 0 top 0 / ${width}px ${height}px repeat-x`;

const sheets = new Map();
// The style rules of the images, set apart from the header: they are long and change only with the state and the night.
export const sceneStyle = (state, night) => {
  const key = `${state} ${night}`;
  if (!sheets.has(key)) {
    const objects = `<defs>${GRADIENTS}</defs>${OBJECTS.join("")}`;
    sheets.set(
      key,
      `  .banner { background: ${tile(WALL_TILE, 80, night)}; }
  .scene-art { background: ${image(SCENE_W, 80, tone(BACKDROP, night, true) + tone(objects, night))} 0 0 / ${SCENE_W}px 80px no-repeat; }
  .strip { background: ${tile(GROUND_TILE, 10, night)}; }`,
    );
  }
  return sheets.get(key);
};

const line = (d, stroke, w, extra = "") => `<path d="${d}" fill="none" stroke="${stroke}" stroke-width="${w}"${extra}/>`;

const SUN = `<g class="sun"><path d="${Array.from({ length: 12 }, (_, i) => {
  const [c, s] = [Math.cos((i * Math.PI) / 6), Math.sin((i * Math.PI) / 6)];
  const far = i % 2 ? 9.9 : 8.6;
  return `M${(389 + 6.9 * c).toFixed(1)} ${(11 + 6.9 * s).toFixed(1)}L${(389 + far * c).toFixed(1)} ${(11 + far * s).toFixed(1)}`;
}).join("")}" fill="none" stroke="#ffd45c" stroke-width="1"/></g><circle cx="389" cy="11" r="5" fill="#ffd25e"/>`;
const STARS = [[264, 8], [276, 18], [288, 5], [318, 8], [330, 16], [402, 20], [448, 6], [466, 12], [482, 20], [494, 5]].map(([x, y], i) => `<circle class="star s${i % 2}" cx="${x}" cy="${y}" r=".6" fill="#ffffff"/>`).join("");
const MOON = '<circle cx="389" cy="11" r="5" fill="#f1ecd2"/><circle cx="387.4" cy="9.7" r="1.2" fill="#cfc8a6"/><circle cx="390.7" cy="12.7" r="1.5" fill="#cfc8a6"/>';
const pane = (x, y, w, h) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx=".4" fill="#ffd27a"/>${line(`M${x + w / 2} ${y}v${h}M${x} ${y + h / 2}h${w}`, "#8a5a24", 0.6)}`;
const LIGHTS = `${pane(331, 37, 9, 9.5)}${pane(360, 37, 9, 9.5)}${[460, 470, 480, 490].map((x) => pane(x, 39, 7, 7)).join("")}<circle cx="509" cy="7" r="1.3" fill="#ff4b3e"/>`;
const SMOKE = [0, 1, 2].map((i) => `<circle class="puff p${i}" cx="509" cy="4" r="2.6" fill="#ffffff"/>`).join("");
const RADON = [[341, 78, 1.5], [346, 74.8, 2], [351, 77.6, 1.6], [349, 71.8, 1.5], [344, 71, 1.1]].map(([x, y, r], i) => `<circle class="gas g${i % 3}" cx="${x}" cy="${y}" r="${r}" fill="#ffe07a" stroke="#c98f12" stroke-width=".4"/>`).join("");
const WAVES = `<g class="water">${line("M398 61q3-1.5 6 0t6 0M415 60.5q3-1.5 6 0t6 0M430 62q3-1.5 6 0t6 0M404 65.5q3-1.5 6 0t6 0M424 66.5q3-1.5 6 0t6 0", "#bfe4f7", 0.7)}</g>`;
const QUAKE = line("M452 75h10l2-3 2 5 3-10 3.5 14 3-9 2 5 2-3 1.5 1h14", "#ffffff", 1.6, ' class="quake"');

// `state`: "new" (an order can be declared) or "ok".
export const sceneSvg = (state, night) => {
  const order = state === "new" ? `<g class="order">${tone(ORDER, night)}<circle cx="443" cy="9.5" r="7" fill="#f59b00" stroke="#ffffff" stroke-width="1.5"/>${line("M443 5.6v4.6M443 13.2v.1", "#ffffff", 2)}</g>` : "";
  const body = `${night ? STARS + MOON + LIGHTS : SUN}${SMOKE}${WAVES}${RADON}${QUAKE}${order}`;
  return `<svg class="scene" viewBox="0 0 ${SCENE_W} 80" aria-hidden="true" focusable="false"><g ${PEN}>${body}</g></svg>`;
};
