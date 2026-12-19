# Replay uploads: Unity Editor to the private R2 bucket

Gameplay replays and their videos go from a developer's Unity Editor to the private Cloudflare R2 bucket
`cosmic-shore-replays`, with metadata, so the replay app (Shombith's, built outside this repo) can fetch them.
Preview of the window and the flow: https://claude.ai/artifact/55i32ANrDSuBbHYDxo8LFp (private to Shombith).

```
Play a match in the editor -> the Theater saves Recordings/<stem>.cstheater + <stem>.replay.json (Docs/REPLAYS.md)
  -> Play ends: the Replay Uploader queues it -> renders Recordings/Videos/<stem>.mp4 + .jpg (Play mode, by itself)
  -> uploads on background threads -> Worker (key check, dedupe) -> R2 -> metadata/<replayId>.json written last
  -> the replay app lists /v1/replays and streams or downloads the files
```

## 1. Parts

| Part | Where | What |
|---|---|---|
| Editor window | `Assets/_Scripts/Editor/ReplayUploads/ReplayUploaderWindow.cs` | FrogletTools > Services > Replay Uploader: queue, Upload all, Sync local footage, Add video file, Render videos, settings. |
| Automation | `ReplayUploadPump.cs` | Turns recording on in this editor, queues each Play session's replays, uploads in the background with retries (5 s doubling to 10 min, 8 tries). |
| Video renderer | `ReplayVideoRenderer.cs` | Enters Play mode, runs `replay watch <file>`, Unity Recorder records the main camera from Go to the end at a constant frame rate. |
| Queue | `ReplayUploadQueue.cs` | `Library/ReplayUploads/queue.json`, saved after every part, so uploads resume after a restart. |
| Metadata | `ReplayMetadataBuilder.cs` | `metadata/<replayId>.json`, section 4. |
| Settings | `ReplayUploaderSettings.cs` | `UserSettings/ReplayUploaderSettings.asset` (never committed): server, personal key, toggles, resolution (1080p default). |
| Worker | `Tools/ReplayUploads/worker/` | The only door to the bucket. `npm test` runs it against an in-memory bucket. |

**Editor only.** Every Unity file above is in an `Editor/` folder, so no player, Steam, mobile or web build contains
it. The game side is one static switch, `ReplayConfigSO.ForceRecordForUploader`, which only this tool sets; a player
build always reads false, so Record Matches (on again since 2026-12-12; it was off from 2026-12-02) still decides for players.

**No credentials in Unity.** The Worker reaches R2 through its bucket binding, so no R2 access key exists outside
Cloudflare. Unity holds a personal Worker key (only its SHA-256 is stored in the Worker). Nothing deletes an object:
the Worker has no delete route, and a second upload to an original's key with a different hash is refused.

## 2. Bucket layout

| Prefix | Written by | Notes |
|---|---|---|
| `raw-replays/<replayId>/<stem>.cstheater`, `.replay.json` | Unity | The raw replay, kept for re-rendering with other cameras later. |
| `original-videos/<replayId>.mp4` | Unity | The rendered video at full quality. Write-once. |
| `thumbnails/<replayId>.jpg` | Unity | 1280x720, a third of the way in. |
| `metadata/<replayId>.json` | Unity | Written last, so its presence means the files above are complete. Rewritable. |
| `rendered-videos/`, `reference-trailers/`, `generated-trailers/`, `archived-videos/` | the replay app | Write-once. |
| `analysis/` | the replay app | Rewritable (scores, feedback). |

`replayId` is `r_` + the first 20 hex characters of the SHA-256 of the `.cstheater` (a video added by hand: `v_` + of
the video), so the same match always has the same id and is never stored twice.

## 3. API (Worker)

Every call but `/v1/health` sends `Authorization: Bearer <key>`. Keys have a role:

| Role | Writes | Reads |
|---|---|---|
| `upload` (a developer's Unity) | `raw-replays/`, `original-videos/`, `thumbnails/`, `metadata/` | `metadata/` |
| `app` (the replay app) | the app's prefixes above | everything |
| `admin` | everything | everything |

| Method and path | Body / query | Answer |
|---|---|---|
| `GET /v1/health` | | `{ok, bucket}` |
| `GET /v1/whoami` | | `{id, role}` |
| `GET /v1/replays` | `?since=<ISO time>&limit=<1-500>&cursor=` | `{replays: [metadata...], cursor}` newest first |
| `GET /v1/replays/{replayId}` | | the metadata JSON |
| `GET /v1/objects/{key}` | `?download=1` adds a download header; `Range` supported (video streaming) | the file |
| `HEAD /v1/objects/{key}` | | size and type |
| `GET /v1/objects` | `?prefix=&cursor=` | `{objects: [{key, size, uploaded, sha256}], cursor}` (bulk download: list, then fetch each) |
| `POST /v1/objects/check` | `{key, sha256}` | `{exists}` |
| `PUT /v1/objects/{key}` | `?sha256=<hex>`, body = the file (95 MB at most) | `{ok, key, size}` or `{exists, skipped}` |
| `POST /v1/multipart/create` | `{key, sha256, contentType}` | `{uploadId}` or `{exists, skipped}` |
| `PUT /v1/multipart/part` | `?key=&uploadId=&part=<1-10000>`, body = the part | `{partNumber, etag}` |
| `POST /v1/multipart/complete` | `{key, uploadId, parts: [{partNumber, etag}]}` | `{ok, key, size}` |
| `POST /v1/multipart/abort` | `{key, uploadId}` | `{ok}` (drops unfinished parts only) |

Errors are `{error}` with 400 (bad request), 401 (key), 403 (role), 404, 409 (an original already has that key), 413.

Example, the app polling for new replays:

```
curl -H "Authorization: Bearer $KEY" "https://<worker>/v1/replays?since=2026-12-15T00:00:00Z"
curl -H "Authorization: Bearer $KEY" -o r_x.mp4 "https://<worker>/v1/objects/original-videos/r_x.mp4?download=1"
```

## 4. Metadata (`cosmic-shore.replay-metadata/1`)

Only what the game records; a field it does not record is empty, never guessed.

| Field | From |
|---|---|
| `replayId`, `contentHash` | the `.cstheater`'s SHA-256 |
| `recordedAt`, `durationSeconds`, `gameMode`, `gameModeId`, `sceneName`, `intensity`, `courseSeed` | `ReplaySummary` |
| `pilots[]` (`name`, `vessel`, `domain`, `isAI`, `isLocal`), `playerCount` | `ReplaySummary.Pilots` |
| `matchResult` (`hasResults`, `winner`, `endedBecause`, `results[]` rank, name, domain, score, scoreText) | `ReplaySummary` |
| `abilityEvents[]` (`t` seconds from the start, `pilot` = index into the recording's tracks, `ability`, `down`), `abilitiesUsed[]` | the recording's action stream (every press and release) |
| `prismEvents` (`born`, `gone`, `restored` counts) | the recording's world stream, when recorded |
| `cellConfig` | the recording |
| `gameVersion`, `unityVersion`, `gitCommit`, `gitBranch` | the editor that queued it |
| `developerId` | the Worker key's id (pseudonymous, e.g. `dev_ab12`) |
| `video` (`key`, `resolution`, `frameRate`, `camera` "chase", `hud`, `sizeBytes`, `sha256`, `thumbnailKey`) | the render settings; empty for a video added by hand |
| `rawReplay`, `summary` (`key`, `sizeBytes`, `sha256`) | the uploaded files |
| `uploadStatus` "uploaded", `analysisStatus` "pending" | for the app to update in `analysis/` |

Not recorded today, so not in it: named moments (a joust, a steal, a near miss), projectiles and blasts, sound, stick
input. The ability presses and prism deaths are the timeline a scoring pass can find moments in.

## 5. Setup

**Cloudflare (Shombith, once).** The GitHub Action `.github/workflows/replay-worker.yml` does the deploy: on every
push to bleeding-edge that touches the Worker, and by hand from Actions > Replay worker > Run workflow. It makes the
buckets `cosmic-shore-replays` and `cosmic-shore-replays-dev` if they are missing (private: no public access is ever
turned on), deploys the Worker, pushes `REPLAY_KEYS`, and writes the Worker's address in the run's summary.
1. A Cloudflare API token (My Profile > API Tokens > Create Token > Custom token) with Account permissions
   **Workers Scripts: Edit** and **Workers R2 Storage: Edit**, for your account only.
2. Keys: `python scripts/make_key.py dev_<name> upload` per developer and `python scripts/make_key.py replay_app app`
   for the app (`node scripts/make_key.mjs` does the same). Put the printed entries into one JSON object. Give each
   person their key once. To revoke one, remove its entry, update the secret and run the workflow.
3. GitHub > the repository's Settings > Environments > New environment `replays`, with three secrets:
   `CLOUDFLARE_REPLAYS_TOKEN` (step 1), `CLOUDFLARE_ACCOUNT_ID` (the R2 overview page), `REPLAY_KEYS` (step 2's JSON).
4. Actions > Replay worker > Run workflow. The run's summary shows the Worker's address and its health.
5. Optional: an Account API token with Object Read & Write on the bucket only, for the replay app to read the bucket
   directly with an S3 client (rclone, boto3) for bulk downloads. The Worker itself needs no R2 token.

By hand instead: from this folder, `npx wrangler login`, `npx wrangler deploy`, `npx wrangler secret put REPLAY_KEYS`.

**Each developer:** FrogletTools > Services > Replay Uploader > Settings: the Worker address and your key. Start Play
from the boot scene as usual; the renderer needs the game to reach the menu.

**Cost:** R2 is free up to 10 GB, then $0.0185 per GB a month, with no charge for downloads; the Worker fits the free
plan (100,000 requests a day; a 1 GB video is about 65 requests).

## 6. Limits and what to verify in the editor

- Written and compiled outside Unity (the reference compile: 0 errors in these files; the Recorder calls checked
  against com.unity.recorder 5.1.2's source). Not yet run in the editor: the first run should check a replay renders,
  the HUD is out of the video, and an upload resumes after closing Unity mid-video.
- The video is the replay played as the match on the chase camera behind the recorded pilot (the replay's own camera).
  Free, orbit and cinematic cameras, slow motion and other aspect ratios are future work; the raw replay is uploaded so
  any of them can be rendered later.
- The game keeps the newest 10 replays on disk (`ReplayConfigSO.KeepNewest`). With uploads on after each Play, each
  is queued before it can be pruned; a backlog over 10 is not.
- Rendering uses the open scene's Play mode: open the scene you normally press Play in.
- **When the editor takes Play mode by itself, and how it stops** (2026-12-19, after two editors kept entering Play
  on their own once the Play-time picker's "Ask every Play" was off; the picker's question had been the only thing
  holding the renderer back). After a play test the renderer starts by itself only when the server and key are set
  and Render video after Play is on, and only for the replays of that play test: older replays are queued without a
  video. Stopping Play by hand, or Stop rendering, ends the session and takes every replay still waiting out of the
  render line; they upload without a video and the **Render videos** button renders them when asked. The Play
  session a render ends in never starts another render. A render whose Play never started ends after 20 s. The
  Play-time picker never asks during a render.
