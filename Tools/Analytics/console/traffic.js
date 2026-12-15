/* The Traffic page of the Froglet Analytics console (Shombith, 2026-12-15: "from where the traffic came from is it
   linkedin, tiktok, google"): where froglet.games visitors come from. GET /v1/traffic?game=website
   (Tools/Analytics/server/analytics_traffic.py). Shown only for the website (the game switch's "froglet.games").

   Visits, engaged visits and unique visitors are three numbers, never one; scripted visitors are set aside and their
   count shown. It draws with the console's own pieces (window.FA_CONSOLE, console.js); every value reaches the page
   through textContent (h()), never as HTML. */
(function () {
  "use strict";
  const F = window.FA_CONSOLE;
  if (!F) return;
  const { h, api, card, empty, table, chartPanel, staticLoad, fmt, state, makeFrame, SEP, filterQuery, setUpdated,
          tileRow, catFrame, howCounted, notesBlock, NOTHING_YET, rangeLabel, deviceLabel } = F;

  const META = { title: "Traffic sources", build: true, days: [7, 14, 30, 90, 365], device: true };
  const MEASURE_NAME = { visits: "Visits", engaged: "Engaged visits", visitors: "Visitors" };
  const pct = (n) => (n === null || n === undefined ? "–" : `${Math.round(n * 10) / 10}%`);
  const SOURCE_NAME = {
    linkedin: "LinkedIn", tiktok: "TikTok", google: "Google", bing: "Bing", duckduckgo: "DuckDuckGo", facebook: "Facebook",
    instagram: "Instagram", x: "X (Twitter)", reddit: "Reddit", youtube: "YouTube", discord: "Discord", bluesky: "Bluesky",
    threads: "Threads", gmail: "Gmail", outlook: "Outlook", steam: "Steam", itchio: "itch.io", "(direct)": "Direct",
  };
  const sourceName = (s) => SOURCE_NAME[s] || s;
  const CLICK_NAME = {
    store_ios: "App Store", store_android: "Google Play", store_steam: "Steam", play_toybox: "Toybox (play in browser)",
    tumult_play: "Play Windrift", discord: "Discord", hub_download: "Froglet Hub download", signup: "Test sign-up",
    social: "Our social pages", youtube: "YouTube", email: "Email us", outbound: "Other site",
  };

  async function trafficPage() {
    const d = await api(`/v1/traffic?${filterQuery()}`);
    setUpdated(d.built_ms);
    state.unfiltered = [];
    if (d.empty && !(d.totals && d.totals.scripted_visitor_days)) {
      return [empty(NOTHING_YET + " The website sends a visit when a page of froglet.games is shown (js/traffic.js)."),
              howCounted(notesBlock(d.notes))];
    }
    const t = d.totals || {};
    const channels = d.channels || [];
    const channelKeys = channels.map((c) => c.channel);
    return [
      tileRow([
        ["Visits", fmt(t.visits), rangeLabel()],
        ["Engaged visits", fmt(t.engaged), `${pct(t.engaged_pct)} of visits: 10 s in view, a scroll, a click or a 2nd page`],
        ["Visitors", fmt(t.visitors), `each once in the last ${d.visitors_span} days`],
        ["Pages per visit", t.pages_per_visit === null || t.pages_per_visit === undefined ? "–" : String(t.pages_per_visit)],
        ["Clicked through", fmt(t.clicked), `${pct(t.clicked_pct)} of visits went on to a store, the game or Discord`],
        ["Scripted, set aside", fmt(t.scripted_visitor_days), "visitor-days with too many pages to be a person",
         (t.scripted_visitor_days || 0) > 0],
      ]),
      chartPanel({ id: "traffic.per_day", title: "Visits per day", note: "by channel", forms: ["bars", "line", "table"],
        defaults: { form: "bars" }, emptyText: "No visits in this range.",
        load: staticLoad(() => {
          const days = [...new Set((d.per_day || []).map((r) => r.day))].sort(), v = new Map();
          for (const r of d.per_day || []) v.set(String(r.day) + SEP + r.channel, r.visits);
          return makeFrame({ time: true, xs: days, keys: channelKeys, v, kind: "count" });
        }) }),
      h("div", { class: "grid2" },
        chartPanel({ id: "traffic.channels", title: "Channels", measures: [["visits", "Visits"], ["engaged", "Engaged visits"], ["visitors", "Visitors"]],
          forms: ["bars", "pie", "table"], defaults: { form: "bars" }, emptyText: "No visits in this range.",
          load: staticLoad(({ measure }) => catFrame(channels, "channel", measure, { kname: "Channel", vname: MEASURE_NAME[measure] })) }),
        chartPanel({ id: "traffic.sources", title: "Sources", note: "LinkedIn, TikTok, Google, ... by visits",
          measures: [["visits", "Visits"], ["engaged", "Engaged visits"], ["visitors", "Visitors"]],
          forms: ["bars", "pie", "table"], defaults: { form: "bars" }, emptyText: "No visits in this range.",
          load: staticLoad(({ measure }) => catFrame((d.sources || []).slice(0, 15), "source", measure,
            { kname: "Source", vname: MEASURE_NAME[measure], label: sourceName })) })),
      card("Every source", "the channel it counts under, and what its visitors did",
        (d.sources || []).length ? table(["Source", "Channel", "Visits", "Visitors", "Engaged", "Pages / visit", "Clicked through"],
          d.sources.map((r) => h("tr", {}, h("td", {}, sourceName(r.source)), h("td", {}, r.channel), h("td", {}, fmt(r.visits)),
            h("td", {}, fmt(r.visitors)), h("td", {}, pct(r.engaged_pct)), h("td", {}, r.pages_per_visit ?? "–"),
            h("td", {}, pct(r.clicked_pct))))) : h("p", { class: "small" }, "–")),
      card("Campaigns", "visits that carried a utm_campaign tag",
        (d.campaigns || []).length ? table(["Source", "Medium", "Campaign", "Visits", "Engaged", "Clicked through"],
          d.campaigns.map((r) => h("tr", {}, h("td", {}, sourceName(r.source)), h("td", {}, r.medium), h("td", {}, r.campaign),
            h("td", {}, fmt(r.visits)), h("td", {}, pct(r.engaged_pct)), h("td", {}, pct(r.clicked_pct)))))
          : h("p", { class: "small" }, "No tagged links in this range. Tag every link we post (Docs/Analytics/utm-conventions.md): "
            + "LinkedIn and TikTok's apps often send no referrer, and a tag is the only way to be sure.")),
      h("div", { class: "grid2" },
        card("Landing pages", "the first page of each visit",
          (d.landing || []).length ? table(["Page", "Visits", "Engaged", "Clicked through"], d.landing.map((r) => h("tr", {},
            h("td", {}, h("span", { class: "code-inline" }, r.landing)), h("td", {}, fmt(r.visits)), h("td", {}, pct(r.engaged_pct)),
            h("td", {}, pct(r.clicked_pct))))) : h("p", { class: "small" }, "–")),
        card("Pages", "every page view, and the views that were engaged",
          (d.pages || []).length ? table(["Page", "Views", "Engaged"], d.pages.map((r) => h("tr", {},
            h("td", {}, h("span", { class: "code-inline" }, r.path)), h("td", {}, fmt(r.views)), h("td", {}, fmt(r.engaged)))))
            : h("p", { class: "small" }, "–"))),
      h("div", { class: "grid2" },
        chartPanel({ id: "traffic.countries", title: "Countries", note: "from the address at arrival; the address is not kept",
          forms: ["bars", "pie", "table"], defaults: { form: "bars" }, emptyText: "–",
          load: staticLoad(() => catFrame(d.countries || [], "country", "visits", { by: "country", kname: "Country", vname: "Visits" })) }),
        chartPanel({ id: "traffic.devices", title: "Devices", forms: ["bars", "pie", "table"], defaults: { form: "pie" }, emptyText: "–",
          load: staticLoad(() => catFrame(d.devices || [], "device", "visits", { kname: "Device", vname: "Visits", label: deviceLabel })) })),
      card("Where visitors went next", "clicks on a store, the game, Discord and other sites, by the source that brought them",
        (d.clicks_by_source || []).length ? table(["Source", "Channel", "Clicked", "Clicks"], d.clicks_by_source.map((r) => h("tr", {},
          h("td", {}, sourceName(r.source)), h("td", {}, r.channel), h("td", {}, CLICK_NAME[r.kind] || r.kind), h("td", {}, fmt(r.clicks)))))
          : h("p", { class: "small" }, "No clicks out in this range.")),
      (t.visits_without_start || 0) > 0
        ? h("p", { class: "small" }, `${fmt(t.visits_without_start)} visits sent pages but never their start (a blocked or lost first send): not counted.`)
        : null,
      howCounted(notesBlock(d.notes)),
    ].filter(Boolean);
  }

  F.register("traffic", META, trafficPage);
})();
