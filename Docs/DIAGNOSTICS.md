# Diagnostics — the crash detector, the shared bug ledger, compile timing, and the on-screen UI report

**FrogletTools ▸ Diagnostics** is one window with four tabs, plus one standalone report:

| Tool | Question it answers | Data it writes |
|---|---|---|
| **Crash Detector** | *Why did my editor die?* — even when Unity itself never got to say | `Logs/CrashDetector/` (machine-local, gitignored) |
| **Bug Ledger** (no window, no question: new errors and captures go to Claude by themselves after a play test) | *What is broken right now, and is the fix actually proven?* | `BugLedger/local/` (gitignored live store) → sent to the sender's own `bugledger/<user>` branch |
| **Compile Timing** | *What does an edit cost?* — compile + domain-reload seconds, seconds until the editor is usable again, and which assemblies rebuilt | `Logs/CompileTiming/` (machine-local, gitignored) |
| **Report On-Screen UI** (menu item, not a tab) | *What is that thing covering my screen?* — every enabled `Graphic` ≥2% of the display, biggest first | nothing — console + clipboard |

## Report On-Screen UI

**Run it in play mode, on the bad frame.** "There is UI in the way" is a report about a RENDERED
FRAME, and a rendered frame is the one thing static analysis of scenes and prefabs cannot see: a
panel is on screen because of the product of several things living in different files — is its
GameObject active, is its `Graphic` enabled, what did every `CanvasGroup` above it multiply its
alpha by, which `Canvas` draws it and in what order, and did some controller leave it that way.
Reading any one of those in isolation invites a confident wrong answer; three of those in a row is
what this tool is a reaction to.

It lists every enabled `Graphic` covering at least 2% of the display, biggest first, with the full
hierarchy path, the effective alpha and WHICH `CanvasGroup` set it, whether it eats clicks, its
texture/sprite, and its canvas — the offender is normally the first line. Two things that are not
`Graphic`s get their own sections, because both draw over the game and neither appears in a UI
hierarchy: cameras rendering into a `RenderTexture` or restricted to a partial viewport rect, and
`VideoPlayer`s set to draw on a camera plane.

The find that paid for it: `GameCanvas/MiniGameHUD/Pip/border`, a `RawImage` reported as
`tex:NONE` at 55% coverage — a frame graphic whose texture asset had been deleted, so it was
painting a solid navy quad over half the screen (see CLAUDE.md's anti-pattern entry). It is a
READER: it writes no assets, so it carries no ship panel.

---

The first three are always on. **Compile Timing is opt-in and off by default** — it exists to
measure the assembly split (`Docs/ASSEMBLY_SPLIT.md` § Measuring), so it is switched on for a
measurement run and back off afterwards rather than left recording.

The crash detector and the ledger exist because of the same gap: editor crashes and red-console bugs were disappearing into
scrollback and memory. Unity's own Crashlytics does not surface error detail without payment, so
the crash story is handled in-repo; the in-game half (devices writing the same signatures into UGS
player data) is planned and already has its shared core (`BugSignature`, below).

Everything here follows the `Docs/TOOLING.md` authoring contract — palette-only UI, config in
ScriptableSingletons under `UserSettings/`, headline-only console output, and no `Assets/` writes
(so neither tool draws a ship panel).

---

## The Crash Detector

An always-on watchdog for THIS editor process. It cannot stop a crash; it guarantees the crash
leaves evidence.

### Mechanism

1. **On editor load** (`[InitializeOnLoad]` → `CrashDetectorMonitor`), a session **sentinel**
   (`Logs/CrashDetector/session.state`) is written: session id, pid, Unity version, start time,
   editor state, `cleanExit=false`.
2. **One background thread** (BelowNormal priority) does all the work:
   - drains a concurrent queue of captured errors/exceptions/asserts into an append-only
     **journal**, flushing after every drain so the tail survives a hard death;
   - re-stamps the sentinel every few seconds (**heartbeat**), including a **main-thread liveness
     stamp** written by `EditorApplication.update`.
3. **Capture** rides `Application.logMessageReceivedThreaded` — it works from ANY thread, so
   nothing depends on the main thread staying responsive. When the main thread is the thing dying
   (or hanging), the journal and heartbeat keep landing. That is the design's whole point.
4. **A clean exit** (`EditorApplication.quitting`) marks the sentinel clean. A **domain reload**
   re-adopts the same session by pid (threads die with the domain; the monitor restarts them).
5. **On the next editor launch**, the previous sentinel is judged:
   - marked clean → verdict "clean";
   - owned by a live Unity process (pid reuse / multi-instance) → no verdict, never cry crash on
     a maybe;
   - otherwise → **the previous session ended abnormally** (Unity crash, PC fault, force-kill,
     hang-then-kill). A `Crash-*.log` report is written from the stale sentinel + the captured
     journal + the tail of Unity's own `Editor-prev.log`, and one console warning names it.
6. The heartbeat-vs-main-thread-stamp gap lets the report distinguish **"died abruptly"** from
   **"was hung for ~N s, then killed"**.
7. **A hang dumps itself** (2026-08-21): when the main-thread liveness stamp goes stale past the
   settings threshold (default 45 s), the writer thread writes a live **minidump** —
   `Logs/CrashDetector/HangDump-<session>.dmp` (Windows only, once per session, pruned with the
   reports; thread stacks + module list, a few MB). Open it in Visual Studio / WinDbg: the main
   thread's stack names the deadlock a Task-Manager kill would otherwise destroy, and the
   next-launch report links the dump. A stall that RECOVERS is journaled as "slow, not hung"
   instead. To make this cover the phase where the 2026-08-21 hangs actually lived, the writer
   no longer stands down at `beforeAssemblyReload` — it stamps the sentinel `DomainReload` and
   keeps running until the domain unload aborts it (handled; the journal flushes in `finally`),
   so a reload that wedges in "Run managed callbacks" still gets dumped.
8. **Only the editor runs it** (2026-10-25). Unity's asset import workers are separate editor
   processes in the same project that also run `[InitializeOnLoad]`, but never tick the editor
   loop. Each one used to start a detector session of its own, read as "unresponsive" from its
   first heartbeat, and when Unity retired the idle worker the next launch reported a crash
   (yskha's Crash-20261026-034810: pid 16260 "unresponsive for ~5324s" while the editor, pid
   7240, played on). The detector and the Bug Ledger both return at once when
   `AssetDatabase.IsAssetImportWorkerProcess()` is true; reports written before this from a
   worker read as long hangs in EditMode from a session nobody played in.

Guard rails: an error storm is rate-capped (20/s, excess collapsed to one count), the journal is
size-capped (drops with one marker past the cap), reports are pruned to a count, and the whole
boot is wrapped so the watchdog can never take the editor down with it.

### Reading a crash report

Top block: when it died, what state it was in (`EditMode` / `PlayMode` / `DomainReload`), the
hang-vs-abrupt verdict. Then the captured error journal (what the console was saying before
death), then Unity's own log tail (native errors, driver faults, OOM — things no C# hook sees).
The **File Bug** button on a report row tracks the crash as a Bug Ledger issue (deduped by report
filename, severity `blocker`).

### Settings (machine-local)

Enable, heartbeat seconds, capture-warnings, stack lines per entry, reports kept, journal cap,
hang-dump threshold seconds (0 = off).
`UserSettings/CrashDetectorSettings.asset` — never on the branch.

### Limitations

- The detector reports on the NEXT launch; there is no in-flight rescue.
- A crash during the few ms of a domain reload reads as `last state: DomainReload` — correct but
  coarser.
- If detection is off, the sentinel is deleted so a later session can't misjudge; nothing watches
  until it is re-enabled.

---

## The Bug Ledger

The team's live bug list, with one hard rule: **a fix is not believed until the game proves it.**

**It has no window and nothing to configure (2026-10-15).** Yash, after using the first version:
*"We cannot have this type of diagnostic panels. It's too much... just after I stop the game, it
shows me a panel: send console logs to Claude... no complex UI toolboxes in Unity."* So the whole
UI is ONE question after a play test (§ "Send to Claude"); capture, fixing, validation and
reopening all run unseen. The Bug Ledger window, its Stage & Push tab, the daily check-in reminder
and every per-issue button (Fix / Ignore / Reopen / pause / delete / severity) were deleted.

### `timesSeen` is a FLOOR, and it is most wrong for the issue you care about

The capture path carries a storm guard — `OnLogMessage` drops an entry outright once the worker
queue is full (`Queue.Count >= MaxQueuedEntries`) — so `TimesSeen` counts what got *through*, not
what happened. That is the right trade for the ledger's job (dedupe makes drops harmless: one
surviving entry per signature still files the issue), and it has one consequence worth stating
because it inverts the obvious reading:

> **A signature that is storming is the signature whose count is most suppressed.** It saturates
> the queue, so most of its own occurrences are the ones dropped — while a once-per-session error
> beside it is captured every single time.

So **do not rank by `timesSeen` when hunting a rate problem.** Measured on a real export: a
per-frame `MissingReferenceException` out of `MiniGameHUD.Update` — running at roughly 200/s and
visibly eating the frame rate — read **7**, beneath a once-per-domain-reload editor import error
that read **15**. The ledger named the offender correctly and ranked it fifteenth.

Rank by **CALL SITE** instead. Only an unbounded producer can make a storm, and the ledger already
tells you which one a signature is: read its `stack` and ask whether the frame it throws from is an
`Update`, a `LateUpdate`, a `FixedUpdate`, or a per-contact/per-prism dispatch. Everything else —
a scene load, a join failure, an import — is bounded by an event the player has to cause, and
cannot produce the symptom however large its count. For the live rate, use
[`ErrorStormReporter`](#error-storms--errorstormreporter), which is the thing that *can* count:
it aggregates by the same `BugSignature` with no drop guard and prints the ranked window.

One more shape to expect in an export: **a warn-once message whose text carries a varying number
files a NEW issue every session.** `PrismClockDiagnostics.WarnNoRenderEntity` keys its own
suppression on a constant `reasonKey` (correct — one console line per session) but interpolates a
live entity count into the text, and the signature is over the TEXT, so a single well-behaved
diagnostic appeared three times under three ids. Three low-count issues that are one issue is the
tell.

### The store — why files, why there, and why two of them

One small JSON file per issue, at the **project root**, in a split store:

```
BugLedger/local/issues/    ← gitignored. The LIVE store: every write the ledger ever makes.
BugLedger/local/resolved/  ← gitignored. Closed issues (archive; doubles as the tombstone set).
BugLedger/shared/issues/   ← tracked. The PUBLISHED set — written only during a Commit & Push.
```

- outside `Assets/` → Unity never imports it, no `.meta` churn, invisible to the asset pipeline;
- **git never sees the ledger working** → auto-capture, occurrence updates, fixes, validation and
  resolution all land in the gitignored `local/`; `git status` stays clean however hard the
  ledger is used. Issues leave the machine only through **Send to Claude**, onto the sender's
  own `bugledger/<user>` branch (never the branch they are working on);
- **merge-friendly** → different bugs are different files (no conflicts possible); one field per
  line in a stable order (a diff is exactly the fields that changed); a reviewer only sees the
  issues a push actually published;
- **cross-machine deduped** → an auto issue's id derives from its error signature, so the same
  bug lands in the SAME file on every machine;
- **synced down** → teammates' published issues import from `shared/` into your local store on
  load/refresh, unless you already have them live or tombstoned (resolved/deleted) — a bug you
  closed cannot resurrect off a teammate's still-shared copy.

Serialization is hand-rolled both ways (`BugLedgerIssue`): the capture path runs on a background
worker where `JsonUtility` is unsafe, and the parser tolerates unknown keys, missing keys and
garbage files (an unreadable file is skipped, never fatal). Store contract for teammates:
`BugLedger/README.md`.

### Signatures — the identity of a bug

`BugSignature` (**runtime-safe**, `Assets/_Scripts/Utility/`, `CosmicShore.Utility`) turns an
error into a deterministic fingerprint:

```
E-<hash10> = MD5( LogType | normalized message | normalized top user frame )
T-<hash10> = MD5( "Tool" | tool name | normalized finding title )
```

Normalization collapses digit runs (`retry 3` → `retry #`), hex runs (`0xDEADBEEF` → `0x#`), and
cuts machine-local absolute paths back to `Assets/…` in BOTH stack-frame formats (mono-style
`" in <path>:line"` and unity-style `"(at <path>:line)"`). Volatile parts vanish; the bug's
identity survives. Pinned by `BugSignatureTests` (edit mode) — including the cross-OS frame case,
because the first implementation failed it.

It lives in the runtime assembly ON PURPOSE: the planned in-game reporter will hash device-side
errors with the same code and write them into UGS player data, so device hits can merge into the
same ledger issues. Keep it a pure function — no editor types, no statics with lifecycle.

### How issues get filed

| Route | Id | How |
|---|---|---|
| **Auto-capture** | `E-…` | Every distinct error/exception/assert signature files itself, once — captured via `logMessageReceivedThreaded` into a background worker (the log path never blocks on file IO). A thousand repeats update one issue. Errors raised inside a Test Runner test are skipped (their stack carries NUnit / TestRunner frames): the Test Runner already judges them, and an expected one is declared with `LogAssert.Expect`. Errors no change to the game can fix are skipped too (`BugLedgerNoise`, 2026-12-01): this computer's video codec, Unity describing the editor's state, the Android device tool or a dead Rider folder, and anything raised through the unity CLI's bridge or `eval`. A rule goes there only when the message can never be a game bug; `BugLedgerNoiseTests` holds the cases. After a script recompile during Play it files nothing until edit mode is back (the reload wipes unserialized state and the rest of the run is a cascade). |
| **Custom** | `C-…` | For anything auto-capture cannot see ("the quest screen is empty"): filed on the Team Bug Board artifact (no Unity needed) and imported by the daily sweep with `bug_ledger.py file`. |
| **Tool findings** | `T-…` | `BugLedger.ReportFromTool` / `ReportToolFindings` — auditors and validators file their failures as tracked issues. The crash detector's File Bug button uses the same route. |

Auto-capture guard rails: own `[BugLedger]`/`[CrashDetector]` console lines are excluded, a
bounded queue absorbs storms (dedupe makes drops harmless), an **auto-issue cap** stops a runaway
error generator from minting files (it counts open issues seen in the last 30 days; counting every
issue ever filed stopped a months-old ledger filing anything new), and occurrence updates are throttled to **one file write per
issue per editor session** — so a published issue doesn't flip to pending-MOD on every single
occurrence.

### The lifecycle

```
            auto / custom / tool
                    │
                    ▼
                 ┌──────┐ fix (in HEAD)   ┌────────────┐   clean-session quota met
      ┌────────► │ OPEN │ ──────────────► │ VALIDATING │ ─────────────────────────► resolved
      │          └──────┘                 └────────────┘                            (archived,
      │              │                      │       │                               removed from
      │            Ignore                 pause   error recurs                      the live ledger)
      │              ▼                    (frozen)  │
      │          ┌─────────┐                        │  ← reopened as a REGRESSION,
      │          │ IGNORED │                        │    console warning, count++
      │          └─────────┘                        │
      └─────────────────────────────────────────────┘
```

- **Marked fixed by whoever fixed it** — in practice a Claude session, `bug_ledger.py mark-fixed`,
  which writes VALIDATING plus the fix commit onto the sender's `bugledger/<user>` branch. The
  editor adopts it only once that commit is in its HEAD (§ "Send to Claude").
- **Compile errors close themselves.** An open `error CSnnnn:` issue is resolved at the first editor
  load where the scripts compiled clean (`EditorUtility.scriptCompilationFailed` false): Unity loads no
  new scripts while a compile error stands, so the load is the compiler's proof. A half-finished pull
  or a branch switch had left 61 of them open across the shared ledgers. One that comes back is filed
  again.
- **Validation evidence** is scope-matched, and only counts while auto-capture is ON (a clean
  session proves nothing while nothing listens):
  - `PlayMode` issues: each play run ≥ the minimum length where the signature stays silent
    counts one clean session (a bounded queue drain runs before the verdict so an in-flight
    error can't be miscounted);
  - `EditMode` issues: an editor span ≥ the minimum length, credited at clean quit and at each
    script reload (a shorter span runs on into the next one; a credited span starts a new one, so
    an error the reload itself raises lands in the new span and reopens the fix);
  - `Tool` issues: **the tool that filed it is the validator** — a FULL clean re-run of that tool
    resolves its validating findings (quota 1: a deterministic re-run is stronger evidence than
    any number of play sessions). Partial sweeps must not call `ReportToolFindings`.
- At the issue's own `cleanSessionsRequired` (stamped at creation, so the policy is deterministic
  per issue) it is **resolved**: removed from the live store, stamped (`state: resolved`,
  `resolvedUtc`, `resolution`) into **`BugLedger/local/resolved/`** (pruned to a cap), and one
  console line says so. The stamp is unconditional — it is also the TOMBSTONE that keeps the
  sync-down from re-importing a shared copy, which is why deleting an issue writes one too. A
  closed issue simply drops out of the next send, so it disappears from the sender's branch.
- **A recurrence while validating reopens the issue as a regression** — the loudest thing the
  ledger says, because a fix that didn't fix is its whole reason to exist.
- The `Ignore`, `Pause`, `Reopen`, `ResolveNow`, `Delete` and `SetSeverity` calls remain in
  `BugLedger`'s API for tools and Claude; no person is asked to drive them.

### Send to Claude — automatic, then a confirmation

`BugHuntAutoSend` (editor, `[InitializeOnLoad]`). When a play test ends and it logged a red error
Claude does not have yet (an OPEN issue seen this run whose `id:regressions` fingerprint was never
sent), or made a new performance capture (`PerfAutoCapture`), AI training record or multiplayer
log, it **sends at once, with no question** (Yash, 2026-10-16: "make send to Claude automatic too, no
question"; it was a Send / Not now dialog until then), logs one console line saying what went, and shows a
small **confirmation** (no question) that opens into the **Project Record**: see the next section. The
fingerprints are recorded (`BugLedgerSettings.SentFingerprints`), so the same error is never sent
twice; only a new error, or one that came BACK after a fix (its regression count moved), sends again.

**Send** (`BugLedgerSender`, background thread) pushes this machine's whole live ledger to its own
branch, **`bugledger/<user>`**, containing only `BugLedger/shared/`:

- `issues/<id>.bug.json` — every live issue (a closed one simply drops out);
- `reports/<user>/<redlog|crash|perf>/<file>` — new redlog sessions (`Logs/RedConsole/`), crash
  reports (`Logs/CrashDetector/`) and DiagnosticsHUD JSONs (`Documents/CosmicShore Diagnostics/`),
  ≤ 14 days old, ≤ 512 KB, ≤ 12 per send (`BugHuntReports`).

**Old reports are retired** (Yash, 2026-12-12: "keep deleting old test reports, once we secure improved results").
Every send drops DIAGNOSTICS (perf, load, net, crash, redlog) from the branch when they are older than 14 days or past
the newest two of their series (the same report of the same scene, the name without its stamp and load hash). Their
result already lives elsewhere: capture numbers as `perf_hunt.py` baselines, errors as ledger issues. After the send,
this machine's report files older than 14 days are deleted. Flights and fun cards are never retired from the branch:
the AI learns from every flight (`learn_from_flights.py`) and fun cards are loop sign-offs. Locally they go only once
the branch holds them. The rule is `BugHuntReportRetention` (tests: `BugHuntReportRetentionTests`).
- `reports/<user>/net/<file>` — multiplayer test logs (`Logs/NetSessions/`, one per player; see
  "Multiplayer test logs" below).
- `reports/<user>/ledger/validation.log` — the **validation trail** (`BugLedger/local/validation.log`,
  ≤ 64 KB, replaced on every send): one line per editor load, fix taken (or waiting for a pull),
  play run judged (its length, which fixes it counted and what fired) and regression. It answers
  "why is this fix still at 0 of 2?" from the branch. Added 2026-10-16 after every fix on
  `bugledger/yskha` sat at 0 of 2 through a day of play although the counting passes every
  simulation off-editor.

**Progress goes back without a question.** A play run that counted toward a fix but logged nothing
new sends the issues and the trail (no report files) in the background, so a fix's k of n, or its
closing, reaches the branch without waiting for the next error. And a play run is judged at
`EnteredEditMode` too when the `ExitingPlayMode` call never arrived: Unity stops calling
`playModeStateChanged` handlers at the first one that throws, so another tool can starve the ledger's.

It never touches the person's work: blobs go straight into the object store (`hash-object -w`), the
tree is built in a THROWAWAY index (`GIT_INDEX_FILE` under `Library/`), the commit is
`commit-tree`d onto the branch's last commit and pushed to `refs/heads/bugledger/<user>`. Their
working tree, staged changes and current branch are never read or written, so there is nothing to
pull first and nothing to conflict; a send whose tree equals the branch's pushes nothing; a push
rejected because Claude pushed in between retries once from a fresh fetch. (The command sequence
was replayed against a throwaway repo on 2026-10-15: first send creates the branch, the second
appends a report and replaces the issue, an unchanged third pushes nothing, the user's HEAD and
staged change untouched.)

**Fixes come back the same way.** `bug_ledger.py mark-fixed <id> --note … [--commit <sha>]` (default
HEAD; push the fix first) rewrites the issue as VALIDATING with `fixCommit` on every
`origin/bugledger/*` branch that carries it — same throwaway-index technique, held by
`--self-test` with a negative control. The editor syncs when it opens, then after a script reload
once this checkout's HEAD has moved (a pull) or `BugLedgerSettings.FixSyncMinutes` (default 15)
have passed, and before every send (until 2026-12-28 it synced after every reload, which started
git on each compile). It adopts
the fix (`BugLedger.AdoptPublishedFix`) **only once `fixCommit` is in its HEAD** — play runs on code
without the fix must never credit it. Until then a send keeps Claude's claim on the branch instead
of overwriting it. Then the lifecycle above runs unseen: clean play runs close it, a recurrence
reopens it and the next play test asks again.

**Claude's side** is the `/bug-ledger` skill over `Tools/Build/bug_ledger.py` (`collect` reads every
`origin/*` branch, `bugledger/*` included; `show`, `mark-fixed`, `file`). "Is it fixed?" is answered
from the sender's branch: open / fixed in `<sha>` (pull it) / validating k of n / gone (closed) /
reopened. A daily scheduled sweep does the same unattended and mirrors the result into the **Team
Bug Board** artifact (https://claude.ai/artifact/5zNw9wDjMrxvZVjGD7KBno), where anyone can read it
and file a bug without Unity.

**Stack excerpts skip the logging plumbing.** With Unity's native trace format an error's first ~10
frames are the stack walker, `DebugLogHandler`, `Logger` and `BenignLobbyLogFilter`; the excerpt now
drops those and the native address prefix, so its first line is the code that logged. (The first
shared "Rpc methods can only be invoked after starting the NetworkManager!" arrived with nothing
but plumbing, so its sender could not be found.)
Native frames with no managed method (Windows, mono, a plugin DLL) count as plumbing too. When ten
SDK frames fill the excerpt before any `CosmicShore.` frame, the excerpt drops SDK frames to fit and
ends with `...` and our first three frames (still under the 1,500-character cap the board keeps).
An issue's stack is kept from its first sighting, except that one which names none of our frames
is replaced by the first later excerpt that does, so issues filed by an older ledger fill in once
their reporter pulls.

**Older path, still read:** issues published before this into a branch's working-tree
`BugLedger/shared/issues/` are still imported at load and still read by `collect`.

### The after-play confirmation and the Project Record

`BugHuntSendConfirmation` (editor window) and `ProjectRecord` (its data). Yash, 2026-10-17: "bring the pop-up back as a
confirmation only, with no question ... minimized ... you can expand it ... performance, network, flights, errors ... a
project diagnosis history ... Ys-bleeding-edge and bleeding-edge as a performance info". It replaced nothing: the send
still happens by itself; this only says what happened.

- **Small (after every send).** A small floating window: a pill (SENDING, SENT, UP TO DATE, NOT SENT, from
  `BugLedgerSender.LastOutcome`), what went (the same summary as the console line), where it went
  (`bugledger/<user>`), and two buttons, **Project record ▸** and **Close**. It closes by itself 20 s after the send
  ends unless it is expanded or the pointer is over it. A run with nothing new sends nothing and shows nothing.
- **Expanded: the Project Record.** Five tabs, each starting with one line on what that data is for:
  - **Overview**: one block per branch on the performance path (gates, regressions, the Amoebius verdict, captures
    still owed, the first next steps), then your last five sends and how many files of each kind are on your branch.
  - **Performance**: per branch, its regressions, Amoebius verdicts, latest captures (who, scene, CPU, GC, verdict),
    next steps and open performance tasks; then your performance files.
  - **Network** and **AI flights**: what they are for, and your files on your branch, newest first.
  - **Errors**: this machine's ledger (open / validating / ignored, the open titles), then the team's console bugs as
    each branch's status reports them, then your error logs.
- **Where the numbers come from.** Each branch's own `Docs/perf/status.json` (written by `Tools/Build/perf_hunt.py`'s
  sweep and status runs, daily and in every performance session), fetched as `origin/<branch>`. The branch list and
  each branch's role are `branchFlow` in that file (`BRANCH_FLOW` in `perf_hunt.py`): **Ys-bleeding-edge first**,
  where the performance work lands (Yash), then **bleeding-edge**. Your sends come from `origin/bugledger/<user>`.
  bleeding-edge's copy is kept current by the daily check (`.github/workflows/perf-daily.yml`, job `publish`), which
  commits its status there every day; if branch protection refuses the bot, it publishes to the `perf-status` branch
  (`<branch>/status.json`) instead and the record reads whichever copy is newer.
  Everything is fetched and read on a background thread; the working tree, index and current branch are never
  touched. **Refresh from GitHub** fetches again.
- **Any time:** **FrogletTools > Diagnostics > Project Record** opens the expanded record without a send.

### Multiplayer test logs — collected by themselves (Unity and Amoebius)

Yash, 2026-10-15: *"auto collect the logs whenever we test the game, just like bug hunt and
performance"*. Nobody pastes a console after a multiplayer test any more. Every player writes its
own log when it stops, the after-play question sends them all, and Claude lines them up into one
timeline.

**What a log is.** One JSON file per player per test, schema `cosmicshore.nettestlog.v1`:
`net_<utc>_<peer>.json` holding that player's `NetSessionRecord` (role, UGS counters, verdict, the
lifecycle timeline: start, signedIn, party, clientApproved, clientLeft, leaverToAI, refused,
bounce...) plus its console (every line, the first game stack frame of each warning/error; the
oldest lines go first if the file would pass 450 KB, and `dropped` counts them).

**Unity (MPPM).** `NetTestLogs` (editor, `[InitializeOnLoad]`) keeps the console from Play start and,
at Play stop, writes the file **if this was a multiplayer test**: always in an MPPM virtual player;
in the main editor when its record shows ANOTHER player (role client/spectator, a client approved
other than its own client 0, a client left, a leaver handed to the AI, a join refused or bounced, a
party joined) or a virtual player's editor is running. A guest's record approves nobody, so its role
is also sampled every 2 s during Play: a client role seen at any point counts. Solo online play (the
presence lobby only) writes nothing. **One Play is one session**: the project enters Play without a
domain reload, so `NetTestLogs` resets the recorder's timeline and `UgsRequestTelemetry` when Play
starts. Before 2026-10-16 a file carried every earlier Play's events and totals.
Virtual players run from `Library/VP/<id>/`, so they write into the MAIN project's
`Logs/NetSessions/` (peer = the MPPM tag, e.g. `p2`, else `vp-<id>`); the main editor's file is
`main`. The main editor waits 4 s for the virtual players' files, then sends them with no
question (one console line names the players). The virtual players never send. The send
is the same `BugLedgerSender` as above: the files go to `reports/<user>/net/` on `bugledger/<user>`.

**Amoebius (START ONLINE, + PLAYER 2).** The launcher passes `COSMIC_SHORE_NET_LOG_DIR`
(`<Amoebius data>/netlogs`) and `COSMIC_SHORE_NET_PEER` (`main`, `p2`) to online games; each game
writes the same file when it closes (`Port/src/CosmicShore.Player/NetTestLog.cs`, format in
`Port/src/Shared/NetTestLogFormat.cs`, `engine: "amoebius"`). Player 2 always writes; `main` by the
same evidence rule. When the last player has closed, a notification asks *"Send this online test's
logs to Claude?"*. **SEND TO CLAUDE** (`NetLogSender`) adds them to the same `bugledger/<user>`
branch and folder with the same throwaway-index technique. It keeps every other file on the branch
(the Unity editor's issues and reports) and never sends a log the branch already has. **CLOSE P2**
closes player 2's window first so it writes its log (it is only killed if it does not close within
5 s). Closing a player some other way also writes its log; a killed process writes nothing.

**Claude's side:** `python3 Tools/Build/net_logs.py collect` lists every test found on every
`origin/*` branch (`bugledger/*` included). Files from the same user and engine within 2 minutes of
each other are one test, and so is another user's file whose Play overlapped them: a test between
two machines, shown as `<user>/<peer>`. The record's `429s` also shows the console's count of
rate-limit warnings when the two differ. A pre-fix file holding earlier Plays is marked "carried
over" and cut to its own Play's events. `show <n|id>` prints each player's summary
(role, CLEAN/DIRTY, errors, warnings, lobby reads, 429s, events) and ONE merged wall-clock
timeline: lifecycle events plus warnings and errors (`--lines` adds every log line). `--dir PATH`
reads a local folder instead (`Logs/NetSessions`, or Amoebius's `netlogs`); `--self-test` holds the
reader. Read with the `/bug-ledger` skill's "Multiplayer test logs" section.

### The Bug Hunt & Performance badge — the one indicator

The after-play question above is the only dialog. Beside it there is ONE passive indicator (Yash, 2026-10-15: "no
extra UIs in our editor ... at the start of each Unity editor, a small indicator which says the bug hunt and
performance report, with few options to do the most basic necessary steps"). `BugHuntPerfBadge` draws a small card in
the bottom-left corner of every Scene view. It opens expanded once per editor start and folds to a one-line pill
(`–`); `×` hides it until the next start. It never opens a dialog and runs nothing slow.

- **Bugs:** the ledger's open count and how many fixed issues your next play runs are still checking.
- **Perf:** the gates, the regressions and the scenarios still owed a Release capture, read from
  `Docs/perf/status.json` (written by every `perf_hunt.py sweep`), the age of that status, and the first next step.
- **Buttons, each shown only when it applies:** **Send to Claude** (open errors exist; the same `BugLedgerSender`
  push as the after-play question) and **Release** (Code Optimization is Debug, so a capture would not count).
- **No Capture button** (Yash, 2026-10-15: "captures should happen automatic"). `PerfAutoCapture` runs
  `capture <label> 15` by itself in Play, once per scene per session, after the scene's time from the status file
  (S2 8 min, Skim Race 90 s, S5 2 min; any other gameplay scene 90 s under its own name). A scene whose time is
  over 4 minutes (today only S2) also gets early captures at 1 and 4 minutes, labelled `S2-1min` and `S2-4min`, so a
  shorter play test still sends data (Yash, 2026-10-18; the 1-minute one 2026-12-03); the sweep keeps their baselines
  apart from S2's. The times live in `PerfCaptureSchedule`, shared with a development build's own auto-capture
  (`PlayerPerfAutoCapture`, 2026-12-03): a development build records each scene the same way with labels ending
  `-build` (the lava lamp as S2 at 1, 4 and 8 minutes; no Profiler hierarchy in a build), into the same
  `Documents/CosmicShore Diagnostics` folder, where the editor's next after-play send carries them; the launch argument
  `-noperfcapture` turns it off for one run (a timed bench). Every record names the local pilot's **vessel** and the
  **commit** it ran on (`RunEnvironment`), because the same lava lamp runs 118 fps with the Squirrel and 83 with the
  Meerkat. **`py Tools/Build/perf_hunt.py trend [--scene Menu_Main]`** reads them and puts each record against the one
  before it of the same kind (scene, label, vessel, editor or build, Debug or Release, GPU), Debug ones included, with
  the frame work against the 10 ms 100 fps allows; `--shared` adds every `bugledger/<user>` branch. It skips a paused editor and
  the boot scenes. **In Debug code optimization it writes a light record instead of standing down** (Yash,
  2026-12-01): `diag <label>-debug 15`, which is the frame statistics, the per-system timings, the stuck frames and
  the machine block below, with no Profiler recording and no renderer census. The sweep never compares a Debug
  record with a baseline (its label and its `codeOptimization` both keep it apart); it is there so an editor left in
  Debug still says what its stuck frames were made of. Before this an editor in Debug sent nothing: one
  collaborator's branch held 498 load reports and no capture. While playing, the badge shows its countdown. A new capture
  then goes to Claude by itself after Play. It costs one short hitch per scene (a 180-frame Profiler recording and a
  renderer census). Turn it off on one machine with the EditorPrefs key `CosmicShore.PerfAutoCapture.Off`.

It replaced the Capture Performance window. Every other question (what regressed, what to test, what to fix next) is
answered in Claude: the `.claude/hooks/health_status.py` hook hands any session that is asked the same status file
(`python3 Tools/Build/perf_hunt.py status`).

### The test-purpose picker: what is this play test for? (2026-12-04)

Yash's idea, designed on the "Test purpose picker" artifact and confirmed before it was built. On the Play press a
small window asks **what are you testing?** (`Editor/Diagnostics/TestPurposePicker.cs`). Keys 1-6 pick, Enter plays
(Enter alone repeats the last choice), Esc cancels Play.

| Choice | Log channels for the run | Opens at Play | Release |
|---|---|---|---|
| Multiplayer | + Party, NetworkFlow, ArcadeMatch, Boot | the multiplayer overlay (Ctrl+Shift+M) | optional |
| Performance | none (every channel off: logging costs frames) | nothing | ticked |
| Game modes | + ArcadeMatch, ArcadeLaunch, MenuUI | nothing | optional |
| Vessels | + VesselTelemetry, Input and the vessel ability channels | nothing | optional |
| AIs | + AITraining, VesselTelemetry | the AI Diagnose panel (F2) when a scene has one | optional |
| Just playing | as the Logging window has them | nothing | optional |

- **The channels** are the same switches as FrogletTools > Toolbox > Logging. The window's own setting is kept and
  put back when Play stops.
- **The choices** are editable: Create > Froglet > Test Purpose Profiles makes an asset whose rows replace the
  built-in ones (`TestPurposeProfilesSO`).
- **Release** ticked in a Debug editor cancels the press, switches Code Optimization to Release (a recompile, never
  during Play) and starts Play by itself when it ends. The editor stays in Release.
- **The label.** The run's multiplayer test log starts with `testPurpose <tag>`, and `net_logs.py show` prints
  `for <tag>` on each player's line. Perf captures (`RunEnvironment.testPurpose`) and fun cards carry the same tag.
- **Never asked:** batch mode, and a launcher's AI-test Play (`AiTestSession`); both are left untouched. An MPPM
  virtual player, an unfocused editor (a script pressed Play) and "Ask every Play" off reuse the last choice.
- **Changing it without asking:** the Bug Hunt badge shows a "Test" line and a "Change test" button, or use
  FrogletTools > Diagnostics > Test Purpose Picker.
- The recorders that already run on every Play (the send, the perf auto-capture, the net test log, the flight records,
  the fun card) do not depend on the choice.

### The machine block: is it the system or the game? (2026-12-01)

Every `diag` report (and so every capture, and the Debug record) now says what the computer was doing during the
run and what each stuck frame was made of, so "it stutters on my PC and not on yours" is answered from the file.

- **`machine`** (`MachineState`, read by `MachineStateSampler` when the run starts and after its last frame, outside
  the measured frames; Windows only, `available: false` elsewhere): `systemCpuPct` (all cores), `processCpuPct` and
  `otherCpuPct` (100 = one logical core), `processRamMB`, `freePhysicalMB` / `totalPhysicalMB`, `freeCommitMB` /
  `totalCommitMB`, `memoryLoadPct`, `cpuMhz` / `cpuMaxMhz` / `cpuSpeedPct`, `powerPlan`, `onBattery`,
  `batterySaver`, `displayHz`, `displayCount`, `busiestOthers` (five names with CPU and RAM), and
  `dynamicAssembliesLoaded` with `lastDynamicAssembly` (assemblies loaded from memory during the run: nothing in the
  game does that, code compiled into a playing editor does).
- **`machineSuspects`**: the plain-language list of what on the machine could explain a slow or stuck frame (free
  RAM under 1 GB, free commit under 2 GB, CPU under 70% of its rated speed, battery, every core busy, other
  processes using a whole core or more, code compiled into the editor). Empty means nothing outside the game stood
  out. The `.txt` twin prints it as `machine verdict:`.
- **Each entry of `spikes`** gains `playerLoopMs` (the game), `editorLoopMs` (the editor's own loop: its windows,
  its tools, a CLI call), `gcMs`, `unaccountedMs` (neither loop) and `held`: `game`, `editor`, `outside` or `mixed`,
  whichever holds half the frame or more. The two clocks do not line up to the frame, so each loop time is the
  largest of the frame before, the frame itself and the frame after.
- `Tools/Build/perf_capture_report.py` prints the suspects and the frames held outside the game as `WARN` lines.

Reading it: `held: game` with an empty `machineSuspects` is the game. `held: editor` is something driving or
drawing the editor (a session's `eval` is a 1.2 to 1.6 s frame with 30 to 80 ms of game loop in it; whether its
time shows as editor loop or as unaccounted is not confirmed yet). `held: outside` with low free RAM, a
throttled CPU or a busy other process is the system. Not recorded: hard page faults a second, script reloads and
asset refreshes during Play, and the machine's state at the moment of each stuck frame (the block is the run's
average). The numbers were checked against Windows' own on 2026-12-01 by compiling `MachineState.cs` by itself.

### Honest limits

- A clean session only proves the code paths that session exercised. Two clean sessions of menu
  idling do not validate a SkimRace bug — the quota and minimum lengths reduce, not remove, this;
  pause validation on an issue you know needs a targeted repro.
- Signature normalization is best-effort: bare GUID-ish tokens without `0x` survive partially, so
  a message embedding raw GUIDs can split one bug across ids. The frame half usually holds the
  identity anyway.
- Two machines PUBLISHING the same auto-filed signature before either pushes is the one add/add
  conflict possible in `shared/`; either side can be kept (durable fields agree, counters are
  advisory). Day-to-day capture can never conflict — it never leaves `local/`.
- Tombstones are pruned past a cap (oldest first), so an issue resolved ages ago whose shared
  copy was never staged for removal could eventually re-import. Stage your DELs.
- "Not from the flow" failures that never log an error are invisible to auto-capture by
  definition — that is what custom bugs and `ReportFromTool` are for. The cheapest way to make a
  silent failure trackable is to make the system log a real error.

### For tool authors

```csharp
// One finding (deduped — same tool+title = same issue on every run/machine):
BugLedger.ReportFromTool("My Auditor", $"{prefab.name}: thing is broken", details);

// A FULL run's findings — files/refreshes each, and auto-resolves the validating
// findings this run no longer reports:
BugLedger.ReportToolFindings("My Auditor", findings);
```

Reference integration: `VesselSkimmerAudit` — collects findings during the sweep, offers filing
via one dialog when faults exist (committable data is the human's call), and credits silently on
a clean run. Copy that shape.

### In-editor verification (5 minutes)

1. **Crash tab ▸ Test Error** → the entry appears in the session journal (Open Journal).
2. Kill the editor from the OS while it runs → relaunch → red verdict card + a `Crash-*.log`
   containing the journal and Unity's log tail.
3. **Send to Claude**: in Play, run `Debug.LogError("bugledger test")` from any script (or hit a real
   error), stop Play → the dialog lists it → Send. Within seconds the console says `Sent to Claude`
   and `origin/bugledger/<you>` has `BugLedger/shared/issues/E-….bug.json`. `git status` is
   unchanged and you are still on your branch.
4. Play and stop again with the same error → **no** dialog (already sent).
5. A Claude session runs `bug_ledger.py mark-fixed <id> --note test`; pull the fix commit; restart
   the editor → the console says `Fix received`, and two clean play runs close the issue (it drops
   off your branch at the next send).

## Files

| Role | Path |
|---|---|
| Crash monitor (watchdog, `[InitializeOnLoad]`) | `Assets/_Scripts/Editor/Diagnostics/CrashDetectorMonitor.cs` |
| Crash settings (`ScriptableSingleton`) | `Assets/_Scripts/Editor/Diagnostics/CrashDetectorSettings.cs` |
| Ledger core (capture, store, validation, tool findings) | `Assets/_Scripts/Editor/Diagnostics/BugLedger.cs` |
| Issue model + hand-rolled JSON | `Assets/_Scripts/Editor/Diagnostics/BugLedgerIssue.cs` |
| Ledger settings (`ScriptableSingleton`) | `Assets/_Scripts/Editor/Diagnostics/BugLedgerSettings.cs` |
| Agent side of the ledger (list / show / mark-fixed / collect / file) | `Tools/Build/bug_ledger.py` + `.claude/skills/bug-ledger/SKILL.md` |
| The automatic after-play send (no question since 2026-10-16) | `Assets/_Scripts/Editor/Diagnostics/BugHuntAutoSend.cs` |
| The after-play confirmation and the Project Record (FrogletTools > Diagnostics > Project Record) | `Assets/_Scripts/Editor/Diagnostics/BugHuntSendConfirmation.cs`, `ProjectRecord.cs` |
| The one indicator: the Scene view's Bug Hunt & Performance badge (reads `Docs/perf/status.json`) | `Assets/_Scripts/Editor/Diagnostics/BugHuntPerfBadge.cs` |
| Sender to `bugledger/<user>` + fix pickup (throwaway index, off-thread) | `Assets/_Scripts/Editor/Diagnostics/BugLedgerSender.cs` |
| Report files that ride along (redlog / crash / perf) | `Assets/_Scripts/Editor/Diagnostics/BugHuntReports.cs` |
| Team Bug Board (artifact page source) | `Docs/BugHunt/TeamBugBoard.html` → https://claude.ai/artifact/5zNw9wDjMrxvZVjGD7KBno |
| Compile-timing recorder (`[InitializeOnLoad]`, opt-in) | `Assets/_Scripts/Editor/Diagnostics/CompileTimingMonitor.cs` |
| The window (Crash Detector + Compile Timing tabs) | `Assets/_Scripts/Editor/Diagnostics/DiagnosticsWindow.cs` |
| On-screen UI report (reader, play mode only) | `Assets/_Scripts/Editor/Diagnostics/OnScreenUIReport.cs` |
| Live-store gitignore (committed, self-healed by the tool) | `BugLedger/.gitignore` |
| Shared signature core (**runtime-safe**) | `Assets/_Scripts/Utility/Foundation/BugSignature.cs` |
| Signature determinism tests (edit mode) | `Assets/_Scripts/Tests/Editor/BugSignatureTests.cs` |
| Committed store contract | `BugLedger/README.md` (project root) |
| Crash logs / reports (machine-local) | `Logs/CrashDetector/` (gitignored) |

Every Diagnostics card on the Froglet Master Tool carries a **DOCS chip** linking straight to
this page on GitHub (`FrogletDocLinks`); the window's **Docs** button does the same.
