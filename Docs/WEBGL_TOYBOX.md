# The browser Toybox (WebGL)

**What it is.** A WebGL build of Menu_Main's freestyle toybox, played at **www.froglet.games/play**
(website repo `froglet-studio/cosmic-shore-landing-page`, `play.html`). The scope was decided by the owner
on 2026-10-14: freestyle in Menu_Main with **all** the toys, single player, and no arcade, party or
matchmaking. The owner's 2026-10-05 decision that the toybox is **not** cut down to "light toys only"
(`PLATFORM_UNIFICATION.md`) holds here too: no toy is removed for the web.

**Status (2026-10-14): code complete, never built or run.** There is no Unity Editor in the session that
wrote it. The C# compiles against the Unity 6 reference assemblies (`unity_refcompile --config webgl`
and `--config player`, 0 project errors). Everything below that says "does" means "is written to do",
until the checklist at the end has been run.

## 0. Fastest path: play it on the site today

The full setup (§5) moves froglet.games's DNS to Cloudflare first. To play sooner, use the bucket's own
`r2.dev` address and move DNS later; only `build_root` changes when you do. `r2.dev` is rate-limited by
Cloudflare and meant for testing, so switch to `play.froglet.games` before announcing the page.

1. **Unity Hub:** add **Web Build Support** to 6000.3.17f1. Check out `claude/webgl-toybox-kg5qx7` (later
   `bleeding-edge`). In Unity, File > Build Profiles > Web > Switch Platform (a long reimport the first time).
2. **Build:** FrogletTools > Build > **WebGL Toybox**. Output: `Builds/WebGLToybox/`.
3. **Try it locally:** `python3 Tools/Build/publish_toybox.py serve --build-dir Builds/WebGLToybox`, open
   http://localhost:8000 in Chrome or Edge. (Opening `index.html` from disk cannot work: the files are
   Brotli-compressed and need the server's `Content-Encoding`.)
4. **Cloudflare (free account; R2 asks for a payment method even on its free tier):** R2 > Create bucket
   (`froglet-play`). Bucket > Settings > **Public Development URL** (the r2.dev subdomain) > Enable; note the
   `https://pub-….r2.dev` address. Settings > CORS policy: the JSON in §5.2 B. R2 > Manage API
   tokens > Create, Object Read & Write on that bucket; note the Access Key ID, the Secret and the account ID.
5. **Upload:** `pip install boto3`, set `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_BUCKET`, then
   `python3 Tools/Build/publish_toybox.py upload --root production --build-dir Builds/WebGLToybox --version <name>
   --commit <the sha you built>`. This hand path goes straight to `/play`; the pipeline (§5.3) stages first.
6. **Check the host:** `python3 Tools/Build/publish_toybox.py check --root https://pub-….r2.dev/toybox` must end
   "All good". It reads every file the way `/play` will, from the www.froglet.games origin.
7. **Website:** in `cosmic-shore-landing-page`, set `_data/toybox.yml` `build_root: https://pub-….r2.dev/toybox`, and
   merge the website PR. GitHub Pages republishes in a minute or two; www.froglet.games/play shows the launch button.

---

## 1. One define, read one way

The build defines **`FROGLET_WEB_TOYBOX`**. Code reads it through **`WebToybox.IsBuild`**
(`Assets/_Scripts/System/WebToybox.cs`), not through its own `#if`. Every branch therefore compiles
in every configuration, and a broken toybox path cannot hide until the WebGL build runs
(`CONDITIONAL_COMPILATION.md`). The only real `#if UNITY_WEBGL` is around the jslib import.

Differences that are about **WebGL** rather than about the toybox (no compute, no threads, no
NativeShare, no listening sockets) key off the platform or `SystemInfo`, so they also hold for any
other WebGL or low-end build.

## 2. Boot: no online services

| Step | Ordinary build | Browser Toybox |
|---|---|---|
| `AppManager.Start` | network monitor, UGS sign-in, disconnect notice | all skipped |
| First-run privacy overlay | age question + consent | the same (2026-12-02): Froglet Analytics only, after consent |
| Authentication scene | cached / anonymous sign-in, username, Relay attempts | straight to the local host (`RunAuthFlowAsync`) |
| `PlanBootNetwork` | may attempt Relay; counts an unwanted fallback | `webToybox: true`: never attempts Relay, never counts |
| Offline host | `UnityTransport` on 127.0.0.1 | **`SinglePlayerTransport`** (NGO 2.13.3), in memory |
| Menu_Main | menu, then the player taps to fly | the same: the menu, then the player taps to fly |

Because UGS never signs in, nothing that starts from `OnSignedIn` runs: Cloud Save, the presence lobby,
Friends, party, leaderboards and UGS Analytics. **Froglet Analytics does run** (Shombith, 2026-12-02: web play has
to reach the analytics console): the same age question and consent as every build, then events go to our own server
only, as `web_<install id>` (no account), with `build_kind` `web` and a `signed_in` of `browser` per visit. Until
then the Toybox sent nothing at all, which is why no web visit ever reached the console. The local data layer still initialises from
`LocalCloudDataCache` (IndexedDB in a browser) through `OfflineModeService.InitializeLocalDataAsync`,
so unlocks and painting progress persist per browser.

`OfflineModeService.UsesInMemoryTransport` is true on a WebGL player and in the toybox build (including
in the Editor, so the toybox path can be played before it is built). Everywhere else the loopback
`UnityTransport` host is unchanged.

## 3. Menu: the toybox and nothing else

- `ScreenSwitcher.IsModalInWebToybox`: Toybox, Toybox configure, Settings and Credits open; every other
  modal is refused, and `WebToyboxTests` enumerates the enum, so a new modal is refused until someone decides.
- Every screen but HOME, and the Arcade, Arena and Mission hub entries, read **Locked: "In the full game"**.
  The layout stays intact, the tap explains itself, and it points at the full game.
- `OfflineUIGate` keeps hiding online-only UI but no longer reveals the offline notice or reconnect button.
  `OnlineStatusIndicator` and `ReconnectButton` hide themselves, and `ReconnectService.ReconnectAsync` refuses.

## 4. Platform work

**Build.** `Editor/Build/WebToyboxBuild.cs`: FrogletTools > Build > WebGL Toybox (+ Development), or
`-executeMethod CosmicShore.Editor.WebToyboxBuild.Build`. Exactly Bootstrap, Authentication and Menu_Main, with
`FROGLET_WEB_TOYBOX` passed for that build only (`extraScriptingDefines`), to `Builds/WebGLToybox/`, plus a
`build_manifest.txt`. It refuses unless the editor is on Web. The release guards judge it by its own build options
(`ReleaseBuildKind`), so the editor's Development checkbox does not matter. Unity Build Automation calls
`WebToyboxBuild.PreExport` instead (batchmode only): it sets the three scenes and appends the define. The release
guard checks the scenes a scripted build declares (`UnityPipelineReleaseGuard.DeclareBuildScenes`) as well as Build
Settings, and `BuildSceneListReconciler` stands down in a toybox-defined editor so UBA's define reload cannot re-add
every arcade scene.

**Player settings (Web only).** Brotli with the decompression fallback off (the host sets `Content-Encoding`); hashed
file names (immutable caching); 256 MB initial and 4 GB maximum memory (boot alone passes 256 MB); exceptions
"without stack trace", which keeps IL2CPP's null and bounds checks (explicit-only drops them, so a null dereference
would read garbage instead of reaching a catch); template `PROJECT:FrogletToybox`. No threads, no debug symbols.

**Template.** `Assets/WebGLTemplates/FrogletToybox/index.html`: a canvas and Unity's loader, used when a build is
opened on its own (`serve`, a UBA share link). It posts `progress`, `ready`, `warning` and `error` to a parent page
and exposes `window.frogletUnity`. www.froglet.games/play does not use it: it reads `latest.json` and calls the
loader itself.

**Web profile.** `PlatformProfile_Web` (in `Resources/PlatformProfiles`) is what any WebGL player runs, whatever its
tier; the tier itself is unchanged, so input is unaffected. It keeps every toy and the no-trail-cap law. It turns the
first-run heuristic off (a browser hides the real hardware), starts at the Low preset with a 2.1 MP budget, FXAA and
60 fps, uses the baked sky, and takes MobileLow's CPU strips: the freestyle pen waits at 10,000 and resumes at 9,700,
a smaller Wanderway belt (8 scenes of 600 prisms) with its lifeforms and crystals, menus off while flying, a
quarter of the cytoplasm shards (thinned, never removed: they point at the crystal). The reason is CPU: wasm runs
single-threaded, without Burst, at roughly half native speed. Because it starts on the Low preset, the Low preset's
render cuts apply in the browser too (`Docs/PLATFORM_UNIFICATION.md` §3.10), except HDR: `keepHdr` keeps it through
Low's `disableHdr` cut, which is a mobile tile-bandwidth cut a browser's desktop GPU does not need. Without it, HDR
crystal cores and emissives clamped to 1 before bloom on the website (Garrett, 2026-12-11).

**Threads.** A WebGL player has none. `CrystalHullFusion`'s fallback solve runs inline there (at vessel spawn, and only
for a missing or stale bake); `TextureScale` scales in one slice. Swarm, Substrate and the NCA creatures already ran
their sims inline on WebGL (`SimulateOffMainThread` is ignored there).

**GPU: no compute on WebGL2.** Swarm members and substrate agents draw through `SwarmMemberFallbackDraw`: the same
80-byte instances as five per-instance float4 rows, 128 per `RenderMeshInstanced` (10 KB, inside the 16 KB uniform
block), through `SwarmMemberInstancedFallback.shader` (SM 3.5), which runs the same pose and shade code. The
renderers choose it from `SystemInfo`, not the define; `memberdraw sm35|auto` forces it in the editor for an A/B
(`SWARM_FAUNA.md` §14.8, `SUBSTRATE_FAUNA.md` §5.1). VFX Graph needs compute too: `ArcLightningFallback` draws the
arc lightning's two strands as LineRenderers (the Rhino's arc is switched off on every platform today, so nothing
shows there yet).

**Prism animation without Entities Graphics.** Entities Graphics needs compute too, so in a browser
`PrismRenderService` stays off and every prism draws through its MeshRenderer. The clock-material stamps (grow-in,
colour lerp, sway, shield bloom, jiggle, turret/builder/plough flight, cell-swap suction) go to each prism's
MaterialPropertyBlock instead of its entity, through `PrismMeshRendererStamps`, and deaths (explosion, suction,
shield shards) are drawn by a capped pool of MeshRenderer pieces (`PrismMeshRendererDebris`, 96 at once,
`PrismRenderConfig.meshRendererDebrisCap`). Same values, same shader properties, one write at the stamp and one at
the end; a settled prism drops its block so it rejoins the SRP Batcher. The choice comes from the device probe
(`PrismRenderService.UsesMeshRendererStamps`), not the define; `prismpath mpb` forces it in the editor for an A/B,
and `prismpath` reports how many prisms hold a block and how many debris pieces are live
(`PRISM_ANIMATION.md` §4.11). Not covered: the Rhino slice (a blade kill explodes instead) and ThreatGrove's danger
glow colour.

In-browser checks (a Development WebGL build, F7 console): prisms laid by the vessel bloom in rather than pop;
a domain change and a fresh Wanderway scene fade their colours; living flora and fauna mass sways with its limbs and
a skeleton stops; a shield blooms on and sheds shards when it breaks; ramming or blasting prisms shows flying,
fading debris and fauna feeding shows suction toward the eater; the console carries no `[PrismClock] STRICT MODE`,
`[PrismDebris] ... batch spawn failed` or `[PrismFactory] ... declined` lines; `prismpath` shows the block count
falling back after laying stops (only swaying mass should keep one), and frame time with a full freestyle cell is
not worse than before.

**Painting SHARE** downloads the viewer `.html` (`Plugins/WebGL/FrogletDownload.jslib`); a WebGL player has no share
sheet, and its files live in IndexedDB.

**Audio (FMOD).** The WebGL node inherits the Default settings, like every shipping platform, and Unity 6 links
`html5/lib/3.1.39`. Banks load asynchronously from StreamingAssets, so the toybox waits on "Loading sound…" (up to
90 s) before the menu: an event created before its bank arrives fails once and stays silent. FMOD resumes the
browser's audio only on click and touch; `WebAudioResume` + `FrogletAudioResume.jslib` add a key press. Open idea:
FADPCM web banks, since Vorbis decodes on the main thread.

**Display.** `GraphicsSettingsApplier.ApplyDisplay` skips WebGL: the page sizes the canvas, and a full-screen mode
there would leave the page on the first click. The page's full-screen button owns that.

**Controllers.** The game reads `Gamepad.current` and follows the last device used (`InputDeviceActuation`); on WebGL
the Input System fills it from the browser's Gamepad API (`WebGLGamepad`, standard mapping: Xbox and PlayStation
pads). No device filter is set, so nothing else is needed. A browser reveals a pad only after one of its buttons is
pressed with the page focused, which `/play` tells the player, and it shows "Controller connected" when it is.
Rumble does nothing in a browser. Menu button glyphs (`ControllerButtonPress`) take the PlayStation set when the
browser's id names Sony's vendor id (054c) and the Xbox set otherwise, and are re-picked whenever `Gamepad.current`
changes, so a pad revealed after the menu opened still gets them.

## 5. Hosting: Cloudflare R2 at play.froglet.games

**Decided by the owner (2026-10-14, round 2):** Cloudflare R2 behind `play.froglet.games`, with froglet.games's DNS
moved to Cloudflare; builds come from a Unity Build Automation WebGL target. GitHub Pages cannot host the build:
it sets no custom headers, and files are capped at 100 MB.

### 5.1 What `/play` expects

- `https://play.froglet.games/toybox/latest.json`, written last by `Tools/Build/publish_toybox.py`:
  `{ "version", "loader", "framework", "code", "data", "streamingAssets", "bytes", "commit", "built_at", "manifest",
  "previous", "published_at" }`. `/play` reads the first seven; the rest say which commit is live, when it was built,
  where its manifest is and what was live before it (the default rollback target). The paths are relative to
  `toybox/` and point into a versioned folder, `builds/<version>/Build/…`; the pipeline's version is
  `<UBA build number>-<commit sha7>`, so it never collides with the hand-uploaded `1` and `2`.
- `builds/<version>/manifest.json`, written before `latest.json`: version, commit, built_at, UBA build number, tag,
  the pointer above, and every file with its size, sha256, content type and encoding. Every build folder written
  from 2026-11-05 on has one; `rollback` refuses a version without one (`adopt` writes one for an old hand upload).
  WebToyboxBuild's `build_manifest.txt` is uploaded with the build when the build has one (a UBA build made through
  `PreExport` has none; its commit comes from UBA).
- **Two roots in one bucket:** `toybox/` (production, what `/play` loads) and `toybox-staging/` (the same layout,
  what a staging page loads). Builds are immutable: an upload or a promote over an existing version with different
  bytes is refused. A promote **copies** the build server side into `toybox/builds/<version>/` and verifies the copy
  against the manifest before moving the pointer, so production never depends on the staging folder (staging can be
  wiped or moved to its own bucket) and the bytes that go live are the bytes that were played on staging. The cost
  is a second ~115 MB copy per promoted build.
- Each build file carries `Content-Encoding: br` (or `gzip`) when compressed. Content types: `application/wasm`
  for the code (without it the browser will not stream-compile), `application/javascript` for `.js`, and
  `application/octet-stream` for `.data` and the FMOD banks.
- `Cache-Control`: `public, max-age=31536000, immutable, no-transform` on build files, which never change because
  each build has its own folder; `no-cache, no-transform` on `latest.json`. `no-transform` stops the CDN
  re-compressing.
- CORS on the bucket for `https://www.froglet.games`.

In the website repo, `_data/toybox.yml` `build_root: https://play.froglet.games/toybox` turns `/play` on.

### 5.2 One-time setup (a person with the accounts)

**A. Move froglet.games's DNS to Cloudflare (free plan).** Its nameservers today are Google's
(`ns-cloud-a1..a4.googledomains.com`: Google Domains, now Squarespace, or Google Cloud DNS). First **export the
zone** from there; a public lookup cannot see every record. Then add the site in Cloudflare, check its scan
against the export and this list (public records on 2026-10-14), and only then switch the nameservers at the registrar:

| Type | Name | Value | Proxy |
|---|---|---|---|
| A | `@` | `185.199.108.153`, `.109.153`, `.110.153`, `.111.153` (GitHub Pages) | DNS only |
| CNAME | `www` | `froglet-studio.github.io` | DNS only |
| MX | `@` | `1 aspmx.l.google.com`, `5 alt1.aspmx.l.google.com`, `5 alt2…`, `10 alt3…`, `10 alt4…` | — |
| TXT | `@` | `235538` (purpose unknown, likely a verification token: keep it) | — |

Keep GitHub Pages records **DNS only** (grey cloud), so GitHub keeps issuing the site's certificate. After the switch,
check that https://www.froglet.games loads and that mail to and from an @froglet.games address works.

**Add mail authentication while there.** froglet.games has **no SPF, DKIM or DMARC** today (froglet.studio has
SPF), so replies from `support@froglet.games` are likely to land in players' spam:

- TXT `@`: `v=spf1 include:_spf.google.com ~all`
- DKIM: Google Admin → Apps → Gmail → Authenticate email → froglet.games → generate, add the TXT record it gives
  (`google._domainkey`), then press Start authentication.
- TXT `_dmarc`: `v=DMARC1; p=none; rua=mailto:support@froglet.games` (tighten to `quarantine` once reports look clean).

**B. R2.**
1. R2 → Create bucket (e.g. `froglet-play`).
2. Bucket → Settings → Custom domains → connect `play.froglet.games`. Cloudflare adds the record and certificate.
3. Bucket → Settings → CORS policy:
   `[{"AllowedOrigins":["https://www.froglet.games","https://froglet.games"],"AllowedMethods":["GET","HEAD"],"AllowedHeaders":["*"],"MaxAgeSeconds":86400}]`
4. Rules → Compression Rules: turn compression off for `play.froglet.games`. The files are already compressed and
   carry their own `Content-Encoding`.
5. R2 → Manage API tokens → create one with Object Read & Write on that bucket only. Note the Access Key ID, the
   Secret and the account ID.

**C. Unity Build Automation target.** Add a target: platform **Web (WebGL)**, Unity **6000.3.17f1**, branch
`bleeding-edge` (or `claude/webgl-toybox-kg5qx7` until it merges), Advanced > **Pre-Export Method**
`CosmicShore.Editor.WebToyboxBuild.PreExport`, Development off. Then create an API key, and note the org ID, project
ID and the new target's ID.

**D. GitHub (game repo).** Two environments (Settings → Environments):
- **`toybox`** (exists): the stage job. Secrets `UBA_API_KEY`, `UBA_ORG_ID`, `UBA_PROJECT_ID`, `UBA_TOYBOX_TARGET`,
  `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_BUCKET`. Deployment branches and tags:
  `bleeding-edge` and the tag pattern `web-v*` (a tag push runs the stage job; a branch-only rule blocks it). No
  reviewer is needed: staging is linked from nowhere public.
- **`toybox-production`** (a person creates it): the promote and rollback jobs. **Required reviewers** (one of the
  core four), deployment branch `bleeding-edge` only. Secrets: **duplicate** the four `R2_*` secrets into it
  (promote and rollback need no UBA key, so do not copy those, and do not move them: the stage job still needs
  them in `toybox`). Better: a second R2 API token for it, so either can be revoked alone. R2 tokens are scoped per
  bucket, not per prefix, so the `toybox` token can still write `toybox/` from outside this workflow: the reviewer
  gate protects the workflow's path to `/play`, not the bucket. For a hard wall, give staging its own bucket.
- Optional environment **variables** (public URLs, not secrets): `TOYBOX_STAGING_ROOT` on `toybox` and
  `TOYBOX_PRODUCTION_ROOT` on `toybox-production`. When set, each run reads its root back with `check`.

**E. A staging page (website repo `froglet-studio/cosmic-shore-landing-page`; nothing here changes it).** It needs a
copy of `/play` that loads the staging root, e.g. `/play-staging` with `build_root:
https://play.froglet.games/toybox-staging` (the `r2.dev` URL + `/toybox-staging` until DNS moves), linked from no
navigation and marked `noindex`. B.3's CORS policy already covers it (same origins). Showing `latest.json`'s
`version` and `commit` small on both pages would let every bug report name its build.

**F. `play.froglet.games` (a DNS step for a person).** After A: R2 → the bucket → Settings → Custom domains →
connect `play.froglet.games`; run `check --root https://play.froglet.games/toybox`; then set the website's
`build_root`. Until then the live root is the rate-limited `https://pub-….r2.dev/toybox`.

### 5.3 Publish and roll back

One workflow, **Publish browser Toybox** (`.github/workflows/toybox-publish.yml`), three actions:

| Action | How | Environment | What it does |
|---|---|---|---|
| **stage** | push a tag `web-v<semver>` on the commit, or Run workflow → action `stage` (+ `commit`) | `toybox` | Takes the UBA build of exactly that commit (`fetch-uba --commit`; when UBA has none it is asked to build it, and the finished build's revision is checked again), uploads it to `toybox-staging/builds/<v>/` with its manifest, points `toybox-staging/latest.json` at it, and prints the version to promote. |
| **promote** | Run workflow → action `promote`, `version` = the staged version | `toybox-production` (waits for a reviewer) | Refuses a version that is not staged or is not what the staging page serves; copies it into `toybox/builds/<v>/`, verifies the copy, points `toybox/latest.json` at it with `previous` = what was live. |
| **rollback** | Run workflow → action `rollback` (+ optional `version`) | `toybox-production` (waits for a reviewer) | Points `toybox/latest.json` at `previous` (or the named version) after checking every file in that version's manifest is on R2 with its size and headers; refuses otherwise. |

Every run publishes launch-status records (`Docs/LAUNCH/STATUS_CONTRACT.md`): `build-web` and `web-staging` for a
stage, `web-production` (with `rollback_to`) for a promote or a rollback, from a final job that holds no R2 or UBA
secret. A tag whose name contains `launchtest` validates its records without pushing them.

By hand, with the R2 variables set:
- `python3 Tools/Build/publish_toybox.py list`: every version on both roots with commit, build date and size,
  marking LIVE and prev.
- `... upload --root staging|production --build-dir <dir> --version <v> --commit <sha>`; `--dry-run` lists every
  object and header and needs nothing.
- `... promote --from-staging <v>` and `... rollback [--to <v>]`, the same refusals as the workflow.
- `... adopt --version 2`: writes the manifest a build uploaded before manifests existed never got (builds `1` and
  `2` on the live bucket), read from R2, so it can be a rollback target. **Run it once before the first pipeline
  promote**, so that `previous` = `2` is a verified rollback. It changes no pointer.
- `... check --root <build_root> [--expect-version <v>]` reads `latest.json` and every build file the way `/play`
  does and names anything that would stop it loading.
- `... serve --build-dir Builds/WebGLToybox`, then http://localhost:8000, plays a local build.
- `... self-test`: offline, with a fake R2 and a fake UBA. Upload → promote → rollback, `adopt` and `list`, and the
  refusals (an unknown version, a version staging no longer serves, an immutable overwrite, a missing file, a
  missing manifest, a UBA build of the wrong commit), plus redaction of signed URLs, response bodies and keys.
  Launch tools check runs it.

**Nothing prints a secret.** UBA and R2 failures print a status code and a short reason, never a response body or a
URL with a query string (a UBA download link is a signed URL GitHub does not mask), and a secret's value that reaches
an error message becomes `***`.

**Not yet proven against the real services:** the `commit` field of UBA's start-build request (its API reference
was not reachable from the session that wrote it; the finished build's revision is checked, so a wrong guess
refuses rather than staging the wrong commit), and R2's `CopyObject` (proven against moto, a local S3 server).

Verified 2026-10-14 without the real accounts: the dry run, three refusing inputs (no `Build/`, two `.wasm`
files, a legacy `.unityweb`), and a real upload to a local S3 server (moto), whose stored `Content-Type`,
`Content-Encoding` and `Cache-Control` were read back per object. Verified 2026-11-05 the same way: the self-test,
and upload → promote → rollback against moto with its refusals (an unknown version, an immutable overwrite, a
rollback to a version with a deleted file). The UBA download has not run: it needs the real API key.

## 6. Verification checklist (first local run 2026-12-19; the checklist itself is still open)

Recorded in `Docs/UNITY_VERIFICATION_CHECKLIST.md` under the toybox branch's entry.

### 6.1 First local run (2026-12-19, development build, `bleeding-edge` 2807d463a7, Windows, Unity 6000.3.17f1)

One cold batch build (`WebToyboxBuild.Build -development`, a fresh checkout with an empty `Library`), served with
`publish_toybox.py serve` and opened in a desktop Chromium browser on the same machine. Nothing was uploaded.

| | Result |
|---|---|
| Web Build Support | Not installed on the machine at first: `install-modules -e 6000.3.17f1 -m webgl` (887 MB download, 4.1 GB on disk) |
| Whole run | 71 min: about 18 min first import, 52 min build. Succeeded |
| Where the 52 min went | 2,572 s (82%) "Postprocess built player", of which one pass of 41 min 10 s is the C# to C++ to wasm compile. Scenes, asset files and packaging together: 419 s. Script assemblies: 105 s |
| Size (development, so uncompressed) | 596 MB: `.wasm` 285 MB, `.data` 274 MB, `SFX.bank` 36 MB, `framework.js` 1 MB |
| Loads to the menu | Yes |
| Toy Box, Vessel Changer | Open. The Stoat is listed, can be picked, and is then the vessel flown (its ability row shows) |
| Build log errors | Five `Shader Graphs/Spindle*` graphs fail on gles3: "Duplicated input semantics can't change type, size, or layout ('TEXCOORD4')" at `MotionVectorPass.hlsl(8)`. No `error CS` |
| Browser console | The music event `{03de9ea9-9b51-400a-b0cb-8bcc12a12697}` is in no shipped bank (`[FmodSafe] CreateInstance failed`, from `AudioSystem.StartMusic`). The arc-lightning VFX Graph outputs are "not supported on this GPU". Entities Graphics is off (no compute shaders), so prisms draw on the MeshRenderer path, as designed. `Stoat/Space` and `Stoat/Time` hull fusions have no bake and are solved at runtime |

Not checked in this run, so still open: the frame rate and memory (the page ran in a hidden, throttled pane, so its
numbers are not valid), the Stoat's black hole drawing and pulling (the hole's button registers on the ability row,
but no hole was seen; scripted input into a hidden pane cannot tell "not placed" from "not drawn"), touch, sound, and
every other row of the checklist. A person flying it with the page in front settles the first two in a minute.

Warm rebuild times are in §6.2.

### 6.2 Warm rebuilds and a compressed development build (2026-12-19, same machine and checkout)

Unity never compresses a development Web build: its Compression Format setting says it applies to release builds
only. So `WebToyboxBuild` now has `-developmentCompression brotli|gzip` (menu: FrogletTools > Build > WebGL Toybox
(Development, Brotli)). After the build it compresses the `.data`, `.wasm` and `.framework.js` with the brotli tool
that ships with Web Build Support (or gzip), deletes the originals and points `index.html` at the `.br` / `.gz`
names, the way a release build ships. It is still a development build. Like a release build it must be served
with `Content-Encoding` set; `publish_toybox.py serve` and R2 both do. Checked: the compressed build, served on
localhost, loads to the main menu in a desktop Chromium browser (the `.wasm.br` arrives with
`Content-Encoding: br` and `application/wasm`).

The same checkout as §6.1 (`B:\CosmicShoreBuild\wt\stoat-web`, its `Library` and Bee cache warm), each run a
batch build `-development -developmentCompression brotli` into one output folder:

| Run | What changed | Whole run | Build (Unity's own total) | Code step (IL2CPP + wasm) | Content (scenes + asset files + package) |
|---|---|---|---|---|---|
| Cold (§6.1) | empty `Library` | 71 min | 52 min | 41 min 10 s | 419 s |
| Update | `2807d463a7` to `bleeding-edge` `c4ff652794` plus this branch: 84 changed asset files and new C# | 50.3 min | 46 min 50 s | 41 min 40 s | 92 s |
| No change | nothing (one editor script, which is not in the player) | 6.4 min | 2 min 40 s | 11 s | 92 s |
| One asset | `BlackHoleConfig.asset` `spin` 0.9 to 0.91 | 3.1 min | 2 min 08 s | 10 s | 85 s |
| One C# line | `BlackHole.cs`, a clamp's `0.9f` to `0.89f` | 8.9 min (10.3 on a second run) | 7 min 03 s (7 min 26 s) | 4 min 09 s (4 min 06 s) | 89 s |

The whole run also holds editor start-up and the asset refresh (30 s to 2 min; a C# change adds a 1 min script
compile), and the compression (8 s at quality 5; the no-change run used quality 9, 76 s; the update run stopped at
a compression bug since fixed, after its build had succeeded). Every run spends about 50 s on "Creating compressed player
package", which rewrites the whole `.data` even when one asset changed.

**A C# change costs 9 or 40 minutes, depending on one file.** Bee's trace of the update run
(`Library/Bee/backend4.traceevents`) shows the code step recompiled 1,464 C++ files on the machine's 12 threads;
all but one were done 16 minutes in. The one left is IL2CPP's generated `Il2CppGenericMethodPointerTable.c`, 92 MB
of C, which took **2,282 s (38 min) on one core**, from minute 1 to minute 39; the wasm link then took 3 minutes. It
is compiled with `-O3` even in a development build (IL2CPP Compiler Configuration does not change that on Web; see
below). The one-line run shows the other case: IL2CPP rewrote that file with the same contents, so Bee
kept its object file and the code step took 4 minutes. That table lists the game's generic method instantiations,
so a change that adds or changes one (a new generic type argument, a new generic call) pays the 38 minutes; an edit
inside existing code does not. Content is no longer the slow part once `Library` is warm. The levers are in §7.

**IL2CPP Compiler Configuration Debug does nothing on Web (tried 2026-12-20).** A build with
`PlayerSettings.SetIl2CppCompilerConfiguration(NamedBuildTarget.WebGL, Debug)` set for the build (its manifest
recorded `Debug`) ran Bee's same build graph (`Player141caf0a`): the table still compiles with `-O3` into
`release_WebGL_wasm`, nothing was recompiled, and the output was the same size to the byte, in 8.3 minutes. Unity
6000.3's Web pipeline takes its C++ optimisation from somewhere else, so that setting is no lever here, and the
experimental flag was taken back out.

**IL2CPP Code Generation "Faster (smaller) builds" does work (`-il2cppOptimizeSize`, tried 2026-12-20).** It sets
`Il2CppCodeGeneration.OptimizeSize` for a development build and puts the project's value back after it. Shared
generic code shrinks the generic method table from 92 MB to **2.4 MB**:

| Run (same checkout, `-il2cppOptimizeSize`) | Whole run | Build | Code step | C++ files compiled | Uncompressed | `Build/` compressed |
|---|---|---|---|---|---|---|
| Switch (every C++ file recompiled) | 13.2 min | 11 min 11 s | 6 min 32 s (all files done at 5.6 min, link 0.9 min) | 728, all of them (the update run compiled 1,464) | 432 MB (597) | 247 MB (267): `.wasm.br` 30.3 MB (49.7) |
| One C# line (as above) | 6.3 min (8.9 without) | 4 min 26 s (7 min 03 s) | 100 s (4 min 09 s) | | 432 MB | 247 MB |

So with it, even a change that recompiles every C++ file costs about 13 minutes, against about 50. Checked: the
one-line build, served on localhost, loads to the main menu with no exception beyond the FMOD music event already
listed in §6.1. Not checked: how much slower the game runs with shared generics (a development build's frame rate is
no valid number anyway), and every screen past the main menu. After such a build the
checkout's `ProjectSettings.asset` shows `il2cppCodeGeneration: WebGL: 0` where it had `{}`: the same value (Faster
runtime) written out explicitly when it is put back. Discard that line; do not commit it.

**Brotli quality** (both files compressed at once, measured on the update run's output: `.wasm` 287 MB, `.data`
274 MB):

| Quality | Time | `.wasm.br` | `.data.br` |
|---|---|---|---|
| 5 (the default) | 8 s | 49.1 MB | 217.7 MB |
| 9 | 90 s | 47.4 MB | 211.9 MB |
| 11 | 15.5 min | 38.5 MB | 204.2 MB |

So a compressed development build is about **300 MB to download** (`Build/` 267 MB plus the 36 MB `SFX.bank`, which
no build compresses; about 280 MB with `-il2cppOptimizeSize`), against 596 MB before. That is still more than twice the ~114 MiB release load recorded in
`Docs/LAUNCH/READINESS.md`. The `.wasm` gap is the development build (symbol names, `BuildTimes` optimisation). The
`.data` gap is content. Textures are 348 MB of the build's 597 MB, already GPU-compressed, so brotli barely touches
them. Shrinking that means Web texture size overrides, which changes how the game looks and needs a person's yes.

### 6.3 What a test address others can open would need (not done: uploads go through Shombith)

Nothing was uploaded. To let someone test from their own laptop through the website, in order:

1. **Yash confirms the Stoat's hole on localhost** (§6.1: not yet seen drawn in a browser).
2. **The build:** a compressed development build from this section (about 300 MB), or a release build made by the
   pipeline's owners. No release build was made here.
3. **An upload to the staging root:** `publish_toybox.py upload --root staging --build-dir <dir> --version <v>
   --commit <sha>` writes `toybox-staging/builds/<v>/` and `toybox-staging/latest.json`. It needs the four `R2_*`
   variables (§5.2 D), and **Shombith runs or approves it** (anything posted to the live backend goes through him).
   `--dry-run` lists every object and header without keys, and is safe to run first.
4. **A page that loads staging:** `/play-staging` in the website repo (§5.2 E) does not exist yet. Until it does,
   the uploaded build's own `index.html` plays from the bucket's URL, since R2 sends the `Content-Encoding` headers.
5. **Never promote a development build.** `publish_toybox.py promote` does not read `configuration=` from
   `build_manifest.txt`, so nothing stops a development build that was staged from being promoted to `/play` (§7).

## 7. Follow-ups

- ~~Make `-il2cppOptimizeSize` the default for development Toybox builds?~~ Done (Yash, 2026-12-20): every
  development build, from the command line or either development menu entry, now shares generic code;
  `-il2cppFasterRuntime` keeps the project's setting for one build. It cut a full C++ recompile from about 41 minutes
  to 6.5 (§6.2), and the compressed load by 20 MB. It changes the code the game runs (shared generics), so a
  development build is for testing mechanics, not for frame-rate numbers (`build_manifest.txt` records
  `il2cppCodeGeneration=`). Release builds are unchanged; whether they should use it is a separate question for the
  pipeline's owners and would need a frame-rate comparison on a release build.
- **`promote` should refuse a development build.** Read `configuration=` from the staged build's
  `build_manifest.txt`. That gate is Shombith's, since it guards `/play`.
- ~~Release guards trust the Development checkbox~~ — fixed: all three guards ask `ReleaseBuildKind`, which reads only
  the build's own options.
- **Display settings in a browser.** The settings modal still shows display mode and resolution, which do nothing
  on WebGL now (`ApplyDisplay` returns). Hide those rows when `Application.platform == WebGLPlayer`.
- **FMOD on the web.** The toybox waits up to 90 s for the banks (SFX.bank is ~37 MB, downloaded after the build
  itself). Measure the real wait; if it is long, build FADPCM or smaller web banks, or load SFX.bank lazily.
- **A Web Build Profile asset** (Build Profiles > Add > Web, the three scenes, `FROGLET_WEB_TOYBOX`) would let anyone
  build from the Build Profiles window; nothing in the repo is a donor for its schema, so it was not hand-authored.
- **The Rhino's arc lightning** is inactive with its renderer off on every platform, so `ArcLightningFallback` has
  nothing to stand in for yet. Incompleteness, not a defect: decide whether the arc should show.
- **Move off `r2.dev`** once DNS is on Cloudflare (§5.2 A): connect `play.froglet.games` to the bucket and change
  `build_root`. `r2.dev` is rate-limited and meant for testing.
