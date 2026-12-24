// ---------------------------------------------------------------------------
// The mini card: the header, and the order to declare or the risks marked; its detail button unfolds the full card
// ---------------------------------------------------------------------------
import { RisquesCard } from "./full-card.js";
import { esc } from "./helpers.js";

export class RisquesMiniCard extends RisquesCard {
  static get mini() {
    return true;
  }

  static getConfigElement() {
    return document.createElement("risques-mini-card-editor");
  }

  // The order to declare, else the risks that are marked.
  _miniLine() {
    const { gone, claim, marked, orders } = this._data;
    if (gone) return "";
    const row = (level, name, text) => `<div class="row one ends s-${level}"><span class="nm">${esc(name)}</span><span class="sm${claim ? " ctx" : ""}">${esc(text)}</span></div>`;
    if (claim) return row("alert", this._t("claim_line"), this._p("days", claim.days_left));
    if (!marked.length) return "";
    return row("warn", marked.map((r) => this._t(r.key)).join(", "), orders.count ? this._p("orders", orders.count) : "");
  }
}
