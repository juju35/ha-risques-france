// ---------------------------------------------------------------------------
// The full card: an order to declare first, then the risks, the industrial sites around, the past orders
// ---------------------------------------------------------------------------
import { IllustratedCard } from "./base-card.js";
import { ICONS } from "./core.js";
import { esc, plural, svgIcon } from "./helpers.js";
import { houseArt } from "./house-art.js";
import { placesOf, readRisks, yearsOf } from "./risk-data.js";

// The orders told one by one under the years, and the years drawn.
const ORDERS = 6;
const YEARS = 8;
const KIND_LEVELS = { flood: "info", sea: "info", drought: "warn" };

export class RisquesCard extends IllustratedCard {
  static getConfigElement() {
    return document.createElement("risques-card-editor");
  }

  getCardSize() {
    return this._isFolded() ? 3 : 10;
  }

  _title() {
    return this._t("title");
  }

  // The place shown: the one of the options, else the first by name.
  _find() {
    const places = placesOf(this._hass);
    if (this._config.place) return places.get(this._config.place) ?? null;
    return [...places.values()].sort((a, b) => a.name.localeCompare(b.name))[0] ?? null;
  }

  // What the render depends on: language, theme, the registries, the states of the place.
  _signature() {
    const h = this._hass;
    if (h.entities !== this._entities || h.devices !== this._devices || this._config !== this._from) {
      this._entities = h.entities;
      this._devices = h.devices;
      this._from = this._config;
      this._place = this._find();
      this._ids = this._place ? Object.values(this._place.ids) : [];
    }
    return [h.language, h.locale, h.themes?.darkMode, h.devices, h.entities, ...this._ids.map((id) => h.states?.[id])];
  }

  _collect() {
    this._signature();
    if (this._place) this._data = readRisks(this._hass, this._place);
  }

  _loadData() {}

  _emptyText() {
    return this._place ? null : this._t("no_source");
  }

  _level() {
    const { gone, claim, marked } = this._data;
    return gone ? "na" : claim ? "alert" : marked.length ? "warn" : "ok";
  }

  _pillText() {
    const { gone, claim, marked } = this._data;
    if (gone) return this._t("offline");
    if (claim) return this._t("new_order");
    return marked.length ? this._p("marked", marked.length) : this._t("none_marked");
  }

  _statsText() {
    const { gone, claim } = this._data;
    if (claim && !gone) return [`${this._kind(claim.kind)} · ${this._day(claim.start)}`];
    return [this._place.commune, this._t("data")].filter(Boolean);
  }

  _scene() {
    return this._data.claim && !this._data.gone ? "new" : "ok";
  }

  _kind(kind) {
    return this._t(`k_${kind}` in ICONS ? `k_${kind}` : "k_other");
  }

  _kindIcon(kind) {
    return ICONS[`k_${kind}`] ?? ICONS.k_other;
  }

  // "2 December", with its year when it is another one.
  _day(iso) {
    const ms = Date.parse(`${iso}T12:00:00Z`);
    const same = iso.slice(0, 4) === String(new Date(this._now()).getFullYear());
    return this._date(ms, { day: "numeric", month: "long", ...(same ? {} : { year: "numeric" }) });
  }

  _km(n) {
    return this._num(n, { style: "unit", unit: "kilometer", maximumFractionDigits: 1 });
  }

  _claim() {
    const c = this._data.claim;
    if (!c) return "";
    const done = this._place.ids.claim_done;
    return `<div class="tile hot claim s-alert" data-key="claim"><div class="zhead"><span class="ci">${svgIcon(this._kindIcon(c.kind))}</span><span class="col"><span class="nm">${esc(this._kind(c.kind))} · ${esc(this._day(c.start))}</span><span class="sm">${esc(
      this._t("published", { d: this._day(c.published) }),
    )}</span></span><span class="right"><span class="big ctx">${esc(this._p("days", c.days_left))}</span><span class="sm">${esc(this._t("to_claim"))}</span></span></div>
      <div class="ends row"><span class="sm">${esc(this._t("before", { d: this._day(c.deadline) }))}</span>${done ? `<span class="s-ok">${this._button("done", this._t("done"), { icon: ICONS.check, primary: true })}</span>` : ""}</div></div>`;
  }

  _colour(r) {
    return r.step === null ? "na" : r.marked ? "warn" : "ok";
  }

  _tiles() {
    const tiles = this._data.risks.map((r) => {
      const steps = Array.from({ length: r.steps }, (_, i) => `<b${i < (r.step ?? 0) ? ' class="on"' : ""}></b>`).join("");
      // The zones of earthquakes have a number of their own.
      const text = r.key === "seismic" && r.step ? `${this._num(r.step)} / ${this._num(r.steps)} · ${this._t(r.text)}` : this._t(r.text);
      return `<button class="tile risk s-${this._colour(r)}" data-action="more" data-arg="${esc(r.id)}"><span class="zhead"><span class="ci">${svgIcon(ICONS[r.key])}</span><span class="col"><span class="nm">${esc(this._t(r.key))}</span><span class="sm ctx">${esc(text)}</span></span></span><span class="steps" aria-hidden="true">${steps}</span><span class="sm">${esc(this._t(r.step === null ? "unknown" : r.hint))}</span></button>`;
    });
    return tiles.length ? `<div class="g2">${tiles.join("")}</div>` : "";
  }

  // The house over its ground, a label on each risk.
  _house() {
    const { risks, sites } = this._data;
    const by = Object.fromEntries(risks.map((r) => [r.key, r]));
    const label = (key, level, title, text, id) => `<button class="lab l-${key} s-${level}" data-action="more" data-arg="${esc(id)}"><i></i><span class="col"><span class="nm">${esc(title)}</span><span class="sm">${esc(text)}</span></span></button>`;
    const labels = risks.map((r) => label(r.key, this._colour(r), this._t(r.key), this._t(r.text), r.id));
    const near = sites.count > 0;
    if (near) labels.push(label("sites", "info", this._t("sites_name"), sites.radius ? `${this._num(sites.count)} · ${this._km(sites.radius)}` : this._num(sites.count), this._place.ids.industrial_sites));
    const art = houseArt(this._night(), { clay: by.clay?.step > 1, flood: by.flood?.step > 0, radon: by.radon?.step > 1, sites: near });
    return `<div class="house">${art}<div class="labs">${labels.join("")}</div></div>`;
  }

  _section(key, icon, level, title, text, rows) {
    const open = this._open === key;
    const head = `<span class="ci">${svgIcon(icon)}</span><span class="col"><span class="nm">${esc(title)}</span><span class="sm">${esc(text)}</span></span>`;
    if (!rows) return `<div class="tile s-${level}"><div class="shead">${head}</div></div>`;
    return `<div class="tile" data-key="${key}"><button class="shead s-${level}" data-action="fold" data-arg="${key}" aria-expanded="${open}">${head}${svgIcon(ICONS.chevron, "chev")}</button>${open ? rows() : ""}</div>`;
  }

  _line(level, icon, name, text, side = "") {
    return `<div class="ln s-${level}">${icon ? `<span class="ctx">${svgIcon(icon)}</span>` : ""}<span class="col"><span class="nm">${esc(name)}</span>${text ? `<span class="sm">${esc(text)}</span>` : ""}</span>${side ? `<span class="sm side">${esc(side)}</span>` : ""}</div>`;
  }

  _sites() {
    const { sites } = this._data;
    if (this._config.show_sites === false || sites.count === null) return "";
    const nearest = sites.list[0]?.distance;
    const seveso = sites.seveso ? this._p("seveso", sites.seveso) : this._t("no_seveso");
    const rows = () => `<div class="lines">${sites.list.map((s) => this._line(s.seveso ? "warn" : "info", null, s.name, [s.commune, s.seveso && this._t(`sev_${s.seveso}`)].filter(Boolean).join(" · "), typeof s.distance === "number" ? this._km(s.distance) : "")).join("")}</div>`;
    const title = plural(this._hass, this._config, "sites", sites.count, this._num(sites.count), { km: sites.radius === null ? "" : this._km(sites.radius) });
    return this._section("sites", ICONS.factory, sites.seveso ? "warn" : "info", title, [typeof nearest === "number" && this._t("nearest", { d: this._km(nearest) }), sites.count && seveso].filter(Boolean).join(" · "), sites.list.length ? rows : null);
  }

  _orders() {
    const { orders } = this._data;
    if (this._config.show_orders === false || orders.count === null) return "";
    const last = orders.list[0];
    const rows = () => {
      const years = yearsOf(orders.list, YEARS)
        .map((y) => `<li class="s-${KIND_LEVELS[y.kind] ?? "na"}"><span class="yr sm">${esc(y.year)}</span><span class="ci" title="${esc(this._kind(y.kind))}">${svgIcon(this._kindIcon(y.kind))}</span><i></i></li>`)
        .join("");
      const lines = orders.list.slice(0, ORDERS).map((o) => this._line(KIND_LEVELS[o.kind] ?? "na", this._kindIcon(o.kind), this._kind(o.kind), o.end === o.start ? this._day(o.start) : `${this._day(o.start)} – ${this._day(o.end)}`));
      return `<ol class="years">${years}</ol><div class="lines">${lines.join("")}</div>`;
    };
    const text = last ? this._t("last", { y: last.start.slice(0, 4), kind: this._kind(last.kind) }) : "";
    return this._section("orders", ICONS.order, "na", this._p("orders", orders.count), text, last ? rows : null);
  }

  _others() {
    const { others } = this._data;
    if (this._config.show_others === false || !others.length) return "";
    const rows = () => `<div class="lines">${others.map((o) => this._line(o.address ? "warn" : "na", o.address ? ICONS.badge : ICONS.town, this._t(`o_${o.kind}`), this._t(o.address ? "here" : "town"))).join("")}</div>`;
    const names = [...others].sort((a, b) => b.address - a.address).slice(0, 3).map((o) => this._t(`o_${o.kind}`));
    return this._section("others", ICONS.badge, others.some((o) => o.address) ? "warn" : "na", this._p("others", others.length), names.join(", "), rows);
  }

  _body() {
    if (this._data.gone) return `<div class="note s-alert">${esc(this._t("gone"))}</div>`;
    return `${this._claim()}${this._config.view === "house" ? this._house() : this._tiles()}${this._others()}${this._sites()}${this._orders()}`;
  }

  _action(action, arg) {
    if (action === "more") this.dispatchEvent(new CustomEvent("hass-more-info", { detail: { entityId: arg }, bubbles: true, composed: true }));
    else if (action === "done") this._call("button", "press", { entity_id: this._place.ids.claim_done });
  }
}
