# Froglet Analytics server

Our own analytics backend (Shombith, 2026-11-05). It takes the game's events, keeps them on our
Oracle VM, and serves the **Froglet Analytics console**: the dashboard picked on Frogma as Rev 50 **B** (a rail of
pages: Overview, Retention, Matches, Data health, Ask Claude, Erasure; `Docs/MENU_REDESIGN_B.md` §137). Claude writes
three notes about the numbers each night and answers questions in the Ask box. UGS Analytics is unchanged.

Status (2026-11-06): live on the Oracle VM, following `bleeding-edge` and updating itself nightly. The game sends to it
directly. The older PostHog history is imported (below); PostHog itself was shut down on 2026-11-23. Where it stands, what is unchecked and what it waits on:
`Docs/Reports/ANALYTICS.md`.

## The console page

`Tools/Analytics/console/` (`index.html`, `console.css`, `console.js`, and the generated `themes.css` and `theme.js`): plain HTML, CSS and JS with no build step and no library, drawn to the Frogma style guide (Aldrich and Chakra Petch, cut corners; a problem in Fire, healthy as the Lime tick). Its **theme** is one of the game's colour sets, picked in the sidebar: **Nocturne**, **Photic** or **Dart Frog**, and the whole UI changes with it. The set's signature face (Plum, Deep cyan, Bronze) re-hues the ground, panels, lines and text at the style guide's Deep Sea lightness steps (Dart Frog is metallic bronze); panels are drawn like the game's prisms, a faint rim over the face; the set's rims paint the sea lines behind every page (the menu's SeaLines, its three slow layers), the data, the selection and focus, and the four category colours where a chart compares play types or builds; its own call to action and danger keep their meanings. `make_themes.py` writes the themes from the game's `ColorSetCatalog` (the assets read as linear HDR) and `froglet-tokens.json`, every text and mark colour fitted to 4.5:1 or 3:1. Re-run it when a colour set changes; `--check` and the server's self-test fail when the files drift. The choice is kept in that browser; with none, the theme is the colour set the game runs on. The server serves the page at `/` with a strict Content-Security-Policy. It asks once for the reader's key and keeps it in that browser. GitHub Pages can host
the same five files; open it there as `https://<pages>/?api=https://analytics.<the VM>` and add the Pages origin to
`allowed_origins`. The page holds no data.

## How the game reaches it (nothing to fill in)

`FrogletAnalyticsSink` posts `{api_key, batch: [...]}` to
`<serverUrl>/batch/`, and `Assets/Resources/FrogletAnalyticsConfig.asset` ships already pointed at the server:

| Field | Committed value |
|---|---|
| `serverUrl` | `https://analytics.130-210-34-146.sslip.io` |
| `ingestKey` | the public key in `Tools/Analytics/server/ingest_key.public` |

The ingest key is write-only and public by design (it ships in every build and can only write events); the
server reads the same file, so no key is copied by hand, and a test fails if the two ever differ. The server checks
every event against the schema and rate-limits each sender; reading needs a read key that never ships. If the
server's address changes (a domain of our own), `serverUrl` is the one value to change, in one commit. Events a
device had queued for PostHog are sent here on its first start with the new sink.

## The older data (PostHog's history)

PostHog was the second sink from July to 2026-11-06. Its history was copied in once, through the same checks as live
events and with their own timestamps: 67,356 events over 99 days from early August 2026, every day matching PostHog's
own count, with no IP address kept (the country came from PostHog's own lookup, two letters) and every `$identify`
kept in `person_snapshots`. Those rows are the **imported** source and the "Old PostHog data" era below. PostHog was
shut down on 2026-11-23 (Shombith): the last import ran, then the personal API key and project 224840 were deleted.
The importer (`import_posthog.py`, the `import-posthog` command) was removed with them, since there is no project left
to read; it is in git history before that commit. The events themselves stay in `events.db` and its backups.

## Updates (nightly, by itself, or from GitHub Actions)

`self-update.sh`, installed as `/usr/local/bin/froglet-analytics-update` and run by `froglet-analytics-update.timer`
at 04:20 UTC: it fetches the branch the server follows (`/var/lib/froglet-analytics/branch`), switches to
`bleeding-edge` by itself once that branch has merged, runs the server's tests on new code, and restarts the service
only if they pass (a failure keeps the running code and is retried the next night). Log:
`journalctl -u froglet-analytics-update`; run it now: `sudo froglet-analytics-update`. Checked in a sandbox through
up to date, update, failing tests (kept the old code), merged branch (moved to bleeding-edge) and deleted branch.

**From GitHub Actions, no terminal** (Shombith, 2026-12-23). The Cosmic-Shore workflow **Analytics update**
(`.github/workflows/analytics-update.yml`) runs on every merge into `bleeding-edge` that changes this server, the
console or `Docs/Analytics/EVENT_SCHEMA.json`, and by hand from Actions > Analytics update > Run workflow. It sends
`POST /v1/update` with the repository secret `ANALYTICS_ADMIN_KEY` (a key in `admin_keys`); the server only writes
`/var/lib/froglet-analytics/update-requested`, and the systemd unit `froglet-analytics-update.path` runs the same
self-update as root (tests first). The job then waits until `/healthz`'s `commit` changes. The VM needs no GitHub
token: Cosmic-Shore is public, and a refused token falls back to fetching without it (the `froglet-analytics-vm` token
expired in 2026-12 and the old script stopped updating). `self-update.sh` installs the path unit itself, so a VM set
up before it gets it at its first update on the new code.


## Pieces

| File | What it does |
|---|---|
| `analytics_server.py` | HTTP server and CLI: ingest, the console's read API, Ask, erasure, the nightly job |
| `analytics_store.py` | `events.db` (raw, with player ids, and the eras, segments, saved queries and dashboards people make), and the rebuild of `aggregates.db` (no player ids) |
| `analytics_views.py` | The console's pages, read from `aggregates.db` only; the switchable charts (`/v1/series`); the guarded SQL runner for Ask and the Query Studio |
| `analytics_geo.py` | Country from an IP address (DB-IP country table), the address not kept |
| `analytics_claude.py` | The overnight read and Ask (official `anthropic` SDK, `claude-opus-5-5`) |
| `analytics_notebook.py` | The Notebook page's routes and rules: notebooks in `events.db` (no player ids), one cell run, Claude's turn over the notebook's re-run totals; `test_analytics_notebook.py` (19 tests) runs with `--self-test` |
| `mode_elements.py` | Writes `mode_elements.json` (each mode's genre element) from the game's `ModeGenre.cs`, `GameModes.cs` and `ModePreviewLibrary.asset`; `--check` fails when it is stale, `--self-test` checks known answers and a negative control |
| `mode_elements.json` | GENERATED: `game_mode` -> `[primary, secondary or null]`, the modes with no element, each mode's metric. The server reads only this file (the VM has no `Assets/`) |
| `test_analytics_server.py` | The server's tests: `python3 analytics_server.py --self-test` (it runs the Notebook's too; 120 together on 2026-11-07) |
| `../console/` | The console page (Rev 50 B), served at `/` |
| `../console/make_preview.py` | A review copy of the console with no server: invented sample data baked in (`--out page.html`), for a claude.ai link |
| `self-update.sh` | The nightly self-update (tests before it restarts) |
| `ingest_key.public` | The public, write-only ingest key every build ships with |
| `setup-analytics-vm.sh` | Installs it on the Compute VM as its own user and service, behind Caddy |

Standard library only, except the two Claude features (`pip install anthropic`, `ANTHROPIC_API_KEY`). Without them
the overnight read is written by rules and the Ask box says it is off.

## What it does with an event

1. **Checks it.** The ingest key must match. The event must be in `Docs/Analytics/EVENT_SCHEMA.json` (or
   `$identify`, or `extra_events` in the config). It needs a player id and a timestamp from the last 90 days, and its
   properties must be under 16 KB. A failing event is counted under its reason (Data health shows them) and the
   rest of the batch is stored.
2. **Stores a resent batch once.** A client that re-sends a batch whose reply it missed does not double the rows.
3. **Flags the double-send.** The same player, event and properties within 50 ms is marked as a near-duplicate,
   which is the PR #1639 bug. Such rows are kept but marked, and every count collapses them by (player, match).
4. **Tags the build and the device.** The client's `build_kind` wins. Until it sends one: `WebGLPlayer` is `web` (the
   browser Toybox), a platform ending in `Editor` is `editor`,
   a version ending in `-port` is `port`, anything else is `release`. Editor rows never mix into release numbers. The
   client's `device` wins too; until it sends one, the platform says the family (below, The web build and devices).
5. **Honours deletion.** The in-game delete button already sends `gdpr_deletion_requested`. Here it deletes every
   row and the person at once. The log keeps a salted hash, not the id. This closes the blocking item in
   `Docs/Analytics/DATA_ARCHITECTURE.md` §8.6, which PostHog's write-only key could only flag.

Every 5 minutes `aggregates.db` is rebuilt. It holds per-play rows (mode, intensity, vessel, play type, completed,
rematched within 600 s, flight time), daily counts, rows per play, players in windows, and D1/D7 return cohorts. Ian's
definitions from `replay_retention.sql` are used as written. Co-op, versus and mixed split once `game_started`
carries the team fields; earlier matches read `multi_human_unknown`, never guessed. Each play also gets a match setup (below, Match setups).

Nightly (05:00 UTC by default): raw events older than `retention_days` (395) are deleted, the aggregates are rebuilt,
and the overnight read is written. The backup runs before it, at 04:40 UTC, from its own timer (below, Backups); the
nightly job makes one itself only when none was made in the last 20 hours (a machine without the timer).

## Pages, and who sees player profiles

Overview, **Players**, Retention, **Sessions**, **FTUE**, Matches, **Balance**, **Quits**, **Economy**, **Social** (with
**Invites**), **Errors**, Data health, Ask Claude, Erasure. The five in the next section came on 2026-11-07.

- **Players**: active players per day, countries, platforms, the first-day funnel (reached the menu, started a match,
  finished one, finished the FTUE, came back another day), launch-to-menu time per platform, and how sessions end.
  Below that, **every player**: display name, player id, country, platform, first and last seen, matches, crystals.
  It is searchable, and a click opens a **profile**: where and on what they play, the person properties the game
  sent, activity per day, modes, vessels and play types, every match (finished, won, flight time, rematched),
  crystals in and out, unlocks, FTUE steps with times, friends, invites and parties, settings, and the event
  timeline.
- **FTUE**: each quest-graph node, with the share of new players who completed it and when.
- **Economy**: crystals earned and spent per day, sources, spends blocked for lack of crystals, unlocks, current
  balances, and **crystals paid twice** (same player, source and amount within 1 s: the October wallet bug).
- **Social**: invites sent and joined, friend requests and acceptance, shares.
- **Matches** adds win rate by mode, vessels, favourites, repeated fails, shares and time paused.
  **Data health** adds double payouts and cloud save failures.

Profiles come from the raw events, so they are shown only to **admin keys and the read keys named in
`profile_readers`** in `config.json`; any other read key sees the totals only. Claude never sees a profile.

**Country**: ingest looks up the sender's address in DB-IP's free country table (CC BY 4.0; the Players page
credits it) and keeps only the two-letter code; the address itself is never stored. The nightly job downloads the
month's table into the data directory when the copy is over 32 days old (`geo_csv` in the config points at your own
file instead). Decided by Shombith, 2026-11-05 (`Docs/Analytics/DATA_ARCHITECTURE.md` §8.11 row 8).

## Rev 65: eras, cohorts, play types, the Query Studio and dashboards

Asked for by Shombith on 2026-11-06 and drawn on Frogma as Rev 65 (`Docs/MENU_REDESIGN_B.md` §141). Every read
below takes the same `build`, `days` and `play` as the other pages, and answers `unfiltered`: the parts of the page
that ignore the play filter or the era. A bad value (an unknown era, a build or measure that does not exist) is a
400 with the reason, never a 500.

**Eras** are named date ranges: Old PostHog data, Pre-beta editor testing, and the planned closed beta and Steam
release. An era has an `id` (`[a-z0-9_]`, up to 40), a `name`, `from` and `to` days, a `source`
(`imported`, `live` or `any`), a `kind` (`data` or `planned`), the `builds` it covers (empty for every build), a
`colour` (`jade`, `ruby`, `gold` or `blue`) and a `note`. The four from the launch plan are made on the first start
that finds none; the PostHog one starts on the first imported day. After that only an admin changes them.
`era=<id>` on Overview, Retention, Matches, Play types, Cohorts, Players, `/v1/series` and dashboard tiles puts the
era's own range (up to today), source and builds in place of the days window, and the page says which (`from`, `to`,
`source`, `era`). **Imported** events are told apart exactly, not by date: they are the ones the history import
stored with their own time (`received_ms = ts_ms`), and the rebuild carries that as `imported` on `plays`,
`daily_events`, `daily_plays` and `returns`.

| Route | Who | What |
|---|---|---|
| `GET /v1/eras[?build=]` | reader | each era with `events`, `players`, `matches`; `weekly` events per week, each counted in the first era (in list order) that holds it, `era: null` for none; `milestones` |
| `PUT /v1/eras` `{"eras": [...], "milestones"?: [...]}` | admin | replaces the list (and the milestones when sent), then rebuilds the aggregates so the era counts are fresh |
| `GET /v1/eras/compare?a=&b=[&build=]` | reader | two eras side by side: players, new players, matches, editor share, finished, rematch, back next day, rows per play. No `build` means every build |
| `GET /v1/cohorts` | reader | `weekly` cohorts (players by the week of their first day, the share active each week after, `null` for weeks not begun) and `tiles` (median lifespan, D1, D7, lapsed 14 days, players). Profile readers also get `lifespans`: one row per player with their active days and the play group they played most |
| `GET /v1/playtypes` | reader | solo vs AI, solo and multiplayer side by side (matches per day, finished, rematch, D1, D7, flight minutes, top modes), their share, and the party funnel with a `funnel_note` saying what each step counts |
| `GET /v1/series?measure=&by=&over=` | reader | one switchable chart (below) |
| `GET /v1/people?play=&era=` | profile readers | as before, plus `active_days` (the latest 120) per player; `play` keeps players who played at least one match of that group |
| `GET /v1/person?id=` | profile readers | as before, plus `duration_seconds` on each match, `activity.by_hour_weekday` (7 x 24 match starts, Monday first, UTC), `economy.by_source` and `lifespan_days` (first day to last, both counted) |
| `GET /v1/segments`, `POST {name, filters, shared?}`, `DELETE ?id=` | profile readers | saved player filters. The server keeps `filters` as sent; a reader sees their own and the shared ones; only an admin shares; the owner or an admin deletes |
| `GET /v1/schema` | admin | every table in `aggregates.db` with its columns and rows; saved tables are `t_<name>` with `saved: true` |
| `POST /v1/query {"sql"}` | admin | `{columns, rows, ms, truncated}` through the Ask box's own door: one SELECT, `aggregates.db` only, a SQLite authorizer that allows nothing but reads, 200 rows, stopped if it runs long. `events.db` cannot be reached |
| `GET /v1/queries`, `POST`, `DELETE ?id=` | read: reader; write: admin | saved queries `{name, sql, chart, x, y, visibility, as_table}`. `chart` is bars, line, donut, gantt, table or number; `visibility` me, readers or admins (a reader sees the readers ones; an admin sees all). A save runs the query once and refuses it if it fails. `as_table` makes `t_<name>` (name `[a-z0-9_]`, up to 40) in `aggregates.db` at the save and at every rebuild, through the same guard with up to 10,000 rows; a query that fails then is skipped and named in `meta.saved_table_errors` |
| `GET /v1/dashboards`, `PUT {id?, name, shared, tiles, email?}`, `DELETE ?id=` | read: reader; write: admin | tiles are `{id, source, title, chart, w 1-4, h 1-3}`, `source` being `query:<saved query id>` or `builtin:` one of new_players, d1_return, ftue_finished, rows_per_play, matches_per_day, play_mix. `email` ("mondays 09:00") is stored only: nothing is sent yet |
| `GET /v1/dashboards/tile?source=` | reader | `{columns, rows}`: a query tile reruns its saved SQL (only one this key may read), a built-in reads its view with the page's filters |

Overview also answers `marketing` (new players per day, players by country and platform, shares, invites sent) and
`business` (crystals earned and spent, players holding 2,000 or more), counts only.

**The switchable charts.** Every chart in the console carries its own switches (form, measure, split), so business,
marketing and analysis read the same chart their own way. The form is drawn in the browser; the rest is one route:
`/v1/series?measure=<m>&by=<split>&over=day|week|none` answers
`{measure, by, over, points: [{x, key, value}], keys, unfiltered, notes}`. `x` is a day, a week's Monday or null;
`keys` are the split's top 8 and `other`. Measures: matches, players, finished_pct, rematch_pct, flight_min,
new_players, events. Splits: none, play_type, era, platform, country, game_mode, vessel_class, build_kind,
intensity. Events can be split only by none, era and build_kind (they carry no mode or platform); any other pair is
a 400 that says so, and the console hides it. Players come from `player_counts`, which the rebuild counts per day,
week, last-N-days window and era (a week's players are not the sum of its days), for every source and build, and
`*` for every build with each player counted once. A player on two platforms in a day counts under both, and the
answer's `notes` say so.

## Elements, the Toybox and saved views (2026-11-06)

Asked for by Shombith on 2026-11-06: "the matches over time should also have element support"; players who "went
inside freestyle/toybox and played vessels ... can we bring it for the old one?"; "save our own view as well and make
it public and that will saved in saved presets under dashboards".

**Elements.** Every mode has a genre element (Charge, Mass, Space, Time; Omni), from the game's
`ModeGenre.TryElementsFor`: the mode's own row (Scurry, Tollway, Scarab Scramble: Mass; Brood Rush: Mass and Space),
else its scoring metric's element. The metric is the one the arcade grid reads, the mode's preview definition in
`Assets/Resources/ModePreviewLibrary.asset` (the arcade cards carry no metric). `mode_elements.py` writes that answer to
`mode_elements.json`; re-run it when `ModeGenre.cs`, `GameModes.cs` or a preview definition changes (the self-test fails
while it is stale). Each play's element (`plays.element`, `element_secondary`, `element_source`) is the one its
`game_started` sent (builds from 2026-11-06: `element_source = 'event'`), else the json's row for its `game_mode`
(`'table'`: every older match, the PostHog history included), else NULL ("No element": a mode with no genre or an old
mode name; Data health lists them as `modes_without_element`). A two-element mode counts under its first element in
every split; its second is listed apart (`secondary` on the series answer, `element_secondary` on Matches), never added
in. `/v1/series` takes `by=element` for matches, players, new players, finished, rematch and flight minutes (not events);
`/v1/matches` adds `by_element` and an `element` on each `by_mode` row. **Elements have no colour** (LOCKED): the console
draws an element split in one neutral hue in steps, with the names beside the marks.

**Freestyle (the Toybox).** `freestyle_entered` came in with the PostHog history (entries since August); builds after
2026-11-06 also send its `vessel_class`, `freestyle_ended {seconds, vessel_class, vessels_flown}` and
`freestyle_vessel_changed {vessel_class, from_vessel_class, seconds_in_freestyle}`. Older switches are **recovered from the
identify history**: builds since 2026-10-12 re-identify after every Toybox flight with `selected_vessel`, so where a
player's selected vessel changes between two `$identify` rows the rebuild counts a switch A -> B at that row's time (the
time is when the profile was sent, not the click, and several switches between two identifies read as one). A player's
recovered switches stop at their first live `freestyle_vessel_changed`, so nothing counts twice. Aggregates (no player
ids): `freestyle_vessels` (per day, build, source, vessel: entries, first entries, stretches, seconds, vessels flown,
switches to and from, recovered to and from), `freestyle_switches` (per day, build, source, from, to, `origin` event or
recovered), and `player_counts` dims `freestyle`/`entered` and `freestyle_vessel`. Near-duplicate rows are left out.

| Route | Who | What |
|---|---|---|
| `GET /v1/freestyle?build&days&era` | reader | `{tiles: {entries, first_entries, players, stretches, minutes, avg_stretch_min, avg_vessels_flown, switches, recovered_switches}, per_day: [{day, entries, players, minutes, switches, recovered_switches}], vessels: [{vessel_class, entries, stretches, minutes, switches_to, switches_from, recovered_to, recovered_from}], switch_pairs: [{from_vessel, to_vessel, switches, recovered}] (top 20), history: {first_entry_day, first_imported_entry_day, last_imported_entry_day, first_minutes_day, first_vessel_entry_day, first_switch_day, first_recovered_switch_day}, notes, unfiltered}` (the Play filter does not reach it: the Toybox is not a match) |
| `GET /v1/series?measure=freestyle_entries\|freestyle_players\|freestyle_minutes\|freestyle_switches` | reader | splits none, era, build_kind, vessel_class; switches also from_vessel_class and switch_source (event \| recovered). The `notes` say what history each has |
| `GET /v1/person?id=` | profile readers | adds `freestyle: {entries, first_entries, stretches, seconds, minutes, vessels_flown, switched_to, switch_count, recovered_switches, switches: [{ts_ms, from, to, seconds_in_freestyle, approx}], stretches_recent, per_day, first_ms, last_ms, first_minutes_ms, note}` (`approx: true` = recovered) |
| `GET /v1/people` | profile readers | adds `freestyle_entries` and `freestyle_seconds` per player |
| `GET /v1/dashboards/tile?source=builtin:freestyle_entries` | reader | Toybox entries per day |

**Saved views ("presets").** Any chart panel's **Save view** keeps its switches and the page's filters under a name, for
its key or for everyone (Public); **Views** on the panel applies one (it sets the switches and the header's build, range,
play and era, and goes to the page). Dashboards lists them all under **Saved presets** (open, delete your own, and **Add
to dashboard** for a series chart, which adds a `preset:<id>` tile that runs the view's own series with its own
filters). Stored in `events.db` (`presets`); no player data. Ownership is by key name: with `all_keys_admin` every key is
an admin for the pages, but a saved view stays its owner's, and only a key in `admin_keys` may delete someone else's
public view.

| Route | Who | What |
|---|---|---|
| `GET /v1/presets` | reader | `{presets: [{id, name, owner, public, page, chart_id, series, settings, filters, created_ms, updated_ms}]}`: this key's own and every public one; someone else's private view is never listed |
| `POST /v1/presets` `{id?, name, page, chart_id, series?, settings: {form?, measure?, by?, over?}, filters: {build?, days?, play?, era?}, public?}` | reader | makes one, or (with the id of your own) replaces it. 400 with the reason for a bad page, chart id, setting, filter or unknown field; another key's id: 400 if private (not shown), 403 if public |
| `DELETE /v1/presets?id=` | owner, or a key in `admin_keys` for a public one | 404 for an id this key cannot see (someone else's private view), 403 for someone else's public one |
| `GET /v1/dashboards/tile?source=preset:<id>` | a key that can see the view | `{columns, rows, series, preset, form, unfiltered}`: the view's own measure, split, over and filters (the page's filters do not reach it); 400 if the view is not a series chart |
| `PUT /v1/dashboards` | admin | a tile may now be `preset:<id>` of a series view the saving key can see |

## Match setups (2026-11-07)

Asked for by Shombith on 2026-11-07: "a sliced grouping in overview with competitive, teams, teams vs ai as per the
domains in both multiplayer and for solo like the same how many AIs". Every play gets a **setup** (`plays.setup`,
`analytics_store.setup_of`), read from that player's own `game_started`; `play_type` is unchanged beside it. Builds from
2026-11-07 send `domain`, `humans_on_my_domain` (the player included), `humans_on_other_domains`, `ai_on_my_domain` and
`ai_on_other_domains`; the four counts are kept as `humans_mine`, `humans_other`, `ai_mine`, `ai_other` (NULL when the
build did not send them).

| Setup | Group | Rule |
|---|---|---|
| `competitive` (Competitive) | multiplayer | 2+ humans; `humans_on_my_domain` = 1 and `humans_on_other_domains` >= 1: every human for themselves, 1v1 |
| `teams` (Teams) | multiplayer | 2+ humans; `humans_on_my_domain` >= 2 and `humans_on_other_domains` >= 1: humans together against humans |
| `teams_vs_ai` (Teams vs AI) | multiplayer | 2+ humans; `humans_on_other_domains` = 0: every human on one domain, the opponents AI |
| `multi_unrecorded` (Teams not recorded) | multiplayer | 2+ humans and no `humans_on_other_domains` (older builds, the PostHog history), or other humans without `humans_on_my_domain`: never guessed |
| `solo_with_ai_team` (With AI teammates) | solo | 1 human and `ai_on_my_domain` >= 1, whatever the opponents. A slice of its own, not a flag, so the pie stays one level. Only builds from 2026-11-07 can say so |
| `solo_alone`, `solo_vs_1_ai`, `solo_vs_2_ai`, `solo_vs_3plus_ai` | solo | 1 human (or none recorded) by the AI opponents: `ai_on_other_domains` when sent, else `player_count_ai`, else `ai_count`, else 0. Old matches and the PostHog history have these too |

Humans are `player_count_human`, as `play_type` reads them, so the multiplayer setups are exactly the Multiplayer play
group. A count that is not a whole number 0 or more (text, negative, a boolean) counts as not sent. Two things to know
when reading them:

- **A match is read from each player's side.** An uneven match (two humans against one) is Teams for the pair and
  Competitive for the one, so its match counts in both; plays, finished, rematch and won count each player once.
- **The Play filter's Solo** is `play_type` `solo_alone`, which reads `player_count_ai` only. A PostHog-era play that
  sent `ai_count` without `player_count_ai` is in Solo there, and its setup says `vs N AI`.

| Route | Who | What |
|---|---|---|
| `GET /v1/overview` | reader | adds `setups: [{setup, label, group: multiplayer\|solo, matches, plays, finished_pct, rematch_pct, win_pct, players}]` in the order above (multiplayer first, every setup, zeros included), `setup_history: {domains_from, first_domain_day, multi_plays, multi_unrecorded_plays, multi_unrecorded_pct}` and `setup_notes`. Takes the Play filter and the era like the rest of the page; `players` come from `player_counts` (a player in two setups is in both) |
| `GET /v1/series?by=setup` | reader | matches, finished %, rematch %, flight minutes, players and new players by setup (not events or the Toybox, which are not matches: 400). With a Play filter, players by setup keep the setups of that group |

The console's Overview has a **Match setups** section: two slices side by side, Multiplayer and Solo, each a switchable
chart (Pie by default, Bars, Table; Matches, Players, Finished %, Rematch %; Players is never a pie, since a player can be
in two setups), and **Match setups over time**. Multiplayer wears the theme's series colours in a fixed order with "not
recorded" in the neutral grey; solo is one hue in steps, light to dark by AI count, AI teammates darkest; the shares are
written on the slices. While most multiplayer is not recorded the slice says "Builds before <the first day a build sent
domains> did not send domains; new builds fill this in." Every series chart (Matches over time included) offers Split:
Setup.

## The Notebook (2026-11-07)

Asked for by Shombith on 2026-11-07: "a chat session or report data session or notebook inside the analytics tool".
One page, **Notebook**, is all three. A notebook is cells in order:

- **Note**: text in a small markdown subset (`#` headings, `-` and `1.` lists, `**bold**`, `*italic*`, `` `code` ``,
  fenced code), drawn as page elements, never as HTML.
- **SQL**: one SELECT over `aggregates.db` through the Query Studio's own door (read-only, SELECT only, 200 rows,
  stopped if it runs long; `events.db` cannot be reached), with its result table. Running one needs an admin key, as
  the Query Studio does (every key is an admin's while `all_keys_admin` is on).
- **Chart**: a SQL cell's result drawn as bars, line, pie, table or number (its X and Y columns picked), or one of
  the console's switchable series (`/v1/series`: measure, split, over) under the notebook's filters.
- **Question**: asked in the box pinned under the cells, as in a chat. Claude's answer comes back as cells: a note,
  and when it wrote a query, that query already run and a chart of it. Claude is shown the question, the notebook's
  filters, the aggregates schema and the earlier cells (the latest 16): their text, their queries and the totals
  those return **re-run on the server** (never a result the browser sent), at most 40 rows a cell and 300 in all, so
  "now split that by platform" builds on what is there. If its query fails the guard, Claude gets one retry with the
  reason; when it runs, Claude writes the note from the rows. Same model, effort and error handling as the Ask box,
  and each question counts toward the reader's 50 a day (one asked while Claude is off costs nothing).

The notebook's filters are the header's while it is open: opening one sets the header to its build, range, play and
era; Save keeps the header's. **Report** shows the outputs only, with the title, the date, the owner and the filters:
**Print / Save as PDF** (a print stylesheet keeps the theme and hides the console around it) and **Copy as
Markdown** (tables as Markdown tables, each query in a fenced block).

| Route | Who | What |
|---|---|---|
| `GET /v1/notebooks` | reader | the notebooks this key may see, as summaries (`cell_count`, no cells) |
| `GET /v1/notebooks?id=` | reader | one, whole; 404 for someone else's private one |
| `POST /v1/notebooks {name, visibility, filters, cells}` | reader | makes one, owned by the key's name; `{duplicate: <id>, name?}` copies one this key may see, as a private notebook of its own |
| `PUT /v1/notebooks {id, name?, visibility?, filters?, cells?}` | owner | changes (renames, shares) one of the key's own; someone else's shared one is 403 (Duplicate it) |
| `DELETE /v1/notebooks?id=` | owner | deletes; a key in `admin_keys` may delete a shared one |
| `POST /v1/notebooks/run {cell, filters?}` | admin (sql), reader (chart) | runs one cell: `{output}` |
| `POST /v1/notebooks/ask {question, cells, filters}` | reader | `{cells, asks_left}` or `{error}`; 429 when the day's questions are used up |

`visibility` is `me`, `readers` or `admins`, as for saved queries: a private notebook is never listed, opened, changed
or deleted by another key. Notebooks are kept in `events.db`, table `notebooks` (made by `analytics_notebook.py` on
first use; in the nightly backup with the rest), at most 200, 80 cells each. **A notebook holds no player ids**: a save
is refused when a SQL cell's result has a player-id column (`distinct_id`, `player_id`, `install_id`, `user_id`, ...)
or when any text or value in it is the id of a player `events.db` knows; the text sent to Claude is checked the same
way and any long id-shaped token is cut out too. The routes and rules are `analytics_notebook.py`; the tests,
`test_analytics_notebook.py`, run with `--self-test` and include the negative controls (a SQL cell cannot read
`events.db`; a result with `distinct_id` is refused; another reader cannot see a private notebook; the prompt holds no
player id, no display name and no row the browser made up). The page is `console/notebook.js` and `notebook.css`;
the review copy (`make_preview.py`) carries two sample notebooks (`console/notebook_sample.py`), and its Ask and Run
say they need the server.

## Sessions, balance, quits, invites and errors (2026-11-07)

Asked for by Shombith on 2026-11-07: "till 3 is done (1 sessions/DAU-WAU-MAU, 2 balance: score/placement/AI difficulty, 3
mid-match quits/frustration), approved 6 (invite attribution)", and the client errors that were a known gap. The game
side (the events and fields below) is in `Assets/_Scripts/System/Instrumentation/`; every new field is Froglet-only
(`"sinks": ["froglet"]`), so UGS never sees it. Everything here is counts in `aggregates.db`, no player id; who invited
whom is worked out in `events.db` at the rebuild and only the counts are kept. Each answer carries `notes` saying what
history it has, and `history` with the first day the new data arrived.

| Route | Who | What |
|---|---|---|
| `GET /v1/sessions?build&days&era` | reader | `tiles {dau, wau, mau, stickiness_pct, sessions, ended, sessions_per_player_day, median_session_min, p90_session_min}`, `per_day [{day, dau, wau, mau, stickiness_pct}]`, `sessions_per_day [{day, cold, resume, unknown}]`, `lengths` (6 buckets), `platforms`, `history.first_session_day`. DAU / WAU / MAU come from any event (so the PostHog history too), from `active_rolling`; sessions only from `session_started` / `session_ended` (builds after 2026-11-07). The Play filter does not reach it (`unfiltered: ["page"]`) |
| `GET /v1/balance?build&days&play&era` | reader | `tiles {plays, finished, scored, avg_placement, win_pct, with_difficulty, placed}`, `by_difficulty` (plays, finished, scored, avg_score, avg_placement, win_pct, avg_behind_by, avg_players, quit_pct), `grid` (intensity x AI difficulty: plays, win_pct, avg_placement, quit_pct), `placements`, `by_mode`, `history` |
| `GET /v1/quits?build&days&play&era` | reader | `tiles {plays, tracked_plays, quits, quit_pct, finished_pct, median_quit_s}`, `reasons`, `by_elapsed` (under 30 s ... 10+ min, and "not sent"), `by_mode`, `by_vessel`, `by_intensity`, `by_setup`, `chain {failed, quit_after, quit_mature, gone_7d, failed_mature, failed_gone_7d, quit_after_pct, gone_after_quit_pct, gone_after_fail_pct}`. The quit rate counts only plays of a build and version that sends `match_abandoned` (from the first day it sent it or `session_started`) |
| `GET /v1/invites?build&days&era` | reader | `funnel` (sent, received, joined, played together within 24 h, invitee back by day 7 `of` the joins 7+ days old), `by_method` (`invite_id`: matched by the invite's own id, builds after 2026-11-07; `time`: older builds, received within 10 min naming the sender, joined within 30), `per_day`, `roles` (inviters, invitees and everyone's first-match cohorts: players, D1 %, D7 %) |
| `GET /v1/errors?build&days&era` | reader | `tiles {occurrences, events, signatures, players, new_this_week}`, `by_frame` (top frame and type: occurrences, players, messages, first and last day, `new`), `by_type`, `by_build` (every build), `by_platform`, `by_version`, `by_scene`, `per_day`. No message text is sent or kept: only `message_hash` |
| `GET /v1/series?measure=score\|placement\|win_pct\|abandon_pct` | reader | the average score and placement of finished plays, won %, quit % (tracked plays only); every plays split |
| `GET /v1/series?...&by=ai_difficulty` | reader | every plays measure, players and new players by the AI difficulty the opponents were set to ("unknown" before 2026-11-07) |
| `GET /v1/overview` | reader | adds `sessions` (the Sessions tiles) |
| `GET /v1/health` | reader | adds `new_events` (each new event, and each new field on an older event: rows and when it last arrived) and `backups` (below) |

New in `aggregates.db`: `plays` gains `score`, `placement`, `players_in_match`, `ai_difficulty`, `behind_by` (from
`game_completed`), `abandoned`, `abandon_reason`, `abandon_elapsed` (from `match_abandoned`; a play is never both) and
`quit_tracked`; new tables `sessions` (one row per session, no id), `session_players`, `active_rolling`, `invites`,
`invite_roles`, `frustration`, `client_errors`, `client_error_signatures`; `player_counts` gains the dims
`ai_difficulty`, `error` and `error_frame`. The frustration chain follows each player-day with a `repeated_game_fail`:
a `match_abandoned` within 1 hour after it, then no event at all for the 7 days after the quit (counted once those
days have passed), beside how many of all fail streaks were followed by 7 days away.

The console: **Sessions** (DAU / WAU / MAU and stickiness over time, sessions per day by cold start or resume, session
length, by platform), **Balance** (score, placement and wins by any split, wins against each AI difficulty, the intensity
x difficulty grid, where players finish, by mode), **Quits** (quit rate by any split, how they left, how far in, the
frustration chain), **Errors** (per day, the top frames with New marked, by type, build, platform, version, scene), and
**Invites** on the Social page (the funnel, inviters and invitees against everyone, sent and joined per day). Overview
gains a row of DAU, WAU, MAU, stickiness, sessions a player a day and median session. AI difficulty is an order, not an
identity: like elements and setups it is drawn in one neutral hue in steps, never a domain or series colour.

## The web build, All builds and devices (2026-11-07)

Shombith, 2026-11-07: "We need another analytics for webgl in our website as well along with release editor port dev,
it should also have platform specific views like iOS iPad android etc", and on the build switch: "Can we have a all
button too?"

**The web build.** The WebGL Toybox (https://play.froglet.games/toybox, embedded in https://www.froglet.games) is its
own build kind, `web`, beside release, editor, port and development. Its builds say so in `build_kind`; older WebGL
rows (`platform` WebGLPlayer, no `build_kind`) are read as `web` too, and the first start of this server re-tags the
ones already stored, once.

**Browser ingest.** A browser page posts only after a CORS preflight. `ingest_origins` in `config.json` (default
`["https://play.froglet.games", "https://www.froglet.games"]`, picked up live like the keys) answers it on the ingest
routes (`/batch/`, `/v1/batch`, `/capture`, `/e`) and nowhere else: POST and OPTIONS, `Content-Type`, no
Authorization. Read routes keep answering CORS for `allowed_origins` only, so a page on the Toybox's origin can send
events but never read a number (tested, with an unknown origin as the negative control). It needs no setup change:
the default applies when `config.json` does not name it, and `setup-analytics-vm.sh` leaves it alone on a re-run.

**Devices.** Every event carries a device: the client's own `device` from builds that send it (2026-11-07 on:
`iphone`, `ipad`, `android_phone`, `android_tablet`, `android`, `windows`, `mac`, `linux`, `web_desktop`,
`web_mobile`, `other`, beside `os` and `device_model`), else read from `platform`: IPhonePlayer is `ios`, Android
`android`, the Windows / OSX / Linux players and editors `windows` / `mac` / `linux`, WebGLPlayer `web`, anything else
`other`. **The PostHog history and every build before the field cannot tell an iPhone from an iPad, an Android phone
from a tablet, or a desktop browser from a phone's**: those rows read "iOS (device not recorded)", "Android (size not
recorded)" and "Web (desktop or mobile not recorded)", never guessed, so iPhone, iPad, Phones and Tablets hold the
newer builds only. `events.device` is set at ingest; a database from before it is filled from each row's own
properties on the first start (once, `store_meta.devices_filled`). The server needs no schema entry to accept the new
envelope fields: properties are stored as sent, and only event names are checked against the schema.

`device=<group>` is a filter on every read route, threaded exactly as `play` is (the `Scope`, `unfiltered`): `all`,
`ios` (iphone, ipad and the old ios), `iphone`, `ipad`, `android` (phone, tablet and the old android),
`android_phone`, `android_tablet`, `windows`, `mac`, `linux`, `web` (desktop, mobile and the old web), `web_desktop`,
`web_mobile`, `phone` (iphone, android_phone, web_mobile), `tablet` (ipad, android_tablet), `desktop` (windows, mac,
linux, web_desktop). Any other value is a 400. Rows (`plays`, `daily_events`, `daily_plays`, `returns`, `sessions`,
`client_errors`, `freestyle_vessels`, `freestyle_switches`) carry a `device` column; distinct players come from the
`_device` twins of `player_counts`, `active_rolling`, `session_players`, `cohort_weeks` and `cohort_days`, counted
once inside each group (a player on an iPhone and an iPad is one iOS player). What has no device is listed in
`unfiltered`: Overview's business tiles, Matches' signals, Quits' chain, Invites but its Everyone row, and the whole
of Players' who-plays part, FTUE, Economy, Social and Data health (`["page"]`). `aggregates.db` still holds no player id.

`/v1/series` splits by `device` (every measure but the Toybox's players) and by `os` (the OS family and major version
from `os`, such as iOS 17 or Android 14; plays only, "not recorded" before the field). Overview answers
`marketing.by_device`, Matches `by_device`, Errors `by_device`, the player list and profile each player's `devices`,
and Data health `events_by_build` (every kind, zeros listed) and `events_by_device`, each with its last day.

**All builds.** `build=all` is valid everywhere a build is: every read route, `/v1/series`, cohorts, play types, eras
and their comparison, dashboard tiles, saved views and the Notebook's filters. Rows add up across the kinds; distinct
players read `build_kind = '*'` (every build, each player once), which the rebuild now writes into every table of
distinct players (`player_counts` and `active_rolling` had it; `daily_players`, `players_in_window`, `returns`,
`players_by_platform`, `players_by_country`, `funnel`, `ftue_steps`, `launches`, `balances`, `settings`,
`session_players`, `cohort_weeks`, `cohort_days` and the `_device` twins have it now). A page that splits or compares
by build (match health by build, a series by build, Data health) keeps one row per kind, so nothing counts twice. The
test checks that All's matches are the sum of the kinds and that a player on two builds is one player of All. The
default build is still release.

## The coop ladder (2026-12-03)

Garrett asked how close we are to, and the date we first see, **the same two people climbing a game's AI levels
together in coop**. A pair is exactly two humans on one team against the AI (`teams_vs_ai`, two humans). Each game mode
is its own ladder: Easy, Medium, Hard, Legendary, and at each level three steps: played together, finished together,
beat it together. A level counts only once the same pair has beaten the level below in the same game. Every build
counts (All), and each build kind has its ladder too.

- **`analytics_pairs.py`**. The nightly job (`App.pair_ladder`, before the aggregates rebuild; also once on the first
  start of a server that never built it) rebuilds `pair_ladder` in **events.db**: one row per build, pair, game and
  level, with both player ids, the totals, the on-ladder counts and the first time of each step. Erasure deletes a
  player's rows at once. Every aggregates rebuild then writes `pair_ladder_steps`, `pair_ladder_unlevelled` and
  `pair_ladder_totals` into aggregates.db: counts and first days only, no ids, so the Ask box can read them.
- **The AI level**: a coop guest never sent `ai_difficulty` (only the machine that seated the bots knew it), so 65 of
  213 editor coop plays carried it. Everyone in a teams-vs-AI match faced the same opponents, so a play without one
  takes a teammate's from the same match (the `plays` table too). From builds after 2026-12-03 the guest sends it
  itself (`Player.NetAIDifficulty`, protocol 43). A match where neither named one level stays apart, never guessed.
- **The Coop ladder page** (`GET /v1/pairladder?build`, Matches group, Cosmic Shore only): tiles (pairs, pair matches,
  the furthest step, matches with no level), the first day any pair reached each step, and per game a table of the
  pairs that reached each step, how many stand on it as their highest, and the first day.
- Tests: `test_analytics_pairs.py`.
- **The game shows it** (2026-12-11, Loop Atlas arc.social hole 4): after a won coop match the scoreboard names the
  pair's rung on that card ("You two beat Easy. Next: Medium.", `ScoreboardCoopRung`). Same rule in C#
  (`Assets/_Scripts/Data/Retention/CoopPairLadder.cs`), the same `ai_difficulty` reader (`OpponentAiLevel`), kept on
  the device per pair (a hash of the two ids) and card in PlayerPrefs; nothing is posted. Change the rule here and
  there together.

## Sign-ins, and the browser Toybox's data (2026-12-02)

Shombith, 2026-12-02: "nothing from the web ends up to the analytics ... we also need a chart where we can see how much
user logged in from what device and which identity provider they used and maybe a graphs to show location and share
between guest accounts and username accounts".

**Why no web visit had ever arrived.** The browser Toybox never signs in to UGS, and every build started collecting
only from `OnSignedIn`, so the Toybox was written to collect nothing and never showed the consent screen
(`Docs/WEBGL_TOYBOX.md` section 2). From 2026-12-02 it shows the same age question and consent as every build and then
sends to this server only (no UGS), as `web_<install id>`, `build_kind` `web`. `ingest_origins` gained
`https://froglet.games` beside `www` and `play`.

**`signed_in`** (Froglet Analytics only): Cosmic Shore sends one when collection starts for a signed-in player and again
when the player id changes, with `provider` (`anonymous`, `username`, `steam`, `apple_game_center`,
`google_play_games`, `other`, or `none` for the browser Toybox), `account_type` (`guest`, `username`, `platform`,
`browser`) and `how` (`launch`, `switch`). Tumult (below) takes the same event from its web version (`provider`
`guest`, `google`, `discord`, `email`; `account_type` `guest` or `account`).

**The Sign-ins page** (`GET /v1/signins`, same build, range, era and device filters as the rest): sign-ins and players
signed in; the guest and account shares; sign-ins per day by account type; the account split (with **Not recorded**,
the players of the range no sign-in came from: older builds); sign-ins and players by identity provider; sign-ins by
device, country, how and build; and every player of the range by device and country from any event, so those two go
back before `signed_in` existed. Table `sign_ins` (no player id) and the `player_counts` dims `signin`,
`signin_provider` and `account_type`.

## Two games: Cosmic Shore and Tumult (Shombith, 2026-12-03)

One server and one console keep both games, with a **Cosmic Shore / Tumult** switch in the console's header. Tumult is
Froglet's browser tabletop game (`froglet-studio/TumultTTG`); its web version sends here.

- **Its own store.** Tumult's events, eras, saved views and queries, notebooks and dashboards live in their own
  database under `<data_dir>/games/tumult/data`, never in Cosmic Shore's. It starts with no eras (Cosmic Shore's launch
  plan is not Tumult's).
- **Its own event list and key, from its repository.** `docs/analytics/EVENT_SCHEMA.json` and
  `docs/analytics/ingest_key.public` on TumultTTG's `bleeding-edge`, downloaded into `<data_dir>/games/tumult/` when
  the server starts and again every night (a new event applies at once; a schema with no events or an empty key keeps
  the files there were). The game list is `GAMES` in `analytics_server.py`; `"games": []` in config.json keeps
  Cosmic Shore only.
- **A batch goes to the game whose key it carries**, so a build of one game can never write into the other's data, and
  an event the game's list does not name is refused. `https://tumult.froglet.games`, `https://www.froglet.games` (the live page at `/tumult/play/`) and `https://tumult.pages.dev` (previews) may send (CORS on the ingest
  routes only), never read.
- **A read names its game**: `?game=tumult` on any read or admin route; none is Cosmic Shore. `GET /v1/me` lists the
  games (`games: [{id, name, ready}]`); a game whose files could not be had yet is `ready: false`, its reads answer 503
  with the reason, and the nightly job tries again. Every read and admin key opens both games.
- **What the console shows for Tumult**: Overview, Players, Cohorts, Eras, Retention, Sessions, Sign-ins, Funnels,
  Releases, Errors, Data health, Ask, the Notebook and the admin pages. The pages built on Cosmic Shore's own events
  (Play types, Matches, Balance, Quits, FTUE, Economy, Social), the Play filter and the Editor, Port and Web builds are
  hidden. Claude's overnight read is written for Cosmic Shore only.

This replaced the plan of 2026-11-20 to run Tumult as a second instance of the server beside this one (its own service,
port, keys and address): that instance was never set up, so its address never answered and no Tumult data was kept.

## The website's traffic sources (Shombith, 2026-12-15)

Asked for: "from where the traffic came from is it linkedin, tiktok, google and provide us with an analytics in the
analytics console ... and the atlas too. We need to get all the data of the website in an authentic way."

**The sender.** froglet.games (froglet-studio/Cosmic-Shore-landing-page) has its own counter, `js/traffic.js`, and is a
third "game" here, `website` (`GAMES`, on by default in `games`): its own store, its event list and public key read
nightly from that repository's `_analytics/` on `main`. Four events: `site_visit_started` (the first page of a visit,
with its UTM tags, the referring host, which ad click id was present, which app's built-in browser it is),
`page_viewed`, `page_engaged` (10 s in view, a quarter scrolled, or a click) and `link_clicked` (a store, the Toybox,
Windrift, Discord, another site).

**Authentic, by rules a reader can check** (`analytics_traffic.py`):
- **Bots.** The page sends nothing from a browser that says it is automated (`navigator.webdriver`), a crawler or link
  preview user agent, or a prerender nobody opened. Here, a visitor-day past 200 page views is set aside as scripted
  and the page shows how many.
- **Consent.** Nothing with Global Privacy Control, Do Not Track or after Reject. Before Accept the id lasts one visit
  (sessionStorage); after Accept a random id is kept so a returning visitor counts once.
- **Three numbers, never one.** Visits, engaged visits and unique visitors (counted per window here, never written
  with an id to `aggregates.db`).
- **Source, first rule that applies:** UTM tags; an ad click id (gclid, msclkid, ttclid, li_fat_id, twclid; fbclid is
  Organic social); the referring host (search engines, social networks, mail, else Referral; froglet.games is not a
  source); the in-app browser (LinkedIn and TikTok's apps often send no referrer); else Direct. The raw fields stay in
  `events.db`, so a rule change re-counts every visit at the next rebuild.

**Where to read it.** The console's game switch shows **froglet.games**; its **Traffic** page (`console/traffic.js`,
`GET /v1/traffic?game=website&build&days&device`) has visits per day by channel, channels, sources, campaigns,
landing pages, pages, countries, devices and clicks out by source. The Froglet Atlas's `data` view shows the same
channels and sources as **Website traffic** (`fetch_analytics.py` writes `website.traffic` into its snapshot).

**On the VM.** If `config.json` sets `games`, add `"website"` to it. The website's files must be on
the landing page's `main` before the server can open it (it says "waiting" until then).

## The website store's sales (Shombith, 2026-12-22)

froglet.games sells Episode Tokens and lifetime access (froglet-studio/Cosmic-Shore-landing-page: `store/`, and
`tools/store/` for the checkout). The console's **Sales** page (`console/sales.js`, `GET /v1/sales?game=website&build&days`,
`analytics_sales.py`) shows the steps from a visit to a payment, money per day, items, what brought the buyers, campaigns,
countries, refunds, withdrawals still waiting for a refund, and buyers who never downloaded the game.

- **Only signed sales count.** The website's ingest key is public, so the store's Worker signs each sale. Put the same
  secret in this server's `config.json` as `sales_secret` (the Worker calls it `ANALYTICS_SIGNING_SECRET`) and restart
  the service. Until then no sale is counted and the page says so; the events are kept, so they count from the next
  rebuild after the secret is set.
- **No buyer is named here.** A sale carries a scrambled order reference, the item, the price and the country. Names,
  emails and order numbers stay in the store's own database.
- **A sale and its source** meet through the visit's id. A buyer whose visit may not be counted (rejected cookies, Do Not
  Track, Global Privacy Control) is still a sale, under "Not counted".
- Stripe test payments are `development` builds, real ones `release`.

## Backups and restore

Shombith, 2026-11-07: off-VM copies come from the **Oracle boot-volume backup policy** (daily at 05:00 UTC, 5 kept),
set in the Oracle console, with no key on the VM. The server cannot see those copies; Data health says so ("off-VM:
Oracle boot-volume policy (check in the Oracle console)").

On the VM, `froglet-analytics-backup.timer` runs `analytics_server.py backup` at **04:40 UTC**, after the 04:20
self-update and before Oracle's 05:00 copy, so each Oracle copy holds that night's consistent snapshot. A backup is
one gzipped tar, `<data_dir>/backups/froglet-analytics-<UTC time>.tar.gz` (600), holding `events.db` and
`aggregates.db` as SQLite's online backup API copied them (ingest and the rebuild keep running). The newest 14 are
kept. Data health shows the last local backup, its file and how many are kept.

```bash
sudo systemctl start froglet-analytics-backup        # one now
systemctl list-timers froglet-analytics-backup       # when the next runs
journalctl -u froglet-analytics-backup               # what it printed
```

**Restore**, from whichever copy you have:

1. **Oracle boot-volume backup**: in the Oracle console, restore the boot volume backup to a new volume and start an
   instance from it (or attach it and copy `/var/lib/froglet-analytics/data/backups/` out). Everything on the disk comes
   back as it was at 05:00 UTC that day.
2. **A local backup** (the newest is in `/var/lib/froglet-analytics/data/backups/`; or one copied out of an Oracle
   volume):

```bash
sudo systemctl stop froglet-analytics
sudo -u froglet-analytics env FROGLET_ANALYTICS_CONFIG=/var/lib/froglet-analytics/config.json \
  /var/lib/froglet-analytics/venv/bin/python /var/lib/froglet-analytics/repo/Tools/Analytics/server/analytics_server.py \
  backup --restore /var/lib/froglet-analytics/data/backups/froglet-analytics-<time>.tar.gz
sudo systemctl start froglet-analytics
```

The restore checks each database (`PRAGMA integrity_check`) before anything moves, refuses an archive that is not one
of ours (anything but `events.db` and `aggregates.db`, or a path), refuses while the server answers on its port
(`--force` overrides), and keeps the databases it replaces in `<data_dir>/before-restore-<time>/`. The aggregates are
rebuilt within 5 minutes of the start anyway.

**A bucket copy (dormant).** The backup can also PUT each archive to an S3-compatible bucket (Oracle Object Storage's
S3 endpoint), signed with AWS Signature Version 4 in the standard library. It runs only when all four of these are in
`/etc/froglet-analytics.env` (root, 600; never `config.json`, never logged, never returned by a route); none are set
today:

| Variable | What |
|---|---|
| `FA_BACKUP_ENDPOINT` | e.g. `https://<namespace>.compat.objectstorage.us-ashburn-1.oraclecloud.com` |
| `FA_BACKUP_BUCKET` | the bucket |
| `FA_BACKUP_ACCESS_KEY`, `FA_BACKUP_SECRET_KEY` | an Oracle "Customer Secret Key" pair |
| `FA_BACKUP_REGION` | optional, default `us-ashburn-1` |
| `FA_BACKUP_PREFIX` | optional, default `froglet-analytics/` |

A failed upload keeps the local copy and is shown on Data health ("Bucket copy"). The tests check the signer against
AWS's published example, and run a fake S3 server that checks every signature (a wrong secret is refused, 403).

## Claude, and what it can see

- **The overnight read**: the aggregates per build (last 7 days against the 14, rematch by play type, match health,
  rows per play, rejects) go to Claude. Three notes come back, each marked problem or info.
- **Ask**: Claude is shown the aggregates schema and the question, and writes one query. The server runs it
  read-only, on `aggregates.db` only, through a SQLite authorizer that allows nothing but reads. The query is capped
  at 200 rows and stopped if it runs long. Claude then answers from those rows, and the page shows the query beside
  the answer. Each reader gets 50 questions a day.
- Claude never receives a player id, a display name or a raw event: it has no door to `events.db`. The tests check
  that the text sent to Claude holds no player id, and that the new tables (`player_counts`, `cohort_weeks`,
  `cohort_days`, saved `t_` tables) hold none either. The Query Studio uses the same door. Since 2026-11-07 a test
  drives `/v1/ask` and then Query Studio's run of the SQL Claude wrote (`/v1/query`) over HTTP with a mocked Claude, and
  checks that nothing sent to Claude holds `distinct_id`, `player_id` or any player's id, while those ids are in
  `events.db` (so the check would see them if the door let them through).
- Server-side fallbacks are on (`fallbacks: "default"`), so a declined request is retried on another model inside
  the same call.

## Running it

On the VM (as a user with sudo), once:

```bash
export GITHUB_TOKEN=...            # can read the repository
export ANALYTICS_DOMAIN=analytics.froglet.studio    # optional; default analytics.<ip>.sslip.io
export ANTHROPIC_API_KEY=...       # optional; turns on Claude
export ANALYTICS_PROFILE_READERS="ian garrett caleb"   # read keys that may open player profiles
bash Tools/Analytics/server/setup-analytics-vm.sh
```

A dashboard key for a person (revoke by deleting their line in `config.json`):

```bash
sudo -u froglet-analytics env FROGLET_ANALYTICS_CONFIG=/var/lib/froglet-analytics/config.json \
  /var/lib/froglet-analytics/venv/bin/python /var/lib/froglet-analytics/repo/Tools/Analytics/server/analytics_server.py key read ian
```

It prints `READ key for ian (shown once): fa_read_...`; paste the line or just the key into the console. The running
server picks up a new or deleted key at the next request, with no restart. A reader in `profile_readers` can open
player profiles; `key admin <name>` makes an admin key (Query Studio, Dashboards, eras, Erasure, every profile). The
console's sidebar says which kind signed in ("garrett · read key, profiles", "shombith · admin key").

- **Every key is an admin's** (Shombith, 2026-11-06: "Give everyone who has a key an admin access there is no seperation
  between us"): while `all_keys_admin` is true (the default), any valid key gets the Admin pages, eras, saved queries,
  dashboards, Erasure and every profile. Set `"all_keys_admin": false` in `config.json` to bring the read / admin split
  and `profile_readers` back; the running server picks it up at the next request.
- `key list` prints every key's name and kind, never a secret.
- `key delete [read|admin] <name>` removes one. A name that is both kinds must say which, and the last admin key
  cannot be deleted.
- A read key cannot be named "admin", and a name is one kind only: `key read admin` once made a READ key called
  "admin", and the person signed in with it saw no Admin pages and no profiles (2026-11-06). The admin key `init`
  made is in `config.json` under `admin_keys`.

Locally, to try it:

```bash
FROGLET_ANALYTICS_CONFIG=/tmp/fa.json python3 Tools/Analytics/server/analytics_server.py init
FROGLET_ANALYTICS_CONFIG=/tmp/fa.json python3 Tools/Analytics/server/analytics_server.py serve
```

## Not done yet

- `build_kind` stamped by the client (would split development builds from release; today they count as release).
- Dashboard email: a dashboard's schedule ("mondays 09:00") is stored only; sending it was left out (Shombith,
  2026-11-07: "Leave emails").

## Froglet Atlas reads it (Shombith, 2026-12-13)

The reading moves into Froglet Atlas (Instrumentation map, and its Live test place); ingest stays here. The atlas's
Worker holds a read key named `atlas` (`key read atlas`, saved as the GitHub `atlas` secret
`ATLAS_ANALYTICS_READ_KEY`; froglet-tools `atlas/web/PORT.md`) and forwards only the read pages, never `/v1/people`,
`/v1/person`, `/v1/segments`, `/v1/schema` or SQL. Two pages are made for it (`analytics_instrumentation.py`):

| Route | What |
|---|---|
| `GET /v1/instrumentation` | every event of the game's list: status (`current`: the newest version of some build sent it; `recent`: seen in 30 days, not by a newest version; `earlier`; `never`), last seen, first day, each build with its versions, each device; `current` names the newest version per build (the one that first appeared most recently) |
| `GET /v1/live[?minutes=1-180&build=&version=&device=&who=&limit=]` | the events received in the last minutes, newest first: build, version, device, `ai_test`, a `who` tag (sha256 of the UTC day and the id, 8 letters: the same all day, not reversible), and which of the event's parameters arrived. Values only for numbers, true/false and the categories in `CATEGORIES` (mode, vessel, element ...); ids and other text show only `true` |

Neither carries a player id. The VM's console stays until the atlas covers its pages; then it is retired (Shombith).

## Funnels and Release compare (Rev 66 A, Shombith 2026-11-17)

`analytics_compare.py`, worked out per player over `events.db` when asked; only counts come back, so any reader key may
ask. Tests: `test_analytics_compare.py` (run with `--self-test`).

| Route | What |
|---|---|
| `POST /v1/funnel` | `{"steps": [event \| {"event", "step_id"?, "label"?}, ...], "within_days": 1\|7\|30, "order": "strict"\|"any", "since"?, "until"?, "by": "platform"\|"device"\|"country"\|"none", "build"?, "device"?}`: players who made the first step in since..until (default the last 30 days), how many reached each step, split, time between steps, and where the ones at the biggest drop went next. `second_day` is a step: any event on a later day. 2 to 8 steps. |
| `GET /v1/funnel/steps` | the events and FTUE nodes a step can be, with players in the last 90 days |
| `GET /v1/releases[?a=&b=&span=first7\|calendar]` | the app_versions (newest first, new players each) and who is on which now; with `a` and `b`, B read against A per measure (too early under 30 in either base), D1 by platform, finished by mode, exceptions by day, the launch histogram (first menu of each app run only), the return curve and B's top exceptions |
