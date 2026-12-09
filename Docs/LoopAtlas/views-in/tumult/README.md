# Tumult snapshot (views-in/tumult)

What the Froglet Atlas `tumult` view reads (`Tools/Build/froglet_atlas/views/tumult.py`). Tumult, the web tabletop
game set in Cosmic Shore's world, lives in another repository (froglet-studio/TumultTTG), so the build reads this
committed snapshot instead and runs offline and in CI.

| File | Holds |
| --- | --- |
| `tumult.json` | The version and commit read; Tumult's own Loop Atlas (its `docs/loopatlas/model.json`: loops, edges, proposals); bloodlines, trait cards, foes, missions, places, threats, patrons, vehicles, gear; the pilot paintings it shares with Cosmic Shore (`PILOT_ART`); its server's modules (their header comments) and database tables; its docs (title and first paragraph). |

**How to refresh.** `python3 Tools/Build/froglet_atlas/fetch_tumult.py --tumult <a TumultTTG checkout>` (or `--clone`).
Needs Node 22: the script loads Tumult's engine through its own `tools/load.js`.

**Privacy.** Only what is in the repository: no secrets, no player data, no accounts.

**The link's Cosmic Shore half** (Cloud Code `tumult-pilots`, `TumultPilotsService`, `TumultCrew`) is read from this
repository at build time; `Docs/Pilots/TUMULT_PILOTS.md` explains it.

**Fetched** 2026-12-09 from TumultTTG 2.149.1 (bleeding-edge, 0608f6ef).
