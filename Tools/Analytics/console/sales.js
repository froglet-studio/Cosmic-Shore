/* The Sales page of the Froglet Analytics console (Shombith, 2026-12-22): who reaches the froglet.games store, who pays
   and what brought them. GET /v1/sales?game=website (Tools/Analytics/server/analytics_sales.py). Shown only for the
   website. Drawn with the console's own pieces (window.FA_CONSOLE); every value reaches the page through textContent. */
(function () {
  "use strict";
  const F = window.FA_CONSOLE;
  if (!F) return;
  const { h, api, card, empty, table, chartPanel, staticLoad, fmt, state, makeFrame, SEP, filterQuery, setUpdated,
          tileRow, catFrame, howCounted, notesBlock, NOTHING_YET, rangeLabel } = F;

  const META = { title: "Store sales", build: true, days: [7, 14, 30, 90, 365] };
  const pct = (n) => (n === null || n === undefined ? "–" : `${Math.round(n * 10) / 10}%`);
  const money = (cents) => (cents === null || cents === undefined ? "–"
    : (cents / 100).toLocaleString("en-US", { style: "currency", currency: "USD" }));
  const tileMoney = (cents) => (cents >= 10000 ? "$" + fmt(Math.round(cents / 100)) : money(cents));   // whole dollars fit a tile
  const TIER = { one: "1 token", twelve: "12 tokens", lifetime: "Lifetime access", other: "Other" };
  const STEP = { visits: "Visited the site", store: "Saw the store", tier: "Pressed Buy", checkout: "Went to payment", paid: "Paid" };
  const SOURCE = { linkedin: "LinkedIn", tiktok: "TikTok", google: "Google", youtube: "YouTube", discord: "Discord", x: "X (Twitter)",
    reddit: "Reddit", instagram: "Instagram", facebook: "Facebook", bluesky: "Bluesky", "(direct)": "Direct", "(not counted)": "Not counted" };
  const sourceName = (s) => SOURCE[s] || s;
  const small = (text) => h("p", { class: "small" }, text);
  const row = (...cells) => h("tr", {}, ...cells.map((c) => h("td", {}, c)));

  async function salesPage() {
    const d = await api(`/v1/sales?${filterQuery()}`);
    setUpdated(d.built_ms);
    state.unfiltered = [];
    const unsigned = d.unsigned ? small(d.signing
      ? `${fmt(d.unsigned)} sales events had no valid signature and are left out. Someone may be posting fake ones, or the store's secret differs from this server's.`
      : `${fmt(d.unsigned)} sales events are waiting: this server has no sales_secret yet, so none can be trusted (server/README.md).`) : null;
    if (d.empty) {
      return [empty(NOTHING_YET + " Sales show here once the froglet.games store is open."), howCounted(notesBlock(d.notes))];
    }
    const t = d.totals, steps = d.steps, seen = (steps.find((s) => s.step === "store") || {}).visits || 0;
    const paid = (steps.find((s) => s.step === "paid") || {}).visits || 0;
    const tiers = d.tiers || [];
    return [
      unsigned,
      tileRow([
        ["Sales", fmt(t.orders), rangeLabel()],
        ["Taken", tileMoney(t.cents), "before tax and Stripe's fee"],
        ["Kept after refunds", tileMoney(t.net_cents), `${fmt(t.refunds)} refunded, ${pct(t.refund_pct)} of sales`, t.refunds > 0],
        ["Store visits that paid", pct(seen ? (100 * paid) / seen : null), `${fmt(paid)} of ${fmt(seen)} counted visits`],
        ["Never downloaded", fmt(t.not_downloaded), "paid, but have not fetched the PC game", t.not_downloaded > 0],
        ["Refunds waiting", fmt(t.waiting), "withdrew, not refunded in Stripe yet", t.waiting > 0],
      ]),
      chartPanel({ id: "sales.steps", title: "From visit to sale", note: "visits that reached each step", forms: ["bars", "table"],
        defaults: { form: "bars" }, emptyText: "No visits in this range.",
        load: staticLoad(() => catFrame(steps, "step", "visits", { kname: "Step", vname: "Visits", label: (k) => STEP[k] || k, whole: false })) }),
      chartPanel({ id: "sales.per_day", title: "Money per day", note: "US dollars, by item", measures: [["cents", "Dollars"], ["orders", "Sales"]],
        forms: ["bars", "line", "table"], defaults: { form: "bars" }, emptyText: "No sales in this range.",
        load: staticLoad(({ measure }) => {
          const days = [...new Set((d.per_day || []).map((r) => r.day))].sort(), v = new Map();
          for (const r of d.per_day || []) v.set(String(r.day) + SEP + r.tier, measure === "orders" ? r.orders : r.cents / 100);
          return makeFrame({ time: true, xs: days, keys: tiers.map((r) => r.tier), v, kind: "count", label: (k) => TIER[k] || k });
        }) }),
      card("Items", "what buyers chose", tiers.length ? table(["Item", "Sales", "Taken", "Refunded", "Kept", "Downloaded the game"],
        tiers.map((r) => row(TIER[r.tier] || r.tier, fmt(r.orders), money(r.cents), money(r.refunded_cents), money(r.net_cents), fmt(r.downloaded))))
        : small("No sales in this range.")),
      card("What brought them", "the source of each visit that saw the store, and what it bought",
        (d.sources || []).length ? table(["Source", "Channel", "Store visits", "Paid", "Sales", "Kept"], d.sources.map((r) => row(
          sourceName(r.source), r.channel === "(not counted)" ? "–" : r.channel, r.store_visits === null ? "–" : fmt(r.store_visits), pct(r.paid_pct),
          fmt(r.orders), money(r.net_cents)))) : small("No store visits in this range.")),
      h("div", { class: "grid2" },
        card("Campaigns", "sales from links with a utm_campaign tag", (d.campaigns || []).length
          ? table(["Source", "Campaign", "Sales", "Kept"], d.campaigns.map((r) => row(sourceName(r.source), r.campaign, fmt(r.orders), money(r.net_cents))))
          : small("No sales from tagged links in this range.")),
        chartPanel({ id: "sales.countries", title: "Countries", note: "the buyer's billing country, by sales", forms: ["bars", "pie", "table"],
          defaults: { form: "bars" }, emptyText: "No sales in this range.",
          load: staticLoad(() => catFrame(d.countries || [], "country", "orders", { by: "country", kname: "Country", vname: "Sales" })) })),
      howCounted(notesBlock(d.notes)),
    ].filter(Boolean);
  }

  F.register("sales", META, salesPage);
})();
