# UGS server code (Cloud Code)

Server-side code the game calls through Unity Gaming Services. It runs on Unity's servers, not on a
player's device, so a modified game cannot change what it decides. Part of the fair-play work
(`Docs/AntiCheat/README.md`).

**Who:** Shombith owns the backend. Yash takes the Cloud Code work for now (Shombith, 2026-10-26); every deploy, policy
or write to the backend goes through Shombith first.

| File | What it does | Threat Board |
|---|---|---|
| `CloudCode/economy.js` | Owns the crystal wallet in the protected Cloud Save key `PLAYER_ECONOMY`: earn, spend and once-only claims, each checked against `RULES` at the top of the file | T3 |
| `CloudCode/economy.test.cjs` | Runs the real script against an in-memory Cloud Save: `node Tools/UGS/CloudCode/economy.test.cjs` | T3 |
| `CloudCode/weekly-score.js` | The only writer of the weekly-challenge leaderboards: refuses unknown boards, times under `RULES.minSeconds` (20 s), posts closer than 20 s apart and more than 200 a week | T2 |
| `CloudCode/weekly-score.test.cjs` | `node Tools/UGS/CloudCode/weekly-score.test.cjs` | T2 |
| `AccessControl/project-policy.json` | Denies players any direct leaderboard write, so `weekly-score` is the only way onto a board | T2 |
| `CloudCode/match-report.js` | Every player reports each match (`start`, `end`); also keeps the birth year (R13) and raises the two bot-farming signals (R10). Counts quits without the quitter's help (`FAIRPLAY_CONDUCT`: started, finished, left, leave rate over the last 20) and compares the players' end reports of one match, recording a `host_result_mismatch` signal against the host in `FAIRPLAY_SIGNALS` when they disagree | T4, T9 |
| `CloudCode/match-report.test.cjs` | `node Tools/UGS/CloudCode/match-report.test.cjs` | T4, T9 |
| (no file) | Faction messages in the Port: Unity Vivox text channels, switched on in the dashboard, below | T8 |
| `AccessControl/moderation-policy.json` | Lets players send reports to UGS Moderation (the Report button on the profile popup) | T8 |
| (no file) | Steam sign-in is a dashboard identity provider plus `Assets/Resources/SteamConfig.asset`, below | T1 |
| `CloudCode/trust.js` | Phase B: each account's trust record (private custom data `fp-<player id>`), its pool (shore, Undertow, quitters), the notice and the appeal, and the review queue (`fairplay-review`) | phase B, R13, R15 |
| `CloudCode/trust.test.cjs` | `node Tools/UGS/CloudCode/trust.test.cjs` | phase B |
| `Commerce/entitlements.js` | Paid content, kept apart from fair play (R14): episode tokens and owned episodes in the protected key `PLAYER_ENTITLEMENTS`. A token is created only from an order its storefront confirmed, counted from the script's own `STORE` table, once per order | T3 |
| `Commerce/entitlements.test.cjs` | `node Tools/UGS/Commerce/entitlements.test.cjs` | T3 |
| (no file) | Game Center sign-in on iOS is a dashboard identity provider plus `Assets/Resources/MobileSignInConfig.asset`, below | T1 |
| (no file) | Sign in with Google (desktop and Android) is a dashboard identity provider plus `Assets/Resources/GoogleSignInConfig.asset`, below | sign-in |
| `CloudCode/launch-flags.js` | The live flags every build reads once after sign-in: the remote kill switches for the five gates, the minimum and recommended versions with their update links, disabled modes and an optional message. The flags are set only here (`Docs/LAUNCH/LIVE_FLAGS.md`) | launch |
| `CloudCode/launch-flags.test.cjs` | `node Tools/UGS/CloudCode/launch-flags.test.cjs`: refuses an invalid flags document (semver, kill-switch names, GameModes names) | launch |
| `CloudCode/tumult-pilots.js` | The player's own Tumult pilots for their crew (at most five, one per callsign), read from Tumult's Worker with the UGS secret `TUMULT_SYNC_SECRET`; answers `linked: false` when no Tumult account signs in with this Cosmic Shore account (`Docs/Pilots/TUMULT_PILOTS.md`) | pilots |
| `CloudCode/tumult-pilots.test.cjs` | `node Tools/UGS/CloudCode/tumult-pilots.test.cjs`: the callsigns match `PilotVision`, the answer is cleaned (five, one per callsign, plain text), and a missing secret or an unreachable Tumult keeps the crew | pilots |
| `deploy.sh` | The gate (every script's tests and the price check), then uploads the six scripts to one environment: `check`, `development [--dry-run]`, `production [--dry-run]` | all |
| `ugs_manifest.py` | What a deploy uploads (deploy.sh's own `SCRIPTS` list, each file hashed) and what changed since the last deploy recorded for that environment; `self-test` | all |
| `install_cli.sh` | Installs the pinned UGS CLI (2.0.0) from Unity's release and checks its sha256 before it runs | all |

## Deploying the scripts

The scripts in this folder do nothing until they are uploaded to UGS: the game calls them by name (`economy`,
`weekly-score`, `match-report`, `trust`, `entitlements`), and until they exist on Unity's servers those calls fail. Each
switch in the game stays off until its script is deployed, so **deploy first, then turn switches on**. Deploying is safe
at any time: nothing calls a script while its switch is off.

**The exception is `launch-flags`:** every build that signs in calls it, so deploying it changes the live flags for
every player. Change it only as `Docs/LAUNCH/LIVE_FLAGS.md` §3 says (pull request, development, then production).

"development" and "production" are the two UGS environments on Unity's servers, not git branches. Only commits already
on **bleeding-edge** are deployed, and production only after development took the same commit.

**With the button (no terminal):** GitHub > Actions > **Deploy UGS scripts** > Run workflow, branch `bleeding-edge`.

| Input | What it does |
|---|---|
| `target` | `development`, or `production`. Production always deploys development first, in the same run, then waits for a reviewer. |
| `ref` | What to deploy: `bleeding-edge` (its newest commit, the default), a tag, or a full 40-character commit sha. It must be on bleeding-edge. An older one is a rollback (below). |
| `dry_run` | Plan only: the gate and the diff, no secret is read and nothing is uploaded. |

What one run does (`.github/workflows/ugs-deploy.yml`):
1. **plan** (no secrets): checks out `ref`, refuses a commit that is not on bleeding-edge, runs the gate
   (`deploy.sh check`: every script's `.test.cjs` and `author_economy_catalog.py --check`), downloads the pinned CLI and
   checks its hash, and writes **the diff** on the run's summary page: each file's hash now against the hash of the last
   successful deploy to development and to production, as recorded on the `launch-status` branch.
2. **deploy-development** (GitHub Environment `ugs-development`): checks the files are the ones the plan listed, prints
   `ugs deploy --dry-run` against development (what the server itself says will change), then deploys.
3. **deploy-production** (GitHub Environment `ugs-production`, required reviewers), only for `target: production` and
   only if deploy-development succeeded in this run: the run stops at "Waiting for review". **The reviewer reads the
   plan's summary page first** (the production table), then approves or rejects. It prints the dry run against
   production, then deploys.
4. **record-development / record-production** publish `ugs-development` / `ugs-production` records
   (`Tools/Launch/launch_status.py`, `Docs/LAUNCH/STATUS_CONTRACT.md`) for every deploy job that started, success or
   failure: the commit, a one-line summary of what changed, and the details `scripts`, `changed`,
   `policies_applied` (always 0), `manifest`, `ref` and one `h_<script>` hash per file. `rollback_to` is the commit of
   the deploy before it. The plan publishes nothing.

Then check the dashboard: Cloud Code > Scripts, that environment: the six are there. Production after the editor
checks pass with a switch on.

Pull requests that touch `Tools/UGS/`, `author_economy_catalog.py` or the workflow run the plan alone, so a broken test
or a drifted price fails the PR before anything can be deployed.

What the diff knows: it compares with the last deploy **this workflow recorded**. A deploy made from a terminal is not
recorded, so the deploy jobs also print the CLI's own dry run against the live environment. A script that an older
deploy uploaded and this one does not list is left on the server (`ugs deploy` never deletes; the plan names it).

**From a terminal instead:** install the CLI (`bash Tools/UGS/install_cli.sh ~/.ugs-cli` on Linux, or
`npm install -g ugs@2.0.0`), `ugs login` with a service-account key, then from the repository root
`bash Tools/UGS/deploy.sh development --dry-run` and `bash Tools/UGS/deploy.sh development`. Prefer the button: a
terminal deploy has no approval and leaves no record.

`deploy.sh` never applies the access policies (`AccessControl/*.json`): `project-policy.json` blocks direct leaderboard
posts, which breaks every build that still posts directly. Apply it only once a build with `ServerScoreGate` on is out
(below). Redeploy after any change to a script, its `RULES`, or a vessel price.

### Setting up the environments (once, a repository admin)

Repository Settings > Environments:
1. **New environment `ugs-development`.** No reviewers. Deployment branches and tags: Selected, add `bleeding-edge`.
   Environment secrets: `UGS_CLI_SERVICE_KEY_ID` and `UGS_CLI_SERVICE_SECRET_KEY`.
2. **New environment `ugs-production`.** Required reviewers: Shombith (and whoever else may approve a production
   deploy); tick **Prevent self-review**. Deployment branches and tags: Selected, add `bleeding-edge`. Environment
   secrets: `UGS_CLI_SERVICE_KEY_ID` and `UGS_CLI_SERVICE_SECRET_KEY`.
3. **Delete the two repository secrets** of the same names (Settings > Secrets and variables > Actions), so no other
   workflow and no other branch can read them. Until they are deleted, an environment without its own secrets falls
   back to them silently.

The key is a UGS service account (Unity Cloud dashboard > Administration > Service accounts > New; project roles Unity
Environments Admin, Cloud Code Script Publisher and Cloud Code Editor; then Add key). One account can serve both
environments; a second account for production (rotated on its own) is better. The workflow cannot check that
`ugs-production` has reviewers: if the environment is missing or has none, GitHub runs the job without waiting. Check
the setting after creating it, and after anyone edits it.

What the CLI prints when the key is wrong (2.0.0, tried with a fake key): `Code: 51, Detail: Authentication failed,
Status: 401, Title: Unauthorized, Error calling: GetEnvironments` and a request id; never the key. A key without the
Environments Admin role fails the same way with `403` on `GetEnvironments`.

### Rolling back

A rollback is a deploy of an older commit:
1. Find the commit to return to: the `rollback_to` of the newest `ugs-production` (or `ugs-development`) record
   (`python3 Tools/Launch/launch_status.py show`, or the Launch Console), or any earlier record in
   `history/ugs-production.jsonl` on the `launch-status` branch, or a tag.
2. Run the workflow from `bleeding-edge` with `ref` = that full commit sha (or a tag) and `target` = the environment to fix.
   Production still goes through development and the reviewer: approve it on the plan's table, which shows exactly
   which scripts go back.
3. Check the dashboard (Cloud Code > Scripts) and the game; then fix forward on bleeding-edge. The next normal deploy
   (ref `bleeding-edge`) puts the fix out the same way.

Limits: a rollback re-uploads the scripts as they were in that commit; it does not remove a script added since (it
stays at its new version; remove it in the dashboard if it must go), and it does not undo data the scripts wrote. Only
commits that carry this pipeline (`Tools/UGS/ugs_manifest.py`) can be deployed by the button; for an older one, check
it out and run `deploy.sh` from a terminal. A rollback that changes a price must match the build players run: prices
come from the Unity assets (`author_economy_catalog.py`).

## Switching on the server-owned wallet

The game ships with it **off** (`ServerEconomyGate.Enabled = false` in
`Assets/_Scripts/System/CloudData/ServerEconomy.cs`). While it is off, nothing calls Cloud Code and the wallet
works exactly as before. Turn it on in this order, development environment first:

1. **Run the tests:** `node Tools/UGS/CloudCode/economy.test.cjs` prints `16 passed`, and
   `python3 Tools/Build/author_economy_catalog.py --check` prints OK.
2. **Install and sign in to the UGS CLI** (needs dashboard access to project
   `3030fd69-28ab-433f-b4bd-22b9b93c5118`):
   ```
   npm install -g ugs@2.0.0
   ugs login
   ugs config set project-id 3030fd69-28ab-433f-b4bd-22b9b93c5118
   ugs config set environment-name development
   ```
3. **Deploy the script:** `ugs deploy Tools/UGS/CloudCode/economy.js`. The endpoint name is the file name,
   `economy`. Check it in the dashboard under Cloud Code > Scripts, and run it there with `{"action":"state"}`
   for a test player: expect `ok: true` and that player's balance.
4. **Switch the gate on** in a test build (`ServerEconomyGate.Enabled = true`) that signs into the same
   environment, and run the editor checks in `Docs/UNITY_VERIFICATION_CHECKLIST.md` ("Server-owned wallet").
5. **Production:** `ugs config set environment-name production`, deploy again, then ship the build with the gate
   on. Debug crystals (the Toolbox crystal field) are refused in production by design.

## Switching on the server-checked leaderboard (T2)

Off in the game (`ServerScoreGate.Enabled = false` in `Assets/_Scripts/System/CloudData/ServerScores.cs`). The gate
and the policy go on **together**: the policy alone makes every weekly time fail to post; the gate alone leaves the
old direct write open.

1. `node Tools/UGS/CloudCode/weekly-score.test.cjs` prints `5 passed`.
2. `ugs deploy Tools/UGS/CloudCode/weekly-score.js` (development first). In the dashboard, run it with
   `{"leaderboardId":"weekly_challenge","seconds":75,"periodKey":"test"}` for a test player: expect `ok: true` and the
   row on the board; with `"seconds":1` expect `impossible_time` and no row.
3. Set `ServerScoreGate.Enabled = true` in a test build, then apply the policy:
   `ugs access upsert-project-policy Tools/UGS/AccessControl/project-policy.json`.
4. Run the "Server-checked weekly leaderboard" editor checks in `Docs/UNITY_VERIFICATION_CHECKLIST.md`.
5. Production: deploy the script, ship the build with the gate on, then apply the policy to production.
   Raise `RULES.minSeconds` (or add a per-board value) when a week's course needs longer; a fake time just above the
   floor still posts until match results are checked (T4).

## Switching on match reports (T4, T9)

Off in the game (`MatchReportGate.Enabled = false` in `Assets/_Scripts/System/CloudData/ServerMatchReports.cs`; while
off, `MatchReporter` is never attached).

1. `node Tools/UGS/CloudCode/match-report.test.cjs` prints `24 passed`.
2. `ugs deploy Tools/UGS/CloudCode/match-report.js` (development first).
3. Set `MatchReportGate.Enabled = true` in a test build and run the "Match reports" editor checks in
   `Docs/UNITY_VERIFICATION_CHECKLIST.md`. Read a player's `FAIRPLAY_CONDUCT` and a host's `FAIRPLAY_SIGNALS` in the
   dashboard (Cloud Save > Player data > protected).
4. Production: deploy, then ship the build with the gate on.

Host observations (T5/T6, phase B): the host's own `end` may carry `observed` (speed, jumps, steering about its
guests); each is filed on the guest as a `host_observed` signal naming the host. `trust.js` counts them only once two
different hosts reported the same account. Steering is never filed on a minor.

Minors (R13): each `start` carries the birth year the age screen recorded, kept in the protected key `FAIRPLAY_AGE`
(only ever moved younger). A player not surely 18, or of unknown age, gets no quit record, and every signal about them
carries `review: "human"`. Phase B's trust record must never move such an account automatically.

Bot farming (R10), observe only: a player who starts matches in 20 distinct hours of the last 24 gets an
`around_the_clock` signal, and one whose last 6 finished matches of a mode (each over 30 s) took the same time to within
2% gets `repetitive_results`, both in their own `FAIRPLAY_SIGNALS` with the numbers. Limits are `RULES` at the top of
the script. Not run for minors.

What it does not do yet: nothing acts on the record. The leave rate and the signals wait for the trust record and the
Undertow (phase B), and a host that tells every player the same false scores is not caught (that needs a server the
host does not run).

## Switching on player reports (T8)

Report and Block are live in the game (no gate): they appear on the player profile popup in Menu_Main.

1. Dashboard: enable **Moderation** for the project (and each environment). Reports arrive in its queue with the reason
   (`hacking`, `player name` or `sabotage`) and the reporter.
2. Apply `ugs access upsert-project-policy Tools/UGS/AccessControl/moderation-policy.json` if a report returns 403
   (the research found Moderation reports need a player allow statement; confirm on first use).
3. Name the person who reviews the queue (the owner decision in `Docs/AntiCheat/README.md` §8).

## Switching on the trust record, the Undertow and the notice (phase B)

Off in the game (`FairPlayTrustGate.Enabled = false` in `Assets/_Scripts/System/CloudData/ServerTrust.cs`). It needs
match reports on first (they write the signals it reads).

1. `node Tools/UGS/CloudCode/trust.test.cjs` prints `18 passed`.
2. `ugs deploy Tools/UGS/CloudCode/trust.js` (development first). Redeploy `match-report.js` and `weekly-score.js` too
   (both read the trust record now).
3. **Twin boards:** for each weekly board (`weekly_challenge` and every regional `weekly_challenge_*`), create
   `<id>_undertow` in the dashboard with the same sort order and reset schedule. An Undertow account's times go there.
4. Set `FairPlayTrustGate.Enabled = true` in a test build and run the "Fair play phase B" editor checks in
   `Docs/UNITY_VERIFICATION_CHECKLIST.md`.
5. Production: deploy, create the twin boards, ship the build with the gate on.

**Tuning:** `trust.js` `RULES` (signal weights, `watchAt` 100, `undertowAt` 300, the 30-day decay, the quit rule,
three matches before the notice). Change them there and redeploy; every account is re-evaluated at its next sign-in.

## Reviewing fair-play accounts (phase B)

Nothing restricts ranked or public play without a person (GDPR Art. 22; `Docs/AntiCheat/README.md` §4.6).

1. **The queue:** dashboard > Cloud Save > Custom data > **private** > `fairplay-review`, key `queue`. Each entry names
   an account the system moved on its own (`undertow`, or `review` for a minor or unknown age) or one with an open
   appeal, and where its record is.
2. **The record:** private custom data `fp-<player id>`, key `trust`: the stage, the reasons with their evidence (the
   match, the scores each side reported, the hours or durations), the appeal text if any.
3. **Decide** by adding a `review` field to that record and saving:
   - `{"decision": "clear", "by": "<you>", "note": "..."}`: a false positive. Every signal so far is set aside, the
     account returns to the shore, an open appeal is upheld.
   - `{"decision": "uphold", "by": "<you>"}`: the measure stands and an open appeal is refused.
   - `{"decision": "restrict", "until": "2026-12-01", "by": "<you>", "note": "..."}`: ranked and public play locked
     until the date (the Undertow pool and the twin boards); the player is told at once. Paid content is never touched.
4. The account's next sign-in applies the decision once (`review.appliedAt` is stamped) and removes it from the queue.

**Who reviews: Shombith** (decided 2026-10-26, `Docs/AntiCheat/README.md` §8). A routine: open the queue once a day
while the gate is on; decide each entry; answer every open appeal within a week (the Code of Conduct promises a person
looks at it).

## Switching on Steam sign-in (T1)

Off in the game: `Assets/Resources/SteamConfig.asset` ships `appId: 0` and `signInWithSteam: 0`, so the Steam API never
starts and every player signs in anonymously. Code: `Assets/_Scripts/System/Steam/`.

1. **Steamworks partner site:** the app id (`Docs/STEAM_BUSINESS_SETUP.md` item A2) and a **Web API publisher key**
   (Users & Permissions > Manage Groups > the group's Web API key).
2. **UGS dashboard:** Player Authentication > Identity providers > add **Steam** with the app id and the publisher key
   (development environment first).
3. **The game:** set `appId` and tick `signInWithSteam` in `SteamConfig`, then run the "Steam sign-in" editor checks in
   `Docs/UNITY_VERIFICATION_CHECKLIST.md` with the Steam client running.
4. **Production:** add the provider to production too, then ship the build with the config on.

What it does: a launch with no cached session (a first launch or a reinstall) signs in with Steam, so the player lands on
the account tied to their Steam id. A launch with a cached anonymous session resumes it and links Steam to it. If that
Steam id already belongs to another account, the session stays put and a warning is logged (no progress is moved).
Every failure falls back to an anonymous sign-in. iOS is Game Center and Android is Google Play Games, below.

## Switching on Game Center sign-in (T1, iOS)

Off in the game: `Assets/Resources/MobileSignInConfig.asset` ships `signInWithGameCenter: 0`. Code:
`Assets/_Scripts/System/PlatformSignIn/` and the native half `Assets/Plugins/iOS/GameCenter/GameCenterSignIn.mm` (no
package: it calls Apple's GameKit directly). Game Center signs in silently, like Steam: Apple asks the player once, in
the iOS Settings app, and the game never shows Game Center's sign-in screen.

1. **Apple developer site:** enable Game Center on the App ID `com.FrogletGames.CosmicShore`, and Game Center in App
   Store Connect for the app.
2. **UGS dashboard:** Player Authentication > Identity providers > add **Apple Game Center** with the bundle id
   `com.FrogletGames.CosmicShore` (development environment first).
3. **The game:** tick `signInWithGameCenter` in `MobileSignInConfig`. The iOS build then adds the Game Center capability
   to the Xcode project itself (`GameCenterCapability`, only while the box is ticked). Run the "Game Center sign-in"
   checks in `Docs/UNITY_VERIFICATION_CHECKLIST.md` on a device signed in to Game Center.
4. **Production:** add the provider to production too, then ship the build with the config on.

Same rules as Steam: no cached session signs in WITH Game Center; a cached anonymous session is kept and Game Center is
linked to it; a Game Center account already tied to another UGS account is left alone; every failure is anonymous.

## Switching on Google Play Games sign-in (T1, Android)

Off in the game: `MobileSignInConfig` ships `signInWithPlayGames: 0` with both ids empty. Code:
`Assets/_Scripts/System/PlatformSignIn/PlayGames*.cs` and the Android library
`Assets/Plugins/Android/PlayGamesSignIn.androidlib` (a Java bridge plus one dependency, Google's
`play-services-games-v2` 22.1.0). The library's own start-up provider is removed from the manifest, so Play Games
starts only when the switch is on. It uses Play Games' automatic sign-in only and never shows a sign-in screen.
(Until 2026-12-29 that removal did nothing, because Gradle never read the library's manifest, and a release build's
shrinker dropped the bridge; both are fixed in the library's `build.gradle` and `consumer-rules.pro`, and neither fix has
been through Unity's own build yet: `Docs/UNITY_VERIFICATION_CHECKLIST.md`.)

An `.androidlib` with its own `build.gradle` needs two things Unity does not add: `sourceSets.main.manifest.srcFile
'AndroidManifest.xml'` (or Gradle builds it with an empty manifest), and a `consumerProguardFiles` keep rule for every
class C# calls by name (or a release build removes it).

1. **Google Play Console:** the app > Grow users > Play Games Services > Setup and management > Configuration. Create
   the Play Games Services project. Add credentials:
   - an **Android** credential for `com.FrogletGames.CosmicShore` with the app's signing-key SHA-1 (Play Console >
     App integrity; add the upload key's SHA-1 too for test builds);
   - a **Game server** credential: it makes an OAuth **web client** in Google Cloud. Note its client ID and secret.
   Copy the Play Games **project ID** (digits) from the Configuration page.
2. **UGS dashboard**, development environment: Player Authentication > Identity providers > Add > **Google Play Games**
   with that web client ID and secret.
3. **The game:** in `MobileSignInConfig`, fill `playGamesProjectId` and `playGamesWebClientId`, tick
   `signInWithPlayGames`. The Android build then writes the project ID into the app's manifest (`PlayGamesAppId`).
4. Build to an Android phone signed in to Play Games (a tester account on the Play Games Services testers list while
   the project is unpublished) and run the "Play Games sign-in" checks in `Docs/UNITY_VERIFICATION_CHECKLIST.md`.
5. **Production:** publish the Play Games Services project, add the provider to production, ship with the config on.

## Switching on Sign in with Google (the Google button; Windows, macOS, Linux, the editor, Android)

Off in the game: `GoogleSignInConfig` ships `signInWithGoogle: 0` with no client ID, so the Google button of the sign-in
window and the Google row of Settings > Account stay locked. Code: `Assets/_Scripts/System/Systems/Authentication/Google*.cs`
(`GooglePlatformSignIn` is the provider; no Unity package). On a computer the player chooses a Google account in their
own browser ("Finish in your browser"), Google posts an ID token back to `127.0.0.1` on the player's computer, and UGS
signs in with it (`SignInWithGoogleAsync`). The game asks Google for the account's ID only (`scope: openid`): no email,
no name.

On Android the player chooses the account on Google's own sheet over the game (Credential Manager's "Sign in with
Google"; `GoogleAndroidSignIn.cs` and the Java bridge in `Assets/Plugins/Android/GoogleSignIn.androidlib`). It asks for a
token for the SAME Web application client, so one Google account is one pilot on a phone and on a computer. It has a
switch of its own (`androidSignIn`), because Google refuses on the phone until step 5 is done. A phone cannot close the
game, so on Android there is no "fly the other pilot" and no sign-out: a Google account that already has a pilot cannot
be linked to a second one there, and the row says the link did not work.

This is NOT Google Play Games (above): that one is silent, Android only and a different UGS provider, so the same person
is a different pilot there until one is linked to the other. iOS and the browser Toybox keep the Google button locked:
Google does not allow the `127.0.0.1` hand-back for phone apps, and iOS needs Google's own SDK (a CocoaPods dependency,
not added).

1. **Google Cloud console** (any project the studio owns; the Play Games one will do): APIs & Services > OAuth consent
   screen, set up as External with the game's name. Then Credentials > Create credentials > OAuth client ID, type **Web
   application**. Under **Authorized redirect URIs** add exactly these three, with no slash and no path after the port:
   `http://127.0.0.1:51731`, `http://127.0.0.1:51732`, `http://127.0.0.1:51733` (the `loopbackPorts` of the config; the
   game uses the first that is free). Copy the **client ID** (`…apps.googleusercontent.com`). The client secret is never
   used and must not be put in the repo.
2. **UGS dashboard**, development environment (through Shombith, who owns the backend): Player Authentication > Identity
   providers > Add > **Google**, with that client ID. UGS takes a Google sign-in only when it was made for this ID.
3. **The game:** in `Assets/Resources/GoogleSignInConfig.asset`, paste the ID into `webClientId` and tick
   `signInWithGoogle`. Run the "Sign in with Google" checks in `Docs/UNITY_VERIFICATION_CHECKLIST.md`.
4. **Production:** publish the consent screen (while it is in Testing only the listed test accounts can sign in), add
   the provider to production, ship with the config on.
5. **Android** (after steps 1 to 3): in the SAME Google Cloud project, Credentials > Create credentials > OAuth client
   ID, type **Android**, package name `com.FrogletGames.CosmicShore`, and the **SHA-1** of the key the build is signed
   with. One Android client per key: Play's app signing key (Play Console > App integrity > App signing) for anything
   installed from Play, the upload key for a release build installed by hand, and the debug keystore for a development
   build (`keytool -list -v -keystore ~/.android/debug.keystore -alias androiddebugkey -storepass android`). Nothing
   from these clients goes in the game: Google only checks that the app asking is one it knows. Then tick
   `androidSignIn` and run the Android checks in `Docs/UNITY_VERIFICATION_CHECKLIST.md`. The phone needs Google Play
   services; with no Google account on it, Google's sheet offers to add one.

What the Android library adds to the build (measured in a Gradle build of the library and a stand-in app, AGP 8.10):
three Gradle dependencies, `androidx.credentials:credentials:1.6.0`, `androidx.credentials:credentials-play-services-auth:1.6.0`
(Apache-2.0) and `com.google.android.libraries.identity.googleid:googleid:1.2.1` (Android SDK licence), which bring
Google Play services Auth and AndroidX with them; about 1.5 MB after shrinking; two permissions the game never uses
and Android never asks the player for, `USE_BIOMETRIC` and `USE_FINGERPRINT` (AndroidX Biometric comes with Credential
Manager; a `<uses-permission ... tools:node="remove" />` line for each in `GoogleSignIn.androidlib/AndroidManifest.xml`
takes them out, tried in Gradle; not done, because sign-in has never run on a phone without them); Google's hidden
sign-in activities; and
`androidx.startup`'s provider, which runs AndroidX's profile installer at launch. The bridge's names are kept from the
release shrinker by the library's `consumer-rules.pro`.

Why a Web application client and not a Desktop one: UGS's Google provider holds ONE client ID and takes only tokens made
for it, and the phone SDKs can only ask for a token made for a Web application client. A Desktop client's tokens carry
its own ID, so desktop and phone could never be the same pilot. A Web application client's code exchange needs its
secret, which a game cannot keep, so the game asks for the ID token itself (`response_type=id_token`, `form_post`),
bound to the request by `state` and `nonce`.

Adding `profile` to `scope` shows the Google account's name on the Account row (for that launch only, never saved). It
is personal data: `Docs/Legal` and the store labels must name it before it is switched on.

## Switching on server-owned episode tokens (T3)

Off in the game (`ServerEntitlementGate.Enabled = false` in `Assets/_Scripts/System/Monetization/ServerEntitlements.cs`).
Nothing sells episodes or tokens yet, so this is the store the storefront will write to, built ahead of it.

1. `node Tools/UGS/Commerce/entitlements.test.cjs` prints `7 passed`; deploy with `deploy.sh`.
2. Set `ServerEntitlementGate.Enabled = true` in a test build and run the "Server-owned episode tokens" checks.
3. **A storefront:** the DLC-vs-tokens decision (`Docs/Legal/DLC_VS_TOKENS_QUESTIONNAIRE.md`) picks it. It joins
   `entitlements.js` as one `PROVIDERS` entry whose `verify()` asks that store's server (Steam: ISteamMicroTxn or DLC
   ownership with the publisher key; Apple: the App Store Server API; Google: the Play Developer API). Until then every
   real storefront answers `provider_not_configured`, and the editor's fake one works only outside production.
4. Keep `STORE` (tokens per episode, bundle sizes) in step with `SO_EpisodeTokenConfig` until that asset exists.

No client-held tokens move across: no storefront has ever sold one, so all of them came from the editor's fake provider.

No Access Control policy is needed for the wallet: players can never write a protected Cloud Save key, so the
game's old client-written copy in `PLAYER_PROFILE` is only a display cache the server ignores.

## What the wallet does and does not protect yet

- **Protected:** the crystal balance, lifetime totals and once-only reward ids (today's toy activity). A forged
  or repeated earn is refused, earning is limited per call, per 30 s and per day, and a spend needs the server
  balance. Each account's first call migrates its old balance once, capped at `RULES.migrationCap`.
- **Not yet:**
  - **Earn amounts are capped, not proven.** The server cannot see a match result until every player reports
    it (Threat Board T4), so a cheater can still claim the top placement reward every match, within the caps.
  - ~~Vessel and hangar unlock records~~ **moved to the server 2026-10-26**: `unlockVessel` and `upgradeHangar` charge
    the catalog price and record the unlock in the same protected write, and the game replaces its own copies with the
    server's list (`VesselUnlockSystem.ApplyServerOwnership`). An account's old unlocks come across once, capped at
    20,000 crystals of value (`migrateUnlocks`). Prices: run `python3 Tools/Build/author_economy_catalog.py` after
    changing a vessel's `UnlockCost`, a starter flag or the Hangar's `crystalsPerLevel`, then redeploy `economy.js`
    (`--check` in the bleeding-edge guard fails until you do). Editor debug unlocks (the Froglet Toolbox) are undone
    while the server wallet is on.
  - **Episode tokens** are unchanged. They are bought with real money and need each store's receipt check,
    which waits on the DLC-vs-tokens decision (`Docs/Legal/DLC_VS_TOKENS_QUESTIONNAIRE.md`).
  - **Offline changes:** if the server cannot be reached, the local change stands until the next server answer,
    which replaces it. An offline match's crystals are lost on reconnect.

## Switching on faction messages (Vivox)

The Port's FACTION MESSAGES tab (`Docs/MENU_REDESIGN_B.md` section 90) runs on Unity Vivox text chat
(`com.unity.services.vivox` 16.12.1, `Assets/_Scripts/System/FactionChat/FactionChatService.cs`). Every player is in one
faction, whose channel is `faction_all`. Until Vivox is on for the project, the tab shows "Faction messages are
offline". Nothing else in the game uses Vivox.

1. **Dashboard:** open project `3030fd69-28ab-433f-b4bd-22b9b93c5118` in the Unity Cloud dashboard, then
   **Products > Vivox Voice and Text Chat > Get started / Enable**, development environment first. Accept the Vivox terms
   for the organisation if asked.
2. **Editor:** open **Edit > Project Settings > Services > Vivox**. Check that the project is linked and the credentials
   are pulled. Leave **Test Mode OFF**: with UGS Authentication signed in, the SDK gets its tokens from Unity's backend.
   Test Mode is less secure and must never ship. Commit what this writes under `ProjectSettings/`.
3. **Hand test:** `Docs/UNITY_VERIFICATION_CHECKLIST.md`, "The Port". Use two players, for example two editors with
   Multiplayer Play Mode.
4. **Moderation:** reports from the Port arrive in the dashboard's **Moderation** queue as "verbal abuse", with the
   Vivox channel as context. They need nothing beyond `AccessControl/moderation-policy.json`, which is already applied.
5. **Production:** enable Vivox for the production environment and ship.

Limits to know:
- A standard text channel seats about 200 players at once. The Port joins only while the tab is shown, but past that the
  faction needs Vivox's large text channels (an enterprise feature, through Vivox support) or rooms.
- Vivox has a free tier; check its current limits in the dashboard.
- There is no word filter. The tools are reports and mutes, and an account whose birth year says it may be under 13
  reads only.

