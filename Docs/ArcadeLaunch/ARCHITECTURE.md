# The arcade launch panel — one card, one panel

Selecting an arcade card opens **one panel** holding everything the player configures before
the match: the game already playing in the preview window, its intensity, its briefing, the
hull's controls, the roster, and Start.

The two-screen flow it replaces — configure, then pick a vessel — existed because a card could
be flown in several hulls. **Every arcade mode locks to one now**, so the second screen had
nothing left to ask and the first had no reason to be a separate step. (The ARENA's cards do
not lock, and their panel asks the one question the second screen used to — see §1.1.)

---

## 1. The two panels, and why there are exactly two

| Panel | Draws | Preview | Controls block | In its place |
|---|---|---|---|---|
| `MinigameLaunchPanel` | every card except the meta-mode | the live window | the hull's four abilities | — |
| `MaelstromLaunchPanel` | `GameModes.Maelstrom` only | a clip | none | the pool list |
| `ArenaLaunchPanel` | the cards in `ArenaGames` | the live window | none | a vessel carousel + SELECT VESSEL |

**The Maelstrom is not one of the arcade grid's cards.** It draws the OTHER modes, so listing it
beside them invites "play this one" when it means "play several of these"; `ArcadeExploreView`
excludes it from the grid and it is opened by its own control through
`ArcadeGameConfigureModal.OpenMaelstrom()`. It stays in `SO_GameList` — that list is also the
roster the tournament pool and the client-side mode lookup read.

Each difference follows from one sentence — *the Maelstrom draws OTHER modes*:

- **A clip, not the live window.** A mode with no arena of its own has nothing to stand up,
  which is why `ModePreviewLibrarySO` excludes Maelstrom in code. `ModeVideoView` is not the
  return of the deleted video fallback (`Docs/ModePreview/ARCHITECTURE.md`): every *playable*
  mode still previews live, and Maelstrom is the one card structurally unable to.
- **No controls block.** The hull changes every round — fifteen of the pool's sixteen modes are
  vessel-locked — so there is no one set of controls to teach.
- **A pool list instead**, because the question this card actually raises is "what am I going
  to end up playing?", and the intensity answers it differently.

A card finds its panel by asking (`ArcadeLaunchPanel.Handles`), not by the modal switching on a
mode enum, so a third kind of card is a new subclass and one entry in the modal's list.

### 1.1 The third panel: the Arena's

`ArenaLaunchPanel` is that third subclass. An arena card (Astro League, Brood Rush, Regatta) can be flown in
more than one hull, so the panel carries a vessel carousel and a SELECT VESSEL button, and
**Start is dead until a hull is confirmed** — the modal's `RefreshStartAvailability` is the one
place Start's availability is decided, so this gate and the weekly-challenge lock cannot disagree.
It lives in its own window (`ModalWindows.ARENA_GAME_CONFIGURE`) exactly as the Maelstrom's does,
must sit FIRST in `launchPanels` because `MinigameLaunchPanel` accepts every non-Maelstrom card,
and answers `Handles` from the `ArenaGames` roster so moving a card between the rosters moves it
between windows with no code. Rosters and the per-session confirmation rule:
`Docs/HomeHub/ARCHITECTURE.md` §3.

## 2. The panel owns its widgets; the modal owns the decisions

A panel exposes the controls it contains — intensity row, domain tiles, Start button, the
roster — and `ArcadeGameConfigureModal` subscribes to them. Config validation, the network
commit, ready-up and launch stay in exactly one place no matter which panel is on screen.

**A panel never writes `ArcadeGameConfigSO`, never talks to `ArcadeConfigSyncManager`, and
never launches anything.** The moment a panel starts making those calls there are two
authorities on the same state, which is the failure the single-writer rule exists to prevent.

A panel is now **required**, not a layout choice: the legacy Screen 1 / Screen 2 fields are gone
from the modal entirely (see §7). A card opened with no panel that accepts it logs which card, and
draws nothing — rather than falling back to a half-way state, which is how a stale widget ends up
driving live config.

`UsesLaunchPanels` survives that removal for a different job: the scene holds a **second copy** of
`ArcadeGameConfigureModal`, on the Maelstrom's own window, carrying the component purely as its
`ModalWindowManager` and wiring no panels. Both copies subscribe to the sync manager's broadcasts,
so the flag is what stops the panel-less one "opening" on every client and drawing an empty frame
over the real one.

### 2.1 Every control resolves through ONE accessor — and a per-control fallback is the bug

`ActiveIntensityButtons`, `ActiveDomainTiles`, `ActiveStartButton`, `ActiveWaitingLabel` and
`ActivePreviewWindow` each answer from the **active panel**, or from nothing — never a mix.

Falling back per-control would look harmless and be wrong twice over: the Maelstrom panel
*deliberately* has no preview window, so a fallback would arm a live satellite arena into a
leftover Screen-1 frame the player cannot see; and a panel that simply forgot to wire its Start
button would silently drive the legacy one instead of reporting the hole.

## 3. There is no Confirm button left, so the commit moves to card-open

`OnConfirmConfiguration` was the host's Screen 1 → Screen 2 step. It is also the call that
publishes the domain count, resets every human's `NetDomain` to Jade, spawns the avatar chips
and opens the same panel on every client. With one panel there is nowhere to go, so
`SetSelectedGame` commits immediately — deferring it would leave the domain tiles inert on a
panel that is already showing them.

Two consequences worth knowing:

- **It commits silently.** The Confirm sting acknowledges a *button press*, and there is no
  press; a confirmation sound for opening a card reads as having agreed to something.
  `CommitConfiguration(playSound: false)` is the auto path.
- **The party sees the card the host opens.** On the old flow the host browsed privately. This
  is inherent to there being no private step, and it is bounded: `ArcadeConfigSyncManager`'s
  own `_isCommitted` guard means one commit per CARD (§3.1.1 — it used to be one per *session*,
  which a close route that skipped `NotifyConfigClosed` left latched forever), and every close
  route re-arms it, because the modal notifies on its own `OnModalClosed`.

`OnStartGameClicked` is a latch (`_localPlayerReady`): the panel subscribes it, a prefab may
*also* carry an inspector `onClick` to it, and a player can double-click — the second call is a
no-op rather than a second sting and a second `ConfirmLocalPlayerReady`.

### 3.1 The open lobby is replicated STATE, not a message

The commit used to be announced to clients as a one-shot `ClientRpc`, and so were close,
intensity and roster changes. A ClientRpc reaches exactly the clients that are
synchronized at the instant it is sent — a guest still inside Netcode scene
synchronization when the host opened a card had it deferred and dropped, and a guest who
joined AFTER the host opened a card was never told at all. The client sat on the lava lamp
while the host looked at a lobby, and re-opening the card was the only way to reach them.

`ArcadeConfigSyncManager` now holds the lobby in one server-written
`NetworkVariable<LobbySnapshot>`: the card, the intensity, the AI difficulty (§3.3), the seat
count, the domain count, the placed AI domains (four fixed slots — a match seats `MaxMatchSeats` = 4 and one
of them is always the host — so the struct stays unmanaged), and a **generation** that
climbs on every open, so a close-and-reopen of the same card is a new open even on a peer
that never saw the close land. A late joiner receives the value with the spawn and applies
it in `OnNetworkSpawn`; every other change is DIFFED against the previous value and raised
through the same C# events (`OnConfigOpenedOnClient` / `OnConfigClosedOnClient` /
`OnIntensityChangedOnClient` / `OnRosterChangedOnClient`) the modal already listened to, so
nothing in the modal's handlers changed. An open is followed by the roster when the host
has already placed AI, so a late joiner's chips are right on the first frame. The modal
asks for a replay when it subscribes (`ReplayLobbyToSubscribers`) for the
re-enabled-mid-lobby case.

Two things stay RPCs on purpose: the ready-up count (a transient acknowledgement, not a
fact a late joiner needs to catch up on) and the legacy screen-change notification (the
one-panel layout never sends it). The ready-up head-count is read LIVE off the connected
clients rather than frozen at commit — a member who joins mid-lobby is a human whose press
the launch must wait for, and one who leaves must stop being waited on; a departure
re-announces the count and never launches, because a launch is something a press causes.

General rule: **anything a peer must be able to catch up on is state, not an event.** A
message is right for "this just happened"; it is wrong for "this is the case now", because
the peers that most need "now" are the ones that were not listening when it was sent.

### 3.1.1 Replicated state is only half of it — the DELIVERY was still an edge

Making the lobby a `NetworkVariable` fixed the peers that were not *listening*. It did not
fix the peers that could not *draw*, and every remaining sync complaint about the arcade
card came from that gap. Three shipped symptoms, one shape.

**A guest in FREESTYLE could not be shown a card at all.** Freestyle is not "the appshell is
on a different screen": `ScreenSwitcher.HandleEnterFreestyle` closes every modal, fades the
screens `CanvasGroup` out and hands the pad to the vessel; `NavigateTo` then refuses outright
(so `FollowHostToArcadeScreen` was a no-op) and `ModalWindowIn` refuses to open at all while
that input gate is engaged. The host's open arrived, ran to completion, drew nothing, and the
guest kept flying while the rest of the party sat in a lobby waiting on their Ready. The open
is a value change, so nothing ever delivered it a second time.

Being pulled into the host's card is the same class of host-driven move
`FollowHostToArcadeScreen` already exists for, so **leaving freestyle is part of it**:
`ScreenSwitcher.RequestExitFreestyle` toggles the guest out and runs the caller back on
`OnMenuStateTransitionEnd`. Never on the start event and never on the live flag — the start
of the exit runs another `CloseAllModals`, so anything opened before the end is closed again
on the way out. (Same rule the Toy Box records for entering freestyle, mirrored.) A guest who
chose to fly *on their own* is left alone: only a host-driven open takes the ship off
somebody, and the catch-up path below explicitly declines to.

**A guest who missed the open once could never see the card again.** Every path that turns
the snapshot into a modal is an edge — `OnValueChanged`, the initial read in
`OnNetworkSpawn`, the replay in `OnEnable` — and each has a real way to be missed: the modal
was still loading when the value landed, the guest was flying, or the modal's GameObject
simply never re-enabled (`ModalWindowOut` fades a `CanvasGroup`; it does not deactivate, so
`OnEnable` runs once per scene). With the host sitting in the card there was no further change
coming, and tapping the card registers a game PICK rather than opening anything. So the guest
was stuck, permanently, with a correct value replicated on their own machine.

`ArcadeGameConfigureModal.ReconcileClientLobby` closes it by asking the state-shaped question
once a second: **which generation has this guest actually DRAWN, against the one the host is
broadcasting?** A mismatch opens the card. It is the same shape as `ScreenSwitcher`'s
self-healing input gate — read the live state, never trust that the event fired. Two rules
keep it from being a nuisance: it declines while the guest is in freestyle (catching up must
not take the ship off someone using it — they get the card when they land), and a guest can no
longer dismiss the host's lobby at all (`AllowGamepadBClose` is false in client mode), so the
reconcile is never fighting a deliberate choice. A local close the host did not order — a
screen sweep, freestyle entry — forgets the drawn generation on purpose, which is what brings
the card back. Tapping any card while a lobby is open also re-enters it, since the host has
already answered the party's request and a pick recorded then sits on a board nobody reads.

**A host who changed their mind could not move the party.** The sync manager's commit guard
is a bool cleared by `NotifyConfigClosed`, and only the host's ✕ ever called it. Gamepad B,
`ScreenSwitcher.CloseAllModals` (raised on freestyle ENTRY, so a host who flew left a phantom
lobby behind) and `ForceCloseImmediate` all ended at `ModalWindowOut`. The guard stayed
latched with `IsOpen` still true, so the host's next card returned on the first line of
`CommitConfiguration` — nothing replicated, and every guest stayed pinned to the previous
card with no way off it.

Fixed at both ends, because either alone would leave the other as a trap:

- **The modal notifies on its OWN close event.** `HandleSelfClosed` is hooked to
  `OnModalClosed` and now runs `CloseAndNotifyClients`, which is the lesson the same method
  already carried for the preview teardown — *one subscription instead of one rule per caller
  is the difference between "every route we thought of" and "every route"*. The launch is the
  one close that must NOT broadcast a dismissal, and it goes out through the same
  `ModalWindowOut` as everything else, so it names itself with a `_launching` flag rather than
  being told apart by inspection.
- **The guard is keyed on the CARD.** `if (_isCommitted && lobby.IsOpen && lobby.GameMode ==
  gameMode) return;` still suppresses a repeat of the card that is already open — its actual
  job — while a *different* card can never be swallowed, whatever a future close route forgets.

General rule: **a value being replicated does not make it delivered.** State fixes "was this
peer listening"; it does nothing about "could this peer act on it", and the second question
needs a reconcile that reads the state rather than another edge that announces it.

### 3.1.2 The human head-count is the HOST's, replicated

The roster draws `seats - humans = AI`, and the two peers used to answer *humans* from
different sources: the host from Netcode's connected clients (ground truth) and a guest from
`HostConnectionDataSO.PartyMembers`, the presence-lobby list, polled every 3 s and very often
1 on a guest. A guest that believes it is alone in a four-seat match draws **three AI avatars
nobody placed and nobody spawns** — the real backfill is `GameDataSO.RequestedAIBackfillCount`,
computed host-side — which is exactly how it was reported: extra AI, client-side only, never
in the game.

`LobbySnapshot.HumanCount` carries the host's own count, republished when a member joins or
leaves mid-lobby, and a guest reads it back instead of deriving one. The host's read moved to
`SpectatorSession.CountHumanClients` at the same time: a spectator is a Netcode client with no
Player object, and counting one as a pilot silently removes an AI seat that the spawner then
fills anyway. `ArcadeLobbySnapshotTests` holds every field of the snapshot inside `Equals` by
reflection, because a field missing there never dirties the NetworkVariable and the omission
shows up only on a second machine.

General rule: **when two peers must agree on a number, one of them owns it and the other reads
it** — a second derivation is a second answer, and the disagreement surfaces as UI nobody can
trace to a count.

### 3.2 A card re-opens on what it was last LAUNCHED with

The panel used to open every card the same way - minimum intensity, no bots, everyone on Jade -
so a player who plays Scarab Scramble at intensity 3 against two Ruby bots re-authored that
setup on every visit. It now re-seeds itself from `LaunchPreferenceStore`
(`_Scripts/System/Preferences/`), one `LaunchPreference` record per `GameModes`, on local disk
through the same `DataAccessor` file store `FavoriteSystem` uses. The arena grid is the same
modal pointed at a different roster, so the one key serves both.

**Written on a LAUNCH, never on a ready press.** `HandleAllPlayersReady` writes the record
before it resets the config - a pilot who readied and whose party then dismissed the card has
not launched anything, and remembering that would restore a setup that never flew. The record
has two halves written by two authorities: the **host terms** (intensity, domain count, the
placed AI in placement order, the AI difficulty) are written only by the launch authority (`SaveHostTerms`), and
the **pilot choice** (own domain, own hull) by every instance, host and guest alike
(`SavePilotChoice`) - so a guest readying on a card this machine once hosted cannot clobber
the host terms it last launched with. The weekly challenge writes nothing: pinned terms are
not a preference.

**Read as a WISH, re-validated at every seam** (`LaunchPreferenceRules`, pure and held by
`HomeHubPreferenceTests`):

| field | restored where | clamped against |
|---|---|---|
| intensity | `InitializeConfigFromGameDefaults`, so the row, the preview and the commit all see it | the card's range AND the player's unlocks - a saved 4 on a mode whose 3 and 4 are still locked opens on 2, never on a dimmed button drawn selected |
| AI difficulty | `InitializeConfigFromGameDefaults`, beside the intensity, so the commit replicates it | `AIDifficultyRules.Resolve` - a record saved before difficulty existed reads 0 and opens on Medium; the weekly challenge pins Medium; a card that does not offer the row (§3.3) launches on Medium whatever it remembered |
| placed AI + domain count | `RestoreRememberedRoster`, AFTER `CommitConfiguration` | only bots placed BY HAND come back where they stood (`LaunchPreference.AIPlacedByHand`); the rest come back as default seats and follow the humans (§5), as does every bot of a record saved before 2026-12-12; Blue dropped; cut to the seats free above the humans present (a party that grew gets fewer bots back); the domain count covers every placement's prefix and stays inside the card's window, through the same `HandlePlayerCountSelected` clamp a live placement takes |
| own domain | `RestoreRememberedDomain`, AFTER the commit on the host, and on a guest's first draw of a NEW lobby generation | only inside `ActiveDomains[0..DC-1]` - a Gold pick on a two-domain lobby falls back to Jade, because lighting a dimmed tile is a promise the spawn would break; routed through `HandleDomainSelected` so it is a real server request, never a lit tile the server never heard about |
| own hull | `InitializeDefaultShipFromAvailable`, step 0 (ahead of the session's last hull and the legacy loadout file) | must be one the card lists; the arena's per-session confirmation gate is untouched - the carousel opens ON the hull, the pilot still presses SELECT VESSEL |

Two orderings are load-bearing. The roster and domain restores run **after** the commit,
because the commit is what opens the replicated lobby (`NotifyRosterChanged` refuses a closed
one, so placements restored earlier would never reach a guest) and what resets every human to
Jade (so a domain restored earlier would be undone). And a guest restores its domain only on a
lobby GENERATION it has not drawn before: the guest path re-runs when a guest taps the card to
get back into the lobby it dismissed, and re-picking there would override a pick they made
since.

What it does not do: it does not remember the Add AI toggle's armed state (a mode, not a
setup), it does not auto-confirm an arena hull, and it does not write to the cloud - a launch
setup is a convenience of THIS machine, made with the party and the unlocks it has. The
legacy `LoadoutSystem.SaveGameLoadOut` "last game play configuration" is superseded for the
hull; its only writer was the retired two-screen path's `PlaySelectedGame`, and its read is
kept as a fallback below this store.

### 3.2.1 Leaving a match lands back on its panel

Pressing Main Menu - on the result panel, in the pause menu, on the Maelstrom summary - used to land
on HOME with the lava lamp, so changing the AI difficulty or the intensity for another go meant
finding the card again. It now lands on **the launch panel of the card the match was launched
from**, over the window that lists it, already seeded with the setup that just flew (§3.2) (Yash,
2026-10-25: "this should be the general flow").

- **The record:** `MenuReturnCard` (`_Scripts/UI/`), the card's mode plus whether it was this week's
  challenge. Written in `HandleAllPlayersReady` beside the launch preference, on every peer. It is
  a static, so it survives the scene loads and not an app restart, and the next Menu_Main load
  TAKES it, so only the first load after a launch counts as a return.
- **The re-open:** `ScreenSwitcher.ReturnToLaunchedCardCoroutine`, started from `Start`. It goes
  through `OpenGame(GameModes)`: the window whose roster lists the card opens, then the card is
  pressed, the same path as the Hangar's Games tab. For this week's challenge (if the week still
  names that mode) it goes through `OpenWeeklyChallenge`. The Maelstrom card opens its own window
  through `OpenFor` as usual.
- **It waits for what a press never has to**, because a press cannot land while the splash covers
  the menu: the menu's vessel (`MainMenuState.Ready`), the boot world (`EnvironmentLoadVeil`: the
  preview stands a second arena, which must not race the first build) and the lobby
  (`ArcadeGameConfigureModal.IsReadyToOpenCards`: before the sync manager spawns, the host's commit
  returns on its first line). After `returnToCardTimeoutSeconds` (90 s, past the splash's own
  60 s boot-world hold) it stays on HOME.
- **Who does not re-open it** (`MenuReturnCard.ShouldReopen`, held by `MenuReturnCardTests`):
  - A party GUEST. The host's open reaches them as the replicated lobby (§3.1), so the whole
    party lands on the panel together. A guest's own `OpenFor` would be a request for the card.
  - A guided path (`MenuGuide`) or the first orientation funnel (`QuestArcadeConstraints.Active`),
    which decide where the player goes; the quest resumes on HOME.
  - A player who already went into freestyle or a window.
  - A host loss or a session end, which clear the record (`PartyInviteController.BounceToSoloMenuAsync`,
    `SceneLoader.HandleActiveSessionEnd`): the party it was launched with is gone.
- **Launches that do not come from a card** (Quick Play, missions, training, benchmarks) write no
  record and still return to HOME.

This is a place the player was, not a guided path (`Docs/HomeHub/ARCHITECTURE.md` §8): the player
pressed Main Menu, and the panel they launched from is where that press now goes.

### 3.3 The AI difficulty row: the opponent, not the map

Three buttons under the intensity row - **Easy, Medium, Hard** - set how well the AI flies.
They are deliberately not intensity: intensity is the MAP (track length, crystals, laps), the
difficulty is the OPPONENT, so a Legendary AI can race intensity 1 and an Easy one intensity 4.
`AIDifficulty` (`_Scripts/Data/Enums/`, `Easy = 1, Medium = 2, Hard = 3, Legendary = 4`) carries it, and
`AIDifficultyRules` holds the four rules every reader shares: the default is **Medium**, any
other number (0 from an old save or a default struct, a member a later build added) resolves to
that default, `IsOfferedFor` is every mode (2026-10-26), and `Step` is the pad's
left/right.

It follows intensity's path exactly, because it is the same kind of fact:

- **The host decides, the panel only draws.** `AIDifficultyPicker` raises a press;
  `ArcadeLaunchPanel` re-raises it as `OnAIDifficultyPicked`; `ArcadeGameConfigureModal
  .HandleAIDifficultySelected` refuses it in client mode and on the weekly challenge, writes
  `ArcadeGameConfigSO.AIDifficulty`, and replicates it. `SetHostControlsInteractable` greys the row
  on a guest, like the intensity buttons.
- **It is lobby STATE.** `LobbySnapshot.AIDifficulty` (an int, so the reflection test can mutate
  it) rides the commit and every change (`NotifyAIDifficultyChanged` -> `OnAIDifficultyChangedOnClient`);
  a guest's open reads it straight off `CurrentLobby`, so a late joiner sees the host's pick on
  its first frame. The field changed the snapshot's wire layout, so the network protocol version went
  8 -> 9 with it: a build without the field cannot join a build with it, and is now refused with
  `NetworkConfig mismatch` in the host's console instead of failing the join silently
  (`Docs/claude/MULTIPLAYER_AND_SOCIAL.md`, the protocol-version rule).
- **It is a host term.** Remembered on launch with the intensity (§3.2), restored on the next open.
- **It reaches the match through `GameDataSO.RequestedAIDifficulty`**, written by
  `SyncAllGameDataForLaunch` beside the AI domains and read on the server where the AI is
  installed. `[NonSerialized]`, survives `ResetRuntimeData` (and so the replay reload), reset by
  `ResetAllData` - the same lifetime as `RequestedAIDomains`.
- **Each AI seat can carry its own** (Shombith, 2026-10-27: "AI pilot 1 can be Easy while AI pilot 2 is Hard, in
  the same Regatta match"; Yash, 2026-10-27: "anywhere where there is AI ... This should also happen in arcade").
  On every card that offers the AI row (`SeatDifficultyAvailable`), Arena and Arcade alike, selecting an AI's pedestal
  points the AI row at THAT AI: a press sets its level, its pedestal reads it ("Hard AI"), and pressing the row with
  your own seat selected (or no AI selected) sets every AI and clears their own levels. On the Arena the same
  selection also points the shared vessel panel at the AI's hull; on an Arcade card, whose hull is pinned, the HOST
  selects an AI for its level alone (`MaySelectAiSeat`) and the strip stays on their own hull. A guest only reads
  each AI's level off its pedestal (and, on the Arena, selects their own allies as before). A kick takes its seat's
  selection with it and the bots after it keep theirs (`SeatAfterKick`).
  The levels ride beside the placements exactly as the hulls do: `ArcadeGameConfigSO.AIDifficulties` (0 = none of its
  own, the seat flies `AIDifficulty`), `LobbySnapshot.AiD0..AiD5` with the roster (protocol 19), and
  `GameDataSO.RequestedAIDifficulties` at launch. The server stamps each AI pilot's level as it seats it
  (`SetAIPilotDifficulty`, by player id) and every handicap reads the pilot's own (`AIDifficultyFor`): the autopilot
  belief, the gate race's ring handicap (`GateRaceController.RaceHandicapLevel(pilot)`) and the Skim Race pilot. The
  flight recorder writes each rival's level (`rivalDifficulties`).
- **It is offered on every mode, and every AI reads it** (Yash, 2026-10-26: "Every game mode should have easy,
  medium, hard AI. That's a generic rule."). A row that changed nothing would be a promise the match breaks, so
  the rule is carried by the AI, not by a list: every AI seat is configured through
  `ServerPlayerVesselInitializerWithAI.ConfigureAIPilotForMode`, which gives the platform autopilot an
  `AIPilotBelief` on every mode without a handicap of its own, and every `GateRaceController` race replaces that
  belief with its ring handicap when it arms its racers (one handicap per pilot, never two). Before 2026-10-26 it
  was offered only on Skim Race (`Docs/SKIM_RACE_AI.md` §10), the gate
  races Slingshot and Warpline (`GateRaceHandicap`), Regatta (Squirrels on `SkimRaceHandicap`, every
  other hull `GateRaceHandicap`), and the Arena's Astro League, Brood
  Rush and Broadside (`AIDifficultyRules.UsesPilotBelief`: the platform autopilot flies on an
  `AIPilotBelief` - the Skim Race's late notice and misjudged target, applied to whatever point
  `AIPilot` wants to reach - installed by `ServerPlayerVesselInitializerWithAI.ConfigureAIPilotForMode`,
  none on Hard). So every Arena card offers it. Everywhere else the row is hidden, the pad steps
  over it, and the launch writes Medium.

**Layout.** The row is authored INACTIVE in the prefab, directly under the intensity row, by
`Tools/Build/author_ai_difficulty_row.py`: the same 141 x 75 plates and 19.2 px spacing as the
intensity buttons, so EASY sits under 1, MEDIUM under 2 and HARD under 3, and every serialized
object cloned from a same-file donor. Its `--check` re-authors the row from the prefab with the
row removed and compares byte for byte, proves the row clears the intensity row, the ADD AI toggle
and the domain tiles in canvas pixels, and measures every label against the UI font's glyph table.
The controls block already starts under the intensity row, so while the row shows
`MinigameLaunchPanel.SetAIDifficultyAvailable` moves the block's top edge to just under the row
(measured from the row's own rect, so moving the row needs no second edit) and puts it back on
the next card; the block is a scroll view and only its viewport shrinks (375 -> 249 px at the
reference resolution).

**The Arena's window** (`ArenaGameConfigureModal`, a scene object in Menu_Main) gets the same row
from the same script, in the same place: under its intensity row (canvas px L=980 B=617 W=709 H=113),
EASY under 1, MEDIUM under 2, HARD under 3. Its vessel carousel used to start there, so the script
re-fits the carousel once, statically - from 8 px under the row to 8 px over ADD AI, the hull icon
(aspect-preserving, 195 px tall) above SELECT VESSEL, the arrows level with the icon - because every
Arena card offers the row and `ArenaLaunchPanel` has no controls block to move at runtime.
`--check` proves the row and the carousel clear every sibling.

## 4. The controls block: the mode's abilities — and the icon animates like the game

`VesselControlsPanel` draws two kinds of row.

**Authored rows come from ONE asset, and the default is none.** `ModeControlsLibrarySO`
(`Resources/ModeControlsLibrary`) says, per MODE, what the section shows besides the abilities —
a list of `FlightControl` rows (headline, description, icon, optional control), plus a per-mode
switch for the derived rows. It ships with an empty default: **a card's designated abilities and
their controls ARE the section.** The stick primer ("Left stick — steer") used to be authored on
the panel itself, which put it on every card whether or not it earned the space and left nowhere
to say "this mode's section opens with THIS" — editing what a mode shows is now editing that one
asset, never a panel, a scene, or a prefab. The panel's own serialized list survives only as the
fallback for a project state with no library asset.

**Ability rows are DERIVED, all the way down.** The hull's own `ElementalAbilityMapSO` names the
ability and the `InputEvents` it rides, `InputHintBindingMap.BindingFor` turns that into a
physical control, and `ControlGlyphSetSO` turns the control into artwork *and* into the name used
in the sentence — the same chain the ability lockup uses (`Docs/ABILITY_LOCKUP.md`). Nothing is
authored per vessel here, so re-binding an ability moves its whole row with it and a wrong label
is structurally impossible.

The headline is a sentence, not a noun: **"Press RT to activate Drift"**, with the
`abilityHeadlineFormat` / `passiveHeadlineFormat` strings on the panel as the only copy.

Three states are drawn honestly rather than papered over:

| State | What is drawn | Why |
|---|---|---|
| a passive ability (no input) | `"<name> (passive)"`, no chip, no recharge | there is no button to show and nothing to recharge |
| a pad control with no keyboard equivalent | no chip and no control name, on keyboard | a pad glyph shown to a keyboard player is misinformation |
| an unauthored map slot (`"(open design slot)"`) | no row at all | drawing it promises an ability that does not exist |

Rows run **charge → mass → space → time**, the fleet's ability-row order, so the block reads
left-to-right the way the in-game HUD row does. A mode listing several hulls (`VesselClassType.Any`)
still draws the mode's **authored** rows — whatever the library says is true whatever you end up
flying — and no ability rows, because naming one of several hulls arbitrarily would be worse than
none.

### 4.1 The icon animates the way it animates in the game

Not a decorative pulse. The row whose turn it is replays the **ability lockup's own three beats**:

1. **press flash** — `AbilityLockupStyleSO.pressFlashColor`, decayed rather than switched off;
2. **the recharge veil** — a *clockwise* radial sweeping off the icon, `cooldownVeilColor`;
3. **the ready flash** — `cooldownReadyFlashColor`, the beat the player is actually waiting for
   and the loudest thing the card ever does.

Every colour comes out of `Resources/AbilityLockupStyle`, the same asset the HUD reads, so the
preview **cannot drift from the game**: retune the recharge veil once and both follow.

Two details carried over verbatim from `AbilityLockupView.BuildCooldownOverlay`, because getting
either wrong looks like a bug rather than a difference:

- **`fillClockwise = false` is what reads as clockwise.** The veil *depletes*, so the flag names
  the direction the wedge is drawn and the edge the player watches is its far end travelling the
  other way. True would draw the wedge clockwise and therefore retreat anticlockwise.
- **The veil and the flash are siblings drawn after the icon, never children of it.** They have to
  darken and light the icon — and a child would inherit the icon's scale, which this row animates,
  and so draw at the wrong size on every pulse.

Both overlays are built **lazily**, on the first row that needs them, and sized from the icon's own
rect. A row that never demonstrates a recharge — a flight axis, a passive — builds neither and
draws neither.

### 4.2 One sweep, not N loops

One phase advances in the panel: the row whose turn it is plays the three beats, every other row
is dimmed, and the highlight wraps off the last row onto the first without a seam. So the block
teaches one control at a time in the game's own visual language, and an off-screen panel costs
nothing (`Update` returns on its first line). Rows scale and fade only; nothing writes a rect, so
a row sits inside a layout group without fighting it.

### 4.3 The row reads correctly on the simplest prefab

A row needs exactly **one text field**. Given both a headline and a description field it uses
them; given only a description it writes the headline first and the detail on the next line. The
block has to be right on the plainest prefab anyone would author — an icon and a line of text —
because that is what a controls row actually is.

Ability ICONS are matched off the vessel asset by NAME (`SO_Vessel.Abilities` ↔
`ElementalAbilityEntry.AbilityLabel`). No match is an ordinary answer: the row keeps its prefab
sprite and the element petal still says which element owns the slot.

### 4.2.1 An ability's icon comes from that vessel's own HUD

The HUD is the authority on what an ability looks like, and it is keyed by **element** — which is
exactly the key a row already has (`VesselHUDView.TryGetAbilityIcon`). The vessel's HUD prefab is
**read, never instantiated**: a prefab asset's components are inspectable as they are, so this
costs one `GetComponentInChildren` per card.

Matching the vessel's ability *assets* by name was the first attempt and it silently found
nothing — `SO_VesselAbility.Name` and `ElementalAbilityEntry.AbilityLabel` are authored
independently and do not agree — so every row fell back to the prefab's placeholder and the
Sparrow's card showed four identical marks. **A name match between two lists nobody keeps in step
is a lookup that reports success by showing the wrong thing.** It survives as the fallback for a
vessel whose HUD binds no icon for that slot (three of the fleet bind none at all).

`VesselPrefabContainer` **must be wired** — unlike the glyph set and the bars config it does not
live in `Resources`, so there is no load to fall back on. The panel warns once rather than quietly
drawing placeholders.

### 4.2.2 The panel owns its row container, all of it

`HideForeignRows` switches off anything in the container the panel did not build. The thing that
is reliably *not* its own is the hand-authored row the wirer cloned into a prefab: it kept
rendering its placeholder copy ("Press RT to active drift") above every real row, on every card,
whatever hull was selected — so a Sparrow card advertised a Dolphin ability. A panel that owns a
container has to own all of it; leaving one child to the scene is how that happens.

### 4.2.3 Every row goes down before any goes up

`Show` deactivates the whole row list first, then builds. Deactivating only the *tail* — rows the
new card did not need — leaves a row visible whenever the new hull has at least as many as the old
one, which is how a card kept showing the previous vessel's ability: the row was not stale data,
it was a row nobody rebuilt because the count happened to match.

### 4.3.1 An authored ability description is a DESIGN NOTE, not player copy

`ElementalAbilityMapSO.AbilityDescription` runs to several hundred characters of mechanism — the
Dolphin's four are essays about multipliers and cooldown curves. Quoting one whole buries the row
it belongs to and every row under it, which is exactly what the first build did.

Rows show the **first sentence**, hard-capped (`descriptionCharacterCap`, 120): that sentence is
reliably the summary and the rest is rationale. `DescriptionStyle` can select `None` (headline
only) or `Full` for a vessel whose descriptions are genuinely player copy. The cap breaks on a
word — an ellipsis mid-word reads as a bug rather than as a trim.

**Rows go under the scroll view's `content`, never the block root.** A row parented to the root
sits outside the viewport's mask and draws over everything below it, which is the overlapping wall
of text a scroll view gets added to fix. The shipped prefabs parent their rows correctly; a
hand-built panel must too (`VesselControlsPanel`'s row container is the scroll `content`).

### 4.4 The briefing is ONE text field, cycling

The description and the tips are the same voice answering the same question at different depths,
so they take turns in one place rather than stacking into a wall of copy beside a preview window.
A permanently-held second line would also mean authoring for the worst case: a card with four tips
needs four lines of space that a card with none leaves empty.

The order is **description first** — a player who has just opened the card is asking "what is
this?" before "how do I play it?" — then each tip, then back. The description holds longer than a
tip (`descriptionExtraDwell`), because it is the card's own answer. A card with no tips never
rotates.

## 5. AI are PLACED on domains, and kicking one removes its placement

There is no AI object to remove yet — the bots are spawned by
`ServerPlayerVesselInitializerWithAI` once the scene loads — so the roster works on the
**placement list**, `ArcadeGameConfigSO.AIDomains` (one entry per bot, in placement order),
which the launch pipeline hands to `GameDataSO.RequestedAIDomains`. The spawner seats bot *i*
in entry *i* and falls back to its balanced pick past the end of the list, so an empty list is
exactly the old auto-balanced behaviour.

**The Add AI toggle** (the control formerly labelled FILL AI — same scene wiring, new meaning;
relabel the TMP text to "ADD AI" in the editor) arms placement: while it is on, tapping a
domain tile seats an AI **on that domain** instead of picking your own, one bot per tap, up to
**the house four seats total** (`MaxMatchSeats`, humans included — the same four the old fill
toggle used; a lobby of twelve bots is not what Add AI means), further clamped by the card.
Toggle off to stop placing. Host only — the toggle hides for clients and every handler
double-guards on `IsClientMode`.

**The ✕ lives ON the tile chip, because the chip strip IS the roster the player looks at.**
`DomainAvatarChip.SetKickable` shows it on placed-AI chips (host only); clicking removes THAT
placement (`HandleKickAIRequested(ordinal)`). The prefab takes an authored `kickButton`; until
that art lands, an unwired chip builds a plain functional ✕ from primitives (a small disc with
two crossed bars) and steps aside the moment the field is wired. Balanced top-up chips get no ✕
— there is no placement to remove. The `LobbySlotRow` seats keep their own ✕ for layouts that
use a roster row.

**An explicit placement OVERRIDES the DomainCount prefix.** `DomainCount` is a Jade→Ruby→Gold
prefix and it is clamped to the seat count — so with one human, a fresh card sits at two
domains and the old "placed domain must be in the active set" guard silently re-balanced every
Gold placement (the "cannot add to gold" playtest defect). Placing is the host widening the
match: `AddAiToDomain` raises `DomainCount` as far as the clamp allows, and the spawner and the
tile chips honour the placed domain even when the prefix cannot stretch that far (only
`Domains.Blue` falls back to balanced). One trap they both respect: a placed domain is never
written into a count dict that lacks its key — `GetBalancedDomain` requires a domain in BOTH
dicts, and a half-known key sets a `minTotal` no listed domain can match, starving the pick to
its error path.

**A card opens with BASE SEATS only, and placements STACK on top of them** (design calls,
2026-08-27/28): no AI is pre-placed — the old fill-to-four is retired
(`FillTarget`/`MaxFilledPlayers` deleted) — but the card's MINIMUM is honoured from the start:
`BaseSeats = max(MinPlayersAllowed, humans)`, so a min-2 card played solo already carries one
**balanced auto-AI** in its base. A placement adds a NEW seat on top of that base (the third,
then the fourth) rather than replacing the auto seat — which stays, at the balanced pick's
domain, and carries no ✕ because there is no placement to remove. Both `AddAiToDomain` and the
kick recompute the count as `BaseSeats + placed`, and the balanced remainder past the placement
list is what fills the base's auto seats at launch. Placed AI seats wear their domain's **live
signal colour** (`GetDomainSignalColor`, resolved per draw — never snapshotted).

**Default seats follow the humans; seats set by hand stay put** (Yash, 2026-12-12; this supersedes the auto seat
above, which since 2026-12-03 is itself a placement with a ✕). Every AI seat is in `AIDomains`, and
`ArcadeGameConfigSO.AIPlacedByHand` says which kind it is. A seat placed **by hand** (a tile's + AI, a seat moved
with `MoveAiToDomain`) plays where it was put. Add AI on the lineup makes a default seat: the panel picked its team (since
2026-12-30). Every other seat is a **default seat**, the card's minimum or a stepper seat
filling itself. `ReconcileAiPlacements` re-derives default seats on every roster redraw, which includes every human
domain change (`HandlePlayerDomainChanged`), using `ArcadeSeatTerms.ResolveDefaultSeats`: the spawner's balanced pick,
against the humans on the active domains and the default seats before them. Hand seats only settle a tie (since
2026-12-30): when a human moves, a default seat takes the tied domain with the fewest AI placed by hand; when no human
moved (an AI added, moved or kicked), a default seat whose domain still ties stays, so building a roster by hand never
makes it jump; and a re-opened card keeps a default seat where it launched while that team still ties. Why the tie: a default AI on Ruby, one put on Jade by hand, then the pilot took Gold, and the default AI
hopped onto Jade (Bidipta, Slingshot). Why default seats follow the humans at all: Slingshot launched the pilot and a default bot on Gold. The default
seats had been placed once (and replayed from the remembered roster) against where the pilot stood before their own
remembered or squad domain landed. Tests: `DefaultSeatsFollowHumansTests`, including a guard that every
`Minigame*.unity` seats pilots through `ServerPlayerVesselInitializerWithAI`, so no mode needs its own fix.

**Clients follow the roster in REAL TIME.** Every placement and kick broadcasts
(`ArcadeConfigSyncManager.NotifyRosterChanged` → playerCount, domainCount, the placement list as
ints); the client mirror (`HandleRosterChangedOnClient`, behind the same two-instance gate as
the open handler) lands them in its config and redraws — placed bots on their exact tiles with
no ✕ (kicking is the host's), the balanced remainder recomputed over the same replicated player
data the host used.

### 5.1 Ready lights are a COUNT, not an identity

`ArcadeConfigSyncManager` replicates **how many** humans have confirmed, not **which**. So seats
light in roster order as that count climbs — with the local player's own seat exact, since that
one is known locally without the wire. Ordering the local seat first would reshuffle the row as
players join, so it keeps its place and simply reads true.

Per-seat identity needs the sync manager to replicate the ready SET. Until it does this is the
honest reading, and it is right in the case players actually watch (their own).

### 5.2 Every domain is unlocked

**Every domain is always pickable.** Tiles used to be dimmed and made non-interactable outside
`ActiveDomains[0..DomainCount-1]`, which reads as "Gold is locked" — a progression claim the game
makes nowhere else. The domain count is a property of how the MATCH is scored, not a gate on which
colour a player may fly.

**The toggle may live on the PANEL or inside a `LobbySlotRow`.** The one-panel layout puts it beside
the domain tiles — where the AI it places actually land — so `ArcadeLaunchPanel` takes an optional
`fillWithAIToggle` of its own. Whichever is wired raises the same event and both may be wired at
once.

**AI seats are previewed under the domain each bot will really join.** The bots do not exist yet —
`ServerPlayerVesselInitializerWithAI` spawns them in the game scene — so these chips preview a
roster rather than showing one. A PLACED bot's chip sits exactly on the tile the host chose (the
same first-N rule the spawner applies); only the top-up seats run the spawner's own
`BuildActiveDomains` / `BuildHumanCounts` / `GetBalancedDomain` over the same counts it will use,
because a preview that distributed them its own way would be a promise the match then breaks. The
avatar is random per chip because a bot has no profile to read one from, and four seats showing
icon 0 read as one player repeated.

One ordering rule: `ClearStaleChipsFromAllStrips` removes **every** chip under a strip, AI included
— it cannot tell one from a hand-placed leftover and should not have to — so `SpawnChipsForAllPlayers`
rebuilds the AI chips itself rather than leaving it to whichever call happened to run last.


#### 5.2.1 Chip placement bugs, both structural

- **Every AI chip landed under one domain** because placement read
  `gameData.RequestedDomainCount` — written only at COMMIT, defaulting to 1 — so the active set
  was `[Jade]` alone and "balanced" meant "all on Jade". Placement now reads the LIVE
  `config.DomainCount`, and with every tile unlocked the default domain count is **3**, so both
  the chips and the real match's backfill spread across the triad. Chips also rebuild only when
  what they SAY changes (count / domain count / human placement) — reshuffling avatars on every
  ready-count tick read as the roster changing when it had not.
- **A player's second domain pick vanished their avatar** whenever the chip had been destroyed
  (modal close, panel switch) while the NetDomain subscription survived — the move handler hit a
  missing chip and silently returned. It now SELF-HEALS: the event that exposes a missing chip is
  the one moment we know it is missing, so it respawns under the player's current tile. And since
  each panel carries its own tile strips, a panel switch re-homes every chip onto the new panel's
  strips instead of leaving them stranded under hidden ones.

### 5.3 The controls block: three marks per row, in two sections

**An ability row is a GLYPH, an ICON and a NAME.** No sentence. "Press RT to activate Boost Ring"
spends a line restating the glyph beside it, and the authored `AbilityDescription` is a *design
note* — several hundred characters of mechanism, written for engineers — which buried the row it
belonged to and dragged in prose about other modes entirely. That prose is where "Skim Race talks
about jousting" came from: the Squirrel's four abilities are Skimming / Trail Volume / Skimmer Reach
/ Boost Ring, none of which mentions a joust.

**The block is sectioned**, the way the Froglet Master Tool groups its own categories: a heading,
then the things under it. `VesselControlRow.BindSection` draws a heading using the SAME prefab with
its control parts switched off — a separate header prefab is one more asset to author and keep in
visual step, for a row that is a piece of text. A heading whose section turned out empty is taken
back, so a vessel with no authored rows never shows a bare "CONTROLS" label.

**Every row animates, headings never do.** The sweep runs over an index list of control rows
(`_sweepRows`), not over every row: leaving headings in it would spend a beat of each cycle
highlighting a word and make the travel visibly stall twice a pass. A flight row now flashes on its
turn like an ability does — a row that only dims and brightens reads as *disabled* next to one that
flashes — and only the RECHARGE stays conditional, because only an ability has one.

**A hull is shared across modes, so a mode may narrow what its card says.**
`ModeControlsLibrarySO.ModeEntry` gained two fields:

- `Abilities` — show only these elements. Empty means all four, which is the right default: they
  are the vessel's abilities and the vessel is what you fly. It exists because Skim Race and Joust
  are *both* the Squirrel, so without it the two cards say exactly the same thing about two very
  different games.
- `Vessel` — describe this hull whatever the card lists. For a card listing several (Scurry 3,
  Brood Rush 6, Freestyle 6) the panel previously required *exactly one* and drew no ability rows at
  all, so those cards showed an empty block. It now falls back to the card's FIRST vessel, and this
  field names a better one. "Nothing" is not more honest than "one of the hulls you may fly", it is
  just less useful.

### 5.4 The chip is the row's reason to exist — and its wiring is checked, not assumed

The first wirer pass bound only `icon` and `descriptionText`, so every card drew ability icons with
**no button beside them** — the exact thing the row template authored its `GlyphIcon` child for —
and section headings drew nothing at all, because `BindSection` wrote only through `nameText`,
which was also unwired. Two symptoms, one wiring function.

- `WireControlRow` now binds `chipGlyph` by NAME (`GlyphIcon`/`Glyph`/`ControlChip`/`Chip`, never
  "the first Image" — that is the row background), and CREATES a `GlyphLabel` TMP under the chip
  when the template authored none, styled off the description text. Without the label a keyboard
  player sees nothing where a pad player sees a button — not the honest blank (that is for a
  control with no keyboard equivalent) but a missing widget.
- `BindSection` draws through whichever text the row HAS (`nameText`, else `descriptionText`) —
  a heading that only knows the nicety field does not exist on the one prefab everyone authors.
- `Bind` restores the prefab's own icon sprite when a row gets none: rows are reused across
  cards, so "leave the sprite alone" meant "keep whichever ability's icon was here last".

The glyph chain itself needed nothing: `InputDeviceIconSetSwitcher.Current` defaults to a pad set,
the Squirrel's `OnlyLeft/RightStickAction` map to the triggers, and `ControlGlyphSet` carries
sprites plus LSHIFT/RSHIFT labels.

### 5.5 The objective is a BOX, not a row — and it counts UP

"How you win" no longer opens the CONTROLS section as a text row. It lives in the panel's
**objective box** (`ObjectiveBoxView`): the word OBJECTIVE, the mode's **metric icon** (a crystal
for Scurry, the joust mark for Joust — resolved through `ModeControlsLibrarySO.IconForMetric`
over the hand-authored `ObjectiveIcons` table), and a **live counter that only ever counts up**.
There is deliberately no "/ target": the box says what scores, and the number rising says it is
working — a target label turns a taste of the mode into a chore bar. The modal binds it at
card-open (`MinigameLaunchPanel.BindObjective(definition.ObjectiveMetric,
definition.ObjectiveText)`) and feeds it from the preview session's `OnObjectiveProgress`
(delta, total) — the same runner progress the old beside-the-window HUD read.

Scoring in the preview also fires the **micro toast** (`PreviewMicroToast`): "+N ⟨metric icon⟩"
popped at the same screen position the in-game toast feed uses, latest-wins, hold-then-fade —
while the objective box **pulses** its icon and counter on the same event. One scoring beat,
two readouts, both driven by the one `NotifyObjectiveProgress` call so they cannot disagree.

**The flash wears the scoring player's DOMAIN colour, resolved live at each event.** The modal
reads `gameData.LocalPlayer.Domain` → `SO_ColorSet.GetDomainSignalColor` (through
`GameDataSO.ThemeManagerData.ColorSet`, the path every domain-tinted UI reads — never
snapshotted, per the domain-sync rule) and hands the colour down with the event: the toast wears
it outright, the objective box lerps its icon + counter toward it at the pulse's peak and back
to the authored rest as it decays. Re-pick your domain on the roster and the very next tick
flashes the new colour.

Consequently `Tools/Build/author_mode_controls_library.py` is now a **retirer**: it removes the
one objective row per mode it used to seed (matched by headline == that mode's `ObjectiveText`)
and still creates a bare entry per previewable mode so the `Abilities` filter, `Vessel` override
and `ShowAbilityRows` have a home. Hand-authored rows pass through untouched. With every
entry's `Rows` empty, `BuildSection` takes the CONTROLS heading back and a card shows the
objective box + ABILITIES only — no scrolling.

### 5.6 A pressed ability lights its row

While the preview window holds focus, physically holding an ability's control lights that
ability's row in the controls block — the panel is a live legend, not a poster.
`VesselControlsPanel` records each row's `HintBinding` as it builds (`RecordBinding`), and
`DriveLivePresses()` polls the actual devices (`Gamepad.current` / `Keyboard.current`) per
frame, calling `VesselControlRow.SetLivePress(bool)` — the row's existing press-flash colour
held at full alpha for the duration of the hold. Gated on `ModePreviewWindow.AnyHasFocus`, the
same gate every direct device poll honours while the pad belongs to the vessel; headings and
rows with `HintBinding.None` never light.

## 6. The preview follows the intensity row

`ModePreviewDefinitionSO.PreviewCellsByIntensity` is the same shape the mode's own scene uses
(`Cell.CellTypeChoiceOptions.IntensityWise` over a `CellConfigs` list, index 0 = intensity 1),
and `ModePreviewArena.Stand` now takes the **resolved config** rather than reading one off the
definition — which arena a mode previews is a function of the chosen intensity, and the arena
has no business knowing where that number comes from.

An intensity past the end of the list **clamps to the last entry**, matching `Cell.IntensityIndex`
exactly: a mode offering four intensities against two authored arenas serves the same arena for
3 and 4 in the real scene, and a preview that disagreed would be lying about the game.

**The rebuild is gated on the arena actually differing** (`ArenaVariesByIntensity` plus a config
comparison). Standing a satellite costs a multi-second cell build and a networked hull swap, so
rebuilding an identical world would make the intensity row feel broken while changing nothing on
screen. A mode whose intensity is not an arena at all — Skim Race's track length, the Maelstrom's
pool — authors one cell and is never rebuilt.

Lists are authored by `Tools/Build/author_preview_intensities.py` (`--check`), which copies each
one **from the mode's own scene**: the scene is the authority, and any second list is a second
answer. It is read-only on scenes and idempotent.

| Mode | Arenas | Note |
|---|---|---|
| Cleave | 5 | the cage's rind count IS the intensity |
| Dog Fight, Salvo's twin arena | 4 | the shared Boneyard configs |
| The Bends | 4 | Rampage's arena, referenced not forked |
| Wildlife Liberation | 4 | |
| **Rampage** | **1, deliberately** | its four configs hold an *identical* 9,830-prism forest and differ only in crystal count and wildlife scale — and a satellite has **no `CrystalManager`**, so the one thing that varies is the one thing a preview cannot draw. Excluded in the script with that reason recorded. |
| the other 12 | 1 | their scene Cell is not `IntensityWise` — the preview correctly does not change |

## 7. The Maelstrom's intensity ladder

`MaelstromDataSO.IntensityTiers` is a **cumulative** ladder over `GameQueue`: a run at
intensity N draws from every tier up to and including N, so raising the lobby's intensity
widens the draw as well as raising each game's own intensity ceiling.

A tier lists what it **adds**, not the full pool. Authoring the full pool per rung means every
new mode has to be pasted into four lists, and the day one is missed the pool silently shrinks
at that intensity.

| Intensity | Adds | Pool |
|---|---|---|
| 1 | Joust, Skim Race, Scurry | 3 |
| 2 | Rampage, Cleave | 5 |
| 3 | Scarab Scramble | 6 |
| 4 | The Bends | 7 |

> **Skim Race *is* SkimRace.** `ArcadeGameSkimRace.asset` carries `DisplayName: "Skim Race"` —
> they are one mode, not two. Anything that reads like a pool of "Joust, SkimRace and Skim Race"
> is naming the same card twice.

**An empty ladder keeps the legacy pool** — every queued mode drawable at every intensity — so
an un-authored asset is never left unable to draw, which would be a mode that cannot start.
`GameQueue` stays the full roster: the hub's pool string, the loading splash and the launch
panel's list all still read it, and the list draws locked modes *greyed rather than hidden*,
because a list that only grows tells the player nothing about what they are missing.

`MaelstromController.DrawNextRound` draws from the filtered list. Repeat-avoidance maps
`CurrentGameIndex` (a `GameQueue` index) **into** that list first — at low intensity the two
index spaces are not the same, and treating them as one would avoid the wrong mode.

Adding a mode to the roster is unchanged and still governed by
`Docs/MaelstromSystem/ARCHITECTURE.md`: domain-scored, scene in Build Settings, player/domain
range containing the Maelstrom card's. Dog Fight and Salvo are **not** in `GameQueue` yet — the
ladder cannot admit a mode the roster does not hold.

## 7.5 The Maelstrom lives in its OWN window — but not its own authority

Its layout shares almost nothing with a minigame card's (a clip instead of the live preview, a
pool list instead of the controls block), so it is a separate modal GameObject —
`MaelstromGameConfigurationModal`, `ModalWindows.MAELSTROM_GAME_CONFIGURE`.

**It carries a plain `ModalWindowManager`, never a second `ArcadeGameConfigureModal`.** Closed
modals in this project stay ACTIVE — `ModalWindowManager` hides through the CanvasGroup precisely
so `OnEnable`/`OnDisable` keep firing for children — so a second configure-modal instance would sit
subscribed to `ArcadeConfigSyncManager` alongside the first, and a client's commit would open both.
One window, one authority: `ArcadeLaunchPanel.hostModal` is how a panel says "I live in that
window", and the one modal still owns every decision.

Three consequences:

- **`ArcadeGameConfigureModal.OpenFor` is the entry point a card tile calls**, replacing
  `ModalWindowIn()` + `SetSelectedGame()`. Which window opens has to be decided *before* anything
  is shown; opening the arcade window first and closing it a frame later would flash the wrong
  window every time a player picks the Maelstrom.
- **`Hide()` on a panel with a host modal closes the WINDOW and leaves the content alone.** The
  window animates out over half a second and deactivating the content under it would cut that off
  mid-frame.
- **A close from the window's own controls is routed back through the modal.** Its X and gamepad B
  call `ModalWindowOut` directly, which is a window animating out — not the session ending, with
  clients still holding the modal open and a satellite arena still standing. `OnHostModalClosed`
  turns it into a real `CloseAndNotifyClients`, behind a reentrancy guard because that close then
  closes the window that reported it.

**`launchPanels` is necessarily a scene-instance override.** The arcade modal is a prefab and the
Maelstrom panel is a scene object, and a prefab cannot reference a scene object. It is legitimate
here rather than the drift `Docs/GAMECANVAS.md` warns about, because Menu_Main is the only scene
these modals appear in — but it is the reason the wirer writes the whole setup into the scene
instead of splitting it across two files.

## 8. The pieces

| Piece | Location | Job |
|---|---|---|
| `ArcadeLaunchPanel` | `_Scripts/UI/View/ArcadeLaunch/` | The contract: which controls a panel exposes, what the modal may ask of it |
| `MinigameLaunchPanel` / `MaelstromLaunchPanel` / `ArenaLaunchPanel` | same | The three concrete panels |
| `VesselControlsPanel` / `VesselControlRow` | same | The hull's abilities and their controls, derived |
| `ModeControlsLibrarySO` | `_Scripts/UI/View/ArcadeLaunch/` | Per-mode authored rows for the controls block; `Resources/ModeControlsLibrary`, default empty |
| `LobbySlotRow` / `LobbySlotView` | same | Seats, ready lights, the AI kick, the fill toggle |
| `GameBriefingView` | same | Description + rotating tips |
| `AIDifficultyPicker` | `_Scripts/UI/Elements/` | The Easy / Medium / Hard / Legendary row (§3.3) - draws and raises, never decides |
| `author_ai_difficulty_row.py` | `Tools/Build/` | Writes that row into `ArcadeGameConfigureModal.prefab` (`--check`) |
| `MaelstromPoolListView` / `MaelstromPoolEntry` | same | What this intensity can draw |
| `ModeVideoView` | same | The Maelstrom's clip |
| `ArcadeGameConfigureModal` | `_Scripts/UI/Modals/` | Still the one authority on config, commit, ready-up and launch |
| `MaelstromDataSO.IntensityTiers` | `_Scripts/Utility/DataContainers/Maelstrom/` | The ladder + `GamesForIntensity` / `UnlockIntensityOf` |
| `ModePreviewDefinitionSO.PreviewCellsByIntensity` | `_Scripts/ScriptableObjects/` | Per-intensity arenas + `ResolveCell` |
| `author_preview_intensities.py` | `Tools/Build/` | Copies those lists from each mode's own scene (`--check`) |
| ~~`ArcadeLaunchPanelWirer`~~ | *retired* | **Gone — scaffolding, its job done.** It built `AbilityControlRow.prefab` and `MaelstromPoolRow.prefab`, added and wired every panel component, and registered the Maelstrom window; that output is on the branch and the prefabs are now hand-maintained. Recover it from git history if the panels ever need rebuilding from nothing. |
| `ObjectiveBoxView` / `PreviewMicroToast` | `_Scripts/UI/View/ArcadeLaunch/` | The objective box (metric icon + count-up counter, no target) and the "+N" toast — §5.5 |
| `ModeControlsLibrarySO.ObjectiveIcons` | same asset | The ONE metric→sprite table both objective surfaces read. **Hand-curated, not generated**: the three crystal metrics wear `ElementIcons/OmniCrystal_Active`, jousts `HuntIcon-PLACEHOLDER`, prisms-destroyed `Silhouettes/BigGapBlock`; goals, lifeforms and combat wear the generated white silhouettes in `_Graphics/ObjectiveIcons/` (`Tools/Build/gen_objective_icons.py` regenerates those). Swap any of them in this one table — nothing else reads a metric's art |
| `ModeMapWindow` | `_Scripts/Editor/` | **Permanent.** FrogletTools > Game Modes > Mode Map — a master–detail view shaped like the arcade page itself: pick a game on the left, and the right half is that card's page in sections. OBJECTIVE (the metric icon at 72 px, metric + text editable), VESSELS (one picture-button per hull the card lists; clicking opens that hull's detailed section — its four abilities with their pad · keyboard controls and L5 upgrades, read live from its `ElementalAbilityMapSO`. The ability and upgrade NAMES are **editable in place** — they write into the map asset through a SerializedObject, so the HUD and every card follow; each line wears its element's petal SHAPE (`ElementalBarsConfigSO` — element identity is shape, never colour) and carries a per-line "this card" toggle that writes the mode's element filter. Plus "Describe THIS hull on the card" to set the library's hull override, and a scanned every-vessel-in-the-project list with Add-to-card for new hulls), CONTROLS BLOCK (ability-rows toggle + the element filter as four plain toggles; all-four-on stores as no filter), SEATS & INTENSITY, and ping buttons to every asset behind the page. **Scan** re-reads the whole project so a newly added vessel/card/rule appears. Drift is stated in plain sentences at the top of the page (metric vs the mode's own `ScoringRuleSO`, metric with no icon, no card); every edit goes through SerializedObjects, lands in the change ledger, and Validate & Push FAILS while any metric drifts from its rule. Spawn block, ability CONTROLS and unlock levels stay read-only (script-authored / gameplay wiring) |

Authored data: `SO_ArcadeGame.Tips` (per-card play tips) and `SO_ArcadeGame.PreviewVideo`
(**Maelstrom only** — every other card previews live and must never fall back to a clip).

## 9. Known limitations

- **Not verified in the Editor.** The UI these components attach to was authored in parallel
  with them; nothing here has been through play mode. Everything in §1–§7 is reasoned from the
  code it sits on, not observed.
- **Ready lights are a count** (§5.1). Per-seat identity needs the sync manager to replicate the
  ready set.
- **`SO_ArcadeGame.Tips` is empty on every card.** The briefing then shows the description and
  never rotates — the correct resting state, not a degraded one — so the panel is right but says
  less than it could until tips are written.
- **One glyph set serves both pad families**, inherited from the ability lockup: a PlayStation
  player sees Xbox `A`/`B` on the Sparrow's rows — and now reads them in the sentence too
  ("Press RT to…"), since `ControlDisplayName` uses the same one-family vocabulary. Closing it is
  one field on `ControlGlyphSetSO` and would fix both surfaces at once (`Docs/ABILITY_LOCKUP.md`).
- **The controls library ships EMPTY** (`Resources/ModeControlsLibrary.asset`: no default rows,
  no mode entries), so every card shows abilities alone until somebody authors a mode's rows.
  That is the intended default, not a stub — but per-mode teaching copy (a Joust card explaining
  the joust, a Scramble card explaining the juke steal) is authored content waiting on a pass.
- **Browsing cards stands and strikes a satellite arena per selection**, plus a networked hull
  swap for a vessel-locked mode — the pre-existing cost recorded in
  `Docs/ModePreview/ARCHITECTURE.md §7`, now paid on intensity changes too for the four modes
  with per-intensity arenas.
- **The party-sync repairs in §3.1.1–§3.1.2 have not been through a real party.** They are
  reasoned from the code and the reported symptoms; the reconcile in particular deserves a
  three-machine pass (host opens a card, one guest flying, one guest cold-joining, host backs out
  and picks another). The self-heal ticks once a second, so a guest can be up to a second behind
  the host on a missed edge — deliberate, and invisible next to the modal's own open animation.
- **A guest cannot dismiss the host's lobby**, by design (§3.1.1): gamepad B is refused in client
  mode and a local close is undone by the reconcile. If a guest ever needs a legitimate way out —
  "leave this lobby" as distinct from "close this window" — it has to be a real request to the
  host, not a window close, or it is the stuck-guest bug again.
- **The AI difficulty row (§3.3) has not been seen in the Editor.** The prefab objects were
  authored as YAML by a script and the C# type-checked against stubs; the first look in play mode
  is owed - the row's position under the intensity row, the plates' lit/unlit swap, the controls
  block moving down on Skim Race and back on the next card, and a guest seeing the host's pick.
- **The in-Maelstrom pre-game panel is not built.** The design calls for the same panel between
  rounds *without* the domain row (domain cannot change mid-tournament); that lives in the
  Maelstrom scene and is deliberately left for its own pass.


---

## 10. What the two-screen path left behind, and its removal

The configure-then-pick-a-vessel pair of screens had been inert in the scene for a while — its
Screen-2 references nulled, its roots hidden — while the code still carried both paths. It is now
gone from the code too:

| Removed | Why it was dead |
|---|---|
| `configurationDetailView` / `gameDetailView` + `SetScreenActive` and the four `Show…Screen` methods | nothing navigates between screens any more |
| the ship summary view (`shipNameText`, `shipPlaceholderIcon`, the two icons, …) | Screen 2 drew it |
| `previousShipButton` / `nextShipButton` + `OnNextShipClicked` / `OnPreviousShipClicked` | every arcade mode locks to one hull, which is what collapsed the flow |
| `confirmConfigurationButton` / `backFromGameSelectButton` + `OnConfirmConfiguration` and the three back handlers | the commit moved to card-open (§3) |
| the legacy `intensityButtons`, `domainInfoItems`, `startGameButton`, `waitingForOthersLabel`, `previewWindow` | the panel carries all five |
| `dpadRowHighlights` + the highlight machinery | the list was empty in every scene instance; the Confirm row it also served is gone |
| `shipClassTypeVariable` | the SAME asset `GameDataSO.VesselClassSelectedIndex` points at — the modal wrote one variable twice |
| `ArcadeConfigSyncManager.NotifyScreenChanged` / `OnScreenChangedOnClient` / its ClientRpc | its only caller was that navigation |

**Two things that look legacy and are not.** The player-count and domain-count steppers live under
the old `ConfigurationDetailView`, but the scene's `MinigameLaunchPanel` was added onto
`ConfigurationContent` — that root's parent, still active — so the steppers are on screen and
driving live config. And `selectedGameName` / `selectedGameDescription` /
`selectedGameFavoriteIcon` are still written on every card open; the panel draws its own copies,
but these are not provably off-screen, so they stayed.

**The dead YAML went with the code.** A `UnityEvent` persistent call to a deleted method logs an
error on every press, and a prefab-instance modification naming a deleted field is never pruned by
Unity — so both were stripped from `ArcadeGameConfigureModal.prefab` and `Menu_Main.unity`. The
buttons those calls sat on still exist and are now inert; delete them in the editor when the
layout is redesigned.

**Left alone as out of scope:** `configChangedEvent` / `RaiseConfigChanged()`. The channel is
raised and nothing subscribes to it, in code or in any scene — a removal candidate, but a SOAP
integration point rather than part of the two-screen path.

## The Maelstrom pool list is a Toy Box VARIANT ROW

> **Superseded 2026-10-25 (kept for the lesson below).** The style-B configure windows (`a326296f6`,
> 2026-10-15) moved the pool list out of `Menu_Main` into `ConfigureMaelstromView.prefab`, with its own
> row, `ConfigurePoolRow.prefab`; both are authored by `Tools/Build/author_menu_configure.py`. The
> `MaelstromPoolRow.prefab` this section describes was then referenced by nothing, and its generator,
> `author_maelstrom_pool_cards.py`, had no grid left to patch, so both were deleted
> (`Docs/REFACTOR_BACKLOG.md` S62). What still holds is the rule at the end of the next paragraphs: a
> card slot is a promise about what the data means.

`MaelstromPoolRow.prefab` was a 228×170 chamfered PNG drawn **Simple** — stretched — into a 260×80
grid cell, carrying one centred label and nothing else. That is the trap §4.1.8 of
`Docs/HomeHub/ARCHITECTURE.md` records for the toy cards and `Docs/GAME_MODE_TOPBAR.md` for the goal
stack (a low-resolution plate upscaled on every display: the pixelated bent corners), squashed to
3.25:1 on top of it. And it said only the mode's NAME, so sixteen rows of a ladder whose entire
subject is *which rung a mode enters on* told the player nothing about the ladder.

It is now the Toy Box's **variant row**: the same two chamfered sprites (`Group 1585.png` body,
`Rectangle 1127 (2).png` rim) drawn **Sliced** at `pixelsPerUnitMultiplier = referencePixelsPerUnit
/ 100`, the mode's name bottom-left and one detail line above it — `TIER 2  ·  SPARROW`. Cell
310×88 against the variant row's 275×88, two columns in a ~713-wide viewport.

**It deliberately does not use the big 400×250 toy CARD, and it deliberately does not fill that
card's portrait slot.** The card's upper two thirds are a baked portrait; a mode's nearest field is
`SO_ArcadeGame.IconActive`, which is the ARCADE GRID's card art and is legacy — **Salvo carries
Rampage's picture and Joust carries Duel for the Cell's**. Filling a portrait slot from a field that
does not mean what the slot wants is the same mistake as the earlier pass that wrote that sprite
over the row's BACKGROUND and turned every row into a cyan slab (`MaelstromPoolEntry.icon` is still
left empty for exactly that reason). The Toy Box's own answer to "this thing has no portrait" is the
accent fill, and a mode has no authored accent either — so the row states facts instead of inventing
art. General rule: **a card slot is a promise about what the data means, not a place to put the
nearest sprite the asset happens to carry.**

The scroll content also gained a `ContentSizeFitter`. Its height was AUTHORED at 1351.7 for a grid
whose rows add up to 903, so the list has always ended in a screenful of nothing, and any cell-size
change makes that worse. A fitter rather than a re-measured literal, because the pool is sixteen
modes today and the whole point of the asset is that adding a seventeenth is one edit.

Authored by `Tools/Build/author_maelstrom_pool_cards.py` (`--check`), which reads the slice
multiplier off the canvas rather than writing it down, and **asserts that the fitter landed on the
pool list's own Content object** — the first cut of that insert anchored on the `m_Layer` line after
the matched body and put the component on whatever object was serialized next (`AvatarSpace`), which
Unity accepts in silence.
