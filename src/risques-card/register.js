// ---------------------------------------------------------------------------
// Registration
// ---------------------------------------------------------------------------
import { pickerDefine } from "./card-picker.js";
import { RISQUES_CARD_VERSION } from "./core.js";
import { RisquesCard } from "./full-card.js";
import { RisquesMiniCard } from "./mini-card.js";
import { RisquesCardEditor, RisquesMiniCardEditor } from "./visual-editors.js";

export const define = (name, cls) => {
  if (!customElements.get(name)) pickerDefine(name, cls);
};
define("risques-card", RisquesCard);
define("risques-mini-card", RisquesMiniCard);
define("risques-card-editor", RisquesCardEditor);
define("risques-mini-card-editor", RisquesMiniCardEditor);

window.customCards = window.customCards || [];
for (const card of [
  {
    type: "risques-card",
    name: "Risques Card",
    description: "The risks of a home in France from the data of the State: clay, floods, radon, earthquakes, industrial sites and natural disaster orders, with the days left to declare a new one.",
  },
  {
    type: "risques-mini-card",
    name: "Risques Mini Card",
    description: "The order to declare or the risks marked, with a detail button to the full card.",
  },
]) {
  if (!window.customCards.some((c) => c.type === card.type))
    window.customCards.push({ ...card, preview: true, documentationURL: "https://github.com/juju35/ha-risques-france" });
}

console.info(
  `%c RISQUES-CARD %c v${RISQUES_CARD_VERSION} `,
  "color: white; background: #c46a00; font-weight: 700;",
  "color: #c46a00; background: white; font-weight: 700;",
);
