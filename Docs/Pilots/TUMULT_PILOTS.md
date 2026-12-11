# The player's own Tumult pilots in their crew

Shombith, 2026-12-02: a player who signs in to Tumult (the web tabletop game) with their Cosmic Shore account finds the
pilots they make there in their Cosmic Shore crew on the next run. "If you delete one and replace that should be
affected as well in cosmic shore." Tumult owns the pilots; the crew keeps a copy.

## How it flows

1. In Tumult the player signs in with their Cosmic Shore username and password (Tumult's Worker checks them against
   UGS's Username & Password sign-in and keeps only the UGS player id; the password is never stored).
2. They make up to five pilots there. Each one chooses one of the top three callsigns Tumult's rule offers for its kit,
   one pilot a callsign, and a bio (a ready-made line or their own, at most 280 plain characters).
3. When Cosmic Shore signs in, `TumultPilotsService` (Assets/_Scripts/System/CloudData) calls the Cloud Code script
   `tumult-pilots` (Tools/UGS/CloudCode), which asks Tumult's Worker for that UGS player's pilots with a shared secret.
4. Once the account's cloud inventory has loaded, `TumultCrew.Reconcile` (Assets/_Scripts/Data/Inventory) makes the
   crew's pilots of origin `tumult` equal to that list and saves: new pilots join, changed ones are rewritten, deleted
   ones leave (out of the captain's chair and the Hangar too). The painted crew and recruits are never touched.

An account Tumult does not know, a script not set up, or any failure leaves the crew exactly as it is.

## How a Tumult pilot reads in Cosmic Shore

| Tumult | Crew pilot |
| --- | --- |
| id (`made_...`) | `pilot.callsign.<word>#<seed>`, the seed hashed from Tumult's id, so the same pilot keeps its place every run |
| chosen callsign | its callsign (a pilot whose callsign changes becomes a new crew pilot on the new one) |
| name | given name (first word) and family name (the rest) |
| two clades | the two animals; seven clades Cosmic Shore has no animal for take the nearest (`TumultCrew.Kin`: orca as killer whale, butterfly as swallowtail, flytrap as Venus flytrap, black hare as hare, jerboa as mouse, grasshopper as mantis, raccoon as red panda) |
| domain (jade, ruby, gold) | a faction of a type in that domain, chosen by the seed (any type when no domain) |
| bio | backstory |
| story lines | chronicle |
| painting (`art`, the key Tumult's `artForPair` picks from the clade pair, e.g. `SIPHON`) | `PilotRecord.ArtKey`: the line-up, profile, morale and Tumult list draw the scene of that word in any case (`PilotSceneCatalogSO.TryGetFor`), and the avatar picker offers it beside the crew's 18 (`CrewAvatars.Faces`, so up to 23). Only the picture: it claims no painted pilot (2026-12-02) |

Tumult's translation rule (which callsigns a kit leans toward) lives in Tumult, `src/engine/cosmicshore.js`.

## Setting it up (Shombith: anything posted to the live backend goes through him)

- Tumult's Worker: vars `UGS_PROJECT_ID` and `UGS_ENVIRONMENT`, secret `CS_SYNC_SECRET` (32 characters or more).
- UGS Secret Manager: `TUMULT_SYNC_SECRET`, the same value.
- Deploy `Tools/UGS/CloudCode/tumult-pilots.js` (`Tools/UGS/deploy.sh`).
- The Username & Password provider is on in UGS Authentication.

Until then the script answers `linked: false` and nothing changes.

## Later

- A button on the Pilots tab that says where these pilots come from and opens Tumult (Shombith: "later").
- A fetch when the Pilots tab opens, not only once a run.

## Checking the link in the game (2026-12-02)

The Ark's Pilots tab has a **Tumult pilots** button (Frogma Rev 167, `Docs/MENU_REDESIGN_B.md` section 261). It opens the
pilots Tumult sent this run and where the link stands. The states are linked, not linked (no Tumult account signs in
with this account in this UGS environment), not set up (the script could not read `TUMULT_SYNC_SECRET`, with the Secret
Manager's own words) and Tumult unreachable. **Add to crew** adds one pilot by hand (`TumultCrew.Redeem`, the same cap of
five). **Refresh** asks again and brings the crew level with the answer. The editor uses UGS development, so the
secret and the Tumult sign-in must cover development too (TumultTTG 2.148.1 links both environments at sign-in).
