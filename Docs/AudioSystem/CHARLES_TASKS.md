# FMOD tasks for Charles (audio owner)

Everything here is authored in **FMOD Studio** (`Cosmic Shore/Cosmic Shore.fspro`) or in the FMOD
inspector fields in Unity — no C# involved. Engineering deliberately did not touch the FMOD project.
Context for each item: `FMOD_AUDIT.md` in this folder. Ordered by impact.

## C0 — Replace the placeholders, in list order (new, 2026-11-16)

Every empty vessel slot (and the race-mode, menu and payload slots beside them) now plays a recycled,
already-banked event, so nothing the player does is silent (Garrett, 2026-11-16). Each one is listed
with the event that replaces it in **[`PLACEHOLDERS.md`](PLACEHOLDERS.md)**, ranked P1 (engines,
primary fire, the race gates) to P4. To replace one, author the event at its target path in FMOD Studio,
build the banks, commit; then `python3 Tools/Build/sound_placeholders.py --promote` moves the slots onto
it. No Unity inspector work. C4 and the four C9 sounds below are part of that list now.

## C1 — Route the buses through the VCAs (unblocks the one-place volume model)

Both VCAs exist (`vca:/Music`, `vca:/SFX`) but are assigned to **no bus**. Assign:

- `Music` group bus → `Music` VCA
- `SFX` group bus → `SFX` VCA

Every event already routes to one of those two buses (checked: 66 events → SFX, `Music` → Music).
Rebuild banks. Then tell engineering: flipping `AudioSystem.driveFmodVcas` makes the in-game
sliders control **everything** — including the `StudioEventEmitter` loops on fauna and crystals that
ignore the slider today — with the slider applied exactly once.

## C2 — `Boost Activate` has a loop region but is fired as a one-shot

`event:/SFX/Oneshots/Gameplay sfx/Boost Activate` loops. The code refuses to fire a looping event
fire-and-forget (it leaked one immortal instance per boost — see `Docs/archive/PERFORMANCE_LOG_2026.md §0.4`),
so **boost is silent** and logs one error per session. Either remove the loop region (a sting), or
tell engineering it is meant to be a sustained bed and it gets an owned start/stop instance like the
drift.

## C3 — Wire the three empty `AudioSystem` slots (Unity inspector, Bootstrap scene)

`AudioSystem` (Bootstrap scene, AudioSystem prefab instance) has three unwired categories that each
log a warning the first time they fire: `driftStartEvent`, `driftEndEvent` (probably intentionally
empty — the Squirrel's drift is `DriftAudioController`; wire them only if the other vessels should
get a generic drift sting) and **`creatureBlockHitEvent`** (a creature eating a non-flora prism —
currently silent; this one wants a sound).

## C4 — Squirrel proximity boost: a one-shot used as a loop

`Squirrel.prefab ▸ ProximityBoostAudioController`: `boostTickEvent` AND `boostLoopEvent` both point
at `…/Gameplay sfx/Skim` (a one-shot). The loop slot expects a looping event with a 0..1
`Boost Amount` parameter (continuous "speed surge" layer). Author one, or clear `boostLoopEvent` so
each skim plays once.

**2026-11-16:** cleared on the Squirrel, Goby and Thresher (the tick keeps playing). The loop is P1 in
`PLACEHOLDERS.md` as `event:/SFX/Vessels/Shared/Proximity boost`; no banked loop takes `Boost Amount`,
so it has no placeholder.

## C5 — Max-instance / voice-stealing limits on the creature loops

Fauna loops (`Mass shark`, `Mass Tadpole`, `Mass brittle star`, the Charge/Space/Time tadpoles) are
one instance per creature; Wildlife Liberation runs ~500–1,200 creatures. Engineering enabled
`StopEventsOutsideMaxDistance` so only creatures inside each event's **max distance** hold a voice —
so please **check every loop's 3D max distance is deliberate** (a huge max distance defeats it),
and set a per-event **Max Instances** with stealing = Oldest/Quietest on each loop.

## C6 — Real channel count for desktop builds (FMOD ▸ Edit Settings ▸ Platform)

Play-in-Editor is set to 1024 virtual / 256 real channels; the **default platform (i.e. builds)
inherits FMOD's default 32 real channels**, so the editor mix and the build mix differ. Set the
desktop platform's Real Channel Count explicitly (128 is a reasonable start) so what you mix in the
editor is what ships.

## C7 — `CrystalTime.prefab` emitters

Two `StudioEventEmitter`s both playing `Creature colide`: one on **Trigger Enter** (fires for every
collider that enters the crystal — skimmers, prisms, fauna) and one on **Object Destroy**. Confirm
that is the intent; the trigger-enter one is a likely source of untuned bursts.

## C9 — Four UI sounds are SILENT until you author their events (new, 12 Sep)

Four menu/UI sounds were playing from `.wav` files inside the **NiceVibrations plugin's demo
folder** (`HapticSamples/`). Those clips sit under a notice that opens by declaring the pack
**CC-BY-NC 3.0 — non-commercial** — and whose source list names freesound titles rather than the
shipped filenames, so no shipped clip can be mapped to a term. They have been unwired and the four
call sites migrated to FMOD `EventReference` fields, per CLAUDE.md's audio convention.

**2026-11-16: no longer empty.** The countdown beat, typing tick and both currency-burst slots in
Menu_Main now hold listed placeholders (`Option Click`, `RedeemTicket`, `SmallReward`); their targets are
in `PLACEHOLDERS.md`. What follows is the original note.

**Every one of those four slots is deliberately EMPTY, so all four are silent right now.** That is
the convention, not an oversight: an empty slot is a visible TODO in the inspector, where pointing
it at a borrowed "temp" event would be an invisible one that survives to release. Nothing was
substituted, so what replaces each is entirely your call.

| Sound | Where the slot is | What it was doing |
|---|---|---|
| Countdown beat | `CountdownTimer.prefab` ▸ `CountdownTimer.countdownBeepEvent` | One tick per countdown number (3 · 2 · 1 · GO), in every game scene |
| Typing tick | `Profile.prefab`, `ModalWindows.prefab`, `Menu_Main` ▸ `ProfileModal.typingAudioEvent` | One tick per character while a random display name types itself in, ~75 ms apart |
| Currency burst — fired | `Menu_Main` ▸ `IconEmitter.onTriggerEvent` (3 emitters) | The moment a currency burst launches |
| Currency burst — landed | `Menu_Main` ▸ `IconEmitter.targetReachedEvent` (3 emitters) | The last icon arriving at the balance |

Two notes for authoring. The typing tick fires **~13 times a second** for the length of a name, so
it wants to be very short and cheap, with Max Instances set. And `IconEmitter` carries a per-emitter
`AudioVolume` trim (0.1 on the shipped emitters) which is multiplied into the player's SFX level, so
author these at full level and let the trim do the ducking.

All four now route through `AudioSystem` / `FMODOneShotVolumeHelper`, so they respect the SFX slider
the moment you wire them — including the `IconEmitter` pair, which previously called
`AudioSource.PlayOneShot` and ignored it.

## C8 — Optional: enable the FMOD error callback while diagnosing

`FMOD ▸ Edit Settings ▸ Enable Error Callback` is off and Logging Level is None, so FMOD's own
diagnostics never reach the console — the "random FMOD errors" you see are all Unity-side messages.
Turn Error Callback on (and Logging to Warning) during a bug hunt; it names the event/function that
failed. Turn back off for release.

## Reference — how volume works after this branch

- Sliders → `GameSetting` (persisted, roams, last-writer-wins) → `AudioSystem`.
- Today: `AudioSystem` applies the slider **per instance** on everything the code creates
  (engine, drift, boost, flora bed, all one-shots, music). Emitters authored on prefabs are not
  covered.
- After C1 + `driveFmodVcas` on: `AudioSystem` writes the two VCAs and the per-instance path
  collapses to each emitter's trim — one knob, everything covered.

## C10 — Mobile banks before the mobile launch (new, 29 Nov)

**Why.** The FMOD project builds one platform, Desktop, and every Unity platform inherits it, so phones ship the
Desktop banks: `SFX.bank` **35.6 MB**, Vorbis at quality 37 for everything (the project's only encoding setting),
with the nine music tracks inside it. Phones would load a desktop-sized bank into memory on every launch. Unity is
ready for your banks now: a phone build switches to `Build/Mobile` by itself the first time that folder holds
`Master.bank` and `Master.strings.bank`, and falls back to `Build/Desktop` until then (`FmodMobileBankRouting`,
FrogletTools > Audio > Route FMOD Mobile Banks). A build whose folder has no banks now fails instead of shipping silent.

**First, a 2-minute fix: save the Thresher release events.** `morning Star Release` and `morning Star Release 2`
play today (they are in the built banks), but on 6 Nov the project was committed before Studio saved them: their
Event XML only went into `Cosmic Shore/.unsaved/`, which the repo now ignores. The next bank build from the repo
drops both. Open the project, save (Ctrl+S), and commit the two files Studio writes:
`Metadata/Event/{d8012851-4cbd-4943-af43-7fd7da1250a6}.xml` and `Metadata/Event/{7312f45c-8e2d-4539-b991-b25836fb5272}.xml`
(if Studio no longer has them, the originals are in git: `git show 3eb039d54:"Cosmic Shore/.unsaved/Metadata/Event/{d8012851-4cbd-4943-af43-7fd7da1250a6}.xml"`).
`python3 Tools/Build/sound_slots.py --check` stops warning `unsaved-event` once they are back.

### 1. Add a Mobile platform in FMOD Studio

In Studio's platform settings (the Build preferences in 2.02): add a platform named **Mobile**, sub-directory
**Mobile**, speaker format **Stereo**. Both Android and iOS load it, so one platform covers both phones.

Recommended encoding on Mobile:

| What | Format | Quality / rate | Why |
|---|---|---|---|
| Short effects (one-shots under ~2 s: clicks, hits, skims, crystals, gun fire) | **FADPCM** | sample rate "optimise" or 32 kHz | Nearly free to decode on a phone CPU, and these fire many times a second with many voices at once. About 3.5:1 against PCM, so bigger than Vorbis, but the clips are short. |
| Loops and beds (engines, boost, drift, element beds, creature loops) | **Vorbis** | quality ~40, 32-44.1 kHz | Long enough that FADPCM's size would add up; one decoder per playing bed is cheap. |
| Music | **Vorbis**, **streamed** | quality ~35, 44.1 kHz | Stream from disk instead of loading whole tracks into memory. |

FADPCM is the FMOD format made for this case (cheap decode, many voices). Vorbis is the smallest on disk and is what
desktop already uses. Set it as a per-platform override on the Mobile platform so desktop stays as it is.

### 2. Music on mobile: recommend its own streamed bank

The nine tracks (132-199 s each, about 25 minutes of stereo) are most of `SFX.bank` today: at Vorbis q37 that is
roughly 20-25 MB of the 35.6 MB (an estimate; `--check` prints the real sizes after your next build).

| Option | Size on the phone | What players get | Risk |
|---|---|---|---|
| **A. Music in its own bank, streamed (recommended)** | the music bank on disk, a few MB of memory while playing | the same game as desktop | needs a `Music` bank in Studio and `Music` added to Unity's bank list; one more bank to load |
| B. Exclude music from the first mobile launch | smallest install | no music on phones | a different-feeling game on phones; the menu is silent |
| C. Leave music in SFX.bank, not streamed | biggest | same game | each track loads whole into memory while it plays (a few MB each), on top of the effects: the low-end Android risk |

### 3. A size budget (proposed, for you and Shombith to agree)

Google Play warns over a 150 MB base module and refuses over 200 MB (`Docs/ANDROID_BUILD.md`); the web Toybox already
spends 37 MB of its 114 MiB load on the bank (`Docs/LAUNCH/READINESS.md`). Proposed starting budget:

- **Mobile SFX bank: 10 MB** (effects and loops, no music).
- **Mobile Music bank: 15 MB** (streamed, so it costs disk, not memory).
- **Total Mobile banks: 25 MB**, against 35.6 MB today.

Put the agreed numbers in `Docs/AudioSystem/bank_budget.json` (`budget_mb.Mobile`); `sound_slots.py --check` then
warns when a build goes over.

### 4. Build steps

1. Studio: add the Mobile platform (step 1), set the encoding overrides, and move the music events to a `Music` bank
   if you take option A.
2. File > Build (all platforms). Studio writes `Cosmic Shore/Build/Desktop/` and `Cosmic Shore/Build/Mobile/`.
3. Save the project and commit `Cosmic Shore/` (Metadata, Build/Desktop, Build/Mobile; never `.unsaved/` or `.cache/`).
4. Tell a session, or run `python3 Tools/Build/sound_slots.py --check`: the `mobile-fallback` warnings go away and the
   sizes print per folder. If you added a `Music` bank, a session adds it to `FMODStudioSettings` Banks.

For CI later, the same build from the command line (FMOD Studio's command-line tool, on a machine with Studio
installed):

```
fmodstudiocl -build -platforms Desktop,Mobile "Cosmic Shore/Cosmic Shore.fspro"
```

(`fmodstudio -build` on macOS, from inside the Studio app bundle; check `fmodstudiocl -help` for the installed
version.) The banks land in `Cosmic Shore/Build/<platform>/`.

### 5. The 20 sounds a player hears most that are still empty or a placeholder

Ranked by how often they fire, from `PLACEHOLDERS.md` (its P1 and the start of P2). Each row there has the target
event path to make.

| # | Sound | How often |
|---|---|---|
| 1 | Proximity boost loop (Squirrel, Goby, Thresher) | every boost; the slot is **empty**, not a placeholder |
| 2 | Gun fire (every gun) | every shot, every match with guns |
| 3 | Engine beds for the six silent hulls (Manta, Scarab, Serpent, Urchin, Tiger Moth, Jewel Wasp) | the whole flight |
| 4 | Gate threaded | every gate, 23 race modes |
| 5 | Countdown beat | start of every match |
| 6 | Course finished | end of every race |
| 7 | Explosion (every blast) | every AOE blast |
| 8 | Manta skim charge | every skim on a Manta |
| 9 | Thresher ball and chain hits (smash, crush, bounce, slice, plant, yank) | every Morning Star contact |
| 10 | Serpent sniper shot | every Serpent shot |
| 11 | Brittle Star guns | every Brittle Star volley |
| 12 | Scarab juke | every Scarab dash |
| 13 | Drift release for Rhino, Jacks, Swordfish | every drift |
| 14 | Manta bomb armed | each bomb's worth of energy |
| 15 | Manta bomb planted | each bomb planted |
| 16 | Manta cascade bloom | per bomb in a cascade |
| 17 | Manta kabloom | each omni cash-in |
| 18 | Urchin charge start | each spike charge |
| 19 | Urchin charged release | each charged burst |
| 20 | Urchin track deploy | each track projected |


<!-- sound-slots:begin -->
## Generated: the slot audit (2026-11-29, `python3 Tools/Build/sound_slots.py --charles`)

Written by the tool from the assets, the code and the FMOD project; edit nothing here by hand, rerun it. Every FMOD slot in the game, what the code expects of it (read from the call sites), what is in it, and what the Studio project says about that event. The hand-written sections above are the tasks; this is the queue.

**Counts.** 509 slots: 137 empty, 372 filled (431 serialised blocks, 77 fields the code declares that no asset has saved yet, 48 scene overrides folded into the prefab slots they set). FMOD: 74 events authored (26 loop), 73 in the built banks (`Build/GUIDs.txt`), 59 distinct events in use. Bank folders built: Desktop.

### Mis-wired slots (what `--check` fails on)

None.

### Slots that play today but need the audio owner (`--check` warns)

- `Thresher.prefab` ▸ `ThresherAudioController.leftTriggerReleaseEvent` (unsaved-event): 'event:/SFX/Oneshots/Gameplay sfx/morning Star Release' is in the built banks (it plays) but no event in the Studio project's Metadata carries its GUID: it was built and never saved in FMOD Studio, so the next bank build from the repo drops it (the audio owner saves the project and commits Metadata/Event/{d8012851-4cbd-4943-af43-7fd7da1250a6}.xml)
- `Thresher.prefab` ▸ `ThresherAudioController.rightTriggerReleaseEvent` (unsaved-event): 'event:/SFX/Oneshots/Gameplay sfx/morning Star Release 2' is in the built banks (it plays) but no event in the Studio project's Metadata carries its GUID: it was built and never saved in FMOD Studio, so the next bank build from the repo drops it (the audio owner saves the project and commits Metadata/Event/{7312f45c-8e2d-4539-b991-b25836fb5272}.xml)

### Bank gaps and sizes

- no Mobile banks for Android yet (listed in ProjectSettings applicationIdentifier.Android; the FMOD project builds for: Desktop): Android builds load the Build/Desktop banks as the fallback, with desktop encoding and size. Add a Mobile platform in FMOD Studio and build it to Build/Mobile (mobile-fallback)
- no Mobile banks for iOS yet (listed in ProjectSettings applicationIdentifier.iPhone; the FMOD project builds for: Desktop): iOS builds load the Build/Desktop banks as the fallback, with desktop encoding and size. Add a Mobile platform in FMOD Studio and build it to Build/Mobile (mobile-fallback)
- Build/Desktop: 35.6 MB (no budget set)

### Empty slots by owner (the brief queue)

| Owner | Empty | Slots (asset ▸ field; ◦ = declared in code, not saved in the asset yet) |
|---|---|---|
| Fauna | 44 | `BeeFauna.prefab` ▸ EventReference (emitter); `BeeFauna.prefab` ▸ pollinateSfx◦ (one-shot); `BeeFauna.prefab` ▸ stingSfx◦ (one-shot); `Arboretum Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Astro League Piranha Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Astro League Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Blob Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Blob Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Chum I1 Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Chum I2 Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Chum I3 Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Chum I4 Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Glasshouse I1 Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Glasshouse I2 Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Glasshouse I3 Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Glasshouse I4 Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Harvest I4 Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Kelpwood I1 Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Kelpwood I2 Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Kelpwood I3 Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Kelpwood I4 Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Lattice Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Nucleus Rush Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Serpentine I1 Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Serpentine I2 Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Serpentine I3 Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Serpentine I4 Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Skim Race Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Thresher Time I1 Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Thresher Time I2 Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Thresher Time I3 Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Thresher Time I4 Tadpole Fauna Config Data.asset` ▸ Variant.AudioLoopEvent (emitter); `Bee Fauna Charge.asset` ▸ Variant.AudioLoopEvent (emitter); `Bee Fauna Mass.asset` ▸ Variant.AudioLoopEvent (emitter); `Bee Fauna Space.asset` ▸ Variant.AudioLoopEvent (emitter); `Bee Fauna Time.asset` ▸ Variant.AudioLoopEvent (emitter); `Tadpole Fauna Charge.asset` ▸ Variant.AudioLoopEvent (emitter); `Tadpole Fauna Space.asset` ▸ Variant.AudioLoopEvent (emitter); `SwarmEvoFateFaunaConfig.asset` ▸ SwarmLoopEvent (emitter); `SwarmFaunaConfig.asset` ▸ SwarmLoopEvent (emitter); `SwarmGridFaunaConfig.asset` ▸ SwarmLoopEvent (emitter); `SwarmSortFaunaConfig.asset` ▸ SwarmLoopEvent (emitter); `TandavaSwarmFaunaConfig.asset` ▸ SwarmLoopEvent (emitter); `TandavaSeveringSwarmFaunaConfig.asset` ▸ SwarmLoopEvent (emitter) |
| Voyages | 36 | `ArkEscortIntro.asset` ▸ goSound (one-shot); `ArkEscortIntro.asset` ▸ openingSound (one-shot); `ArkEscortIntro.asset` ▸ shots[0].Sound (one-shot); `ArkEscortIntro.asset` ▸ shots[1].Sound (one-shot); `ArkEscortIntro.asset` ▸ shots[2].Sound (one-shot); `ArkEscortIntro.asset` ▸ shots[3].Sound (one-shot); `CrystalRunIntro.asset` ▸ goSound (one-shot); `CrystalRunIntro.asset` ▸ openingSound (one-shot); `CrystalRunIntro.asset` ▸ shots[0].Sound (one-shot); `CrystalRunIntro.asset` ▸ shots[1].Sound (one-shot); `CrystalRunIntro.asset` ▸ shots[2].Sound (one-shot); `CrystalRunIntro.asset` ▸ shots[3].Sound (one-shot); `DockOutro.asset` ▸ goSound (one-shot); `DockOutro.asset` ▸ openingSound (one-shot); `DockOutro.asset` ▸ shots[0].Sound (one-shot); `Voyage.asset` ▸ arkHornSound◦ (one-shot); `Voyage.asset` ▸ scoreboardSound◦ (one-shot); `Voyage.asset` ▸ toastEventSound◦ (one-shot); `Voyage.asset` ▸ toastGoodSound◦ (one-shot); `Voyage.asset` ▸ toastThreatSound◦ (one-shot); `VoyageIntroAlreadyFlying.asset` ▸ goSound (one-shot); `VoyageIntroAlreadyFlying.asset` ▸ openingSound (one-shot); `VoyageIntroAlreadyFlying.asset` ▸ shots[0].Sound (one-shot); `VoyageIntroAlreadyFlying.asset` ▸ shots[1].Sound (one-shot); `VoyageIntroAlreadyFlying.asset` ▸ shots[2].Sound (one-shot); `VoyageIntroRollCall.asset` ▸ goSound (one-shot); `VoyageIntroRollCall.asset` ▸ openingSound (one-shot); `VoyageIntroRollCall.asset` ▸ shots[0].Sound (one-shot); `VoyageIntroRollCall.asset` ▸ shots[1].Sound (one-shot); `VoyageIntroRollCall.asset` ▸ shots[2].Sound (one-shot); `VoyageIntroSternWatch.asset` ▸ goSound (one-shot); `VoyageIntroSternWatch.asset` ▸ openingSound (one-shot); `VoyageIntroSternWatch.asset` ▸ shots[0].Sound (one-shot); `VoyageIntroSternWatch.asset` ▸ shots[1].Sound (one-shot); `VoyageIntroSternWatch.asset` ▸ shots[2].Sound (one-shot); `VoyageIntroSternWatch.asset` ▸ shots[3].Sound (one-shot) |
| Pilots | 18 | `CallsignSet.asset` ▸ callsigns[0].openSound (one-shot); `CallsignSet.asset` ▸ callsigns[10].openSound (one-shot); `CallsignSet.asset` ▸ callsigns[11].openSound (one-shot); `CallsignSet.asset` ▸ callsigns[12].openSound (one-shot); `CallsignSet.asset` ▸ callsigns[13].openSound (one-shot); `CallsignSet.asset` ▸ callsigns[14].openSound (one-shot); `CallsignSet.asset` ▸ callsigns[15].openSound (one-shot); `CallsignSet.asset` ▸ callsigns[16].openSound (one-shot); `CallsignSet.asset` ▸ callsigns[17].openSound (one-shot); `CallsignSet.asset` ▸ callsigns[1].openSound (one-shot); `CallsignSet.asset` ▸ callsigns[2].openSound (one-shot); `CallsignSet.asset` ▸ callsigns[3].openSound (one-shot); `CallsignSet.asset` ▸ callsigns[4].openSound (one-shot); `CallsignSet.asset` ▸ callsigns[5].openSound (one-shot); `CallsignSet.asset` ▸ callsigns[6].openSound (one-shot); `CallsignSet.asset` ▸ callsigns[7].openSound (one-shot); `CallsignSet.asset` ▸ callsigns[8].openSound (one-shot); `CallsignSet.asset` ▸ callsigns[9].openSound (one-shot) |
| UI | 12 | `ModalWindows.prefab` ▸ onTriggerEvent◦ (one-shot); `ModalWindows.prefab` ▸ onTriggerEvent◦ (one-shot); `ModalWindows.prefab` ▸ onTriggerEvent◦ (one-shot); `ModalWindows.prefab` ▸ onTriggerEvent◦ (one-shot); `ModalWindows.prefab` ▸ onTriggerEvent◦ (one-shot); `ModalWindows.prefab` ▸ targetReachedEvent◦ (one-shot); `ModalWindows.prefab` ▸ targetReachedEvent◦ (one-shot); `ModalWindows.prefab` ▸ targetReachedEvent◦ (one-shot); `ModalWindows.prefab` ▸ targetReachedEvent◦ (one-shot); `ModalWindows.prefab` ▸ targetReachedEvent◦ (one-shot); `Screens.prefab` ▸ onTriggerEvent◦ (one-shot); `Screens.prefab` ▸ targetReachedEvent◦ (one-shot) |
| Music | 9 | `Soundtrack.asset` ▸ tracks[0].trackEvent (loop); `Soundtrack.asset` ▸ tracks[1].trackEvent (loop); `Soundtrack.asset` ▸ tracks[2].trackEvent (loop); `Soundtrack.asset` ▸ tracks[3].trackEvent (loop); `Soundtrack.asset` ▸ tracks[4].trackEvent (loop); `Soundtrack.asset` ▸ tracks[5].trackEvent (loop); `Soundtrack.asset` ▸ tracks[6].trackEvent (loop); `Soundtrack.asset` ▸ tracks[7].trackEvent (loop); `Soundtrack.asset` ▸ tracks[8].trackEvent (loop) |
| Mode Breakwater | 8 | `MinigameBreakwater.unity` ▸ bestLapEvent◦ (one-shot); `MinigameBreakwater.unity` ▸ cleanLapEvent◦ (one-shot); `MinigameBreakwater.unity` ▸ doorPassEvent◦ (one-shot); `MinigameBreakwater.unity` ▸ eyeThreadEvent◦ (one-shot); `MinigameBreakwater.unity` ▸ hotEyeThreadEvent◦ (one-shot); `MinigameBreakwater.unity` ▸ lapCompleteEvent◦ (one-shot); `MinigameBreakwater.unity` ▸ missedPortEvent◦ (one-shot); `MinigameBreakwater.unity` ▸ streakCalledEvent◦ (one-shot) |
| AudioSystem | 2 | `AudioSystem.prefab` ▸ driftEndEvent◦ (one-shot); `AudioSystem.prefab` ▸ driftStartEvent◦ (one-shot) |
| Thresher | 2 | `MorningStar.prefab` ▸ EventReference (emitter); `Thresher.prefab` ▸ boostLoopEvent (loop) |
| Goby | 1 | `Goby.prefab` ▸ boostLoopEvent (loop) |
| Grizzly | 1 | `GrizzlyFlamethrowerAction.asset` ▸ sliceEvent (one-shot) |
| Mode GrizzlyTime | 1 | `MinigameGrizzlyTime.unity` ▸ kegRammedEvent (one-shot) |
| Orca | 1 | `OrcaCrewConfig.asset` ▸ chargeRamSound◦ (one-shot) |
| Serpent | 1 | `Serpent.prefab` ▸ pelletIgniteEvent◦ (one-shot) |
| Squirrel | 1 | `Squirrel.prefab` ▸ boostLoopEvent (loop) |
<!-- sound-slots:end -->
