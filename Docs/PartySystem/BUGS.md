# Party System — Open Bugs

> One-line status of every multiplayer bug: [`Docs/Multiplayer/BUGS.md`](../Multiplayer/BUGS.md). Full entries stay here.

Living tracker for party-side issues found in MPPM testing. Companion
to `ARCHITECTURE.md` (locked design), `REFACTOR.md` (active refactor
queue), and `../NetworkDiagnostics/ARCHITECTURE.md` (catch-block diagnostics).

Presence-lobby-specific bugs (B1, B4, B6 from the old tracker) moved
to `../PresenceSystem/BUGS.md`.

Statuses: 🔴 open · 🟡 investigating · 🟢 fixed (commit) · ⚪ deferred.

| ID | Title | Confidence | Status |
|----|-------|-----------|--------|
| B2 | `ObjectDisposedException` (semaphore) on Play-Mode abort / fast invite-accept | Root-caused & fixed | 🟢 |
| B3 | TC4 bounce leaves 2 vessels + dead controls | Fixed-by-construction | 🟢 |
| B5 | TC2/TC4 second joiner fails to join | Root-caused 2026-09-16: a leaked fauna `NetworkObject` (B16 via **six** producers that skipped `FaunaNetworkSync.ServerSpawn` — three found by reading, three by the new gate). Seams moved to the funnels, sweep added at connection approval, gate added. Wants a multi-machine pass | 🟢 |
| B7 | Client pair-init runs before remote identity replicates (`InitializePair Player=` empty, vessel-type `Random`) | Verified mostly benign | ⚪ |
| B8 | Host-side phantom-rejoin loop after a client leaves (stale `joined_party`) | Fixed & MPPM-verified | 🟢 |
| B9 | Host-return: one client's vessel stuck in autopilot drift + party domains not reset to menu (Jade) | Root-caused & fixed | 🟢 |
| B10 | Host leaves/disconnects mid-party → client stuck (no bounce-to-solo + "Host disconnected") | Fixed & verified | 🟢 |
| B11 | Idle Relay allocation goes stale; every later join bounces at step 3 | Superseded by B16; recycle reverted | 🟢 |
| B12 | A host can never re-invite a guest who once accepted or declined | Fixed & live-verified | 🟢 |
| B13 | Open-lobby ClientRpc dropped on a syncing / late-joining client | Fixed & live-verified | 🟢 |
| B14 | A host whose NetworkManager was restarted in-process cannot get a new guest through synchronization | Root cause = B16; fixed & live-verified | 🟢 |
| B15 | Nobody is ever shown "in game"; friends list only moves on return to menu | Fixed; live retest pending | 🟢 |
| B16 | Un-spawned fauna NetworkObjects break synchronization for every guest | Root cause; fixed & live-verified. **Recurred 2026-09-16 via three producers that skipped the seam — see B5** | 🟢 |
| B17 | Boot parks forever on a blank Authentication panel when the sign-in loses the race to the splash timer | Root-caused & fixed | 🟢 |
| B18 | A client cannot leave a match at all, and cannot leave a Maelstrom tournament until it ends | Root-caused & fixed | 🟡 |
| B19 | Nothing watches a client's scene transition, so a lost one is a permanent black screen | Root-caused & fixed | 🟡 |
| B20 | A player leaving mid-wait strands the whole party at the ready screen, forever (match AND lobby gate) | Root-caused & fixed; the lobby half did not work and was re-fixed 2026-10-08; both halves passed on Amoebius (5 processes) | 🟡 |
| B21 | A pilot who leaves mid-match takes their ship AND their score out of the arena | Root-caused & fixed; passed on Amoebius 2026-10-08 | 🟡 |
| B22 | The Scoreboard's client exit and rematch caption were never wired (`{fileID: 0}`), so B18's propagated fix was a no-op here | Root-caused & fixed | 🟡 |
| B23 | The arcade card lobby does not follow the host: a flying guest is never pulled in, a guest who missed it once never gets it, a host who changes card cannot move the party, and guests draw phantom AI | Root-caused & fixed | 🟡 |
| B24 | A rate-limited (HTTP 429) session create/join matched NEITHER retry filter, so the retry budget never ran: the guest bounced to its own solo menu and the host fell back to an OFFLINE session, which then correctly hid the online-only party panel | Root-caused & fixed 2026-10-06 from the first MPPM run | 🟡 |
| B25 | Nothing enforced the four-player party size: two simultaneous Joins on a 3/4 party seated a fifth | Fixed 2026-10-08 (one size, 4, enforced by the session's own seats); passed on Amoebius 2026-10-08 | 🟡 |
| B26 | A late online success could still build a Relay session over a live OFFLINE host: the §4.2 invariant was checked only at entry | Fixed 2026-10-08 (re-checked under the mutex and after the shutdown); L1 test + negative control | 🟡 |
| B27 | A late sign-in re-joined the presence lobby of an OFFLINE session | Fixed 2026-10-08; L1 test + negative control | 🟡 |
| B28 | The boot gate's in-attempt retry was unbounded, so "three attempts" was a minimum and the offline fallback could arrive minutes late | Fixed 2026-10-08 (bounded by the per-attempt timeout) | 🟡 |
| B29 | The Join/Accept pre-flight refuses on STALE presence: a party that just shrank reads as "full", and a host that just re-created its session reads as "no longer available" | **Session case fixed 2026-10-09** (an invite and the `partySession` it names now go out in one save; this was "defect 5"); the Count case is open - its cure is Block 5 (push instead of poll) | 🟡 |
| B30 | A party guest's swapped-in vessel never moves, and the gap throws every 250 ms | Root-caused & fixed 2026-10-13; playtest-confirmed by the owner | 🟢 |
| B31 | While a party exists, its session refresh is rate-limited (429) about every 10 s, and the record did not count it | Fixed 2026-10-17 by averaging under 1 GET/s; that did not hold (1,061 party-read 429s, 21-23 Oct) because the presence and party reads still went out in the same second. Fixed again 2026-10-24: every read passes `LobbyReadPacer` (1.05 s apart) and a tick reads one lobby. Needs a two-machine retest | 🟡 |
| B32 | After a guest leaves mid-match, the host's presence lobby answers `NotInLobby` and the host sits in `Reconnecting` for the rest of the session | Root-caused & fixed 2026-10-17: the leaving player hosted the shared presence lobby and its leave DELETED it; the host then never left `Reconnecting`. Needs a two-machine retest | 🟡 |
| B33 | In the editor, a new Play starts inside the PREVIOUS Play's party session (no domain reload), so the first ~30 s fail with "lobby not found" | Root-caused & fixed 2026-10-17: `GameDataSO.ActiveSession` outlived Play and `CreateAsync` no-oped on it. Needs an editor retest | 🟡 |
| B34 | In the editor, `ObjectDisposedException: Cannot access a disposed object. Object name: '$lobby!!!…'` some time after Play stops (Bug Ledger E-c523697cae, all four testers) | Root-caused 2026-10-17 in the SDK source: B33's leaked session meets Wire's Play-exit teardown. The console copy is filtered; the leak is B33 | 🟡 |
| B35 | Every direct join fails: the host logs `NetworkConfig mismatch`, the joiner gets `NetworkManagerStartFailed` and falls back to hosting alone (Caleb and Gradi, five tests 21-23 Oct) | Root-caused & fixed 2026-10-24: 11 of the 31 network prefabs committed a wrong `GlobalObjectIdHash`, and each editor used the wrong or the right one depending on what it had opened in edit mode. Committed Unity's values; the gate fails on a wrong one; each test log records the config. Needs a two-machine retest | 🟡 |
| B36 | The Relay drops the host ("player timed out due to inactivity", "allocation is invalid", transport failure, bounce to the menu with "Connection lost") | Root-caused 2026-10-25: Relay cuts a player it has not heard from for ~10 s, and the transport only pings from the main thread. The owner's three drops each came ~3 s after a Bloomrush scene teardown, in a mode that ran at 190-680 ms a frame on that machine. Freezes are now recorded in the test log and each drop names the one it followed; the freeze itself needs a profile. Measured since: the boot's menu load (10-62 s frames on three machines) and a menu Cell swap (24.2 s returning 76,115 trail prisms; fixed 2026-10-29). **Boot drop fixed 2026-11-01:** the boot loads Menu_Main before its Relay host starts (the bounce paths' order), so that load no longer runs with a live Relay. **Two limits, not one (2026-12-30):** Relay's 10 s is reset by any message to or from the player, so it only cuts a player who is alone; in a party the cut came from our transport's own disconnect timeout, set to 10 s (Garrett's host froze 11.8 s on 28 Dec, kept its Relay link, and both guests bounced). That timeout is now 20 s, which outlasts every party-breaking freeze on record (11.8-17.9 s); not played. A solo host frozen past 10 s is still dropped by Relay, and a freeze past 20 s still breaks a party | 🟠 |
| B37 | "Could not create presence lobby: Object reference not set..." then "[INVITE-SEND] ABORT - presence lobby is null" (Bug Ledger E-6b79cd07f1, E-ca3bc5cbe1; Gradi and Shombith, 2-11 Sep) | Fixed 2026-10-25 (cause likely, not proven: the log kept only the message): the join waits for Unity Services and a sign-in; a create failure the rejoin recovers from is a warning, anything else is logged with its stack; an invite with no presence lobby tells the player. The lobby-less session itself was fixed 2026-10-08 (the boot-time rejoin) | 🟡 |
| B38 | "[PartyInviteController] Recovery failed" after Play stops: "This can only be used during play mode" or "Value cannot be null. Parameter name: asyncOperation" (Bug Ledger E-41b7610878, belac 19 Oct; E-0de9ec6c70, Gradi, Sep) | Root-caused & fixed 2026-10-25: the recovery and the leave-lobby flow awaited the party leave and the Netcode shutdown, and loaded Menu_Main after Play had stopped. Each step after an await now stops once Play has ended or the controller is gone | 🟡 |
| B39 | The ONLINE list shows a player who has only pressed Play: they sit in the presence lobby 7-24 s before their menu is up (the four-player test of 2026-10-30), and an invite or join sent then goes nowhere | Fixed 2026-10-31: a player publishes `ready` the first time their lava lamp is shown (`LavaLampPresence`), and only players with it are listed. Needs a two-machine retest | 🟡 |
| B40 | A failed join leaves the joiner LISTED in the lobby: a Relay step that fails ("join code not found") skips the SDK's own leave, and a Play stopped without a leave keeps the old membership; every later join answers "player is already a member of the lobby" (Caleb's three joins; his presence converge failed every ~22 s for nine minutes) | Fixed 2026-10-31: `StaleLobbyMembership` removes us after a failed party join and, on "already a member", removes the stale membership and joins once more (party and presence joins). **Did not hold on the first press (2026-12-02, Garrett and Will):** the rejoin after the clear was refused "already a member" again, went red, and left the membership for the next press. Fixed again 2026-12-03 (section "B40 again" below): up to two clears with a 1.5 s settle, a final refusal removes us, the policy no longer retries this refusal itself, and a client leave that fails removes us. **Held in play** (5 Dec four-player test and 4 Dec: Kyoki's three joins each cleared a stale membership and seated on the first press, no red error) | 🟢 |
| B41 | Every machine keeps offering JOIN / SPECTATE / REJOIN into a host that froze past Relay's limit: five joins into Garrett's dead session over 4.5 min each tore down the joiner's party and bounced | Fixed 2026-10-31: "join code not found" / "allocation ID not found" classify as Gone ("That party has ended."), and a session a join found Gone is offered to nobody on that machine for 5 min (`DeadPartySessions`), the Rejoin offer included | 🟡 |
| B42 | Pressing REJOIN right after a bounce does nothing ("Already transitioning - ignoring rejoin"), and a host loss reported during a recovery is dropped, leaving the player in a dead party that reads `InParty` (Garrett's re-host died "server didn't answer any BIND message" inside his bounce) | Fixed 2026-10-31: the Rejoin offer waits for the bounce to end, a join pressed during a transition waits for it (20 s), and a host loss during a transition is acted on when it ends if the link is still down (at most 3 recoveries in 90 s) | 🟡 |
| B43 | A HOST with others in its party who presses Join or Spectate ends the party for all of them without a word (Caleb's spectate bounced Shombith; his join bounced Yash and Shombith) | Fixed 2026-10-31: refused before teardown with an authored toast (`PartyInviteController.leavePartyFirstToast`); accepting an invite is unchanged | 🟡 |
| B44 | `NullReferenceException` in `PartyMemberService.SyncFromSession` 0.1 s after a join starts (belac x2, 2026-10-30) | Fixed 2026-10-31: the refresh reads the session after its await and stops when a transition has let it go | 🟡 |
| B45 | The host's machine freezes long enough for Relay to drop it: one 82.6 s frame in a Maelstrom cell swap to Skein, one 39.6 s freeze on the menu after Regatta and a 14.6 s one during the re-host (all Garrett's machine; the other three did the same swap in 1.2-2.4 s) | Investigated 2026-10-31 (section below): not the prism lay's own work and not its clone watchdog; the frames are spent outside anything the game measures. Each stall now records focus, memory against RAM and async clones in flight (`stallContext`), so the next one names its cause. Open. 2026-12-22: two frames of 82.5 s and 142.2 s in Tollway on Soncub's editor, both in `EarlyUpdate.UpdateAsyncReadbackManager` while the editor filmed the match with Unity Recorder; both dropped Relay. 2026-12-28: a filmed match that runs under 20 fps now stops its film (`LiveVideoFrameFloor`), and each stall says whether a film was running (section below). Not proven on a GPU; the scene-load frames are 3-7 s on current logs. 2026-12-28: an 11.8 s script LateUpdate on Garrett's Skim Race return, just after the exit drain; the script markers of 2 Dec had never matched Unity's names, fixed 2026-12-30 (section below). Cause unknown. 2026-12-30: a 16.5 s frame in the Toy Box, a world preview that loaded nearly every creature; fixed in code, not played (section below). 2026-12-30: a launch after 40 minutes in the menu froze 9.6 s with 161,322 trail prisms still alive; the trail is now cleared by frame length behind the splash, 25 s at most (section "B45 on a launch after a long menu"); not run in Unity. Open | 🔴 |
| B46 | `ArgumentNullException` (Dictionary key) every time a match HUD rebuilds its domain panels while a seat has no name yet: 1,636 times on Garrett's client after Yash rejoined a Serpent match (2026-10-31, `gradi+shombith+yskha-20261031_173835`; Bug Ledger `E-376e5a6f8d`) | Fixed 2026-11-01: `MiniGameHUD.ResolveAIAvatarSprite` answers null for an empty name. Why the reclaimed seat had no name on another client is open (B47) | 🟡 |
| B47 | A rejoin reclaims the seat (`clientApproved 4 rejoin`, `seatReclaimed ys1`) but the rejoining client logs `Double initialization not allowed!` from `VesselController.Initialize`, and another client sees that seat with no name (B46); the rejoiner left again 35 s later (same test) | Double init root-caused and fixed 2026-11-01 (`claude/mp-rejoin-b47`, section below): the seat claim re-ran `Initialize` on a vessel the roster had already initialised, so the rejoiner got no input, camera or HUD; the claim now hands the live hull over with `ChangePlayer`, as the pilot swap does. Not editor-verified. The missing name is NOT explained: it is `Player.Name` null on Garrett's machine, which pilot is unknown; a one-line warning now names it next time | 🟡 |
| B48 | After the party lobby drops a host (`Party session gone server-side ... auto-recovering to solo session`), the menu's spawner logs `FindUnprocessedPlayerByOwnerClientId(0) returned NULL` and the pilot is never paired again; the next match seated a pilot who picked Jade on Gold, with no Jade column on the scoreboard (Yash, Thresher Time, 2026-11-07) | Fixed 2026-11-07 (section below): the session-gone recovery restarted the host IN PLACE on the live menu; it now takes the same teardown + Menu_Main reload + solo session as every other route back to a solo menu. Not editor-verified | 🟡 |
| B50 | A pilot who rejoins a running match lands on READY: the HUD plays the intro and shows the button, the press shows "Waiting for others" for good, because the racing pilots never press Ready again (Yash, 2026-11-10) | Fixed 2026-11-10 (section below): nothing told the rejoiner the turn was running; the seat hand-back now carries the turn state and the client joins the turn where the others are. Not editor-verified | 🟡 |
| B51 | Three pilots pressed Join on one party in the same 40 ms: the host's roster showed all three within 4 s, but on each joiner `PartySessionService.JoinByIdAsync` never returned and nothing timed out, so all three sat in `JoiningParty` for 5.5 min until the harness gave up (built Release players on one PC, 2026-12-01; once in four runs) | Time limit added 2026-12-01 (section below): a join with no answer in 30 s fails, leaves the lobby and returns the pilot to a solo party with a toast. Why the SDK's join hangs is not found; no player build has run it | 🟡 |
| B52 | Editor host + built guest: at a match launch the guest logs `NetworkPrefab hash was not found! In-Scene placed NetworkObject soft synchronization failure!` twice, then `[Deferred OnSpawn]` timeouts, and never gets the scene's `Game` and `Cell` (22 Nov, 26 Nov, and on a Release guest of the editor's own commit 27 Nov). Never seen between two built players | Root-caused 2026-12-20 (section below): the match scenes were cloned on disk and carried their donor scene's `GlobalObjectIdHash` for `Game` and `Cell` (154 of 183 stale on 27 Nov), so an editor and a build disagreed on exactly those two objects. The scenes were corrected and the generators fixed on 1 Dec (`ff3062afe2`); `check_network_prefab_hashes.py` is now a ship gate. Not retested with an editor host and a built guest | 🟡 |
| B53 | At every scene change (a launch, a return to the menu) the HOST logs `[Netcode] [Deferred OnSpawn] Messages were received for a trigger of type NetworkVariableDeltaMessage` (or `NetworkTransformMessage`) `associated with id (N), but the NetworkObject was not received within the timeout period 10 second(s)`, 10 s after the load starts: 16 in `belac+yskha-20261201_224501` (Caleb hosting, Yash the guest) | Fixed 2026-12-03 (section below): the host despawned the guest's vessel while the guest was still writing to it; it now takes the vessel back for the server first and despawns it once the writes on the wire have landed (`SceneExitDespawn`). Not played | 🟡 |
| B54 | One party read refused (429) on the host 10 s after a guest left (`belac+yskha-20261201_224501`, +2070.9 s), one on the guest too: a read of ours in the same second as one of the Sessions SDK's own lobby reads, which the B31 pacer did not see | Fixed 2026-12-03 (section below): the pacer reserves the SDK's refresh 2 s after each create or join, and every pushed change of the presence lobby and the party session claims the read slot. Not played | 🟡 |
| B55 | Rejoin pressed in the first seconds after Play: the pilot ends as a HOST who is still listed in the other party's session, with no bounce, no toast and no error; the two screens disagree about who hosts whom (Yash, Caleb and Will on three PCs, 2026-12-03) | Fixed 2026-12-03 (section below): a join that cannot begin is refused before anything is torn down, a session create stands down for a join, and a join counts only as a real client of the session it asked for. Compiled outside Unity; no editor run, no two-PC run | 🟡 |
| B56 | One pilot's game floods UGS with saves of the party player record: every crystal and spend changes the profile, and every change saved name and avatar again, so Dragun's machine sent 336-456 saves in a burst, all refused (429), every session on 3-4 Dec; their presence row then stayed stale ("PARTY FULL" while in nobody's party, no JOIN) and their joins failed | Fixed 2026-12-04 (section below): a save of the same name and avatar to the same session is skipped, saves made while one runs are merged, a refused save waits 15 s before the same values are tried again, and the presence republish runs only when the shown identity differs. Played on 5 Dec by four players (0-6 refused requests each, no save burst); and on 8 Dec on Dragun's machine, where it was seen: 0 refused requests in both sessions, joins seated on the first press, readied for three games (`shombith+belac-20261208_194050`, `belac+shombith-20261208_201751`) | 🟢 |
| B57 | A pilot who joins a party sees only themselves and the host in the party tree for 17-20 s; every other member appears on the next safety poll (four joins on 5 Dec, 17.0-19.8 s each) | Fixed 2026-12-07 (`claude/b57-joiner-tree`): both join paths (invite accept, direct join) seed the roster from the joined session's own player list at the join (`PartyMemberService.SeedFromJoinedSession`, no extra read). `PartyJoinRosterSeedTests` (6). Not compiled in Unity; awaiting the three-player retest. Played 8 and 11 Dec: in eight joins every member was listed at the join itself (`shombith+belac-20261208_194050`, `belac+shombith-20261208_201751`, `gradi+belac+will-20261211_231425`) | 🟢 |
| B58 | After a host drop the bounced members keep advertising the dead party ("4/4") until their new solo party is up, 6-20 s later; a Join on one of them in that window is refused "party is full" (Kyoki on Soncub, 5 Dec, 21 s after Caleb left) | Fixed 2026-12-07 (`claude/b58-bounce-publish-6cd7bf`): the bounce publishes a party of one with no session at once, and the pre-flight says "no longer available" for a party it saw end. Not compiled in Unity, not played (section below). Two host drops on 8 and 11 Dec, no refusal, but nobody pressed Join in the gap: the hand test is still owed. 2026-12-19: the leaver's half fixed too: a Leave advertises a party of one with no session at once (`DroppedPartySession.MarkVacated`; section below), not compiled in Unity, not played | 🟡 |
| B59 | At a scene exit (a launch, a return to the menu) with a guest in the party, the host logged `[Netcode] ... Rpc message received from a client without permission to perform this operation!` on the guest's vessel (`Stoat(Clone)`, 14 times, Kyoki hosting, 5 Dec) | Fixed, not played: the guest's button presses still on the wire arrived after the host had taken the ship back (B53's hand-over), and Netcode's owner check logs an error for each; the vessel's owner-only ServerRpcs now check the sender themselves and drop a late one silently (`OwnerOnlyRpc`; protocol 45). Not seen again on 8 and 11 Dec: 0 errors on the host across 9 launches and returns with guests. 2026-12-20: NOT fully fixed - a Serpent logged it on 8 Dec on a build with the fix (Bug Ledger E-50783a381f, NetworkBehaviourId 5 = `NetworkVesselImpactor`); the second half moves the vessel's seven other owner-only RPCs onto `OwnerOnlyRpc` (protocol 57; section below), not compiled in Unity, not played | 🟡 |
| B60 | A client the host already dropped (its game froze about 15 s, B36) stays in a dead party for 10 more seconds while Relay answers every packet `not connected`: 811 and 803 errors in the two recorded cases (Garrett 23 Nov in Regatta, Shombith 4 Dec in the menu; Bug Ledger `E-5fa838820d`, 835 sightings) | Fixed 2026-12-08 (`claude/vibrant-montalcini-d9130c`, section below): the client leaves on the third such answer (`RelayNotConnectedWatch`), through the same host-loss recovery the timeout reached 10 s later. The freeze itself is B36 / B45 and is not fixed. Not compiled in Unity, not played | 🟡 |
| B61 | Play stopped while a party session was being created: the create went on in edit mode and failed with `SessionException: Cannot start when Singleton is not set.` (Bug Ledger E-81100c14a5, 14 sightings on five machines since 18 Oct, all in edit mode), `There is no allocation` (E-56cc81fb44) or a lost events subscription (E-cd8ad9dbfe on Yash's machine, 14 s before a "Singleton" one on 5 Dec) | Fixed 2026-12-08 (`claude/angry-lehmann-80850d`): the create runs under `PartySessionCreateGuard`, which drops a failure that follows the stop, starts no create after it and claims no session made after it. `PartySessionCreateGuardTests` (6, run outside Unity). Not compiled in Unity, not played | 🟡 |
| B62 | The Lobby SDK logs errors of its own that no call of ours can catch: `LobbyServiceException: lobby not found` from its event task after we left a lobby (E-0a427c50aa; Yash, 5 Dec, 0.1 s after leaving a party), and `Subscription to lobby events was lost while it was busy trying to subscribe` / `Failed to connect to lobby events` (E-cd8ad9dbfe, E-dc45515190), each logged and then thrown to the create or join. The "lost while busy" one, when it reached us unconverted, was classified Fatal and never retried | Fixed 2026-12-08 (`claude/angry-lehmann-80850d`): both subscription failures are Transient (retried by the policy); the SDK's own copies and its re-read of a gone lobby show as one warning line each (`BenignLobbyLogFilter`, editor and development builds). Tests in `UgsRequestPolicyTests` (run outside Unity). Not compiled in Unity, not played | 🟡 |
| B63 | An invite pressed in the seconds a party session is being replaced (the party the pilot was in ended 3.7 s earlier and the solo session was not up yet): two errors (`[INVITE-SEND] ABORT - party session creation failed`, `[INVITE-SEND] ERROR: Party session unavailable.`, E-b61b021245, E-30eeaa1351; Yash, 3 Dec) and on screen the invite row just reset, with no word | Fixed 2026-12-08 (`claude/angry-lehmann-80850d`): that state is warned once (`PartySessionNotReadyException`), and the friends panel shows its authored "not ready" line, as it does for a missing presence lobby (B37). Not compiled in Unity, not played | 🟡 |
| B64 | A crystal hit in the menu while the host restarted its NetworkManager after its party session ended: `Rpc methods can only be invoked after starting the NetworkManager!` from `NetworkCrystalManager.RespawnCrystal` (E-b616bf230d; Caleb, 3 Dec, 0.4 s after `InParty->HostingParty`) | Fixed 2026-12-08 (`claude/angry-lehmann-80850d`): `RespawnCrystal` and `RelocateCrystal` do nothing with no session, the split `ExplodeCrystal` already made. Nothing on the wire changed. Not compiled in Unity, not played | 🟡 |
| B65 | The host is removed from its own party (and the presence lobby) mid-match, 120 s after its lobby websocket died, while the game link on Relay was fine: both players are sent to the menu (`gradi-20261207_225232`, twice in five minutes, in Undertow) | Fixed 2026-12-08 (`claude/lobby-socket-reconnect-1208`): `LobbySocketRecovery` reads the websocket's failure line and sends the lobby service's Reconnect for the party and the presence lobby at 5, 40 and 80 s. That Reconnect stops the removal is NOT proven (it needs a live drop); a socket the server closes cleanly logs nothing and is not covered. Compiled with Unity's Roslyn, not compiled in Unity, not played. Played 11 Dec (`gradi+belac+will-20261211_231425`): Kyoki's websocket failed twice; each time the three Reconnects answered ok and nobody was removed (the first time Kyoki was a guest and stayed in the party 590 s more). Not yet seen on a host mid-match | 🟢 |
| B66 | One-way invite after a long freeze: the pilot who froze still lists the other pilot with Invite, every Invite press fails (`[INVITE-SEND] ERROR: Object reference not set`), and the other pilot does not list them at all (`bidipta-20261227_223018`, `Ys-work` `027b047861`: beautiful B frozen 1110 s unfocused, then 5 failed invites and 24 `PublishPartyState error` in 270 s) | Fixed 2026-12-28, not compiled in Unity, not played: the service had removed the frozen pilot from the presence lobby and the websocket that carries that news was dead, but the lobby is public so the 10 s read kept succeeding as a non-member. The presence read now checks that it still lists us and, if not, reports `NotInLobby`, which the refresh already answers by rejoining at once (`PresenceLobbyService.LocalPlayerMissing`) | 🟡 |
| B67 | Back in the menu after a flight (the lava lamp), a JOIN press on a listed pilot does nothing: no cover, no toast, no join (`bidipta+gradi+eaashita-20261228_203022`, `bleeding-edge` `7ebae61754b`: Kyoki listed `1/4` and joinable from 3222 s; from 1944 s to the end, 2,600 s, no `refused`, no `party ...->JoiningParty`, no warning on either instance) | Mitigated 2026-12-28, not compiled in Unity, not played. The record proves the press never reached the party layer; it cannot say where in the menu it stopped. Closed: a menu group left drawn but dead by a flight blend that was cut short (the friends drawer sits under one) now ends on its end state and is restored within a second (`menuGroupHealed`); party refusals went to a toast channel nothing in the menu listens to and now show; a refused press left the row's button greyed; every way out of a press now writes `joinPress` | 🟠 |
| B68 | A guest is dropped from the party 16 s before the host launches, told "Host disconnected", and neither log says why (`belac` hosting, `bidipta` a guest, 2026-12-29: host `partyRemove beautiful B`, then `clientLeft 1` 1.8 s later) | Cause LIKELY, not proven: the guest was taken out of the party session, most likely by the host's ✕ (a kick, which has no confirmation and left no mark). Proven: the guest's own machine closed the link after that, so it was no freeze, timeout or Relay drop. No behaviour changed; every way out of a party now writes who and why (`partyKick`, `partyGone`, `sessionLost`, `sessionLeft`, `linkClosed`). Not compiled in Unity, not played | 🟠 |
| B69 | A join into a party whose host has just left waits about 30 s behind the cover before it returns to the menu (`bidipta-20261229_172122`, Bug Ledger E-1a19b98b0d) | Fixed 2026-12-30 (`claude/fix-join-host-loss-wait`, section below): the host was lost while the UGS join call was still returning, so the connection wait began after the client had already stopped and never saw it stop. A join's waits now end on the host loss itself. `PartyJoinHostLossTests` (6). Not compiled in Unity, not played | 🟡 |

*(The table used to list only seven of these. B8 and B11–B16 had entries below
but no index row, so the index read as "seven bugs, two of them red" while the
file held sixteen — which is how B2 and B11 stayed red in the index long after
the code moved. Keep the row and the entry in step.)*

---

## B2 — `ObjectDisposedException`: "The semaphore has been disposed" 🟢 (fixed 2026-08-20; closed on a source audit 2026-09-11)

**Closed.** The first of the entry's three candidate approaches was taken and is in
the shipped code: `HostConnectionService.OnDestroy` no longer disposes either
semaphore. The block says so where it used to dispose them
(`HostConnectionService.cs`, immediately after the `_lobbyService.LeaveAsync()`
await), and it cites the same evidence this entry does — the crash-detector journal
of 2026-08-20.

The reasoning that made it safe is the one this entry flagged for confirmation, now
confirmed by audit: `SemaphoreSlim.Dispose()` is only *required* when
`AvailableWaitHandle` has been read, because that is what allocates the OS handle.
The string `AvailableWaitHandle` appears nowhere in `Assets/_Scripts` except in that
explanatory comment, and no `.Dispose()` call on `LobbyMutex` or
`SessionCreationMutex` survives anywhere in the tree. Both semaphores are async
mutexes over main-thread continuations only, so letting the GC collect them leaks
nothing.

Note what that fix does and does not cover. It removes the DISPOSAL, so the race
itself — an in-flight `SaveWithRetryAsync` completing after `OnDestroy` and hitting
`_lobbyMutex.Release()` — is now harmless rather than prevented: the late `Release`
runs against a live semaphore on an object that is going away. That is the correct
trade for teardown. **A future `ObjectDisposedException` on this path is therefore a
DIFFERENT bug** (a `CancellationTokenSource` most likely — `PartyInviteController`
disposes four) and should be filed as one rather than reopening this.

*Historical record of the original diagnosis follows.*

### Original entry

**Symptom.** `HostConnectionService.RefreshAsync()` at `:1052` →
`SemaphoreSlim.Release()` → "The semaphore has been disposed." Triggered
by stopping Play Mode (Editor abort) while players are partied/roaming,
or by clicking invite / accepting too fast.

**Root cause (~95%).** `RefreshAsync` acquires `_lobbyMutex` (`WaitAsync(0)`
at `:927`), then awaits `PublishPartyStateIfChangedAsync` (`:1592`) →
`SaveWithRetryAsync` (`LobbyPropertyWriter.cs:147`, a UGS save that can
complete frames later). Meanwhile `OnDestroy` runs and **disposes**
`_propertyWriter.LobbyMutex` / `SessionCreationMutex` (~`:374-375`). The
late save completes, the `finally` calls `_lobbyMutex.Release()` on the
disposed semaphore → throw. No `CancellationToken` aborts in-flight
refreshes before disposal; no `_destroyed` guard on the `Release`;
`OnDestroy` disposes *before* its `await _lobbyService.LeaveAsync()`
settles.

**Candidate approaches.** Don't dispose the semaphores at all
(`SemaphoreSlim.Dispose` is only required if `AvailableWaitHandle` was
used — confirm it isn't); **or** add a `_destroyed` flag + cancellation
that stops `Update`→`RefreshAsync` re-entry and guards the `finally`
`Release`; **or** reorder `OnDestroy` so disposal happens only after
in-flight work is cancelled/awaited. Pick the simplest that fully closes
the race.

**Diagnostic upgrade (post commit `aaba872`).** Any future occurrence
will now carry a NetDiag tag on its log line — likely `class=Cancelled`
(if it fires during Play Mode stop) or `class=Unknown` (if it fires
during fast-accept). The class will help confirm the trigger.

**Evidence.** `HostConnectionService.cs:927, 1052, ~340-385` (OnDestroy),
`:1592`; `LobbyPropertyWriter.cs:141-171`.

---

## B3 — TC4: bounce leaves two vessels + broken control toggle 🟢 (fixed-by-construction)

**Symptom (historical).** VP1 has VP3 partied (ok). VP1 invites VP2; VP2
accepts but can't connect and bounces to its own solo lava-lamp. There,
**two vessels** spiral on autopilot (no target crystal); tapping to take
control yields a vessel that **stays in AI mode / won't steer**.

**Original root cause — two vessels.** The bounce path
`PartyInviteController.RecoverFromFailedTransitionAsync` reloaded
`Menu_Main` but did **not** despawn the failed-session vessel before the
solo-host restart — unlike its sibling `LeavePartyAndReturnToMenuAsync`.
Menu vessels spawn `DestroyVesselWithScene = false`
(`MenuServerPlayerVesselInitializer.cs`), so the leftover vessel survived
the restart while the reload spawned a fresh one → two vessels (the
dead-control half was the orphan/half-paired vessel, same mechanism as
B3.b).

**Status. 🟢 Fixed-by-construction.** The same architectural refactor that
fixed the clean-leave path (B3.b, commit `74cde70`) also rewrote the
bounce path: `RecoverFromFailedTransitionAsync` now mirrors
`LeavePartyAndReturnToMenuAsync` **exactly** — `gameData.DestroyPlayerAndVessel()`
→ `gameData.ResetRuntimeData()` → `HostConnectionService.LeavePartySessionAsync()`
→ `NetworkTransitionService.ShutdownAsync` + `ClearStaleReferences()` →
`SceneManager.LoadSceneAsync(_sceneNames.MainMenuScene, Single)` →
`HostConnectionService.EnsurePartySessionAsync()`. The scene is fresh
before the solo session recreates, so the post-reload initializer spawns
exactly one paired vessel — no orphan, controls wire normally. The
deleted `LeavePartyKeepHostAsync` is gone; the hardcoded `"Menu_Main"`
literal is replaced by `_sceneNames.MainMenuScene`.

**Verification note.** The clean-leave path (B3.b) was MPPM-verified
2026-06-02. The bounce path shares the **identical** decomposed sequence,
so it is fixed-by-construction; the dedicated TC4 bounce repro
(Phase C.2 in `MPPM_SESSION_LOG.md`) is the only outstanding confirmation.

**Diagnostic.** The bounce path emits a NetDiag log in
`RecoverFromFailedTransitionAsync` — classifies the trigger if it ever
recurs.

**Evidence.** `PartyInviteController.cs` `RecoverFromFailedTransitionAsync`
(currently ~`:424-455`) vs `LeavePartyAndReturnToMenuAsync` (~`:275-330`)
— both call `DestroyPlayerAndVessel()` + `LeavePartySessionAsync()` +
`LoadSceneAsync(_sceneNames.MainMenuScene)`; `MenuServerPlayerVesselInitializer.cs`
(`DestroyVesselWithScene = false`).

### B3.b — same symptom on the CLEAN-LEAVE path (MPPM Session 1, 2026-06-02)

**This is a distinct variant of B3.** The original B3 (above) is the
*bounce* path (`RecoverFromFailedTransitionAsync` after a failed join).
B3.b reproduces the **identical symptom — two vessels + a vessel that
won't steer and whose AI no longer seeks crystals — on the deliberate
Leave Party button**, which goes through
`LeavePartyAndReturnToMenuAsync`, the path B3 calls "the working one".
So the original B3 root cause (missing `DestroyPlayerAndVessel` in the
bounce path) does **not** explain B3.b — the leave path *does* call
`gameData.DestroyPlayerAndVessel()` (`PartyInviteController.cs:299`).

**Reproduction (2-VP, clean happy path until leave).** VP-A (Ys1, host)
invites VP-B (Ys2, client). VP-B accepts, both fly, all good. **VP-B
presses Leave Party.** VP-B returns to its own solo host session but
ends with **two vessels** (NetObjId 4 and 6 both re-spawn) and one
`Player`; the local vessel cannot be controlled and its AI wanders
without seeking crystals. Host (VP-A) side is clean. No log repetition
on the client (unlike B8).

**Log trace (client / VP-B, sequential key lines).**
```
[SoapPartyEventBus] RaiseInviteResolved                          ← LeavePartyAsync entry (HCS:705, benign UI clear — NOT the bug)
[SoapPartyEventBus] RaisePartyMemberLeft → Ys2
[PartyMemberService] Party members cleared with Left events.
[LobbyPropertyWriter] ClearJoinedParty error (SessionException: [Error: Unknown] Object reference not set ...)   ← B8 fix-2 clear write hits B1/B6 SDK NRE
[PartyInviteController] Starting leave-lobby flow...
[PartySessionService] Clearing session reference xifykg7...
[VESSEL] OnNetworkDespawn 'Squirrel(Clone)' NetObjId=6  IsOwner=True   ← client's own vessel despawns
[VESSEL] OnNetworkDespawn 'Squirrel(Clone)' NetObjId=4  IsOwner=False  ← host's replicated vessel despawns
[MultiplayerSetup] Disconnected from host. Returning to menu
[SceneLoader] HandleActiveSessionEnd deferring to server — IsListening=True, IsServer=False, IsClient=True
[VESSEL] OnDestroy NetObjId=6
[VESSEL] OnDestroy NetObjId=4
[PartySessionService] Left party session xifykg7...
[PartyStateMachine] InParty → HostingParty
[NetworkTransitionService] NetworkManager not running — skipping shutdown.
... (solo restart) ...
[VESSEL] OnNetworkSpawn 'Squirrel(Clone)' NetObjId=4  IsServer=True IsOwner=True   ← FIRST respawn
[FLOW-6] [ClientVesselInit] Raising OnClientReady (local player initialized)
[FLOW-5] [ServerVesselInit] FindUnprocessedPlayerByOwnerClientId(0) returned NULL  ← ⚠ spawn-chain desync
[HostConnectionService] Solo party session ready: TR8irv... — InParty, vessel will spawn
[PartyInviteController] Leave-lobby flow completed.
[CellRuntimeDataSO] Runtime data reset complete
Container Menu_Main (-4960322) disposed
NullReferenceException: MainMenuCameraController.StartRandomSwitchLoopIfEnabled (MainMenuCameraController.cs:647) ← via OnValidate during teardown
Scene (Menu_Main) Bindings Installed
[VESSEL] OnNetworkSpawn 'Squirrel(Clone)' NetObjId=6  IsServer=True IsOwner=True   ← SECOND respawn = two vessels
[FLOW-6] [ClientVesselInit] AddPlayer done. Players.Count=1, LocalPlayer=Ys1
[FLOW-6] [ClientVesselInit] Raising OnClientReady
[FLOW-8] [SceneLoader] FadeFromSplashOnReady — OnClientReady fired!
[FLOW-5] [ServerVesselInit] FindUnprocessedPlayerByOwnerClientId(0) returned NULL  ← ⚠ again
UnknownContractException: Cannot resolve contract 'CosmicShore.Utility.GameDataSO'  ← AOEExplosion DI inject fails post-teardown
```

**Root-cause hypotheses (ordered by confidence).**

1. **Two-respawn / scene-reload race (high).** The vessel spawns
   **twice** (NetObjId 4 then 6, both `IsServer=True IsOwner=True`). The
   sequence shows a vessel respawn (NetObjId 4) and an `OnClientReady`
   *before* `Container Menu_Main disposed` + `Scene (Menu_Main) Bindings
   Installed`, then a *second* respawn (NetObjId 6) + second
   `OnClientReady` after. So the solo host's `EnsurePartySessionAsync`
   spawn-chain fires a vessel **before** the `Menu_Main` network scene
   reload completes, and the scene reload spawns **another**. The first
   vessel (NetObjId 4) is a scene-survivor (menu vessels are
   `DestroyVesselWithScene=false`, `MenuServerPlayerVesselInitializer.cs:40`)
   that is *not* cleaned up by the reload — same root mechanism as the
   original B3, but reached via the ordering of solo-restart-vs-reload
   on the leave path rather than the missing-cleanup-call of the bounce
   path.

2. **`FindUnprocessedPlayerByOwnerClientId(0) returned NULL` →
   spawn-chain desync (high).** Fires twice. The host's
   `ServerPlayerVesselInitializer.HandlePlayerNetworkSpawnedAsync`
   (`:188-193`) early-returns when it can't find an unprocessed Player
   for clientId 0 (the host's own id after solo restart). The Player
   list was cleared by `ResetRuntimeData()` and the persistent Player
   NetworkObject's `OnNetworkSpawn` doesn't re-fire (it survives scene
   loads, `DestroyWithScene=false`), so `ProcessPreExistingPlayers` /
   the `ConnectedClients` re-trigger path (`:130-145`) is supposed to
   re-kick it — but the NULL return means the pairing between the
   respawned vessel (NetObjId 4/6) and the Player did not complete.
   **A vessel with no completed player-pairing = no input controller
   wired = "wanders on AI, won't steer"** — this is almost certainly the
   dead-control half of the symptom.

3. **`MainMenuController.ActivateLocalPlayerAutopilot` races the
   double-spawn (medium).** `HandleMenuReady` (`MainMenuController.cs:198`)
   → `ActivateLocalPlayerAutopilot` (`:249`) fires on `OnClientReady`.
   `OnClientReady` fires **twice** in the trace (once per respawn). The
   autopilot/input state is set against whichever `LocalPlayer` is
   current at each fire; with two vessels and a NULL-paired one, the
   toggle/input ends up bound to the wrong or a half-initialized vessel.

**Secondary errors in the same trace (likely consequences, not causes).**
- `MainMenuCameraController.StartRandomSwitchLoopIfEnabled` NRE
  (`MainMenuCameraController.cs:647`) — fires via `OnValidate` during
  `Container Menu_Main disposed`. Editor-time validation running against
  a half-disposed scene; probably benign teardown noise but worth a
  null-guard.
- `UnknownContractException: GameDataSO` on `AOEExplosion.gameData`
  inject (`ExplosionHelper.cs:79` via a crystal-impact RPC) — a vessel
  from the *old* session is still alive and processing a crystal-impact
  `ClientRpc` after its DI `Container Menu_Main` was disposed, so the
  recursive injector can't resolve `GameDataSO`. **This is direct
  evidence of hypothesis 1** — a leftover vessel from the pre-leave
  session is still live and interacting with crystals after teardown.

**Distinction from B8.** B8 was host-side, fixed by the session
cross-check + awaited clear. B3.b is **client-side**, on the leaving
client's own solo restart, and is about vessel/scene lifecycle ordering
— a different subsystem. The `ClearJoinedParty error` line in the trace
is the B8 fix-2 write hitting the B1/B6 SDK NRE (expected; non-fatal —
the await is bounded and the host ignores the property via B8 fix-1).

**Candidate approaches (discussion stage — NO code yet).**

- **A. Order solo-restart AFTER the scene reload settles.** The leave
  flow currently does `LeavePartyKeepHostAsync` (which calls
  `EnsurePartySessionAsync` → fresh solo Relay + spawn) *then*
  `LoadScene(Menu_Main)`. If the spawn chain is kicked before the scene
  reload completes, we get the double-spawn. Investigate gating the
  solo-session vessel spawn on scene-load completion (mirror how the
  initial Menu_Main load sequences it).
- **B. Explicit despawn of scene-surviving vessels before the reload.**
  The original B3 fix idea (explicit despawn before solo restart)
  applied here too — ensure NetObjId 4 (the scene-survivor) is despawned
  so only the reload's fresh vessel exists.
- **C. Fix the `FindUnprocessedPlayerByOwnerClientId` NULL on solo
  restart.** Ensure the persistent host Player is re-registered into
  `gameData.Players` and re-processed after `ResetRuntimeData()` clears
  it, so the respawned vessel completes its player-pairing (restores
  input control). This likely fixes the dead-control half independently
  of the duplicate.
- **D. All three** — they target different facets (duplicate, lifecycle
  ordering, pairing). Likely need B+C at minimum.

**Status.** 🟢 Fixed via architectural refactor — **clean-leave path
MPPM-verified 2026-06-02 (commit `74cde70`).** User confirmed: after
VP-B leaves the party, exactly ONE vessel in solo Menu_Main, controllable,
AI seeks crystals; no `[PLAYER] OnNetVesselIdChanged prev=N, new=M`
during the leave flow (the bug's signature); no `UnknownContractException:
GameDataSO`. Cold-boot smoke also clean (untouched path, no regression).
The bounce/recovery path (`RecoverFromFailedTransitionAsync`) shares the
**identical** decomposed sequence, so it is fixed-by-construction — but it
has not been independently exercised yet; its dedicated repro is Phase C.2
(B3 original / TC4 bounce) in `MPPM_SESSION_LOG.md`.

**Note on the fix path.** An earlier band-aid (commit `3e0c5bc`) added a
`gameData.LocalPlayer.Vessel.DestroyVessel()` call between
`LeavePartyKeepHostAsync` and `LoadScene("Menu_Main")` to despawn one of
the two vessels. **That band-aid has been reverted** and replaced with
the architectural fix described below — the user (correctly) rejected
the band-aid as a smelly temp fix.

**Architectural fix (active).** The leave flow's two methods —
`PartyInviteController.LeavePartyAndReturnToMenuAsync` and
`RecoverFromFailedTransitionAsync` — were rewritten to sequence the
Menu_Main scene reload **before** the solo Relay session is recreated,
mirroring cold-boot exactly: tear down vessel/Player/SOAP refs → leave
UGS session (new bare-leave primitive `HostConnectionService.LeavePartySessionAsync`)
→ shut down NM via `NetworkTransitionService.ShutdownAsync` → clear
stale refs → load Menu_Main locally via `UnityEngine.SceneManagement.SceneManager.LoadSceneAsync`
(NM is down, so not via Netcode's SceneManager) → recreate solo session
via `HostConnectionService.EnsurePartySessionAsync`. Because the scene
is already fresh by the time `EnsurePartySessionAsync` auto-starts NM
and the persistent host Player respawns, the scene-placed
`ServerPlayerVesselInitializer` (now also fresh) catches the Player
exactly once → one vessel, no orphan. The old combined
`LeavePartyKeepHostAsync` primitive was deleted (no callers remain). The
hardcoded `"Menu_Main"` string literals in PIC were replaced with
`SceneNameListSO.MainMenuScene` (injected). No spawn paths were touched —
`ServerPlayerVesselInitializer.SpawnVesselForPlayer` remains the single
canonical Netcode vessel spawn site.

**Root cause confirmed via a second, sequential MPPM trace
(2026-06-02).** The trace bracketed `[PartyInviteController] Starting
leave-lobby flow...` through the second `OnNetworkSpawn NetObjId=6` and
showed:

```
... LeavePartyKeepHostAsync runs ...
[FLOW-4] [Player] OnNetworkSpawn — persistent host Player (NetObjId=1)
[FLOW-5] [ServerVesselInit] HandlePlayerNetworkSpawnedAsync ownerClientId=0
[FLOW-5] Found player Ys1
[VESSEL] OnNetworkSpawn NetObjId=4           ← FIRST vessel, BEFORE the reload
[PLAYER] OnNetVesselIdChanged prev=0, new=4
[FLOW-6] OnClientReady #1
[PartySessionService] Created party session nEAQ
[HostConnectionService] Solo party session ready
[PartyInviteController] Leave-lobby flow completed.
Container Menu_Main disposed
Scene (Menu_Main) Bindings Installed         ← scene reload completes
[FLOW-5] [ServerVesselInit] OnNetworkSpawn  ← NEW scene-placed initializer instance
[FLOW-5] HandlePlayerNetworkSpawnedAsync ownerClientId=0
[FLOW-5] Found player Ys1                    ← persistent Player, found again
[VESSEL] OnNetworkSpawn NetObjId=6           ← SECOND vessel, AFTER the reload
[PLAYER] OnNetVesselIdChanged prev=4, new=6  ← Player ditches vessel 4 → 6
[FLOW-6] OnClientReady #2
```

**The mechanism (definitive):** the post-reload `ServerPlayerVesselInitializer`
is a **brand-new scene-placed instance** with an **empty `_processedPlayers`
HashSet**. The persistent host `Player` (DestroyWithScene=false) survives
the reload, so the new initializer iterates `nm.ConnectedClients`
(`ServerPlayerVesselInitializer.cs:130-145`), finds the Player still
connected and unprocessed, runs `HandlePlayerNetworkSpawned`, and spawns
a second vessel. `Player.NetVesselId` updates `4→6`. **Vessel 4 is left
alive but orphaned** — no Player pairing, AI ticks against a disposed
`Menu_Main` DI container (proven by the `UnknownContractException:
GameDataSO` on crystal-impact RPC seen in the prior trace).

**Correction to earlier hypothesis 2.** Yesterday I claimed
`FindUnprocessedPlayerByOwnerClientId(0) returned NULL` was the
"dead-controls cause." On a re-read of the trace, that NULL is benign
noise: `HandlePlayerNetworkSpawnedAsync` is invoked twice for the same
`ownerClientId` (visible in both the buggy *and* working cycles); the
second call lands after the Player was added to `_processedPlayers` by
the first, returns NULL, early-returns harmlessly. It fires every cycle,
not just buggy ones. **Hypothesis 1 (orphan vessel from spawn-vs-reload
ordering) is the sole root cause** — fixed below.

> **Superseded history (kept for the audit trail).** An earlier writeup of
> this entry described a band-aid "single commit" fix — a
> `gameData.LocalPlayer.Vessel.DestroyVessel()` call wedged between
> `LeavePartyKeepHostAsync` and `LoadScene("Menu_Main")` — as if it had
> landed. It had **not**: that band-aid (`3e0c5bc`) was reverted (see "Note
> on the fix path" above) and replaced by the decomposed architectural fix
> (`74cde70`, "Architectural fix (active)" above). The shipped code uses
> `LeavePartySessionAsync` (not the deleted `LeavePartyKeepHostAsync`) and
> `_sceneNames.MainMenuScene` (not the `"Menu_Main"` literal).

**Evidence (file:line — current code, drifts; re-grep before trusting).**
- `PartyInviteController.cs` — `LeavePartyAndReturnToMenuAsync` (~`:275-330`):
  `DestroyPlayerAndVessel()` (~`:309`) → `LeavePartySessionAsync()` (~`:315`)
  → `LoadSceneAsync(_sceneNames.MainMenuScene)` (~`:320`) →
  `EnsurePartySessionAsync()` (~`:324`).
- `PartyInviteController.cs` — `RecoverFromFailedTransitionAsync` (~`:424-455`):
  the **identical** sequence (`DestroyPlayerAndVessel()` ~`:439`,
  `LeavePartySessionAsync()` ~`:445`, `LoadSceneAsync` ~`:450`,
  `EnsurePartySessionAsync()` ~`:454`).
- `GameDataSO.DestroyPlayerAndVessel` — clears `Players`, destroys vessels.
- `ServerPlayerVesselInitializer` — `ConnectedClients` re-kick of persistent
  Players after a scene load (the post-reload single-spawn path).
- `MenuServerPlayerVesselInitializer` — `DestroyVesselWithScene = false`.
- Secondary teardown noise from the original trace (now moot): the
  `MainMenuCameraController` NRE via `OnValidate`, and the `ExplosionHelper`
  `GameDataSO` resolve failure that was the leftover-vessel evidence.

---

## B5 — TC2/TC4: the second joiner fails to join 🟢 (ROOT-CAUSED 2026-09-16 — a leaked fauna `NetworkObject`; fixed at the producer + a sweep at approval)

**The retest below happened, and it failed.** Reported 2026-09-16 after several
days of play: *"Multiplayer with 4 players does not work"* → **"not everyone gets
in"**, and **"3 fails too"**. Per this entry's own instruction, that is a NEW root
cause and was hunted as one rather than re-walking the table further down.

### Root cause — B16, through a door nobody had swept

`FaunaNetworkSync.ServerSpawn` is what strips the `NetworkObject` from any fauna
that will never be network-spawned. It had exactly **two** callers: the banded
spawner and reproduction. **Three other producers** instantiate fauna through
`CellLifeSpawnerBase.SpawnFaunaWithDomain` directly and therefore skipped it:

| Producer | What it releases |
|---|---|
| `ModePreviewArena` | `PreviewFaunaCount` (**4**) copies of one prefab, every time an arcade card is selected |
| `SpawnMatrixToy` | the freestyle release bench |
| `Microscene` | the Wanderway conveyor |

Only **`QuadFish.prefab`** and **`TadPoleFauna.prefab`** carry a `NetworkObject`
— and those are exactly the menu's fauna. So browsing the arcade in Menu_Main
planted four un-spawned `NetworkObject`s **of one prefab**, i.e. four identical
`GlobalObjectIdHash` entries in one scene. Netcode adopts an un-spawned
`NetworkObject` as an IN-SCENE PLACED object keyed `(GlobalObjectIdHash,
sceneHandle)`, so the second one makes `NetworkSceneManager.PopulateScenePlacedObjects`
**throw** — *the moment a host starts **or a client synchronizes***.

That matches the report in every detail:

* **host + 1 works** — nobody had synchronized since the strays appeared, or no
  card had been browsed yet;
* **the next joiner fails** — the throw lands during *their* synchronization;
* **the host stays broken** for the rest of the session;
* **3 fails too**, and it is **intermittent** — it depends on whether anyone
  opened an arcade card before the next guest knocked.

The 2026-09-11 audit was right about everything it examined and was looking in
the wrong place: it swept the JOIN path, and the defect was planted by the MENU
long before anyone knocked.

### Three MORE producers, found by the gate rather than by reading

The fix above came with a gate (`Tools/Build/check_fauna_replication_seam.py`).
Running it named three producers nobody had looked for — they do not go through
`CellLifeSpawnerBase` at all, they call `Instantiate` themselves, and **none of
them names a fauna**, so no amount of grepping for "fauna" would have produced
them:

| Producer | What it releases | Live? |
|---|---|---|
| `BoidManager.SpawnBoids` | **100–150** `TadPoleFauna` — one of the two prefabs that CARRY a `NetworkObject` | **yes** — `MinigameDuelForTheCell` and two tool scenes |
| `LightFaunaManager.SpawnGroup` | a school of `QuadFish` — the other one | dormant: no shipped multiplayer cell wires one |
| `WormFauna` (×5) | four segment producers plus the split colony | dormant: no worm prefab carries a `NetworkObject` |

`BoidManager` is the one that matters. `MassTadpolePopulation.prefab` and
`SpaceTadpolePopulation.prefab` both wire `boidPrefab` to `TadPoleFauna.prefab`
and spawn **150** and **100** of them, so one of those populations is a hundred
identical-hash un-spawned `NetworkObject`s in a single scene. The other two are
dormant rather than absent and were closed for exactly that reason — *a defect
fenced behind an unused prefab is one consumer away from shipping.*

### Fix

1. **At the producer, in three places** — the same move each time: put the seam
   at the one `Instantiate` a family of producers all reach.
   **`CellLifeSpawnerBase.SpawnFaunaWithDomain`** takes the lineage bind and the
   seam down out of `SpawnFaunaBanded` (covering the mode preview, the Lifeform
   Matrix toy and the Wanderway conveyor);
   **`WormFauna.AddSegmentToChain`** absorbs the `Instantiate` its four segment
   producers each did for themselves, so the colony has ONE; and
   `BoidManager` / `LightFaunaManager` / the worm split each seam their own single
   site. `SpawnFaunaBanded` collapses to placement, which is all it was
   ever about. The unused `SpawnFauna` overload gets the seam too, rather than
   leaving the hazard parked in an entry point that has no callers today.
   Ordering is preserved: `AssignLineage` first (the bind rolls the element that
   *is* the replicated identity), `ServerSpawn` after.
2. **A backstop at approval.** `MultiplayerSetup.OnConnectionApprovalCallback`
   now calls `NetworkSceneObjectGuard.Sweep` before the guest synchronizes.
   Every other sweep runs at a session's **start**, so it covers what existed
   then and nothing created since — while a host sitting in Menu_Main keeps
   creating objects for as long as it is up. Approval is the last server-side
   moment before synchronization, runs exactly once per join, and `Sweep` is
   non-destructive (skips spawned objects; strips only the *duplicates* of a
   hash, keeping one). This is what makes the NEXT leak survivable instead of
   session-ending.

3. **A gate at the door.** `Tools/Build/check_fauna_replication_seam.py`
   (`--self-test`) requires every runtime `Instantiate` of a creature prefab to
   reach `FaunaNetworkSync.ServerSpawn` in the same method. It is what found the
   three producers in the second table — none of which a human reading the diff
   had thought to look for.

**The general rule, which is the platform's own arriving from a new direction:**
*a rule enforced at one PRODUCER can only ever see that producer.* The old
`SpawnFaunaBanded` comment asked the next author not to add a spawn site that
skipped the seam. Three sites did anyway — not carelessly, but because they
needed placement that method already did and had no reason to suspect a seam
lived in a sibling.

**Verification.** All seven out-of-editor gates pass. A standalone dotnet repro
compiles every changed call shape — the new 6-parameter `SpawnFaunaWithDomain`
plus its four updated callers and two legacy shapes, and the re-signatured
`AddSegmentToChain` with all four of its callers including the one that uses the
return value — with a negative control on the old signature that fails with
`CS1501`, since arity and overload errors are otherwise editor-only.
**Nothing has been run in a Unity editor.** This still wants a real
multi-machine pass: host + 2 guests, **with an arcade card selected before the
second guest joins**, which is the condition that made the old build fail.
A second, independent reproduction now exists thanks to `BoidManager`: **play a
round of Cellular Duel (`MinigameDuelForTheCell`) and come back**, which loads
`SpaceTadpolePopulation` and its 100 strays into the host's session. Either
precondition alone should be enough; neither is optional to the test, because
without one the pre-fix build passes too.

*The 2026-09-11 source audit and the original diagnosis follow, kept because the
table of closed causes is still the record for each of them.*

### Source audit, 2026-09-11 (superseded by the root cause above)

**Status after a source audit, 2026-09-11.** This entry is still open on the
strength of a repro from before the fixes that were written to close it. Nothing
below is new code; it is a statement of what the audit could and could not
establish, so the retest starts from the right place.

**Every cause this entry names is closed in source.** Traced individually:

| Named cause | Where it stands |
|---|---|
| Premature `OnClientReady` with no local vessel, which also cancelled `RosterPullRetryLoop` | Fixed. `ClientPlayerVesselInitializer.ProcessPendingPairs` returns without completing the batch while `gameData.LocalPlayer?.Vessel == null`, keeping the flag armed and the retry loop alive. The comment names this bug. |
| `AcceptanceSignalService.ScanForSignals` returning the FIRST accepter only, so with two invites out the first accepter masked the second's signal | Fixed. It returns every accepter, and the host's scan handles them as a set. |
| A re-invite to a guest who once accepted or declined, swallowed forever | Fixed — B12, live-verified 2026-09-02. |
| A joiner whose owner-written name / vessel type land late, stranded by the spawn latch | Fixed. `ServerPlayerVesselInitializer` re-arms up to `MaxSpawnReArms` (6). |
| Host-side synchronization never completing for a guest | Fixed — B16, the root cause, live-verified 2026-09-02. |

**Two more that this entry never named, both also closed.** The `WaitForClientReadyAsync`
subscribe race (`OnClientReady` firing between the accept and the subscribe) is
closed by the `gameData.LocalPlayer?.Vessel` re-check on *both* sides of the
subscribe. And `RosterPullRetryLoop`'s budget was raised to 40 × 1500 ms = 60 s
specifically because it used to expire while the watchdog that bounces the player
was still counting — the two clocks do not start together, so the loop has to
outlive the whole connect + ready budget.

**Nothing second-joiner-specific remains on the join path.** Connection approval is
unconditional (`MultiplayerSetup.OnConnectionApprovalCallback` sets
`Approved = true` with no capacity or count test); `_processedPlayers` is keyed on
`NetworkObjectId`, so two joiners cannot collide; `HandleRosterRequest` is an
idempotent ensure-then-send per requester; and `_inviteService` is keyed by target.
The one single-slot piece of state in the area, `_lastFiredInvite`, is on the
RECIPIENT and holds one inviter — which is one per joiner, not one per party.

**So the honest reading is that this record is stale, not that the bug is fixed.**
The last observation predates all of the above *and* the MPPM tag prerequisite —
and untagged clones share one UGS `PlayerId`, which corrupts concurrent joins on
its own and is a sufficient cause of exactly this symptom (see the caveat at the
end of this entry, and Session 3 in `MPPM_SESSION_LOG.md`). An audit cannot
distinguish "fixed" from "still broken for a reason nobody has named yet", so this
stays 🟡 rather than 🟢.

**What the retest has to do** (it is H10's, and it needs MPPM or several machines):
three UNIQUELY TAGGED players, VP1 invites VP2 and VP3, accept in BOTH orders. On
the joiner, the `[FLOW-6]` `OnClientReady` raise must FOLLOW the local
`InitializePair` log, never precede it. A failure now is a NEW root cause and wants
a fresh entry with both `Player.log`s — do not re-walk the table above.

*Original diagnosis and the fix history follow.*

### Original entry

**Symptom.** VP1 invites VP2 and VP3. VP3 accepts first → joins ok. VP2
accepts second (invite **was** received — confirmed) → **join fails**
(→ Commit-16 watchdog bounce, hence B3).

**Notes.** Invite carries the **real** session id (eager creation,
`HostConnectionService.cs:524`), so this is **not** the `PENDING` path.
Connection approval is unconditional and capacity is fine
(`MaxPartySlots` ≥ 4). So the most likely failure is **host-side**: the
second late client never reaches `OnClientReady` (host vessel-spawn /
client-pull roster path), so `PartyInviteController` times out
`WaitForClientReadyAsync` and bounces.

**Approach.** Diagnose first — NetDiag now classifies the timeout via
the `WaitForClientReadyAsync` or `WaitForClientConnectionAsync` catch.
Look for `class=Cancelled` on the joiner with `monitor=Online` to
confirm the host's server-side spawn never completed (vs. a network
event).

**Evidence.** `PartyInviteController.cs` (AcceptInviteAsync awaits);
Commit-16 roster-pull in `ClientPlayerVesselInitializer` /
`ServerPlayerVesselInitializer`; `MultiplayerSetup.cs` (approval).

**Code audit (2026-07-16, invite-chain Task 4) — candidate root cause
found + fixed; MPPM retest required.** The client-pull roster request
fires from the joiner's own `ClientPlayerVesselInitializer.OnNetworkSpawn`,
so the host's `InitializeAllPlayersAndVessels_ClientRpc` reply
legitimately arrives BEFORE the host has spawned the requester's vessel
(`HandleRosterRequest` kicks the spawn chain and replies immediately;
the spawn takes preSpawnDelay 200ms + spawn + postSpawnDelay 200ms).
That reply therefore contains every pair EXCEPT the joiner's own — and
`ProcessPendingPairs` treated "no pending pairs + `_signalClientReadyWhenDone`"
as batch-complete: it raised `OnClientReady` with **no local vessel**,
set `_localPairResolved = true`, and **cancelled `RosterPullRetryLoop`**
— defeating the exact self-heal the pull loop exists for. If the host's
follow-up `NotifyClients` push is then lost or stalls, the joiner is
stranded vessel-less with the retry loop dead, and (when the premature
raise landed before `WaitForClientReadyAsync` subscribed) PIC times out
→ the B5 bounce. The window is per-join and widens under load, which
fits "second joiner" (host is busier; two admits in flight). **Fix:**
the completion branch now defers (keeps the flag armed + the retry loop
alive) until `gameData.LocalPlayer?.Vessel != null` — the local pair
must actually resolve before the client declares ready. Failure
semantics preserved: if the vessel truly never spawns, the retry loop
expires and `WaitForClientReadyAsync` times out → clean bounce.
**Retest (MPPM):** TC2 (VP1 invites VP2+VP3, accepts in both orders) and
the invite-chain S10 (VP2 invites VP3 from inside VP1's party); confirm
no premature `OnClientReady` (FLOW-6 raise must follow the local
`InitializePair` log) and no `[FLOW-5]`/roster-pull stall.

**Update (2026-09-01).** Two more second-joiner-specific holes closed, both on the
INVITE side rather than the spawn side — see B12 (a re-invite to a guest who once
accepted/declined was swallowed forever) and the `AcceptanceSignalService.ScanForSignals`
change (it returned the FIRST accepter only, so with two invites out the first accepter
masked the second's signal until the first join was corroborated or the invite expired).
The spawn-side latch also gained a bounded re-arm (`ServerPlayerVesselInitializer`,
`MaxSpawnReArms`) so a joiner whose owner-written name/vessel type lands late is not
stranded. Retest with three uniquely-tagged players, both accept orders.

**⚠ Repro validity caveat (2026-07-16).** The original TC2/TC4 sessions
predate the MPPM tag prerequisite (`TESTS.md` § "MPPM prerequisites").
With untagged clones, VP2 and VP3 shared ONE UGS PlayerId — which by
itself corrupts concurrent joins (two "players" with the same id in one
session). Retest with uniquely-tagged VPs; the audit fix above stands
on its own merits either way.

---

## B7 — Client pair-init runs before remote identity replicates ⚪

**Symptom.** Observed on 3-VP MPPM with YS1/YS2/YS3 after the YS2/YS3
join succeeded. YS2's first `[ClientPlayerVesselInitializer]
InitializePair` log shows `Player=` (empty); YS3 spawns on YS2 as
`Name=, VesselType=Random`. Self-heals within a few ticks once
NetworkVariables replicate.

**Root cause.** `player.Name` is `NetName.Value` snapshotted at
`Player.OnNetworkSpawn` (`Player.cs:148`); `NetName` and
`NetDefaultVesselType` are **owner-written** `NetworkVariable`s
(`Player.cs:30,32`) that replicate a tick *after* the `NetworkObject`
spawns. The server mirrors the same issue with an `IsSpawnReady` gate
(`Player.cs:486-488`) before it processes a player — but the client
`InitializePair` path in `ClientPlayerVesselInitializer` (re-triggered
by spawn events `OnPlayerNetworkSpawnedUlong` /
`OnVesselNetworkSpawned`) does *not* gate on identity, so a remote pair
can wire through with empty `Name` / `Random` vessel-type.

**Verified mostly benign (don't escalate, document and revisit).**
- **Vessel GameObject correct.** Server spawns the right prefab from
  the authoritative vessel type; the client attaches via `NetVesselId`.
- **Party-member UI correct.** Names come from
  `PartyPlayerData.DisplayName` (resolved from the lobby/invite via
  `RaisePartyMemberJoined`), not `player.Name`.
- **Scoreboard / score cards correct.** `Scoreboard` reads names from
  `RoundStats.Name` (server-written only after `IsSpawnReady` gate).
- **Vessel visuals / HUD correct.** HUD/icon/customization key off the
  spawned vessel's own `vesselType` field and live `Domain`, not the
  player's `NetDefaultVesselType`.
- **Residual risk (thin, not menu-reachable).** `GameFeedAPI` (now
  `GameToastAPI`)
  joust/disconnect feed text *could* read empty if the relevant event
  fired inside the sub-replication window. Not reachable in the menu —
  there's no joust/disconnect feed there.

**Two candidate approaches** (when this is tackled):

1. **Gate (mirror server `IsSpawnReady`).** Defer client `InitializePair`
   until `NetName` is non-empty *and* `NetDefaultVesselType` is valid.
   Touches the fragile spawn-critical path; needs a new identity-
   replication trigger + timeout fallback.
2. **Notify-on-change (lighter).** Make the client branch of those two
   handlers raise a SOAP notification so any live/cached consumer
   refreshes; don't gate spawn. Smaller blast radius.

**Status.** Deferred — verified mostly benign. Revisit if a real
consumer (joust feed, disconnect feed, scoreboard pre-spawn read)
becomes reachable in a flow where the timing window matters.

**Evidence.** `Player.cs:148` (snapshot), `Player.cs:30,32` (owner-
written NetworkVariables), `Player.cs:152-156,486-488` (server-only
`RoundStats.Name` + spawn gate), `Player.cs:446-464` (server-only
deferred-spawn raise from handlers),
`ClientPlayerVesselInitializer.cs:35,284,344-349` (pending queue,
re-trigger, pair init), `Scoreboard.cs:307,315` (uses `RoundStats.Name`).

---

## B8 — Host-side phantom-rejoin loop after client leaves party (stale `joined_party` presence property) 🟢 (fixed + MPPM-verified 2026-06-02)

**Symptom (observed in MPPM Session 1, Phase A.1, 2026-06-01).** On a
2-VP MPPM run: VP-B (Ys2) accepts VP-A's (Ys1) invite, joins the party,
flies in the lava-lamp, then presses Leave. The client (VP-B) leaves
cleanly and returns to its own solo Menu_Main. **On the host (VP-A)
the following log cycle repeats indefinitely at refresh-tick cadence
(~3 s):**

```
[SoapPartyEventBus] RaisePartyMemberLeft → Ys2 (<id>)
[PartyMemberService] Member left: Ys2 (<id>)
[SoapPartyEventBus] RaisePartyMemberJoined → Ys2 (<id>)
[INVITE-SEND] Presence scan detected joined member 'Ys2' (<id>)
[LobbyPropertyWriter] Save failed (SessionException: Index was out of range ...) — retry 1/3 in 2000ms
[SoapPartyEventBus] RaisePartyMemberJoined → Ys2 (<id>)
[INVITE-SEND] Presence scan detected joined member 'Ys2' (<id>)
```

UI manifestation on host: Ys2's profile icon appears in the `+` party
slot, disappears, reappears — flickering forever. UI on client: no log
spam, no icon flicker, no host's profile in their `+` slot (client is
fully disengaged).

**Root cause (code paths verified, hypothesis level: high).** The
`joined_party` presence-lobby property on the client is not reliably
cleared when the client leaves the party. The host's
`HostConnectionService.ScanPresenceForJoinedPartyMembers`
(`HCS:1303-1333`) reads each presence-lobby player's `JOINED_PARTY_KEY`
property; if it matches the host's current party session ID and the
player is not yet in `PartyMembers`, it adds them and raises
`OnPartyMemberJoined`. Meanwhile `PartyMemberService.SyncFromSession`
(`PartyMemberService.cs:106-146`) iterates the *party* session's
players and removes anyone from `PartyMembers` who is no longer in the
session. **The two scans disagree, every tick, forever:**

1. `SyncFromSession` removes Ys2 (correctly — they really did leave the
   party session) → `RaisePartyMemberLeft`.
2. `ScanPresenceForJoinedPartyMembers` then sees Ys2 in the presence
   lobby with `joined_party == hostSessionId` and re-adds them →
   `RaisePartyMemberJoined`.
3. Next refresh tick, repeat.

**Why is `joined_party` stale?** The client's leave path
(`HostConnectionService.LeavePartyAsync` at `HCS:684-708`) is:
```csharp
ClearJoinedPartyAsync().Forget();
await controller.LeavePartyAndReturnToMenuAsync();
```
`ClearJoinedPartyAsync` (`HCS:1595-1604`) is a `UniTaskVoid`
fire-and-forget that calls
`_propertyWriter.WriteAsync(... SetProperty(JOINED_PARTY_KEY, ""))`.
**Three suspected contributors** (any one is sufficient):

- **a) Race with leave teardown.** The fire-and-forget property write
  is launched, then `LeavePartyAndReturnToMenuAsync` immediately begins
  Netcode shutdown + session leave + scene reload. The write may not
  reach the server before the lobby reference is disrupted.
- **b) `LobbyPropertyWriter` retry exhausts on B1 stale-index churn.**
  `SaveWithRetryAsync` filters on "Too Many Requests" / "Index was out
  of range" and retries 3× with 2 s backoff. The cycle logs *include*
  a `Save failed (Index was out of range)` retry — confirming the
  write path is hitting B1. If three retries fail, the exception
  propagates *out* of the fire-and-forget (where it's logged but
  cannot be acted on by the now-departed leave flow).
- **c) Host cache not refreshing the cleared property.** Even if the
  client's write succeeds server-side, the host's
  `_lobbyService.ActiveLobby` cache must refresh to see the update. If
  the host's refresh is hitting B1/B6 read-path churn (now silenced by
  `IsBenignSdkStaleIndexError` — silenced *but still failing* on the
  inside), the cached lobby data may stay stale indefinitely.

**Functional impact.**
- Host UI flickers: `+` slot shows/hides Ys2 every ~3 s.
- Cascading B1 write retries (`partyCount` / `partyMax` updates after
  the phantom join trigger the SDK stale-index churn on the write
  path).
- Console spam — every cycle adds ~7 lines on the host. The
  user-facing `RaisePartyMemberJoined` / `RaisePartyMemberLeft` SOAP
  events fire indefinitely, which any listener (UI badges, audio cues,
  notifications) will react to forever.
- **Not crashing, not blocking other testing**, but the host's view of
  party membership is fundamentally unreliable after any party leave.

**Reproduction.** 2-VP MPPM. VP-A invites VP-B → VP-B accepts → VP-B
leaves. Observe VP-A's console: the cycle starts within one refresh
tick of the leave and continues until something resets the host's
presence lobby (returning to authentication, restarting Play, etc.).

**Evidence (file:line).**
- Cycle producers:
  - `HostConnectionService.cs:1303-1333` — `ScanPresenceForJoinedPartyMembers`
    (re-adds based on stale `JOINED_PARTY_KEY`).
  - `PartyMemberService.cs:106-146` — `SyncFromSession` (removes based
    on authoritative party session).
- The clear path that should have prevented this:
  - `HostConnectionService.cs:705` — `ClearJoinedPartyAsync().Forget()`
    in `LeavePartyAsync`.
  - `HostConnectionService.cs:1595-1604` — `ClearJoinedPartyAsync`
    implementation (fire-and-forget property write).
- The write path that retries on B1:
  - `LobbyPropertyWriter.cs:158-181` — `when ("Index was out of range")`
    retry filter.
- Property semantics:
  - `HostConnectionService.cs:653` — `PublishJoinedPartyAsync(realSessionId)`
    called on accept.
  - `HostConnectionService.cs:1310-1316` — read predicate
    (`joinedProp.Value == sessionId`).

**Fix paths under consideration (no commit yet — discussion stage).**

1. **Defensive host scan (preferred — simplest, most robust).** In
   `ScanPresenceForJoinedPartyMembers`, before raising
   `OnPartyMemberJoined`, cross-check that `p.Id` is also present in
   `_partySessionService.ActiveSession.Players`. If not in both, skip.
   The party session is the authoritative source of truth for party
   membership; the presence lobby is a discovery signal that should
   never override the session. Pro: 2-3 lines, no race window, no
   timing dependency, robust against any presence-property staleness
   regardless of cause. Con: leaves the stale property in lobby data
   (cosmetically wrong but functionally irrelevant once the host stops
   trusting it).
2. **Await `ClearJoinedPartyAsync` in `LeavePartyAsync`.** Change the
   `Forget()` to `await` and change the return type to `UniTask`. Pro:
   guarantees the property write completes before leave teardown
   begins. Con: introduces a leave-time delay (the write + refresh is
   1-3 s in good conditions); blocks the leave if the write fails on
   B1 (current behavior is "leave anyway"); doesn't help if the host
   cache fails to refresh.
3. **Both 1 + 2.** Belt + suspenders. Cost: small.
4. **Host raises a leave from the party session as the authoritative
   trigger.** Already does this via the `PlayerLeaving` event (Commit
   17). This is the path that fires `SyncFromSession` removal. The
   bug is that the *scanner* keeps adding back. So fix 4 is "rely on
   the PlayerLeaving event and disable the presence-scan add-back for
   any player who recently raised PlayerLeaving" — but this requires
   adding event-history bookkeeping. More complex than 1.

**Status.** 🟢 Both fixes landed — needs MPPM re-verify (the
MemberLeft/MemberJoined cycle must stop after a client leaves).

- **Fix 1 (DONE, commit `cb65cf3`).** `ScanPresenceForJoinedPartyMembers`
  now builds a `HashSet` of the authoritative party-session player IDs
  and skips any presence-lobby player not in it
  (`if (!sessionPlayerIds.Contains(p.Id)) continue;`). The host can no
  longer be tricked into re-adding a departed client by a stale
  `joined_party` presence property. Makes the host's party-membership
  view depend solely on the authoritative session — race-free and
  robust against any presence-staleness cause.
- **Fix 2 (DONE).** `ClearJoinedPartyAsync` changed from `UniTaskVoid`
  to `UniTask`; `LeavePartyAsync` now waits for it (bounded by
  `CLEAR_JOINED_PARTY_TIMEOUT_SECONDS = 3s` via `UniTask.WhenAny` +
  `UniTask.Delay`) before starting leave teardown, so the stale
  `joined_party` property is actually removed on the wire rather than
  just ignored by the host. `WriteAsync` swallows its own exceptions
  (so the clear can only be slow, never throw); on timeout the leave
  proceeds anyway — Fix 1 already protects the host, so a slow/failed
  clear is non-fatal. Bounded await chosen over a raw `await` precisely
  because B1 stale-index churn can stretch the write's retries; a clean
  leave must never hang on a flaky property write.

**Why both, in this order.** Fix 1 is the load-bearing fix (host stops
*trusting* stale data — race-proof). Fix 2 is hygiene (host stops
*receiving* stale data — the property is correct on the wire). With Fix
1 alone the bug is functionally dead; Fix 2 keeps the lobby data honest
for any other consumer and prevents the stale property from confusing
future features. Separate commits so a regression can be bisected.

**Residual / follow-up.** Fix 2's effectiveness still depends on the
clear-write succeeding within 3s; under heavy B1 churn it may time out
and leave the stale property on the wire — but Fix 1 makes that
harmless. The deeper B1/B6 SDK stale-index defect (the thing making the
write flaky) is tracked separately in `../PresenceSystem/BUGS.md` B1.

---

## B9 — Host-return: one client's vessel stuck in autopilot drift + party domains not reset to menu (Jade) 🟢

**Observed (MPPM, 1 host + 3 clients, 2026-06-09 — Session 2).** The S9
host-return fix works: the host taps **Main Menu** on the scoreboard and
all three clients return to `Menu_Main` together on the same live Relay.
But two defects surface on arrival:

1. **One client's vessel roams in a single direction and is
   uncontrollable.** It drifts straight — autopilot doesn't fly it
   normally and the player can't take control. Reproduced on "client 3"
   (one of the three); the other two roamed normally.
2. **Party domains are not reset to the menu domain (Jade).** Returning
   vessels keep their in-game domains (Jade/Ruby/Gold) instead of all
   re-syncing to Jade the way a fresh `Menu_Main` entry does.

**Root cause (confirmed 2026-06-11).** The old `MainMenuController.
ApplyMenuDomain` (since deleted) was the only menu domain "reset", and it
ran **client-locally** on each machine's own vessel:

1. **Domains not reset (symptom 2):** `Player.NetDomain` is
   `WritePermission.Server`; a client cannot write it, so the reset never
   reached the server — the server (and every other peer) kept each
   client's in-game domain. The method's comment claiming "NetDomain is
   owner-writable" was wrong. No server-side menu reset existed anywhere.
2. **Drift-stuck vessel (symptom 1):** for a returning client whose
   in-game domain ≠ Jade, the illegal `NetDomain.Value = Jade` write is
   rejected by Netcode; when the rejection throws, the exception aborts
   the rest of `ActivateLocalPlayerAutopilot` — `StartPlayer()`,
   `ToggleAIPilot(true)`, `SetPause(true)` never ran. That selects
   exactly the clients on non-Jade domains, matching "one of three stuck".
   The method's local `Player.Domain` / `RoundStats.Domain` stamps also
   desynced that machine's mirrors from the replicated truth
   (`../ScoringSystem/BUGS.md` B11).

**Fix (verified in code; granular commits squashed into the bleeding-edge
merge `0ea12370`, so the original `53294068` / `65d4da96` / `c073636e`
hashes no longer resolve — the surviving host-return-together hardening is
`f33abbb6`).** The menu domain
reset is now **server-authoritative**: `MenuServerPlayerVesselInitializer.
OnPlayerReadyToSpawnAsync` writes `NetDomain = menuVesselDomain` (Jade)
for every human BEFORE the vessel spawns, on every menu entry path
(fresh start, party join, host-return); the delta replicates and every
peer's mirrors + vessel paint follow via `Player.OnNetDomainChanged`
(whose repaint was completed via the init-aware
`ShipHelper.SetShipProperties`). `ApplyMenuDomain` and its field were
deleted — client code never writes domain state. Activation is now
exception-free and idempotent.

**Related.** The same session also fixed the party-join stale
`RoundStats` shadow (`../ScoringSystem/BUGS.md` B12; its `52923bf8` /
`6400eca0` hashes were likewise squashed into `0ea12370`) — a
returning/joined client's name-keyed stat lookups resolved a destroyed
pre-party component (frozen Jade).

**Repro (for verification).** 1 host + 3 MPPM clients → party up in
`Menu_Main` → host launches a domain game (e.g. Skim Race) → play to the
scoreboard → host taps **Main Menu** → every vessel on every peer
renders Jade, all clients roam on autopilot and can toggle freestyle; no
"not allowed to write" / `InvalidOperationException` in any console.

**Status.** 🟢 Fixed — domain-pick + ready-feed flow verified in a
2-human MPPM test (2026-06-11); full 4-player host-return sweep still to
be re-run.

---

## B10 — Host leaves/disconnects mid-party → client stuck (no bounce-to-solo) 🟢 (fixed; MPPM-verify)

**Symptom (reported 2026-06-18).** Host + client(s) in multiplayer freestyle
(Menu_Main lava lamp) — or any game mode. The host leaves mid-session or
disconnects. The client(s) **freeze / get stuck**: no return to a working menu,
no fresh solo host, no notice. Expected: each client cleanly exits the dead
party and **re-starts Menu_Main as its own host** (like a fresh launch), with a
**"Host disconnected"** notice.

**Root cause (confirmed in code).** A client whose host drops gets a genuine
per-machine `NetworkManager.OnClientDisconnectCallback`
(`MultiplayerSetup.OnClientDisconnect`, local-client branch ~`:362`), which raised
`gameData.InvokeOnSessionEnded()` → `SceneLoader.HandleActiveSessionEnd` (~`:302`).
That handler's **defer-to-server guard** (`IsListening && !IsServer`, ~`:308`)
returns early "deferring to server" — but the host/server is **gone**, so nothing
drives the transition and the client hangs. Even when it fell through, the path
(`ReturnToMainMenu` → `LoadSceneAsync` local fallback) **never recreated the
client's own solo Relay host** (`EnsurePartySessionAsync`), so the client would
land in a hostless menu (no autopilot vessel, can't invite/play). No notice either.

**Why the guard exists (and why it's wrong here).** The guard stops a
still-connected MPPM client from running `ResetAllData()` on the *shared*
`GameDataSO` when `OnSessionEnded` (a shared SOAP event) fires spuriously. But
`OnClientDisconnect` is a **real per-machine Netcode callback**, not a shared SOAP
event — so host-loss must be handled at *that* source, not routed through the
shared-SOAP-guarded SceneLoader path.

**Fix (this commit).** Route host-loss from the genuine per-machine signals
(`MultiplayerSetup.OnClientDisconnect` local branch + `OnTransportFailure`) into a
new `PartyInviteController.HandleHostLossAsync(reason)`, which reuses the proven,
MPPM-verified self-rescue `RecoverFromFailedTransitionAsync` (the B3.b sequence):
destroy local player+vessel → reset → leave UGS session → **NM shutdown** → load
`Menu_Main` locally → **`EnsurePartySessionAsync`** (recreate own solo host) — plus a
"Host disconnected" bounce toast. Works uniformly from the lava-lamp menu AND any
game scene (recovery always returns to Menu_Main). Idempotent via `_transitioning`
so the `OnClientDisconnect` + `OnTransportFailure` double-fire on a hard drop runs a
single recovery.

**Does NOT affect graceful host-return.** The host's deliberate "Main Menu /
return whole party together" (S9) keeps the Relay alive and uses a Netcode scene
load, so clients **never receive `OnClientDisconnect`** — this fix only fires when
the host actually leaves/drops (Relay torn down). So there's no false "Host
disconnected" on a normal host-led return.

**Notice — interim.** Uses the existing bounce **toast** ("Host disconnected").
Because `ToastService` is a **scene-bound** MonoBehaviour (subscribes to the
channel in `OnEnable`, no `DontDestroyOnLoad`), a toast raised *before* the
recovery's Menu_Main reload is silently dropped (the renderer is destroyed by
the reload, and there is no `ToastService` at all in a game scene). So
`BounceToSoloMenuAsync` was changed to recover **first**, then raise the toast on
the fresh menu's live `ToastService`. Once Task 0 (the SOAP confirm-popup,
`INVITE_ENHANCEMENTS.md`) ships, upgrade the notice to a 1-button "OK" popup
(same post-recovery timing).

**Recommendation (the "better thing").** Bounce-to-solo is the right call now —
reliable, and it reuses proven machinery. True **host migration** (promote a
remaining client to host and keep the party alive) is the fancier alternative but a
much larger project: Relay has no native re-host, Netcode has no native host
migration, and it needs full game-state transfer. Tracked as the
`../MultiplayerArchitecture/ROADMAP.md` "Host-loss resilience / migration (High)"
item — revisit when the party core is otherwise stable.

**Evidence (file:line — drifts).** `MultiplayerSetup.cs` `OnClientDisconnect`
(~`:344-379`), `OnTransportFailure` (~`:396-431`); `SceneLoader.cs`
`HandleActiveSessionEnd` defer-trap (~`:302-323`), `ReturnToMainMenu` (~`:190-222`),
`LoadSceneAsync` (~`:224-257`); `PartyInviteController.cs` `HandleHostLossAsync` +
`BounceToSoloMenuAsync` + `RecoverFromFailedTransitionAsync`.

**Status. 🟢 Fixed — verified in engine (2026-06-19).** The core bounce-to-solo,
the post-recovery notice timing, and the `joined_party` hygiene clear are all
confirmed working: a client whose host leaves reforms as its own solo host and can
invite + play normally. The cases below stand as the regression checklist (re-run
the 4-VP + hard-drop variants on any change to the recovery path):
- **Menu freestyle (2-VP):** host + client in the lava lamp; host leaves → client
  shows "Host disconnected", returns to its OWN Menu_Main as solo host (autopilot
  vessel spawns, can invite again). No hang.
- **Game mode:** host + client in SkimRace / Joust / etc.; host quits mid-game →
  client bounces to solo Menu_Main with the notice + working solo host.
- **3-4 VP:** host drops → every client bounces to its own solo menu.
- **Regression:** host's graceful "Main Menu" return still brings the whole party
  back together — no false "Host disconnected".
- **Hard drop:** kill the host process (not graceful) → clients still recover
  (covers the `OnTransportFailure` path + the double-fire idempotency).
- **Unrestricted after recovery (key acceptance).** The recreated solo host must be
  a *full* host, not a degraded state — verify the bounced client can then, with no
  app restart: (a) **invite** another player and have them join (client is now the
  host of the new party); (b) **launch every game mode** (solo + AI backfill, and a
  2-human game after re-inviting); (c) be **seen as invitable** by others again.
  Guaranteed by construction: `EnsurePartySessionAsync` sets `IsPartyHost = true`,
  `PartyState.InParty`, a fresh Relay session (`IsServer = true`), and
  `SeedLocalPlayer(clearFirst:true)`; the presence lobby is never left (separate UGS
  WebSocket on the always-alive HCS) — i.e. the **identical end-state as the
  deliberate "Leave Party" flow** (`LeavePartyAndReturnToMenuAsync`), where play +
  invite already work normally.

> **Hygiene (done).** `HandleHostLossAsync` now also fires
> `HostConnectionService.ClearJoinedPartyAsync()` (exposed public) so the client's
> own stale `joined_party` — still pointing at the dead host's session — is cleared
> on recovery, mirroring the deliberate `LeavePartyAsync`. Fire-and-forget: the
> presence lobby is independent of the torn-down party session / NM, so the write
> lands; and B8 fix 1 already makes a stale value inert, so recovery never blocks on
> it. This is a real (not just cosmetic) clear because `BuildLocalPlayerProperties`
> only resets `joined_party` on a presence-lobby *rejoin*, which recovery does not do
> — so without the explicit clear the stale value would persist until the next
> join/leave.

**Re-run on Amoebius (`Tools/Build/prisma_party_scenarios/run.sh`, 2026-10-08).** T7: with a party of host + member + spectator in a match, the host was `kill -9`ed. The member and the spectator each became a solo host at 1/4 on Menu_Main within 2.3 s wall. TCP sees the dead peer at once; UTP waits out its 10 s disconnect timeout, so the real figure is about 10 s more. Amoebius, not Unity.

---

## B11 — Idle Relay allocation goes stale; every later join bounces at step 3 🟢 (CLOSED 2026-09-11 — the symptom was B16; the recycle stays reverted)

**Ruling (2026-09-11).** Closed as superseded. It was left ⚪ with a reverted fix,
which is the one state a bug must not be parked in: the next person reads "the fix
was reverted" and re-lands it.

**Why closed.** Every symptom in this entry is B16's, and B16 was root-caused and
LIVE-verified on the reporter's two machines with this exact sequence — party up,
play, return, leave, re-invite — on 2026-09-02. The chain: an in-place NetworkManager
restart loads `Menu_Main` locally, so the lava lamp's fauna are already swimming when
the host starts; Netcode adopts them as in-scene placed objects; two instances of one
prefab share a `GlobalObjectIdHash`, so `PopulateScenePlacedObjects` throws; the scene
manager is left half-built and no guest can ever synchronize. The guest's 30 s
watchdog then bounces them at step 3, which is what this entry recorded. "Restart the
game" worked because a cold boot starts the NM before `Menu_Main` exists — not because
it minted a fresh Relay allocation.

**The stale-allocation theory itself is not supported.** B11's own retest note
already says so: with `runInBackground` on, UTP keeps a bound host's Relay allocation
alive with its own pings, and the `player timed out due to inactivity` lines in the
host log are as likely the OLD transport's allocation after a restart as a live one
going stale. No independent evidence for idle-allocation death was ever produced.

**The recycle stays reverted, and re-landing it is the specific mistake to avoid.**
It made things worse for a reason that is now fully understood: recreating the session
runs `EnsurePartySessionAsync`, which restarts the NetworkManager — i.e. it
manufactured B16's trigger every four minutes. This bug's fix and this bug's cause
were the same action.

**What would reopen it.** A guest bouncing at step 3 against a host that has NOT
restarted its NetworkManager in-process since boot (no party leave, no host-loss
bounce), with the host's log showing `Relay allocation is invalid` and NO
`PopulateScenePlacedObjects` exception. That is a different bug and wants a new entry;
the fix would be to keep the allocation alive (a transport-level keepalive), never to
recycle the session.

*Original record follows — the symptom description is still the best one we have.*

### Original entry

**Symptom.** Host has been sitting in Menu_Main for a few minutes. Guest accepts an
invite, sees the splash for ~30s, is bounced ("Couldn't join - returned to your menu").
Host's log shows `player timed out due to inactivity` / `Relay allocation is invalid`;
the guest's log shows `[Deferred OnSpawn]` for every scene NetworkObject and
`IsConnectedClient` never turns true. Reported as "players across the globe cannot
connect" and "invites keep failing, need to restart the game" — both are elapsed
COORDINATION TIME, not distance: the further apart two players are, the longer the
host idles before the invite lands.

**Root cause.** The locked EAGER per-user Relay design allocates a Relay slot the moment
a player enters Menu_Main. Relay reclaims an allocation whose host sends nothing for a
few minutes — and a host with zero peers has no connection to send on, so its
allocation dies on the shelf. The UGS session keeps advertising the dead join code:
the guest joins the session fine, connects to a Relay allocation nobody is listening on,
Netcode synchronization never completes, and the 30s connect watchdog bounces them.
Nothing in the project observed `RelayConnectionStatus.AllocationInvalid` and nothing
kept the allocation alive. "Restart the game" worked because it minted a fresh one.

**Reverted.** The recycle (leave + recreate the solo session every 240s of idling) was
shipped and then REVERTED the same day: recreating the session goes through
`EnsurePartySessionAsync`, which shuts down and restarts the NetworkManager — so every
idle host got the "restarted host" state B14 describes every four minutes, plus a visible
menu-vessel despawn/respawn. The live retest also showed the theory was at best partial:
with `runInBackground` on, UTP keeps a bound host's Relay allocation alive with its own
pings, so the "player timed out" lines in the host log are as likely the OLD transport's
allocation after a restart as a live one going stale. Keep the symptom record; do not
re-land the recycle.

**What the fix was.** `HostConnectionService.RecycleIdlePartySessionIfStaleAsync` (refresh tick,
before the acceptance scan): a host session that has sat `IDLE_SESSION_RECYCLE_SECONDS`
(240s) with no remote members, no outgoing invites, no connected Netcode clients and no
transition in flight is left and recreated, and the party state republished — so the
advertised join code is always one the Relay still honours. Skipped the moment anyone is
in or on their way in.

**Retest.** Host idles > 4 minutes in Menu_Main, then invites; guest accepts and lands
in the party without a bounce. Watch for one `Recycling idle party session` line per
4 minutes of solo idling and nothing else.

---

## B12 — A host can never re-invite a guest who once accepted or declined 🟢 (fixed 2026-09-01, live-verified 2026-09-02)

**Symptom.** Guest B accepts A's invite and bounces (B11, or any join failure). A
invites B again: B's popup never appears, forever. Same if B DECLINED. Only a host
restart (new session id) clears it. This is one leg of "the 3rd player can never get
in": the third player tried once, failed, and every re-invite was silently eaten.

**Root cause.** `HostConnectionService.TryRaiseIncomingInvite` keyed its dedup on the
SENDER and kept `_lastFiredInvite` forever. `_lastInviteResolved` is set at the TOP of
`AcceptInviteAsync` (before the join is attempted) and by `DeclineInviteAsync`, after
which every later invite from that host matched the "PENDING → real id transition of
an already-resolved invite" branch — same host, same session id — and was swallowed
without a log line (the same pair also satisfies the `isDuplicate` test).

**Fix.** `ForgetWithdrawnInvite`: the record is dropped two refresh ticks after the
host's `invite_payloads` line for us is gone — which happens exactly when the invite is
over (cleared on our corroborated join, cancelled by the host, or the 60s timeout) —
so the next line from that host surfaces as a NEW invite. Not while a join is in
flight (the line vanishes as the corroboration lands) and not while we are inside
that host's party (the in-session guard answers a stale re-appearance there). An
UNRESOLVED invite whose line vanished was withdrawn by the host, so `OnInviteResolved`
is raised and the popup goes too — which also gives the host's ✕-cancel its recipient
half. Two consecutive misses are required so one stale lobby snapshot (a presence
converge mid-tick) cannot flicker a live invite.

**Retest.** A invites B → B declines → A invites B again → popup appears. A invites B →
B accepts → B is bounced (pull the cable) → A waits for the invite to expire (60s) or
cancels it → A invites B again → popup appears and the join completes.

---

## B13 — Open-lobby ClientRpc dropped on a syncing / late-joining client 🟢 (fixed 2026-09-01, live-verified 2026-09-02)

**Symptom.** Host opens a card; the guest stays on the lava lamp. "If the host comes
out of the card and clicks again the client should be pulled in" — and even that only
worked when the guest happened to be fully synchronized at the instant of the click.

**Root cause.** `ArcadeConfigSyncManager` announced open / close / intensity / roster
with one-shot ClientRpcs. A ClientRpc reaches the clients that are synchronized when it
is SENT: a guest inside Netcode scene synchronization has it deferred then dropped
(`[Deferred OnSpawn]`), and a guest who joins after the host opened the card is never
told at all. "Come out and click again" only worked when the retry happened to land
after sync — and after B11 it never did, because sync never completed.

**Fix.** The open lobby is one server-written `NetworkVariable<LobbySnapshot>` (card,
intensity, seats, domain count, placed AI domains, and a generation that climbs on every
open). A late joiner receives it with the spawn and applies it in `OnNetworkSpawn`;
every other change is diffed against the previous value and raised through the SAME
C# events the modal already listened to, so the modal's handlers did not change. The
modal also asks for a replay when it subscribes (re-enabled mid-lobby). The ready-up
head-count is read live off the connected clients, so a member who joins mid-lobby is
waited for and one who leaves stops being waited for.
`Docs/ArcadeLaunch/ARCHITECTURE.md` §3.1.

**Retest.** Host opens a card BEFORE the guest finishes joining → guest lands directly in
the lobby. Host closes and reopens → guest follows both. Host changes intensity / places
an AI with a guest in the lobby → guest's row and chips follow.

---

## B14 — A host whose NetworkManager was RESTARTED in-process cannot get a new guest through synchronization 🟢 (root cause = B16; fixed + LIVE-VERIFIED 2026-09-02)

**Symptom (live retest, 2026-09-01, post-fix branch).** First run: A and B form a party,
play a game, come back. Then (a) A leaves the lobby and quits, B stays; A relaunches; B
invites; A accepts and gets the step-3 bounce every time. (b) Both leave the lobby; either
invites the other; the accept bounces every time. Invites themselves are instant.

**What the failing cases share.** The INVITER's NetworkManager had been shut down and
restarted in-process at least once — by a party leave (`LeavePartyAndReturnToMenuAsync`), by
a host-loss bounce (`RecoverFromFailedTransitionAsync`), or by the now-reverted idle recycle
(B11). Every restart path is the same shape: NM shutdown → LOCAL `SceneManager.LoadSceneAsync
(Menu_Main)` → `EnsurePartySessionAsync` (new session, SDK `StartHost` on top of a
locally-loaded scene). The one host that has always worked is the cold-booted one: NM started
in the Authentication scene, Menu_Main loaded THROUGH `NetworkSceneManager`. The joiner's
state does not matter — (a)'s joiner was a fresh process. The game being played first is
incidental: it is what put both players through a leave.

**Ruled out from source.** Presence/invite layer (invites arrive and are accepted instantly);
`MultiplayerSetup`'s legacy matchmaking path (it lives in Bootstrap, runs once at boot);
dependency injection on NGO-spawned Players (`gameData` is a serialized field); party
state-machine gates (nothing on the join path checks `CurrentState`); capacity.

**Not yet ruled out (needs the logs).** NGO scene bookkeeping on a host that starts with a
LOCALLY loaded scene (`ScenesLoaded` / in-scene object scene handles → the Synchronize
payload a new client is sent); the Multiplayer SDK's network-handler rebinding after a
session delete + create on the same NetworkManager; an exception on the host during the
new client's approval/synchronize that NGO swallows.

**RESOLVED by B16 (2026-09-01).** The restart WAS the trigger, and the mechanism is the
stray-NetworkObject adoption described in B16 - a restarted host loads Menu_Main locally, so
the lava lamp's fauna are already swimming when it starts, and Netcode adopts them. Everything
below stands as the investigation record; the fix is B16's.

**Trace (shipped).** `MultiplayerSetup` now logs `[NetTrace]` lines on BOTH peers: network
start/stop with the active scene, every `NetworkSceneManager` scene event (Synchronize,
SynchronizeComplete, Load, LoadComplete, Unload…) with client id, and every connected client.
A failing join now shows which half stalled — the host never sending Synchronize, or the
client never completing its scene load.

**Discriminating test (run this before anything else).**
1. Fresh boot both. A invites B → B joins. **B leaves** (client leave; A's NM untouched).
   A re-invites B → expect JOIN OK (A is still a cold-booted host).
2. Now **A leaves** (host leave; A's NM restarts; B is bounced and restarts too).
   A invites B → expect the bounce. B invites A → expect the bounce.
3. Send both `Player.log`s from step 2 — the `[NetTrace]` lines around the accept are the
   evidence.
If step 1 passes and step 2 fails, the restart is the trigger and the fix is to bring a
restarted host back to the cold-boot shape (start the host first, then load Menu_Main
through `NetworkSceneManager`) — a structural change to the leave/bounce paths that should
land on evidence, not on this hypothesis.

---

## B15 — Nobody is ever shown "in game"; friends list only moves when someone returns to the menu 🟢 (fixed 2026-09-01, live retest pending)

**Symptom.** A player who launches or joins a match keeps showing as plain "online" for
everyone, and the online list of a player IN a match freezes until somebody comes back to
Menu_Main.

**Root cause (two halves).** `HostConnectionService.Update` returned outside Menu_Main, so
the presence lobby was never refreshed, no invite expired and nothing was published for the
whole match; and the one publish that did fire, `HandleGameLaunch`, ran on `OnLaunchGame`
BEFORE the scene changed, so `ResolveCurrentMatchName` still saw Menu_Main and published an
EMPTY match name. Separately, `FriendsInitializer.SetPresenceInGame` / `SetPresenceInMenu`
existed but were called by nothing outside the tests, so UGS Friends presence read "In Menu"
forever.

**Fix.** The presence lobby keeps ticking in a game scene at a tenth of the menu cadence
(`IN_GAME_REFRESH_INTERVAL_SECONDS`, 10s); `HostConnectionService.OnSceneLoaded` publishes
presence again once a game scene is active (match name now real); `FriendsInitializer`
follows `sceneLoaded` into In Game / In Party / In Menu.

---

## B16 — Un-spawned fauna NetworkObjects break synchronization for every guest 🟢 (root cause; fixed + LIVE-VERIFIED 2026-09-02)

> **It came back on 2026-09-16 through three producers this fix never reached** —
> the arcade mode preview, the Spawn Matrix toy and the Wanderway conveyor all
> call `CellLifeSpawnerBase.SpawnFaunaWithDomain` directly and so skipped
> `FaunaNetworkSync.ServerSpawn`. Same mechanism, same prefabs, a different door.
> See **B5** for the second root-cause pass and for where the seam lives now (in
> `SpawnFaunaWithDomain`, the one `Instantiate` every producer reaches) plus the
> sweep at connection approval that makes the next leak survivable. *This entry
> stays 🟢: what it fixed is fixed. Read the pair together.*

**Symptom.** A guest accepts an invite, sits on the splash for 30s and is bounced
("Couldn't join"). The guest's log shows `[Netcode] [Deferred OnSpawn] Messages were received
for a trigger of type NetworkVariableDeltaMessage / ClientRpcMessage associated with id (1/3/4),
but the NetworkObject was not received within the timeout period 10 second(s)`, then
`[NetworkTransitionService] Client connection not confirmed after 30s`. The HOST's log carries
an exception whose stack runs through **`Unity.Netcode.NetworkSceneManager.PopulateScenePlacedObjects`**.
Once a machine is in this state, no invite it sends or accepts can ever complete, and only an
application restart clears it — which is the whole "invites keep failing, restart the game"
report, and (through elapsed coordination time, never distance) the "players across the globe
cannot connect" one.

**Root cause.** When a NetworkManager starts as a server, Netcode sweeps the loaded scenes and
adopts every NetworkObject that is not already spawned, treating each one as an IN-SCENE PLACED
object. It then indexes in-scene objects by `(GlobalObjectIdHash, sceneHandle)` — and every
instance of one prefab carries the SAME hash, so the second un-spawned instance of a prefab in
one scene makes `PopulateScenePlacedObjects` **throw**. That leaves the scene manager
half-built; the host then advertises scene objects a guest cannot resolve, the guest's
synchronization never completes, and the deferred messages above are the far end of it.

The prefabs supplying those instances are the **fauna**: `QuadFish`, `TadPoleFauna`,
`MassSharkFauna` and `MassBrittlestarFauna` each carry a root NetworkObject as their
replication opt-in (`FaunaConfigurationSO.NetworkSynced`, `Docs/ECOSYSTEM_NETWORK_SYNC.md` §5),
and every shipped fauna config leaves that opt-in **off**. So each creature the lava lamp
spawns is an un-spawned NetworkObject, and Menu_Main holds a dozen of them.

**Why a COLD-BOOTED host never noticed.** It starts in the Authentication scene, before
Menu_Main and its fauna exist, and Menu_Main is then loaded THROUGH `NetworkSceneManager` — the
index is built while the scene is still empty of fauna (they arrive behind `Cell.InitDelayMs`).
Every in-place restart inverts that order: `LeavePartyAndReturnToMenuAsync` and
`RecoverFromFailedTransitionAsync` shut the NM down, load Menu_Main **locally**, and only then
call `EnsurePartySessionAsync` — so the host starts into a scene already full of identical-hash
strays. That is why the failures always followed a leave or a bounce, why they looked like they
followed "playing a game" (a game is what you leave), and why the reverted idle-session recycle
(B11) made it worse: it restarted the NM every four minutes.

**Fix.**
- `NetworkSceneObjectGuard.NeutralizeStray` strips the network layer (NetworkBehaviours, then
  the NetworkObject) from anything that will never be network-spawned, so strays never
  accumulate. `FaunaNetworkSync.ServerSpawn` calls it on both of its declining branches — the
  species is not `NetworkSynced`, or this peer is not a live server — which covers every
  creature both spawners and reproduction produce.
- `NetworkSceneObjectGuard.Sweep` is the backstop for anything else that instantiates a
  networked prefab without spawning it: it strips the surplus of any group of two or more
  un-spawned NetworkObjects sharing a `(hash, scene)` pair, keeping the first (a genuine
  in-scene object is legitimately un-spawned before the host starts). It runs immediately
  before each of the four calls that start a NetworkManager: party session create, party
  session join, the offline `StartHost`, and the game-scene matchmaking path.
- `FrogletTools ▸ Utilities ▸ Audit Stray Network Objects` reports the authoring combination
  (a fauna config whose prefab carries a NetworkObject with replication off) so the guard never
  has to fire.

`GlobalObjectIdHash` is `internal` in Netcode, so the sweep reads it by reflection — resolved
once, at transition boundaries only, and degrading to a no-op with one warning if a future
Netcode renames it. The birth-time strip needs no reflection and is the primary defence.

**Verified live (2026-09-02).** The sequence that had failed every time - party up, play a
game, return, leave, re-invite - now joins cleanly on the reporter's two machines, and the
audit reports the fauna prefabs as the staged-rollout state with no unstaged strays. The
invite/accept path also stayed fast, so B12 and B13 are confirmed with it.

**Retest.** (1) A and B fresh-boot, party up, play a game, return, **A leaves**, then A invites
B → the join should complete. (2) Repeat with B leaving, and with both leaving. (3) With a
guest in the party, watch for `[NetworkSceneObjectGuard]` warnings — one per prefab is expected
and harmless the first time each species spawns; a `stripped N stray NetworkObject(s)` line
from the sweep means something other than fauna is instantiating a networked prefab and should
be tracked down with the audit.

---

## B17 — Boot stalls on a blank screen: the sign-in loses the race to the splash timer 🟢 (root-caused + fixed 2026-09-08)

**Symptom.** "Sometimes on bleeding edge the game does not load and gets stuck at the loading
screen." No error, no exception, no bounce. The console shows the whole online stack coming up
perfectly — QoS, `[PartySessionService] Created party session …`, `[PartyStateMachine]
HostingParty → InParty`, `[SoapPartyEventBus] RaiseHostConnectionEstablished`,
`[HostConnectionService] Solo party session ready … InParty, vessel will spawn` — and then
**absolute silence** until the tester stops play mode ~38 s later. Menu_Main is never loaded:
there is no `[NetTrace] SceneEvent` and no `[AuthScene] Loading Menu_Main …`.

**The tell is what is MISSING, not what is there.** Every failure path in
`AuthenticationSceneController` logs — including its 10 s `safetyTimeout`, which exists exactly
to force-navigate out of a hang. So a run with *zero* `[AuthScene]` lines and no safety-timeout
warning is not a hang at all: it is the flow having **completed**, into a state that logs
nothing.

**Root cause — three defects in a row, each harmless alone.**

1. **The race.** `AppManager.RunBootstrapAsync` loads the Authentication scene after
   `MinimumSplashDuration` and does **not** wait for authentication.
   `AuthenticationServiceFacade.StartAuthentication` is fired from `AppManager.Start` and never
   awaited. Those are two independent clocks, so on a slow UGS round trip the scene load wins
   and `AuthenticationSceneController.Start` runs while `SignInAnonymouslyAsync` is still in
   flight. `IsAlreadySignedIn()` is therefore false, and the happy path is skipped.

2. **The second sign-in.** `TrySignInCachedAsync` then issued a *competing*
   `SignInAnonymouslyAsync` against the one already running. The SDK refuses it
   (`ClientInvalidUserState` — "already signing in"); the catch stamped `AuthState.Failed` over a
   sign-in that was in fact succeeding and returned `false`. (A machine with no cached session
   token reached the same `false` even faster, with no log at all.) The scene concluded "no
   session" for an account that was a heartbeat from being signed in.

3. **The dead end.** `RunAuthFlowCoreAsync` fell to its last branch — `HideLoading();
   ShowAuthPanel();` — and **returned**. That return is what retires the safety timeout:
   `UniTask.WhenAny(core, Delay(safetyTimeout))` completes on index 0 and the watchdog is
   dropped. Nothing was ever going to navigate again. And the panel it parked on was
   unusable: `AuthPanel` has exactly two children, `LoginStatusText` (blanked by
   `ClearStatusMessages` / `HideLoading`) and **`GuestLoginButton`, authored `m_IsActive: 0` in
   `Authentication.unity` with no code anywhere activating it**. So the player was left looking
   at a bare `Background` — indistinguishable from a stuck loading screen, with nothing to press.

Seconds later the original sign-in completed and raised `OnSignedIn`, so the presence lobby, the
party session and the Relay host all came up **behind a screen that was never going to move**.
That is the log above, in full.

**Fix.**
- `AuthenticationServiceFacade` now **coalesces concurrent sign-ins** onto one attempt
  (`_signInTask` / `SharedSignInAsync` / `SignInAnonymouslyCore`), the sign-in twin of the
  `_initTask` coalescing that was already there for initialization. `TrySignInCachedAsync`
  JOINS an in-flight attempt instead of racing it and reports what is true once it lands; the
  session token now decides only whether to *start* a sign-in, never whether to *wait* for one.
  The spurious `AuthState.Failed` write is gone with the competing call.
- `AuthenticationSceneController` gained a **resume net**: it subscribes to
  `AuthenticationData.OnSignedIn` and, if a sign-in lands while the boot is parked, resumes
  `HandlePostAuthFlowAsync` instead of leaving the player behind the rest of the app. (Marshalled
  through `MainThreadDispatcher` — the SDK's own `SignedIn` event can raise off-thread and SOAP
  raises listeners inline.)
- A parked boot now **announces itself** (`ParkForPlayerInput`), and the watchdog force-navigates
  if the flow ever finishes without navigating *and* without leaving the player a surface.
- `EnsureGuestLoginVisible` activates the guest-login button when the panel is shown and warns if
  it was inactive or unwired; `Authentication.unity` now authors it active.

**The general lesson.** *A terminal state that logs nothing is indistinguishable from a hang* —
this one cost a whole investigation because the hardest fact to establish was an ABSENCE. And its
sibling: *finishing is not the same as succeeding* — a watchdog armed on "did the work finish?"
is retired by the very branch it exists to rescue. Arm it on "did we get where we were going?".

**Retest.** (1) Boot repeatedly on a slow/throttled connection — the first frame after the splash
should reach Menu_Main every time, never a blank screen. (2) Force the parked path (offline at
boot, or a build with no cached session token): the guest-login button must be visible and
pressable, and `[AuthScene] Waiting for the player: …` must appear in the console. (3) With the
panel parked, restore the network — the boot should resume on its own and log
`[AuthScene] Sign-in landed while the boot was waiting for the player - resuming.`

---

## B18 — A client cannot leave a match at all, and cannot leave a Maelstrom tournament until it ends 🟡 (root-caused & fixed 2026-09-11; needs a playtest)

**Symptom (owner report, live play, 2026-09-11).** "Once you get off the happy path the game is
bugged, and the experience is not good for clients… leaving is a challenge. Not in Maelstrom, not in
the whole game." Reported against 4 players all in the US, so it is not latency.

**Root cause — the exit was hidden, not broken.** Every screen a client can be on during a party
match gated its way out behind `IsServer`:

| Where a client is | Exit before this fix |
|---|---|
| Mid-match, pause menu | ❌ `PauseMenu.ConfigureHostOnlyButtons` set `mainMenuButton` inactive for any non-host |
| Per-game Scoreboard, normal mode | ❌ — see **B22**. `leaveLobbyButton` was `{fileID: 0}` in the prefab, so the branch that fixed B18 propagated an exit that was itself a no-op here |
| Per-game Scoreboard, **Maelstrom** | ❌ the Maelstrom branch set **all four** buttons inactive for a client |
| Maelstrom hub between games | ❌ only READY is shown (`ShowActive` never activates the end buttons) |
| Maelstrom final summary | ✅ the one screen that was right |

So in a normal game a client could not leave until the match ended; **in a Maelstrom a client could
not leave until the entire race-to-N ended.** The only exit was killing the application — which is
exactly what "leaving is a challenge" describes, and why it was reported as worst in Maelstrom.

**Why hiding it looked right.** Raising the Main Menu event on a client genuinely does not work:
`SceneLoader.ReturnToMainMenu` defers scene loads to the server, so a client that raised it would
fade to black and wait on the host forever (that is B19). Faced with a button that hangs, hiding it
is a reasonable local call. The mistake was stopping there rather than asking what a client's press
*should* mean.

**The answer was already in the tree, applied once.** `MaelstromSceneView.OnMainMenuPressed` has the
correct shape and its comment names this exact trap: a client LEAVES THE PARTY instead —
`PartyInviteController.LeavePartyAndReturnToMenuAsync` disconnects, loads Menu_Main locally and
restarts a solo Relay. That is the same proven path as the Scoreboard's Leave Lobby. It was
implemented on the summary screen and nowhere else.

**Fix.** Propagate it. `PauseMenu` shows Main Menu to everyone and routes a client's press to the
leave-party path (host's press is unchanged); `Scoreboard`'s Maelstrom branch shows `leaveLobbyButton`
to clients. Replay stays host-only — the host's Play Again forces everyone to replay, so offering it
to a client would be misleading, which is the distinction the original gate was reaching for.

**General rule.** *When one screen solves a cross-cutting problem correctly, the fix is not done
until every screen with that problem uses it.* The client's ability to leave depended on which screen
they happened to be looking at, and nothing in the code said it was supposed to be uniform.

**Known gap (not a blocker).** `PauseMenu.mainMenuButtonLabel` is optional and unwired in the shipped
prefabs, so a client's button still reads "MAIN MENU" rather than "LEAVE PARTY". It works either way
and the player does land in their main menu; wiring the label is a prefab edit for the editor pass.

**Retest.** Host + at least one client. (1) Client opens the pause menu mid-match → Main Menu is
present → press → client lands in its own menu, host's match continues. (2) Same in a Maelstrom game,
and from the per-game scoreboard. (3) Host is unaffected on both: its Main Menu still takes the whole
party back. (4) Watch the host for clean roster removal (`ReconcilePartyMembersNow`).

---

## B19 — Nothing watches a client's scene transition, so a lost one is a permanent black screen 🟡 (root-caused & fixed 2026-09-11; needs a playtest)

**Symptom.** The client half of the same report: transitions that sometimes never complete, leaving
the player on an opaque screen with no error and no way out. Amplified by Maelstrom, because a
tournament is a chain of host-driven scene loads and every link is another chance to hang.

**Root cause.** Every path where a client follows the host into a scene covers the screen and then
waits with **no timeout**:

- `SceneLoader.LaunchGame` / `ReturnToMainMenu` / `HandleActiveSessionEnd` each call
  `SetFadeImmediate(1f)` (or arrive already covered) and then `return` at the defer-to-server guard.
- `MultiplayerMiniGameControllerBase.ShowReturnToMenuVeil_ClientRpc` blacks out every client's screen
  ahead of the host's teardown.

The veil then lifts only when the new scene loads. If the host's scene event never reaches this
client, nothing ever lifts it.

**This was already known in one direction.** `MultiplayerSetup.OnClientDisconnect` deliberately
routes host-loss *around* `SceneLoader.HandleActiveSessionEnd` because — in its own comment — "the
defer-to-server guard hangs the client when the server is gone". That covers a host that is
definitively gone. It does nothing for a host that is alive and simply never got us into the scene,
because there is no event to react to: **the absence of an event is the failure**, so the only
possible detector is a timeout.

**Fix.** A client scene-follow watchdog in `SceneLoader`, generation-counted so a transition that
lands (or one a newer transition supersedes) retires its own watchdog, and disarmed by the scene
actually loading. On expiry it takes the same self-rescue as host loss
(`PartyInviteController.HandleHostLossAsync`): back to the player's own working menu, with the toast
raised after recovery so it lands on the fresh menu's live `ToastService`.

**Why the timeout is 90s and not 10.** A false positive costs a player their party and leaves them
somewhere they can rejoin from. The black screen it replaces costs them the application. Those are
not close, so the bound is set to be certain the transition is never coming rather than to react
quickly.

**The load-bearing detail — the call site that matters is NOT in `SceneLoader`.** Its three defer
guards are reached through SOAP events, and **a SOAP raise is local; it does not cross the wire.** On
separate machines a client never runs `LaunchGame` or `ReturnToMainMenu` at all — those guards exist
for MPPM virtual players, which share one `GameDataSO` in one process. What blacks out a *shipped*
client's screen is the `ShowReturnToMenuVeil_ClientRpc`, so the watchdog arms there too. Arming only
the `SceneLoader` guards would have looked correct in the editor and protected nobody in the build.

**General rule.** *A guard whose trigger is a local event only fires for peers that share the
process.* When a fix has to hold on real hardware, find the path that runs on real hardware — which
for anything cross-machine means an RPC, not a SOAP raise.

**Retest.** Host + client, in a game scene. (1) Host presses Main Menu → client follows normally, no
watchdog line. (2) Force the failure (suspend the host process, or pull its network, after the veil
lands) → the client should bounce to its own menu with a toast instead of holding black. (3) Confirm
no spurious bounce on a slow but legitimate load of the heaviest arena.


---

## B20 — A player leaving mid-wait strands the whole party at the ready screen, forever 🟡 (root-caused & fixed 2026-09-11; needs a playtest)

**Symptom.** Everyone sits at a ready screen that never advances. No error, no timeout,
no way forward. Two separate gates, same shape — the MATCH gate (per turn/round) and the
LAUNCH LOBBY gate (before the scene loads).

**Root cause.** Both gates were evaluated **only inside the press RPC**, comparing a
running tally against a human count read live at that instant. So when a player left,
dropped or crashed while the others were waiting on them, the comparison that would now
pass was never run again:

> Three humans. A presses (1/3). B presses (2/3). C leaves. The head count is now 2 and the
> tally is 2 — the gate is satisfied — and nothing evaluates it. A and B wait forever.

Nobody can press again either: neither gate is a toggle, so a player who already pressed
early-returns. In the lobby the host has to close the card and start over; in a match
(before B18) there was no way out at all.

**A count is a snapshot of an answer; the ROSTER is the question, and it keeps changing.**

**Second defect, match gate only.** It kept a bare `int`, so a double-press — a rebound
tap, or a Ready button not yet hidden on a laggy client — satisfied the gate on behalf of
somebody who had not pressed, and the match started without them. Keying on the sender
makes a press idempotent.

**Fix.** A set of WHO, re-evaluated on every Ready press **and** every client disconnect,
with departed clients pruned rather than trusted (a stale id would let the gate pass on
behalf of somebody who is gone). `humanCount <= 0` holds rather than launching for nobody.

**Written twice, so fixed once.** The match gate existed in two copies —
`MultiplayerDomainGamesController` and `CoOpWildlifeBlitzMiniGame` — with *both* defects in
each. It now lives on `MultiplayerMiniGameControllerBase` (`MarkClientReady` /
`EvaluateReadyGate` / `OnAllPlayersReady` / `ResetReadyGate`), so a third mode cannot write
a third copy. **Two copies of a rule is how the second one gets forgotten.**

**The lobby's own reasoning, and why it was overridden.** Its disconnect handler removed the
client and re-announced the count but deliberately did NOT re-decide — *"a launch is
something a PRESS causes, never a departure."* That is a fair instinct and it left the gate
satisfied-but-unchecked. Launching there is not a surprise: every remaining player has
explicitly pressed Ready, and the departure does not CAUSE the launch, it removes the last
thing blocking one the others already asked for. Reversible in one place if playtest
disagrees (`EvaluateLobbyReadyGate`).

**Retest.** 3 humans in a match and in a launch lobby. Two press Ready, third leaves →
the turn/launch should proceed within a tick. Also: press Ready twice quickly → the match
must NOT start until everyone has pressed.

**Run on Amoebius (`Tools/Build/prisma_party_scenarios/run.sh`, 2026-10-08). The match half held; the LOBBY half did not, until fixed.** T4 (match): three pilots clicked the HUD's Ready button and the fourth left. The host's gate logged `3/4`, then `(client N disconnected): 3/3`, and the countdown started. The gate re-counts inside the disconnect callback, and NGO 2.13.3 removes the id from `ConnectedClientIds` before invoking it (`NetworkConnectionManager.cs` 1537 → 1567, read from the package), so the count is right on real NGO too. **T4-lobby (the arcade card lobby) FAILED on run 2:** three pressed Start, the fourth (unready) left, and the lobby sat at 3/4 forever. `ExpectedHumanCount` is `Max(_committedHumanCount, connected)`. The departure lowered `connected` but never the commit-time floor (4), so the re-decide this entry added compared 3 with 4 and returned, with no log. The fix in `ArcadeConfigSyncManager.HandleClientDisconnected` clamps the floor to the humans still connected; the floor exists for members still connecting, not for ones who left. The lobby gate now also logs each re-decision, as the match gate does. Run 6, after the fix: T4-lobby passed (`All players ready (client 3 left) - launching game`, and the three loaded the match). Amoebius, not Unity: the shipped C# ran in five processes over the port's TCP Netcode and a shared-directory Lobby/Relay stand-in, so this is evidence for the logic, not for UGS's error shapes or UTP timings. Stays 🟡 until the MPPM retest.

---

## B21 — A pilot who leaves mid-match takes their ship AND their score out of the arena 🟡 (root-caused & fixed 2026-09-11; needs a playtest)

**Symptom (owner report).** *"Once one client leaves mid game the vessel should be replaced
by an AI and the score of the client should still count… The vessel should not just
disappear."*

**Root cause.** Netcode destroys a client's owned objects when that client disconnects, and
BOTH the vessel and the `Player` are owned by that client. `Player` is where `RoundStats`
lives — the score. So a departure removed a ship from the arena mid-flight with no
explanation, and silently subtracted that player's contribution from their domain's total:
every surviving player was finishing a different match than the one they started.

**Fix — the AI takes the ship.** Both objects are flagged `DontDestroyWithOwner` **at
spawn**, so Netcode keeps them and reassigns ownership to the server itself; the disconnect
handler then only has to switch the pilot on. That split is deliberate: the callback runs
inside Netcode's own cleanup, so a handler that tried to rescue objects there would be
racing it. By the time we run they are already safe, and switching on a pilot is safe
whenever it happens.

The result is exactly an AI backfill bot reached from the other direction — a server-owned
`Player` marked `NetIsAI`, flying a server-owned vessel under `AIPilot`, configured to the
same standard as a backfill bot (mode-aware seeking, skill from intensity). `RoundStats` is
untouched, so the score earned still counts, and so does anything the AI earns after.

**Announced on every peer** (`GameToastSituation.PilotHandedToAI`). A ship flying under new
management is *less* confusing than one that vanishes — but only if everyone is told,
otherwise a pilot who suddenly flies differently reads as a cheat.

**Identifying who left needs its own map.** `_humanPlayersByOwner`, recorded at spawn:
Netcode may already have reassigned ownership by the time the callback runs, so asking "who
owned this?" then is asking a question whose answer has been erased. AI players share the
HOST's owner id, so only remote humans are recorded.

**The menu opts out** (`ConvertDepartedPlayersToAI => false`): an abandoned lava-lamp vessel
has no match to finish and would just accumulate autopilot ships.

**Retest.** Host + 2 clients in a scored match. One client leaves mid-match (Leave, and
separately a hard kill). Expect: the ship keeps flying under AI, a toast names the departed
pilot, the scoreboard still shows their score, and their domain's total still includes it.
Watch that the host's roster does not double-count them.

**Passed on Amoebius (`Tools/Build/prisma_party_scenarios/run.sh`, 2026-10-08).** T3: a guest left mid-race. The host logged `left mid-match - handing '<name>' to the AI`; that vessel's owner flipped to the server and its position kept changing; the leaver's RoundStats row was still on the host. Amoebius, not Unity: the shipped C# ran in five processes over the port's TCP Netcode and a shared-directory Lobby/Relay stand-in, so this is evidence for the logic, not for UGS's error shapes or UTP timings. Stays 🟡 until the MPPM retest.

---

## B24 — a rate-limited session call matched neither retry filter, so one 429 took the guest to solo and the host offline 🟡 (root-caused & fixed 2026-10-06; needs the MPPM retest)

**Symptom (owner report, first MPPM run, 2026-10-05).** Two Play Mode Scenario instances, one
Server+Client ("player 1"), one Client-only ("player 2"). Three things at once:

1. The console carried `SessionException ... HTTP 429 too many requests` attributed to player 2.
2. Player 2 then "restarted in its own lava lamp" — i.e. bounced to its own solo menu+host.
3. Player 1's **arcade panel had no party UI panel**; player 2's did. Reported as a UI mismatch.

**All three are one root cause, and it is not a UI bug.**

**Root cause.** `PartySessionService` guarded both its create and its join loops with

```csharp
IsRateLimitException(e) => e is RequestFailedException rfe && rfe.ErrorCode == 429;
```

`SessionException` derives from `Exception`, **not** from `RequestFailedException` — in UGS
Multiplayer 1.1.8 and 2.3.3 alike, so this is **latent, not something the SDK upgrade
introduced**. And `LobbyConverter.ToSessionException` builds it with the two-argument
constructor (`new SessionException(message, SessionError.RateLimitExceeded)`), so
`InnerException` is `null` too: the original `LobbyServiceException`/429 lineage is discarded
and **only the message text survives**. The sibling predicate
`IsTransientSessionException` probes for the NRE and `23006` families, which a 429 message does
not match either.

So **both catch filters declined and the exception escaped the retry loop.** Zero of the three
rate-limit retries ever ran. Then:

| Path | What the escaped 429 did |
|---|---|
| **Join** (`JoinByIdAsync`) | propagated to `AcceptInviteAsync` → `PartyInviteController` logged it and called `RecoverFromFailedTransitionAsync` → **symptom 2**, the bounce to solo |
| **Create** (`CreateAsync`, via `EnsurePartySessionAsync`) | counted as a failed boot attempt; after 3, `AuthenticationSceneController` took the **offline fallback** → `OfflineModeService` sets `GameDataSO.IsOfflineSession = true` → `OfflineUIGate` hides every online-only object, and `ArcadeLobbyList` is on that list (`OfflineMenuWirer.OnlineOnlyPanels`) → **symptom 3** |

**Symptom 3 was the gate working correctly.** The panel is wired and active in `Menu_Main` — all
**four** `ArcadeLobbyList` instances (Toybox, Arena, Arcade, Mission panels) have 4/4 slots,
`connectionData`, `onlineStatusText` and `leaveButton` all non-null, and no inactive ancestor on
any of their parent chains. Nothing was mis-wired. Player 1 had simply fallen into an offline
session, where that panel is *supposed* to be hidden. **The two instances do not share the flag**
— MPPM additional instances are separate processes (see the correction in B23), so each has its
own `GameDataSO`. The "mismatch" was two instances in genuinely different session states.

**The confirming observation, for the retest.** An unwanted offline start calls
`ShowOfflineNoticeAsync` before falling back, and the `OnlineStatusIndicator` lamp reads offline
for the rest of the session. **If player 1 showed the offline notice at boot, or its lamp read
offline, symptom 3 is fully explained by this entry.** If it did not, the panel was hidden by
something else and symptom 3 needs its own investigation.

**Fix.** Recognise a rate limit **structurally first** — `SessionError.RateLimitExceeded`, the
SDK's own classification, which cannot drift with wording or locale — then `ErrorCode == 429`,
then the message text as the floor. That message probe is what the three sibling predicates in
`PresenceLobbyService`, `HostConnectionService` and `MultiplayerSetup` use *exclusively*, which
is exactly why those three kept working while the one typed implementation did not.

Also reordered `CreateAsync`'s catch filters to test rate-limit **before** host-conflict.
`IsHostConflictException` matches any message containing `"host"` and its retry carries **no
back-off at all**, so an exception matching both was retried three times with zero delay — the
worst possible response to a 429. A genuine host conflict is not a 429, so the ordering cannot
mis-route one.

**Verification.** The two predicates were compiled and **run** against the SDK's real exception
shapes (copied from the package sources), old against new:

| case | OLD | NEW | want |
|---|---|---|---|
| SDK rate limit (the real one) | **False** | True | True |
| typed rate limit, foreign wording | False | True | True |
| plain `RequestFailedException` 429 | True | True | True |
| `NotInLobby` | False | False | False |
| lobby-events `23006` transient | False | False | False |

The negative controls hold, so it is not over-matching. File parses clean under Roslyn.
**No Unity in the authoring container, so `/verify-unity` did not run.**

**General rule.** *A typed check that is narrower than the type it is handed fails silently and
looks rigorous doing it.* It never throws and never logs — the retry simply never happens. Four
copies of this predicate exist and three of them, written the "sloppy" way against the message,
were the three that worked.

**Still open after this fix.** Why there was a 429 at all with only two instances. Both were
polling presence on the same machine under one UGS project; the refresh jitter landed in
`a230ced2c` spreads that, and this fix makes a burst survivable rather than fatal, but neither
reduces the underlying request *rate*. If the retest still shows 429s, the next step is
`Docs/PresenceSystem/TODOS.md` TODO-P2 (write-coalescing), not another retry tweak.

---

## How we work bugs

Method: see `../README.md` § "How we work bugs". Party-side priority order as of
2026-09-16: **B5 multi-machine confirmation → B7**. Everything above B5 is closed;
B7 stays deferred as verified-mostly-benign.

**B5's retest happened on 2026-09-16 and it failed**, which was exactly what that
step was for. The 2026-09-11 note below said its next step was a TEST rather than a
code change — that was right, and the test bought a new root cause (a leaked fauna
`NetworkObject`, planted by the MENU, not by the join path) that no amount of
re-reading the join path would have produced. It now carries a fix and needs the
confirmation run described in its entry — host + 2 guests, **with an arcade card
selected before the second guest joins**. Presence B4 likewise carries a fix nobody
has executed.

**The lesson worth keeping:** an audit that traces every named cause closed has
established that the NAMED causes are closed, and nothing else. It is evidence about
where you looked, not about where the bug is — so a stale repro is a reason to run
the test, never a reason to close the entry.

Three bugs are 🟢 but carry an unrun retest in their entry — B3 (its dedicated TC4
bounce repro), B10 (the host-loss MPPM sweep) and B15 (the in-game presence retest).
They are fixed on evidence; the retests are confirmation, and they belong to the same
MPPM pass.

The presence-lobby cluster (B1, B4, B6) is the locked-design area and lives in
`../PresenceSystem/BUGS.md`.

---

---

## B22 — The Scoreboard's client exit and its rematch caption were never wired, so B18's propagated fix was a no-op on the one screen it claimed already worked 🟡 (root-caused & fixed 2026-09-11; needs a playtest)

**Symptom (owner report).** *"In a multiplayer game the client can press play again and the host
would not know, and the game is not started until the host presses the button."* Reported as a
missing signal; it was three separate gaps stacked.

**Root cause.** Two serialized fields on `Scoreboard` were `{fileID: 0}` in
`_Prefabs/CORE/GameCanvas.prefab`:

| Field | What was dead |
|---|---|
| `leaveLobbyButton` | `ConfigureLobbyButtons` calls `leaveLobbyButton.SetActive(isClient)` behind an `if (leaveLobbyButton)` guard, so a null field makes the whole branch a silent no-op. A client had NO exit on the per-game scoreboard, in any mode. |
| `playAgainLabel` | The rematch caption and the live tally (`REMATCH?`, `PLAY AGAIN (2/3)`) had never drawn on any peer. |

**Why it survived B18.** B18's table recorded the normal-mode Scoreboard as ✅ — the one screen
that already had a working exit — and the fix propagated that shape to the pause menu and the
Maelstrom branch. The claim was read off the CODE, which is correct and complete; the exit did not
exist because the PREFAB never pointed at a button. This is `/ship` §2's producer rule reached from
the other side: *a guarded call site reads exactly like a working feature when the reference is
null, because the guard is what a careful author writes.* Grep the prefab for the field, not just
the call site.

**Fix.** `LeaveLobbyButton` is a clone of the Continue button inserted as its next sibling in the
`Buttons` row (`HorizontalLayoutGroup`), which is the one slot where the two can share: Continue is
host-only Maelstrom and Leave is client-only, so no peer ever needs both. Text `CONTINUE` → `LEAVE
LOBBY`, `onClick` → `Scoreboard.OnLeaveLobbyButtonPressed`, ships INACTIVE so `ConfigureLobbyButtons`
decides. `playAgainLabel` points at the `PlayAgain` TMP.

**A defect the wiring exposed.** `"REMATCH ✓"` cannot render: the label's font
(`ChakraPetch-Regular SDF`) carries 97 glyphs — printable ASCII plus NBSP and an ellipsis — with no
fallback asset on the font, none in TMP Settings, and `m_missingGlyphCharacter: 0`. U+2713 would
have drawn a blank, and LiberationSans (the fallback if one were ever configured) does not carry it
either. It reads `REMATCH SENT`. The tally stays because it was measured against that font's own
metrics: the widest string the label can produce, `PLAY AGAIN (4/4)`, is 301.9 of the button's 326.4
units, and the label has wrapping ENABLED — a wrapped caption in an 86.4-tall button reads as two
captions.

**Open.** `PauseMenu.mainMenuButtonLabel` is still unwired (a client's exit there reads MAIN MENU
rather than LEAVE PARTY — it works, it just misnames itself). Untested in the editor.

## B23 — The arcade card lobby does not follow the host 🟡 (root-caused & fixed 2026-09-11; needs a three-machine playtest)

**Symptom (owner report).** Four, reported together as *"the worst feature in the party
experience"*:

| # | Reported | Root cause |
|---|---|---|
| 1 | A guest in FREESTYLE stays flying when the host opens a card | `HandleEnterFreestyle` closes every modal, fades the screens `CanvasGroup` and engages the input gate, so `NavigateTo` refuses (`FollowHostToArcadeScreen` is a no-op) and `ModalWindowIn` refuses to open. The open ran to completion and drew nothing. |
| 2 | A guest who missed the card *"can never see the card again"* | Every path that turns the replicated lobby into a modal is an EDGE. With the host sitting in the card no further change was coming; `OnEnable`'s replay never re-ran (`ModalWindowOut` fades a CanvasGroup, it never deactivates); and tapping the card registers a game PICK. |
| 3 | The host backs out, picks another card, guests do not move | Only the host's ✕ called `NotifyConfigClosed`. Gamepad B, `ScreenSwitcher.CloseAllModals` (raised on freestyle **entry**) and `ForceCloseImmediate` all ended at `ModalWindowOut`, leaving `_isCommitted` latched with `IsOpen` true — so the next card returned on `CommitConfiguration`'s first line and nothing replicated. |
| 4 | Extra AI avatars pre-fill the lobby, client-side only, never in the game | The roster draws `seats − humans = AI`, and the two peers answered *humans* differently: the host from Netcode's connected clients, a guest from `HostConnectionDataSO.PartyMembers` (presence poll, 3s, usually 1 on a guest). |

**The shape.** B13 made the lobby replicated STATE, which fixed every peer that was not
*listening*. All four of these are peers that could not *act on it* — so state was necessary and
not sufficient. **A value being replicated does not make it delivered.**

**Fix.**

- **(1)** `ScreenSwitcher.RequestExitFreestyle(onExited)` toggles the guest out and runs the caller
  on `OnMenuStateTransitionEnd` — never the start event, which fires another `CloseAllModals` that
  would close whatever was opened. `HandleConfigOpenedOnClient` defers through it.
- **(2)** `ArcadeGameConfigureModal.ReconcileClientLobby`, once a second: which lobby GENERATION
  has this guest actually DRAWN, against the one the host is broadcasting? A mismatch opens the
  card. Same shape as `ScreenSwitcher`'s self-healing input gate. It declines while the guest is
  flying or mid-blend (catching up must never take the ship off someone using it), and a guest can
  no longer dismiss the host's lobby (`AllowGamepadBClose` false in client mode), so it is never
  fighting a deliberate choice.
- **(3)** Two independent ends. The modal notifies on its OWN `OnModalClosed` — the lesson
  `HandleSelfClosed` already carried for the preview teardown, *one subscription instead of one
  rule per caller* — with the launch naming itself (`_launching`) rather than being inferred. And
  the sync guard is keyed on the CARD, so a different one can never be swallowed whatever a future
  close route forgets.
- **(4)** `LobbySnapshot.HumanCount` carries the host's count, republished on join/leave; the
  guest reads it back. The host's own read moves to `SpectatorSession.CountHumanClients`, so a
  spectator stops silently eating an AI seat.

**Verification.** Roslyn syntax-parse clean; all five `Tools/Build` gates clean.
`ArcadeLobbySnapshotTests` (new, unrun) holds every `LobbySnapshot` field inside `Equals` by
reflection — a field missing there never dirties the NetworkVariable, and the omission only shows
on a second machine. **Nothing has been through the Editor.** Needs three machines: host opens a
card with one guest flying and one guest cold-joining, host backs out and picks another.
**MPPM is a weaker test than three machines, but it is not the no-op this entry used to claim.**

> **Corrected 2026-10-06.** This read *"MPPM is not that test — virtual players share one
> process and one `GameDataSO`"*. **That premise is false**, and it was load-bearing — it is why
> this entry demanded three machines, and the QA item written from it repeated the claim.
> MPPM's own documentation (`com.unity.multiplayer.playmode@2.0.2`,
> `Documentation~/instance-types/instance-types.md`) states: *"Additional instances are clones of
> the Editor that **run in separate processes**."* Each one gets its own `/Library/VP/<id>/` for
> its configuration and data. Separate processes mean separate managed heaps, therefore
> **separate `GameDataSO` instances** — a guest really does have its own copy of the replicated
> state, which is the thing this bug is about. So MPPM *can* exercise symptoms 1–4.
>
> What clone editors genuinely DO share, and what therefore still makes three machines the
> stronger test: the project's **`Library` asset cache** (per the same page, asset and code
> changes propagate automatically), and **`PlayerPrefs`** — one OS user, one company/product
> name, so every instance reads and writes the same store. Any state that rides either of those
> leaks between "players" on one machine and will look synchronised when it is not.
>
> Run it under MPPM first, since that is cheap and now known to be meaningful. Keep the
> three-machine pass as the confirmation, not as the entry fee.

**Open / accepted.**
- A guest cannot dismiss the host's lobby, by design. A legitimate "leave this lobby" has to be a
  real request to the host, not a window close, or it is symptom 2 again.
- If `MenuCrystalClickHandler.ToggleTransition` no-ops (already transitioning), the deferred open
  waits for whenever the guest next leaves freestyle. The reconcile is the backstop.
- `RepublishHumanCount` reads the connected clients inside `OnClientDisconnectCallback` and so
  inherits whatever that callback's ordering guarantees are — the same dependency
  `ExpectedHumanCount` already had. A transient over-count costs one AI chip for a tick.

## B25 — Nothing enforces the four-player party size: two simultaneous Joins on a 3/4 party seat a fifth 🟡 (diagnosed + fixed 2026-10-08; needs the MPPM retest)

**Shape.** A party has two sizes (`HostConnectionDataSO`): `partyDisplaySlots` = **4**, the size
players see and the game's rule, and `maxPartySlots` = **6**, the transport capacity with spare
seats so a flickering double-count in the polled roster cannot refuse the fourth member (the
header comment on the field). Every check of the GAME's size runs on the **joining or inviting
client**, against **published, polled** data:

| Where | What it checks | Against |
|---|---|---|
| `FriendsListPanel` (Invite button) | `HasOpenDisplaySlots` (4) | the local roster |
| `JoinTargetValidator` (Accept / Join / Spectate pre-flight, review Phase 1c) | target's `partyCount >= partyMax` | the target's **presence-lobby properties**, refreshed on the presence poll (seconds old) |
| `HostConnectionService.SendInviteAsync` backstop (`:639`) | `HasOpenSlots` | **6**, the transport size |
| The party session itself | `CreateAsync(connectionData.MaxPartySlots)` | **6** |

Nothing on the **host** compares the live member count with `PartyDisplaySlots` after a join.

**Failure.** Party at 3/4. Two players press **Join** on it within one presence-refresh window.
Both pre-flights read `3/4` and pass; both `JoinSessionByIdAsync` calls succeed because the
session holds 6; the party is 5/4. What follows is unspecified: the arcade lobby draws four slots,
`PARTY_MAX_KEY` publishes 4 while the count says 5, and a 4-seat card launches with five humans.
The same window lets an invite to a full party out of the host (`:639` checks 6), though there the
acceptor's pre-flight usually catches it with "…party is full".

**Why it has not been seen.** It needs two joins inside one refresh interval on a party that is
exactly one short; MPPM runs so far have used two or three instances. The hardening plan's L1 test
"two guests join-direct simultaneously → both seated" (HARDENING_PLAN_STEAM_LAUNCH.md §5.1 #2) is
written for a party with room for both, and **passes on exactly the case that breaks**.

**Fix (applied 2026-10-08, the owner's call: "only four players, no six anywhere").** One party
size, 4. `partyDisplaySlots` / `PartyDisplaySlots` / `HasOpenDisplaySlots` are gone;
`maxPartySlots` is 4 in code and in `HostConnectionData.asset`, and the party session is created
with 4 seats, so **UGS itself refuses the fifth join** - the authority the client checks lacked.
The loser of the race gets "That party is full." (`PartyInviteController` catches the policy's
`Full` class and bounces to its own menu with that toast, instead of a red error and a silent
bounce). `SendInviteAsync`'s backstop now checks 4. `HasOpenSlots` counts distinct player ids,
which is what the spare seats used to absorb. A spectator also takes a seat, so a full party
can no longer be spectated; `JoinTargetValidator` refuses that before teardown.

**Options considered before that call** (kept for the record):
1. Host-authoritative admission: when the host's reconcile sees `PartyMembers.Count >
   PartyDisplaySlots`, it removes the most recent joiner(s) (`RemovePlayerAsync`, the kick path at
   `HostConnectionService.cs:1090`) with a "party is full" reason the joiner's bounce path already
   toasts. Keeps the transport headroom for flicker; makes 4 a rule instead of a hint.
2. `SendInviteAsync`'s backstop gates on `HasOpenDisplaySlots`, the property its own doc comment
   names as the one "an invite affordance must gate on".
3. L1 tests: "party at 3/4, two guests join simultaneously → exactly one seated, the other toasted
   'party is full' and back in its own menu"; and the existing 4/4 variant.

**Evidence.** Read from code on `Ys-bleeding-edge` 280c0475: the call-site table above
(`grep -rn 'HasOpenSlots\|HasOpenDisplaySlots\|PartyDisplaySlots\|MaxPartySlots' Assets/_Scripts`).
The capacity split was pinned by `PartyInviteSystemTests.FourMembers_PartyIsFullByTheGameRule_TransportKeepsHeadroom`,
deleted with the split; the one size is pinned by `HostConnectionDataSOTests.MaxPartySlots_IsFour` /
`HasOpenSlots_CountsEachPlayerOnce` and `JoinTargetValidatorTests.Spectate_FullParty_IsPartyFull`.

**Passed on Amoebius (`Tools/Build/prisma_party_scenarios/run.sh`, 2026-10-08).** T2b: two players pressed Join on a 3/4 party, the presses < 1 ms apart. Both passed the pre-flight; the session's 4 seats refused one (`Session is full.`), which `UgsRequestPolicy` classified `Full`; it bounced with "That party is full." and came back as a solo host at 1/4. The host ended at members 4/4, conns 4. **Found by the run:** that loser also logged a red `[HostConnectionService] JoinPartyDirect error`. The Phases 0–1 checklist promised a warning, so the three join catch sites now share `LogJoinFailure`, which keeps the error for real faults only. Amoebius, not Unity: the shipped C# ran in five processes over the port's TCP Netcode and a shared-directory Lobby/Relay stand-in, so this is evidence for the logic, not for UGS's error shapes or UTP timings. Stays 🟡 until the MPPM retest.

---

## B26 — A late online success could still build a Relay session over a live OFFLINE host 🟡 (found by reading + fixed 2026-10-08; L1-tested)

**Shape.** `HostConnectionService.EnsurePartySessionAsync` stands down while `IsOfflineSession`
is up, which is how it honours HARDENING_PLAN §4.2: a late online success must never tear down a
live offline host. But it checked the flag once, at entry. `OfflineModeService` raises the flag
only after a party-layer reset and a profile load that can take seconds. So a call that had passed
the entry check could still be queued on the session-creation mutex, or inside its NetworkManager
shutdown, when the offline host came up, and would then go on to `CreateAsync` over it. The callers
that can be in flight at that moment:
- the boot gate's retry;
- a late sign-in's init;
- the invite controller's recovery.

**Fix.** The flag is re-checked at two points:
- **Under the mutex,** with no await between that check and the shutdown, so the shutdown can never
  land on a live loopback host.
- **After the shutdown,** so no session is built over one. That path returns the state machine to
  `Disconnected`, where the offline reset left it.

**Evidence.**
- `OfflineSessionTests.ALateOnlineSuccess_NeverBuildsASessionOnTopOfALiveOfflineHost` raises the
  flag while the call's shutdown is pending, then completes the shutdown. It passes with the fix,
  and fails without it (`CreateAsync` is called).
- Found by a code read during Block 4's mapping (2026-10-08). It has never been seen in a play
  session.

---

## B27 — A late sign-in re-joined the presence lobby of an OFFLINE session 🟡 (found by reading + fixed 2026-10-08; L1-tested)

**Shape.** Auth can succeed after the boot gate has fallen back to offline, while Relay keeps
failing. `HandleSignedInEvent` → `EnsureInitializedAsync` had no offline guard. It even checked the
flag a few lines later, to skip the presence rejoin, but it still re-joined the presence lobby and
moved the party state to `InPresenceLobby`. That undid step 1 of `OfflineModeService` and restarted
UGS traffic under a player who had been told they were offline.

**Fix.** `EnsureInitializedAsync` stands down while the flag is up. Coming back online is
`ReconnectService`'s re-boot, which lowers the flag first.

**Evidence.** `OfflineSessionTests.Case5_OfflineSession_ALateSignIn_DoesNotRejoinThePresenceLobby`
passes with the fix and fails without it.

---

## B28 — The boot gate's in-attempt retry was unbounded 🟡 (found by reading + fixed 2026-10-08)

**Shape.** `AuthenticationSceneController.LoadMainMenuNetworkedAsync` gives each Relay attempt a
timeout, then on failure awaits `HostConnectionService.EnsurePartySessionAsync()` with no timeout
and no token. When UGS is reachable but not answering, a hung create held the gate as long as it
liked. "Three attempts, then offline" was therefore a minimum, not a maximum.

**Fix.** The retry is bounded by the same per-attempt timeout (`AttachExternalCancellation`).
Abandoning the wait is safe: the call keeps running, and B26's re-checks stop it from touching an
offline host.

**Evidence.** Compile only (`unity_refcompile`). This path needs a hanging UGS, which no harness
here can produce. QA: boot with UGS blocked at the firewall but the NIC up. The offline notice
must arrive within five attempt timeouts: three Relay waits plus two bounded retries, 75 s at the 15 s floor.

---

## B29 — The Join/Accept pre-flight refuses on stale presence 🟡 (found by the five-process runs 2026-10-08; Session case fixed 2026-10-09, Count case open)

**Shape.** `JoinTargetValidator`, the zero-request pre-flight from review Phase 1c, decides from
the target's **polled presence**. A host publishes `partyCount` and `partySession` on its own
refresh tick, and a guest reads them on its tick. The guest's view can therefore be up to two
refresh intervals old. A refusal made on it is a false refusal, and a person sees it as a toast
for a party they could have joined:

- **Count.** Right after a kick and a leave, B's party was really 2/4. A's row still read 4/4, and
  A's Join was refused with "PilotB's party is full." (instrumented run, T2.)
- **Session.** Right after a host drop, the new host's invite carried its new session id. Its
  presence still carried the old one, and the guest's Accept was refused with "…party is no
  longer available." (runs 3 and 4, `SessionChanged`.)

**Why it is not simply relaxed.** A refusal here is what saves a player's own session from a
doomed teardown. The validator cannot tell "the invite is stale" from "presence is stale" without
a fresher source. Its count check is advisory anyway: since B25 the session's own seat count is
the authority, so a false "full" costs the player a retry and nothing else.

**Cure.** Block 5 (push instead of poll) shrinks the window this rides on. Until then the
scenarios wait until each racer's row shows the host's real count before pressing Join
(`wait_joinable`), as a person reads the row.

**The Session case is fixed (2026-10-09).** For an Accept there *is* a fresher source, and it was
being published out of order:
- `SendInviteAsync` saved the invite lines alone.
- The sender's `partySession` advertisement went out only on its next presence tick
  (`PublishPartyState`).
- A guest's poll that landed in between read a brand-new invite next to the sender's previous
  session, and refused it.

Now `PublishInvitePayloadsToCurrentPlayer` stages both properties for the same save
(`HostConnectionService.InvitePublicationProperties`). No poll can read an invite without the
session it names, so an Accept is refused only when the session really moved.

This was "defect 5" of the Block 3 runs, mislabelled as "the new host's invite expired on send".
The expiry in the host's log is a symptom: an unaccepted invite outlives its 60 s lifetime during
the harness's 240 s wait. The cause was on the invitee's side:
`Join pre-flight refused (SessionChanged) … PilotC's party is no longer available.`
- **Reproduced** on Amoebius's five-player harness with every player on a simulated 4G line
  (`COSMIC_SHORE_NET_SIM=4g`, `Port/docs/MULTIPLAYER.md`).
- **Tests:** `JoinTargetValidatorTests` pins the failure shape and the one-save rule.
- **Harness:** the T4-lobby classifier now reads the invitee's log first.
- **Direct Join** (no invite) compares the row's own session with itself, so it never had this
  case.


## B30 — A party guest's swapped-in vessel never moves, and the gap throws every 250 ms 🟢 (root-caused & fixed 2026-10-13; playtest-confirmed by the owner 2026-10-13)

**Report.** Join someone's lobby, change vessel (the vessel changer toy, or a mode preview's hull
swap): the new ship sits still, and the console repeats
`MissingReferenceException: The object of type 'VesselController' has been destroyed` from
`DomainVolumeIndicator.ResolveCell`.

**Cause 1, the ship that never moves.** `VesselController.Initialize` ends in
`VesselStatus.ResetForPlay`, which sets `IsStationary = true`, and `VesselTransformer` does not
move a stationary hull. Only `Player.StartPlayer` → `VesselController.StartVessel` releases it.
- On the **host**, `MenuServerPlayerVesselInitializer.SwapVesselAsync` → `ActivateAutopilot` calls
  `StartPlayer` on every swap, but on the host's copy only. The guest owns its vessel's movement.
- On the **guest**, `ClientPlayerVesselInitializer.ReInitializePair` raises
  `OnPlayerPairInitialized` and never `OnClientReady`. `MainMenuController.HandlePlayerPairInitialized`
  skipped the local player, because `HandleMenuReady` (on `OnClientReady`) starts it. That is true of
  the first pair only. Nothing started the swapped-in hull.

**Cause 2, stuck on autopilot.** `VesselChangerToy.RestoreControlAfterSwap` gave up waiting
after 600 ms + 20 × 100 ms. A guest's swap latch (`MenuServerPlayerVesselInitializer.ClientSwapPending`)
holds until the new hull is bound, up to 5 s, and a relay round trip can outlast 2.6 s. An early
restore found the old hull destroyed and did nothing, so the new hull stayed on autopilot under a
pilot who was flying.

**Cause 3, the exception.** The server despawns the old hull before
`ReplaceVesselForPlayer_ClientRpc` binds the new one, so for the whole gap the guest's
`Player.Vessel` is a destroyed `VesselController`. `IVessel` is an interface, so `?.` cannot see a
destroyed object. `DomainVolumeIndicator.ResolveCell` (4 Hz) and
`SpawnMatrixToy.TryPointAheadOfPilot` read `LocalPlayer?.Vessel?.Transform` through it.

**Fix.**
- `HandlePlayerPairInitialized` now activates the local pair too: start, autopilot on, input
  paused. That mirrors the host's `ActivateAutopilot` exactly. `StartPlayer` is idempotent, so the
  first pair being started twice is harmless.
- `RestoreControlAfterSwap` waits out the whole swap. `IsSwapping` is bounded on both sides.
- Both readers go through `VesselLiveness.IsAlive`. The gauge holds its last cell through the gap.

**Verified 2026-10-13** by the owner's playtest: the guest's swapped-in vessel flies. Steps kept for regressions.

**Verify (two machines or MPPM).** Host a party, join it from the second instance. On the guest:
1. Change vessel from the menu (autopilot) state. The new hull must fly on autopilot at once.
2. Enter freestyle, change vessel with the vessel changer. The new hull must move and answer the
   stick within about a second of appearing.
3. The console must show no `MissingReferenceException` during either swap.
4. Repeat 2 on the host. Behaviour must be unchanged.

---

## B31 — While a party exists, its session refresh is rate-limited about every 10 s 🟡 (observed 2026-10-16; root-caused & fixed 2026-10-17; needs a two-machine retest)

**Seen in.** Caleb's two-machine test with ys1 on `bleeding-edge` @ `08b058966` (his multiplayer log
`bugledger/belac`, `net_20261016_200524_main.json`; read with `python3 Tools/Build/net_logs.py show`).
From 31 s, when his party session existed, to 678 s, the console logged
`[HostConnectionService] Party session refresh rate-limited - backing off` (or the presence refresh's
`Rate limited during refresh`) **69 times, 7-10 s apart, steadily**. His second log shows the same rate
(18 in 2.8 min).

**What it costs.** Each 429 backs the refresh off by `refreshIntervalSeconds * 2` (3 s), so party
state (members, `partyCount`, the session id other players read) is refreshed late all the time. This
is the window B29 rides on.

**Measured wrong until now.** The refresh ticks count as `lobbyReads` but their 429s were never counted
(only calls through `UgsRequestPolicy.ExecuteAsync` were), so the session record said `429s 2`. Both
refresh catches now count `UgsRequestCounter.RateLimited`, and `net_logs.py` shows the console's count
beside the record's.

**Root cause (2026-10-17).** Every menu tick (1.5 s) read BOTH lobbies: the presence lobby
(`PresenceLobbyService.RefreshAsync`) and the party session (`RefreshPartyMembersAsync` →
`PartySessionService.RefreshAsync`). That is 1.33 GETs/s against UGS Lobby's **1 GET/s per player**, the
arithmetic the request-discipline review had already written down (§3.1). The deficit is 0.33/s, and each
429 backs off 3 s, which predicts a 429 every ~9-10 s. The log measured 7-10 s. The boosted presence poll
(0.75 s) was over the cap on its own.

**Fix.** `LobbyRefreshScheduler.TryTakePartySessionPoll`: the tick GETs the party session at most every
`PARTY_SESSION_POLL_SECONDS` (6 s; 15 s while boosted). It still syncs the roster from `ISession.Players`
every tick, which the SDK keeps current from its lobby events, so a join or leave still shows within a
tick. The leave reconcile (`ReconcilePartyMembersNow`) always reads. `BOOSTED_INTERVAL_SECONDS` went from
0.75 to 1.1 s. Budget: 0.67 + 0.17 = 0.83 GETs/s at rest, 0.91 + 0.07 = 0.98 boosted. The full cure is
still Block 5 (push instead of poll).

**Verified.** `PartyRefreshRecoveryTests` (edit mode, run on Amoebius): the poll gate, the boosted
spacing, and the budget under 1/s with the old cadence as the negative control. **Hand test:** two
machines party up and idle 10 minutes in the menu; `net_logs.py show` reports `429s 0` and no
`rate-limited` line.

**The first fix did not hold (measured 2026-10-24).** Caleb's and Gradi's tests of 21-23 Oct, all on code
with the fix above: 1,061 `Party session refresh rate-limited` warnings against 12 presence-refresh ones,
spaced 7.8 s apart (one per party poll plus its 3 s back-off). Nearly every party read was refused. The
average was under the cap, but the tick still read the presence lobby and then the party session back to
back, milliseconds apart, so the party read always fell in the same second as the presence read. UGS's cap
is one GET per second, not one per second on average.

**Second fix (2026-10-24).**
- `LobbyReadPacer` (`Assets/_Scripts/Utility/`) is the one gate every lobby GET of ours passes: the
  presence refresh, the party refresh, and `LobbyPropertyWriter` / `PartySessionService`'s reads before and
  after a save. No two go out less than 1.05 s apart; a read that would waits its turn. It resets at Play
  start.
- The refresh tick makes one read: on the tick the party session is due a read
  (`LobbyRefreshScheduler.IsPartySessionPollDue`, asked without claiming it), it skips the presence read and
  works from the presence lobby as last read. So the tick never waits a second in the middle, and the
  presence lobby is read every tick but one in four.
- Held by `PartyRefreshRecoveryTests` (13): the pacer refuses a read right behind another and allows it at
  1.05 s, a refused try claims nothing, the Play-start reset frees the slot, and the party poll can be asked
  without claiming it. **Hand test:** same as above: `429s 0` and no `rate-limited` line in a 10-minute
  party. If 429s remain, they come from reads outside the pacer (the SDK's own), and the next step is Block 5.

**First retest, 25 Oct (multiplayer sweep, `shombith+gradi-20261025_175453`, both on `bleeding-edge` with the
pacer).** A 6-minute two-machine party with a join: Shombith 1 rate-limit failure in 310 reads, Gradi 3 in 200
(against 1,061 in Caleb's and Gradi's 21-23 Oct logs). All four came in the first 2-3 s after a party started,
when the SDK's own create / join calls had just read the lobby. One of them cost something: the identity
republish's read before its save was not under `UgsRequestPolicy`, so that one 429 dropped the write ("[LobbyPropertyWriter]
RepublishLocalIdentity error ... RateLimitExceeded", in Gradi's 25 Oct solo log too). **Fixed 2026-10-25:**
`LobbyPropertyWriter.WriteAsync` runs that read under the policy like the save, so a 429 is retried with
back-off; held by `LobbyPropertyWriterRetryTests` (3; the retry test fails with the old code). The other
writes through it (joined party, invite clear) had no per-tick fallback and gain the most.

**The SDK's own reads collide with each other (measured 2026-12-01; the red console in a development build).**
Seen in the four-player harness run `r1201c` (`win_mp1e79`, four built players on one PC, Breakwater after Skim
Race), player `join3`, 15:01:41.332Z: one `[Multiplayer]: Unity.Services.Lobbies.LobbyServiceException:
request_rate_limited ---> ... (429) HTTP/1.1 429 Too Many Requests`, logged by the SDK as an exception. In a
development build that opens Unity's error console over half the screen (Yash's screenshot, 20:35 IST).

- **Whose call.** None of ours. The bottom of the trace is `LobbyChannel.HandleLobbyChanges` → `ProcessEvent` →
  `WrappedLobbyService.GetLobbyAsync`: the SDK re-reads a lobby itself when a change event's version is not the
  one after its cached lobby (`LobbyChannel.cs:202`). It also reads once right after it subscribes to a lobby's
  events, in every create and join (`LobbyHandler.SubscribeToLobbyEventsAsync`, `LobbyHandler.cs:891`). Neither
  read passes `LobbyReadPacer`, and nothing spaces them from each other.
- **Why then.** All four players booted in the same second, each found no presence lobby (`Presence query: 0
  lobbies`) and made its own; three then migrated into the fourth's (`QSJ7...`) at 15:01:40.86, 41.12 and 41.21.
  `join3` was the last: the lobby's version had moved twice in the 350 ms before its join returned, so the first
  change event it received skipped a version and the SDK re-read, in the same second as its own read after
  subscribing. UGS allows one GET per second per player.
- **What it costs.** Nothing a player sees. The SDK catches the 429 on its event task, logs it and drops that one
  event; the read it collided with had already brought the lobby up to date, and `join3` converged, joined the
  party, played Breakwater and returned (`PASS` on all four). One failure, not a retry loop: the wall of red is one
  exception whose async stack repeats the same `HttpClient` frames at every await (26 lines name
  `Lobbies.Http.HttpClient`, about 700 lines in all).
- **Test artefact or real.** The frequency is the harness's: four boots in one second is what makes three joins
  land on one lobby within 350 ms. On a player's machine it needs somebody else to join or leave the presence
  lobby in the half second around their own join, and then it is invisible: a release build has no error console.
- **What changed.** No request of ours was at fault, so no request changed. The failure was invisible to the record
  (`429s 0`) and shown as a fault it is not, so `BenignLobbyLogFilter` now reads this one shape
  (`UgsRequestPolicy.IsSdkLobbyRereadRateLimited`: the rate-limit words AND the `LobbyChannel` / `ProcessEvent`
  frame), counts it as `UgsRequestCounter.RateLimited` and shows one warning line, `[Lobby SDK] Rate-limited (HTTP
  429) on the SDK's own lobby re-read ...`, as a refused read of ours is shown. The SDK's re-read failing for any
  other reason, and every 429 on a request of ours, are untouched. Editor and development builds only, like the rest
  of the filter.
- **Held by** `UgsRequestPolicyTests`: `SdkLobbyRereadRateLimited_MatchesOnlyTheSdkEventReadRefusedWith429`,
  `LobbyLogFilter_TurnsTheSdkRereadRateLimitIntoOneCountedWarning`, `LobbyLogFilter_LeavesEveryOtherErrorAsItWas`
  (the fixture text is cut from `join3`'s log). Compiled with Unity's Roslyn against the editor's references and
  run on Unity's Mono outside the editor: 3 pass; with the rule switched off the first two fail. Not run in the
  editor's Test Runner.
- **Also in that run: the party create "refused" at boot, explained the same day.** (From the 2026-12-01 log and
  SDK review; not checked again since.) One player in each of the four
  games had `[UgsRequestPolicy] party:create: attempt 1 failed (RateLimited ...) Refused in:
  LobbyHandler.CreateLobbyAsync` (retried by the policy after about 0.9 s and created). **The create itself was not
  refused.** The stack under that line ends in `InitLobbyEventsAsync` -> `SubscribeToLobbyEventsAsync`
  (`LobbyHandler.cs:915`) -> `WrappedLobbyService.GetLobbyAsync`: the lobby was made, the SDK subscribed, and its
  read after subscribing got the 429 (1 GET per second per player). The other GET in that second was ours: the
  refresh tick's first presence read. `OnPresenceLobbyJoined` asks for it 2 s after the join
  (`FIRST_POLL_AFTER_JOIN_SECONDS`), the scheduler counts `Time.unscaledDeltaTime`, and a boot has 3 s frames, so
  the tick fires on the very next frame, while the party create that started in the join's frame is between its
  POST and its read. The four refusals were logged 1.6, 2.0, 2.6 and 2.8 s after "Presence lobby joined", every
  player in its own account, so it is per player and not the four players behind one address. `join3` of the Skim
  Race and Spearline games show the same collision lost the other way: one refused read of ours 3 to 6 s after the
  presence lobby came up, party create in flight (`Rate limited during refresh - backing off`, a warning, counted,
  the tick backs off 3 s). So 6 of the 16 boots had it. Reported, not checked: the next item removes our half (it
  conflicts with that item's note about boot refusals; needs checking).
  **What a refusal costs (read from the SDK's source, not seen on the server):** `LobbyHandler.CreateLobbyAsync`
  throws after the lobby exists and nothing in `SessionManager.CreateAsync` leaves it, so the policy's retry makes
  a second party lobby and the first stays on the server with this player in it: private, never queried, no
  heartbeat, gone when the player disconnects or UGS ages it out. A join refused the same way leaves a seat, and
  `StaleLobbyMembership` (B40) already removes that one. Not built: leaving the lobby a failed create left behind
  (its id never reaches us; it would take a joined-lobbies read, 1 per 30 s).
  Totals for the 16 player boots read: 1 SDK re-read refused, 2 reads of ours refused, 4 party creates refused once.
- **Third fix, for the reads of ours next to the SDK's (2026-12-01).** The pacer spaced our reads from each other
  and knew nothing of the SDK's. The SDK reads a lobby inside every session create and join (after it subscribes),
  then saves to it twice on the way out, and a change event that skips a version makes it read again. Now:
  - every session create and join of ours runs through `LobbyReadPacer.DuringSdkSessionCallAsync` (presence create
    and both presence joins, party create and join, match create and join), inside the delegate handed to
    `UgsRequestPolicy.ExecuteAsync`, so each attempt is marked;
  - while one is in flight the refresh tick skips its two optional polls, the presence read and the party session
    read (`LobbyReadPacer.IsSdkSessionCallInFlight`), and works from the lobbies as last read and as the SDK's
    events keep them. The converge query, the party sync and the publish still run;
  - the call's end claims the read slot, so our next read of any kind goes out no sooner than 1.05 s after it;
  - nothing WAITS on a call in flight (a join can stay pending for good, B51), and a call that never ends stops
    counting after `MAX_SDK_CALL_SECONDS` (8 s). The Play-start reset forgets calls the last Play left pending.
  A read something waits on (the read before a write, the reconcile after a leave) is not skipped; it can still
  share a second with the SDK's read and is retried by the policy as before.
  **Cost:** the first read after a create or join can wait up to 1.05 s longer, which includes the joined-party
  write a guest makes right after its join.
  **Held by** `PartyRefreshRecoveryTests`: `ReadPacer_ASessionCallInFlightIsSeen_AndItsEndClaimsTheReadSlot`,
  `ReadPacer_ASessionCallThatNeverEnds_StopsCountingAtItsLimit_AndANewPlayForgetsIt`,
  `ReadPacer_DuringSdkSessionCall_MarksTheCallUntilItReturnsOrThrows`, and the gate
  `EverySessionCreateAndJoinOfOurs_TellsTheReadPacer` (it scans the runtime source for an unmarked
  `CreateSessionAsync` / `JoinSessionByIdAsync`; `TheSessionCallGate_FindsAnUnmarkedCall` is its negative
  control). The tick's two lines have no test of their own. This does nothing for the SDK's two own reads
  colliding (the item above). Reported, not checked: it does nothing for the party creates refused at boot (this
  conflicts with the boot item above; needs checking).
- **Hand test.** A development build (or the harness), four players started together: no red console for a lobby
  rate limit; if the collision happens the log has the one `[Lobby SDK] Rate-limited` warning and `net_logs.py show`
  counts it (`429s 1 (console 1)`). For the third fix: no `Rate limited during refresh - backing off` in the first
  ten seconds of any boot (2 of 16 boots had one on 2026-12-01), and each joiner still reaches "in the party as a
  client" and "the host counted everyone" in about the time it took before (5 to 7 s after JOIN in `r1201c`).

## B32 — After a guest leaves mid-match, the host sits in `Reconnecting` for the rest of the session 🟡 (observed 2026-10-16; root-caused & fixed 2026-10-17; needs a two-machine retest)

**Seen in.** Same log as B31. ys1 joined Caleb's party (client 1 approved at 72 s), both pressed Ready in
Regatta, and ys1 left mid-race: `clientLeft 1` and `leaverToAI ys1` at 589 s (B21's fix worked: its ship
flew on). Then Caleb's party refresh got `NotInLobby: Player is not part of an active lobby` three
times (606-626 s). That triggered
`3 consecutive refresh errors - reconnecting to presence lobby`, and the party went
`InParty->Reconnecting` at 621 s. **No later party transition is recorded** in the remaining 36 minutes,
although Caleb played another Regatta match at 2640 s. Every transition goes through
`PartyStateMachine.TryTransition`, which marks the record, so the machine really stayed in
`Reconnecting`.

**Why the host was "not part of" its own party lobby is unknown.** The guest's side would say; ys1's
editor wrote no log (see the log-writer fix of 2026-10-16: a guest's record had no evidence of another
player). By design, recovery from `Reconnecting` waits for the boot-status retry button
(`HostConnectionService`, "Relay re-creation is driven by an explicit user action"), so the host may
also have been shown "Connection lost".

**Root cause (2026-10-17).** The `NotInLobby` came from the PRESENCE lobby (the refresh loop's outer
catch), not the party. The presence lobby is the one lobby every online player sits in, and its creator
hosts it. `PresenceLobbyService.LeaveAsync` DELETED it whenever the leaver was its host, so when ys1
stopped Play (`HostConnectionService.OnDestroy` → `LeaveAsync`) it deleted the lobby under Caleb. Caleb was
mid-match, where the refresh runs every 10 s: three `NotInLobby` errors 10 s apart, then the 3-strike
`ForceReset` → `Reconnecting`. After the rejoin, `ApplyPostLobbyJoinState` cleared the "Connection lost"
panel, but no code took the state machine out of `Reconnecting`, although the party (Relay) was still
running. The converge path already refused to delete an occupied lobby for exactly this reason (B4); the
leave path never got the same guard.

**Fix.**
- `PresenceLobbyService.DeletesOnLeave`: a host deletes the presence lobby only when alone in it. Otherwise
  it leaves, and UGS Lobby makes another member the host.
- `HostConnectionService.PresenceErrorForcesRejoin`: a presence refresh that answers Gone (`NotInLobby`,
  `SessionNotFound`, deleted) rebuilds the presence layer at once instead of after three errors.
- `LeaveReconnecting` after both background rejoins: `InParty` when the party session is still served,
  `InPresenceLobby` otherwise (`StateAfterPresenceRejoin`). The front-door init keeps its own step.

**Verified.** `PartyRefreshRecoveryTests`: the leave rule (an occupied lobby is never deleted), Gone
versus other errors, and both ways out of `Reconnecting` are legal transitions. **Hand test:** two
machines; the one that started first (it hosts the presence lobby) leaves a match mid-race and stops
Play. The other stays `InParty` (`net_logs.py show`: no `->Reconnecting`, or one followed by
`Reconnecting->InParty`), and its online list recovers within a refresh.

## B33 — In the editor, a new Play starts inside the previous Play's party session 🟡 (observed 2026-10-16; root-caused & fixed 2026-10-17; needs an editor retest)

**Seen in.** Caleb's second log (`net_20261016_215640_main.json`, a new Play after the session in B31/B32,
nobody else joined). Within 1.9 s of Play the party went `Disconnected->InPresenceLobby->HostingParty->
InParty`, straight into a party, before any join. At 4.9 s
`[PartySessionService] UpdateLocalPlayerProperties failed: lobby not found` ×2 followed. Then came
`Hosting<->InParty` churn and `Relay session not ready (attempt 1/3, 2/3) - retrying HCS init`. At
31.7 s: `Party session gone server-side: lobby not found - auto-recovering to solo session`.

**Likely cause.** The project enters Play without a domain reload (`ProjectSettings/EditorSettings.asset`:
`m_EnterPlayModeOptions: 3`). The party layer has no `[RuntimeInitializeOnLoadMethod(SubsystemRegistration)]`
reset, and the UGS SDK's own session state also outlives Play, so the new Play finds the old party
session and tries to use it. The same carry-over made the session record hold the earlier Play's
events and counters. The log writer now resets those at Play start.

**Why it matters.** Editor only (a player build starts a fresh process), but every editor and MPPM
multiplayer test after the first Play spends its first ~30 s recovering. Meanwhile its presence may
advertise a dead party. That would explain Caleb's `direct-join -> ys1 failed: SessionNotFound (lobby
not found)` at 33 s in the first log, if ys1 had just restarted Play (B29 family).

**Root cause (2026-10-17).** `PartySessionService.ActiveSession` is stored on `GameDataSO.ActiveSession`,
a property of the `Runtime GameData` asset. `ResetAllData` deliberately keeps it (the "Always InParty"
lock), and an asset outlives Play in the Editor, so the new Play started holding the old Play's dead
`ISession`. `UpdateLocalPlayerProperties` then hit its deleted lobby ("lobby not found", 4.9 s).
`CreateAsync` returns early on any non-null session, so `EnsurePartySessionAsync` "created" nothing in
3 ms and went `InParty` with no Relay host. The auth scene's "Relay session not ready ... retrying HCS
init" then looped on it until the refresh saw the session gone at 31.7 s. Only then did a real Relay
creation start (the QoS probe at 33.9 s). Reflex rebuilds its container every Play, so the services
were fresh; the asset was not. `IsOfflineSession` and `HostConnectionDataSO`'s party flags (`IsPartyHost`,
`IsSpectating`, ...) carried over the same way.

**Fix.**
- `GameDataSO` and `HostConnectionDataSO` clear that state in a `[RuntimeInitializeOnLoadMethod(SubsystemRegistration)]`
  hook, as the project's other runtime-only state does (`SpectatorSession.ResetStatics` and friends). The
  carried session is left in the background, so its lobby stops advertising a party.
- `EnsurePartySessionAsync` leaves any session reference it is not serving before it creates its own, so
  `CreateAsync` can never no-op into a fake `InParty` again (a guest's dropped session took the same path).

**Verified.** `PartyRefreshRecoveryTests`: the hooks run at Play start and clear every loaded asset (an
unloaded one is the negative control). **Hand test:** in the editor, Play, party up, stop, Play again.
The second Play's `net_logs.py` log shows `HostingParty->InParty` more than a second apart (a real Relay
creation), no "lobby not found", and no "Relay session not ready".

**Also seen (2026-10-25, Bug Ledger `E-c2a4d444b8`, Yash; `E-81100c14a5`, Yash and Andrew).** Stopping Play while
the game is still starting an online session logs `SessionException: Failed to start the network manager` (the
SDK's `NetworkManagerSession.OnStopCompleted`: the NetworkManager shut down before its start finished) or
`Cannot start when Singleton is not set` (the start began after the NetworkManager was gone). Both surface
unobserved through `UniTaskExtensions.AsMainThread`, so the caller that started the session (boot's solo host,
`MultiplayerSetup`, the presence or party create) is fire-and-forget at that moment and the 1,500-character stack
excerpt does not name it. A teardown race, not a gameplay fault: the fix is for the starting caller to observe
Play stopping (cancel, or catch `NetworkManagerStartFailed` while `IsQuitting`) - the same shape as B38.

## B34 — `ObjectDisposedException` on a `$lobby` channel after Play stops 🟡 (root-caused 2026-10-17; the leak itself is B33)

**Seen in.** Bug Ledger `E-c523697cae`, on every tester's branch (`bugledger/yskha`, `gradi`, `mrglo`,
`belac`; 21 sightings by 2026-10-17), always in EDIT mode, some time after a Play that had a party:
`ObjectDisposedException: Cannot access a disposed object. Object name: '$lobby!!!<lobby id>!!!…'`, from
`Subscription.UnsubscribeAsync` ← `LobbyChannel.UnsubscribeAsync` ← `LobbyHandler.LobbyUnsubscribeCallbacksAsync`
← `LobbyHandler.ResetAsync` ← `LobbyHandler.OnAccessTokenChanged`.

**Cause, read in the package source** (`com.unity.services.wire` 1.5.1, `com.unity.services.multiplayer` 2.3.3):

1. With no domain reload (`m_EnterPlayModeOptions: 3`) the Play's party session outlives Play (B33):
   its `LobbyHandler` keeps `State != None` and its events subscription.
2. Wire's `Centrifuge/Client.cs` handles `ExitingPlayMode` by disconnecting and **disposing every
   subscription**.
3. Later, in edit mode, the access token clears (it expires, or a sign-out), and the SDK's
   `private async void OnAccessTokenChanged(null)` calls `ResetAsync`, which unsubscribes the disposed
   subscription. `Subscription.UnsubscribeAsync` throws `ObjectDisposedException`; being `async void` inside
   the SDK, nothing of ours can catch it, and Unity logs it.

**What changed.** `UgsRequestPolicy.IsLobbyUnsubscribeAfterWireTeardown` names that one shape (an
`ObjectDisposedException` whose stack has the SDK's `LobbyChannel` `UnsubscribeAsync` frame; held by
`UgsRequestPolicyTests`, with negative controls), and `BenignLobbyLogFilter` drops its console copy, as it
already does for the LobbyPatcher stale index (Presence B1). The error itself was harmless: the handler
it fails to reset belongs to a session that no longer exists.

**Still open.** The leak behind it is B33. When B33 leaves the SDK session cleanly as Play exits, this
error has nothing left to fire on, and the filter rule can be deleted.

## B35 — Every direct join fails with `NetworkConfig mismatch` 🟡 (root-caused & fixed 2026-10-24)

**Seen in.** The multiplayer test logs of Caleb (`belac`) and Gradi, five two-machine tests from
2026-10-21 to 2026-10-23, both editors on the same commit. Each time one of them direct-joins the other:
the host logs `[Netcode] NetworkConfig mismatch. The configuration between the server and client does not
match` (twice, once per connection attempt); the joiner logs `Received error message from Relay: not
connected`, then `SessionException NetworkManagerStartFailed`, and its party falls back from
`JoiningParty` to `HostingParty` alone. Later tries in the same Play add `SessionConflict: player is
already a member` (the lobby join had succeeded; only Netcode failed). The 19-20 Oct tests had none.

**Cause.** With `ForceSamePrefabs` on, the connection request carries a hash of the sorted
`GlobalObjectIdHash` of every registered network prefab (NGO 2.13.3 `NetworkConfig.GetConfig`), and the
host refuses any client whose hash differs. Each editor uses the hash IN MEMORY, and
`NetworkObject.OnValidate` regenerates it from the prefab's GUID only in edit mode: it skips while
entering Play. So a prefab first loaded as Play starts keeps its COMMITTED value, and one the editor had
already loaded (selected it, opened a scene or a tool that holds it) carries the regenerated value.
Eleven registered prefabs committed a value that is not the one Unity computes (AstroLeagueBall,
Butterfly, Falcon, MassSharkFauna, NetworkVesselSpawner, Player, QuadFish, Rhino, Scarab, TadPoleFauna,
Termite; AstroLeagueBall at 0). Two editors on the same commit therefore disagreed whenever their
histories differed, and nothing said which prefab. Same mechanism, no logged proof of WHICH prefab
differed in these tests: the logs carry only the host's one-line refusal.

**What changed.**
- The eleven prefabs carry the value Unity computes (`xxh32("GlobalObjectId_V1-1-<guid>-<fileID>-0")`,
  checked against prefabs Unity regenerated itself), so every editor and every build agrees whatever it
  loaded first. One line per prefab; no other field moved.
- `Tools/Build/check_network_prefab_hashes.py` fails on a stale hash as well as a collision, and `--fix`
  writes Unity's value (`--self-test` proves both fire, with negative controls).
- Each peer's test log records `netConfig`: its config hash and the prefab keys inside it, once per
  Netcode start (`MultiplayerSetup.MarkNetworkConfig`, pinned by `NetworkConfigMarkTests`).
  `python3 Tools/Build/net_logs.py show <test>` prints `NetworkConfig differs between players (B35)` with
  the keys only one player has, so a future mismatch names its prefab.

**Hand test.** Two machines on this commit: one hosts a party, the other direct-joins (and once by
accepting an invite). Pass: the joiner lands in the party, no `NetworkConfig mismatch` on the host. If it
still fails, send the logs; `net_logs.py show` will name the prefab or setting.

## B36 — The Relay drops the host after the game freezes 🟠 (root-caused 2026-10-25; the freeze itself is not fixed)

**Seen in.** Bug Ledger `E-4d0d17e44b` ("Received error message from Relay: player timed out due to
inactivity", 16 sightings), `E-0a098d80df` ("Relay allocation is invalid", 16), `E-fda866d511` ("Failed to
establish connection with the Relay server", 11), `E-e5ff2abb8c` ("Transport failure! Relay allocation needs to
be recreated", 10) and `E-e6054bc064` ("Host is shutting down due to network transport failure", 10). In the
multiplayer test logs: the owner's 20 Oct test (`owner-20261020_195824`, solo against AI in Bloomrush) lost its
host three times in 20 minutes, each time about 3 s after the Bloomrush scene was torn down (twice on the way
back to the menu, once on a Bloomrush replay). Each ended in `Bouncing to solo menu: Connection lost`.

**Not this bug.** The `Received error message from Relay: not connected` lines in Caleb's and Gradi's 21-23 Oct
joins are the joiner's side of B35 (the host refused the connection). The floods of that line on 23 Nov and 4 Dec
are B60: a client this bug's freeze had already dropped.

**Cause.**
1. Unity Relay disconnects a player it has heard nothing from for about 10 s. Our UnityTransport pings the
   Relay every 0.5 s (`m_HeartbeatTimeoutMS: 500` on `NetworkManager.prefab`; UTP 2.7.4 `RelayLayer` sends a
   ping when nothing else went out). Those pings go out from the transport's update on the main thread, so
   a frame that lasts 10 s sends nothing.
2. The owner's Bloomrush flights record a mean frame of 190, 290, 273 and 300 ms (676 ms in one short run),
   against 17-21 ms for every other mode on the same machine. Between "return to menu" (`AppState ->
   MainMenu`) and the Bloomrush scene's unload, about 85 s passed with nothing logged. The Single-mode load's
   final frame (destroy the Bloomrush scene, build Menu_Main, unload unused assets) is the likely 10 s freeze.
   The logs had no frame timing, so this is inferred, not measured.
3. Gradi's 19 Oct boot drop (`Failed to establish connection with the Relay server (server didn't answer any
   BIND message)`) followed `HCS retry did not finish within 15s`: an allocation that sat unused about as
   long. Same family, not proven.

**What changed (2026-10-25).**
- `FrameStallWatch` (`Assets/_Scripts/Utility/`): while the NetworkManager is listening, a frame of 3 s or
  more is recorded in the session record as `stall` ("12.4s in MinigameBloomrush"). One of 9 s or more also
  warns that Relay may drop the session. Resets at Play start; runs every frame from Play start.
- `MultiplayerSetup.OnTransportFailure` records `relayDrop` with the freeze it followed ("after a 12.4 s freeze
  2.9 s earlier") or "no freeze in the last 30 s".
- `net_logs.py show` prints each player's `longest freeze` on its summary line.
- Held by `FrameStallWatchTests` (5) and the `net_logs.py --self-test` checks.

**Still open.** These changes make the next drop name its cause; they do not stop the freeze. If the next log
shows a `stall` of 10 s before the `relayDrop`, the fix is in the freezing frame: profile the Bloomrush to
menu load (`Docs/claude/SHADERS_AND_PERFORMANCE.md`, `/perf-hunt`) and why Bloomrush runs at 3-5 fps on that
machine. If it shows "no freeze", the drop is a network fault and needs a different look.
Tickets: T-20261025-482c (#1520, the retest) and T-20261024-0212 (#1495, Bloomrush's slow frames after the
prism creation queue; it now also times the return to the menu).

**Which freeze a drop names (2026-12-02).** `relayDrop` named the latest freeze in the last 30 s, so a 3.2 s one hid a
21.1 s one that ended 15 s before the drop. It now names the longest that ended in those 30 s and after the previous
recorded drop; reports within 5 s of a drop's first report are that same drop and repeat its answer
(`FrameStallWatch.RecordRelayDrop`; `DescribeRecentStall` only reads). This changes which freeze is named, not whether
Relay drops anyone. A Python model of the rule, replayed over 37 recorded drop reports, changes 3: one clearly better,
two not confirmed (the logs hold no connection id). The longest freeze alone, without the previous-drop rule, named the
wrong freeze in 2. **Limit:** it follows recorded drops, not connections, so after a reconnect with no drop recorded it
can still name an older freeze. A freeze just before a drop can be recorded just after it (Netcode reports in
EarlyUpdate, the watch records in Update), and then counts toward the next drop. `FrameStallWatchTests` not yet run.

**The freeze, measured in Amoebius (2026-10-25).** Lever L14 in `Docs/PERFORMANCE_OPTIMIZATION.md` §3.3 has the
numbers. After 90 s of Bloomrush on `Ys-bleeding-edge`, 26,680 laid prisms still wait for creation, each already a
GameObject, and the switch to the menu is one frame of 1.3-1.5 s in Amoebius. A sampling trace of that frame puts
almost all of it in the engine (scene parsing, GC, object destruction); the game's own teardown is ~0.06 s, and no
game `OnDestroy` grows with the square of the count. So the 10 s in Unity is most likely Unity destroying those
objects and unloading assets, which Amoebius cannot reproduce. The 24 Oct creation queue (`5de4316d05`) already
removed the 57,000 coroutines each such destroy also had to stop, after the 20 Oct drops. Not fixed further until a
Unity Load Time Insights capture of the return says which of L14's two fixes applies.

**The capture is automatic now (2026-10-25).** Load Time Insights records every load while online with no arming,
including the return to the menu (`loadKind: "menuReturn"`), and the after-Play send ships each report to
`bugledger/<user>`. So the next online Bloomrush anyone plays, on any machine, brings the measurement L14 waits for;
`net_logs.py show` lists it under the test, with a RELAY RISK flag on a frame over 9 s. The scheduled multiplayer
sweep (`Docs/MULTIPLAYER_START_HERE.md` §3.1) reads it. No hand step is needed for the capture any more.

**Measured at boot (2026-10-26 sweep, `shombith-20261026_182837`).** Cause 3 above is now measured, not guessed.
Shombith's solo Play on `claude/new-session-76hnyc` (`1779d97ef8`) hosted its solo party over Relay at 12.3 s. The
Relay took 12 s to come up (`HostingParty` at 12.3 s, `InParty` at 24.6 s), so the boot's first 15 s wait timed out
at 24.4 s, a beat before it did. Then one frame lasted **10.4 s** while the Authentication scene was still active
(`stall 10.4s in Authentication`). Relay answered no BIND (`Failed to establish connection with the Relay server`),
the host shut down (`relayDrop after a 10.4 s freeze 0.0 s earlier`) and the game bounced to the solo menu at
35.1 s. It re-hosted by 50.5 s and played on. The menu's objects woke at 36.4 s, so the frozen frame is most likely
the boot's own load of Menu_Main: `AuthenticationSceneController.LoadMainMenuNetworkedAsync` loads it through
Netcode's scene manager with the Relay host already up, the same shape as the Bloomrush return. **That load was not
timed:** Load Time Insights covered game launches, cell swaps and returns to the menu, not the boot. Now it does:
`LoadInsights.BeginBootLoad` (loadKind `"boot"`) starts just before that `LoadScene`, and `SceneLoader` ends it when
the menu shows, as it ends a return. So the next online boot on any machine brings a report that names the slow part
of the load (under "Loads" in `net_logs.py show`, RELAY RISK over 9 s). `LoadInsightsAutoRecordTests` (8) hold it.
Not fixed yet: the freeze itself. When the report names it, the fix is in that frame. If the boot must keep loading
the menu over a live Relay, the other lever is to start the Relay host after the menu is up (a boot-order change for
whoever owns the boot).

**The boot freeze, measured (2026-10-28 sweep, `yskha-20261028_162901`, on `Ys-bleeding-edge` `4ed5438321`).** The
boot-load report works and says what froze. Yash's first Play of the day: the boot's menu load took 40.2 s, and its
worst frame, **20.1 s**, is the Single-mode scene load itself (from "Netcode scene load begins" at 20 ms to "Unity scene
loaded" at 25.6 s). 35.9 s of the load is Unattributed (engine & other); the game's own work is 2.3 s (Cell & Environment).
The Relay dropped and the game bounced and re-hosted, as on 26 Oct. **The same machine's next two boots that day took
9.2 s and 8.0 s, with worst frames of 3.0 s and 2.7 s: no drop.** So the 10-20 s frame is the Editor's cold first Play
(the log is full of Burst "Synchronous compilation was requested" and "Entering playmode with assembly reload locked"
warnings: first-run compilation and asset loading), not every boot. A player build compiles Burst ahead of time, so
there it is likely far shorter, but no build has been measured yet. The real fix is a boot-order decision for whoever owns
the boot: start the Relay host after the menu is up, so no long load runs with a live Relay. Until then a cold first
Play in the Editor costs a bounce and a re-host (about 17 s).

**Not only the cold first Play, and a second freeze found (2026-10-29 sweep, `gradi-20261029_015022`, on
`cece/eloquent-franklin-2b67vp` `855e4b3867`, which carries all of Block 5).** Garrett's boot dropped the Relay the same
way: hosting at 16.9 s, `InParty` at 23.3 s, the menu load began, one frame of **10.1 s** ended at 34.3 s, no BIND
answer, the host shut down, bounced and re-hosted by 47.3 s. This boot shows none of the cold-Play warnings (no Burst
"Synchronous compilation", no "assembly reload locked"), so the 28 Oct reading above is too narrow. Garrett's 19 boot
reports since 26 Oct put the menu load's worst frame at 1.8-3.3 s in 13 boots, 4.5-5.6 s in 5, and 10.1 s in this one:
the boot routinely spends half of Relay's ~10 s margin in one frame, and an unlucky boot goes past it. The boot-order
change (host after the menu is up) stays the real fix and stays the boot owner's call.

The same reports name a second, larger freeze on the menu, where the player is also hosting over Relay: a **Cell swap**
(the Cell Selector toy) to Barren on `bleeding-edge` (29 Oct 00:26) froze one frame for **24.2 s** while
**76,115 pooled trail prisms** went back to their pool, and the frame before it for 14.1 s while the world was
gathered to suction away. Garrett's other ten swaps returned 464-16,619 prisms in 15-956 ms, and the cost per prism
climbs with the count (0.03 ms at a few hundred, 0.06 ms at 16,619, 0.17 ms at 76,115): the loop detached the prisms
from the FRONT of the retiring root, and each detach shifts every later sibling. **Fixed on `Ys-bleeding-edge`:**
`Cell.ReturnRetiredTrailToPool` returns them newest first (each detach from the back is constant) in 12 ms slices, the
same slice `ReleaseRetiredWorld` uses since `911c8c2b78`, and `RetireWorldIntoSuctionRoot` gathers them newest first
so their trail containers are also emptied from the back. The 14 s gathering frame is one move by design and is not
sliced; the next long swap's report (under "Loads" in `net_logs.py show`, or `bugledger/<user>/load/`) says how much
of it the order change took off.

**The boot drop, fixed (2026-11-01, Shombith's decision as the boot's owner).** Measured again on Garrett's machine
the same day (`gradi-20261101_191458`, `gradi-20261101_183654`, on `be1f4d5821`): the boot's menu load froze one frame
for **22.1 s, 51.9 s and 62.3 s** (Load Time Insights: "Unattributed (engine & other)" 48-144 s of the load), with
`stallContext focused yes`, 2.3 GB reserved of 32 GB RAM and no prism clones waiting, so neither focus nor memory nor the
pool. Each was followed by the three red lines `Failed to establish connection with the Relay server (server didn't
answer any BIND message)`, `Transport failure! Relay allocation needs to be recreated` and `Host is shutting down due
to network transport failure` (Bug Ledger `E-a2a3f23a3c`/`E-ced2f8d740`, `E-e5ff2abb8c`, `E-e6054bc064`), then a
bounce. Shombith saw the same three after one game on 1 Nov.

What changed: the boot now uses the order the leave-party, bounce and recovery paths already used (load the menu
with Unity's SceneManager, then `EnsurePartySessionAsync`), so no load runs with a live Relay host on the way in.
- `AuthenticationSceneController.LoadMainMenuNetworkedAsync`: on the Relay path with no host listening yet
  (`LoadsMenuBeforeHost`), it loads Menu_Main locally FIRST, then walks the same three Relay attempts and the same
  offline fallback. The load destroys the controller, so the rest runs on `Application.exitCancellationToken`
  (cancelled when Play stops, B38). Without Relay attempts (offline chosen, no network, the browser Toybox) nothing
  changed: a loopback host starts first and the menu loads through Netcode, since a loopback host cannot time out.
  A host already listening also keeps the Netcode load.
- `HostConnectionService`: the presence join no longer starts the party session while the boot has not loaded
  Menu_Main (`HoldsPartySessionForBootMenu`: not since the last Bootstrap/Authentication load, and the active scene
  is one of those two); `OnSceneLoaded(Menu_Main)` starts it. `EnsurePartySessionAsync` already sweeps the menu's
  stray NetworkObjects before the host starts (B16), as on every re-host.
- Held by `BootMenuBeforeRelayTests` (12 cases).

**Hand test (Editor, cold first Play after a pull):** Play from Bootstrap online. Expected: no `BIND`, transport
failure or host-shutdown lines, no "Connection lost" bounce; the splash stays up until the menu vessel spawns, as
before. `net_logs.py show` should list the boot's load and, if a frame still passes 9 s, no `relayDrop` after it.
Also: Play with the offline toggle on (unchanged path), and Play with UGS unreachable but the network up (the three
attempts now run with the menu loaded behind the splash, then the offline notice and the loopback host).

**Still open:** a 10 s freeze during a match or on the return to the menu (B45) still drops a live Relay host; this
change only takes the boot out of that window. The boot's long frame itself is unexplained (engine-side, unattributed; cold and warm boots, per the 29 Oct section above).

**Two limits, not one: the transport's timeout raised from 10 s to 20 s (2026-12-30; not played).**

*What the 28 Dec test shows.* Garrett's editor host (`7ebae61754b`, `net_20261228_203052_main`) froze 11.8 s on the
return from a three-player Skim Race (B45, "the return from Skim Race"). Read from both sides:

| | Host (Garrett) | Guest (Bidipta, `net_20261228_203022_main`) |
|---|---|---|
| Scene exit drain done | 1376.5 s | 1409.2 s |
| The frozen frame | 1377.0 to 1388.8 s | - |
| Then | `clientLeft 2`, `clientLeft 1` as the frame ends | `bounce Host disconnected` at 1419.5 s, 10.3 s after its drain |
| Relay | no `relayDrop`, no transport failure; it went on hosting | - |

The host never lost Relay. Each guest gave up 10 s after it last heard from the host: Unity Transport's
`DisconnectTimeoutMS`, 10 000 on `NetworkManager.prefab` since 7 Oct (`8a0eaa0d503`, down from the package's 30 000).
B60's four freezes of 15.1-16.5 s (4 Dec) and its 15.8 s one (23 Nov) read the same way from the other side: the
frozen client's allocation was still valid, and it was the host's transport that had timed it out.

*Why Relay kept the frozen player.* Unity's Relay message protocol (PING): "Relay servers automatically disconnect
clients after 10 seconds of inactivity. Any message received by the Relay server involving this client, either as a
sender or receiver, resets this timeout." A frozen player in a party is still a receiver: the others keep sending
to it. So Relay's 10 s cuts a player who is ALONE (every boot drop, the owner's solo Bloomrush of 20 Oct), and in a
party the first limit reached is our own setting. Cause 1 above ("Relay disconnects a player it has heard nothing
from") is true only of a solo host.

*What changed.* `m_DisconnectTimeoutMS: 20000` on `NetworkManager.prefab` (one line; nothing crosses the wire
differently, `ProtocolVersion` unchanged, and two builds with different values play together, each using its own).
Every party-breaking freeze on record is under it: 11.8 s (28 Dec), 15.1-16.5 s (four, 4 Dec), 15.8 s (23 Nov),
17.9 s (a guest loading Bloomrush, 15 Nov). `FrameStallWatch`'s warning and header say which limit applies.
Held by `TransportTimeoutTests` (3): over Relay's 10 s and over 17.9 s, under the package's 30 s, heartbeat at most 2 s.

*The cost.* A player who is really gone (a crash, a lost network, a phone app suspended) is noticed after 20 s where
it was 10: a guest of a dead host waits that long for the bounce, and a dead guest's vessel stands still that long
before the AI takes its seat. A player who leaves on purpose still goes at once (the transport sends a disconnect),
and a client the host has already dropped still leaves on Relay's third `not connected` answer (B60). 30 s was
refused on 7 Oct because "a dead peer holds the ready gate and its vessel for 30 s before anyone is told"
(`Docs/MultiplayerArchitecture/REVIEW_INVITE_AND_RESILIENCE.md` 5.5); 20 s is the smallest round value over the
record, not a measured optimum.

*What it does not do.*
- A solo host frozen past 10 s is still dropped by Relay and bounced. No setting of ours moves that limit, and a
  keep-alive from another thread is not possible (B60: the allocation is bound to the transport's own socket).
- A freeze past 20 s still breaks a party (the 82.5 s and 142.2 s Tollway frames, an editor paused for minutes).
- The freezes themselves are B45. The 11.8 s LateUpdate frame is unnamed; `claude/fix-match-end-host-freeze`
  (in flight, 30 Dec) makes the next one name its script.
- Whether Netcode's own state survives a 10-20 s gap is unproven: frames of 5.0 s (two guests) and 7.3 s (one guest)
  on a host dropped nobody on 28 Dec, and nothing over 10 s has been possible until now.

**Hand test (two machines, or the editor and MPPM Player 2, the guest in the host's party, in a match):**
1. Pause the HOST's editor for 15 s, then resume. Expect: the guest's world stands still and then carries on; no
   `Host disconnected` bounce on the guest, no `clientLeft` on the host. With the old value the guest bounced at 10 s.
2. Pause the GUEST's editor for 15 s, then resume. Expect: the guest carries on in the same match; the host's record
   has no `clientLeft` and no `leaverToAI` for it.
3. Stop the guest's Play outright (or pull its network) and time the host: `clientLeft` and the AI takeover come about
   20 s later. Then the other way: stop the host, and the guest bounces to its own menu after about 20 s.
4. A solo host paused 15 s is still dropped by Relay (`relayDrop`), as before: this is the limit that did not move.

## B37 — "Could not create presence lobby: Object reference not set to an instance of an object" 🟡 (fixed 2026-10-25; cause likely, not proven)

**Seen in.** Bug Ledger `E-6b79cd07f1` (Gradi, 5 times, and Shombith, twice, 2-11 Sep) and, in the same
second as one of them, `E-ca3bc5cbe1` ("[INVITE-SEND] ABORT - presence lobby is null", Gradi, 11 Sep). Not seen
since 11 Sep on any machine. Gradi's 13 Oct crash log shows the same create still failing for other reasons:
`(0) Request timeout` and `An unknown error occurred`.

**Cause.** `PresenceLobbyService.CreateAsync` logged `e.Message` only, so no report kept the frame that threw.
What fits: `JoinOrCreateAsync` ran before Unity Services had initialized (or with nobody signed in). The SDK
then has no session service to call, so the query threw a bare `NullReferenceException` (logged as "Join
failed ... creating new lobby as fallback"), and the create threw the same one. Without a presence lobby, an
invite aborts (the second issue). The party code was reworked since (every UGS call through
`UgsRequestPolicy`, 7 Oct), so this is a likely cause, not a proven one.

**Already fixed, 2026-10-08 (`ceabacdd50`).** A failed boot-time join left the player with no presence lobby
for the whole session; it now retries with back-off (3 s up to 60 s, `SchedulePresenceRejoin`).

**What changed (2026-10-25).**
- `JoinOrCreateAsync` does not call the SDK until Unity Services are `Initialized` and a player is signed in
  (`UgsNotReadyReason`); the lobby stays null and the rejoin back-off tries again.
- A create failure the rejoin recovers from (`Transient`, `RateLimited`, `Benign`, `Cancelled`; Gradi's timeouts)
  is a one-line warning. Anything else, a bare `NullReferenceException` included, is logged with the whole
  exception, so a recurrence names its frame.
- `SendInviteAsync` with no presence lobby is a warning naming whether a rejoin is pending, and the friends
  panel shows its authored `serviceNotReadyLine` ("Connection service not ready. Try again shortly.") instead
  of silently resetting the row. `HostConnectionService.HasPresenceLobby` is the public read for it.
- Held by `PresenceLobbyCreateTests` (2).

**Hand test.** Start Play with the network cable out (or Wi-Fi off), wait 10 s, plug it back in: no
`Could not create presence lobby` error; a `Presence lobby not rejoined - retrying` warning, then the online list
fills. Press Invite on a friend during the outage: the "Connection service not ready" toast.
Ticket: T-20261025-3506 (#1524).

## B38 — "Recovery failed" when Play stops during a failed join's recovery 🟡 (root-caused & fixed 2026-10-25)

**Seen in.** Bug Ledger `E-41b7610878` (belac, 19 Oct: `Recovery failed (InvalidOperationException): This can
only be used during play mode, please use EditorSceneManager.OpenScene() instead`, at
`PartyInviteController.RecoverFromFailedTransitionAsync`, the Menu_Main load) and `E-0de9ec6c70` (Gradi, 3
times, 2-28 Sep: `Recovery failed (ArgumentNullException): Value cannot be null. Parameter name:
asyncOperation`). Both are marked **EditMode** in the ledger: they were logged after Play had stopped.

**Cause.** After a failed join (or a lost host, B10), `RecoverFromFailedTransitionAsync` awaits the party
leave and the Netcode shutdown (up to its shutdown timeout), then loads Menu_Main, then creates the solo
session. The leave-lobby flow does the same. Stopping Play inside those awaits let the flow continue in edit
mode: `SceneManager.LoadSceneAsync` throws there (Unity 6000.4), or returns null and UniTask's `ToUniTask`
throws on it (6000.3). Had the load not thrown, `EnsurePartySessionAsync` would then have created a UGS
session in edit mode, where nothing ever leaves it (the leak class behind B33/B34).

**What changed.** `PartyInviteController.PlayEnded(flow)` is checked after every await in both flows and in
their catch blocks: once Play has stopped (`IsPlaying`, Unity's flag; tests substitute it) or the controller
is destroyed, the flow stops with a verbose line on the `Party` channel instead of loading a scene or
creating a session. Held by `PartyRecoveryAfterPlayTests` (3). `ReconnectService`'s scene load is started by a
button and has no report; it is unchanged.

**Hand test.** Two machines: one joins a party that is not there (or the host stops Play mid-join), and the
joiner stops Play while "Bouncing to solo menu" is on screen. No `Recovery failed` error in the console after
Play stops.
Ticket: T-20261025-6541 (#1527).

**Again, 2026-11-06 (belac, `E-0de9ec6c70`, past the guard).** Caleb, a client in a six-pilot Regatta on
`claude/regatta-overnight-balance` (which carries the fix), stopped Play during the recovery; the error came from
line 908 (the catch's `LogError`) on UniTask's `ForceEditorPlayerLoopUpdate`. That loop only runs once
`EditorApplication.isPlayingOrWillChangePlaymode` is false - i.e. once Stop has been requested - but
`Application.isPlaying` stays true until Play has torn down, so `PlayEnded` read "still playing" and the
Menu_Main load returned null. `IsPlaying` now defaults to `UnityIsPlaying()`: in the editor a requested Stop
counts as ended. Held by `PartyRecoveryAfterPlayTests.UnityFlag_IsOff_InEditMode` (4 tests). Hand test unchanged.

## B46-B47 and B36 again - the tests of 2026-10-31 and 2026-11-01 (multiplayer sweep, 2026-11-01)

Read: `gradi+shombith+yskha-20261031_173835` (three machines, Skim Race, Thresher and Serpent time trials),
`shombith+gradi-20261031_180511` (two, Grizzly and Serpent), `gradi-20261101_033303` and `gradi-20261101_183654` (solo).

- **The recovery work holds.** Joins, invites and returns to the menu worked on every machine; one config hash on
  all of them (`1b02b809ee878c3d`); 1-9 rate-limited reads per test. Garrett's presence lobby dropped him once
  (1 Nov 03:33, 474 s) and he was back in his party within 9 s; a host leaving bounced him and he re-hosted in 3 s.
- **A rejoin worked, with two faults.** Yash's client lost its connection mid-Serpent (window unfocused, "Baselib
  failed to send" for 6 s before the bounce: his network, not the game). He pressed REJOIN, Shombith's host gave him
  his seat back, and then B47 and B46 above.
- **B36 at boot, a fourth time.** Garrett, 1 Nov 18:36 on `bleeding-edge` `be1f4d5821`: the boot's menu load froze
  one frame for 21.75 s, Relay answered no BIND, bounce. His 03:33 boot also reached a 13.2 s frame. The fix is still
  the boot-order decision (host after the menu is up).
- **The Amoebius edit-mode suite no longer builds**: code merged since 29 Oct (Third Eye HUD, Game Center and Play
  Games sign-in, Fulmen, the multiplayer debug overlay) uses 102 engine APIs the port lacks. Not filled in this sweep.

### B47 investigated (2026-11-01, remote fix session, `claude/mp-rejoin-b47`): the double initialization

**Not reproduced and not run in the editor.** Read from the code and the test log above
(`net_logs.py show gradi+shombith+yskha-20261031_173835 --lines`).

**What happened on the rejoiner (Yash, client 4).** The claim (`ClientPlayerVesselInitializer.ClaimReclaimedSeatAsync`)
waits until the Player is ours, is human and has a vessel. `Player.Vessel` is set only by `InitializePair`
(`Player.InitializeForMultiplayerMode`), so **the roster has always initialised the pair before the claim runs**: there is
no order in which the claim comes first; it simply waits. The claim then called `ReInitializePair`, which calls
`vessel.Initialize(player)` on that same vessel. `VesselController.Initialize` sees `VesselStatus.Player` set, logs
`Double initialization not allowed!` and returns. Two orders reach it:
- The roster pairs land before the ownership and the human flag (the likely one here: the host hands the seat back 2 s after
  approval, and the roster reply follows at once): `Initialize` ran with `IsLocalUser` false, so the guard skipped the
  local user's bindings (`ActionHandler.ToggleSubscription`, `VesselCameraCustomizer.Initialize`, the HUD's
  `SubscribeToEvents`) and the local pilot's platform laws. The log agrees: 1.8 s after the error, on Yash's machine,
  `[SerpentScope] The scope window is NOT being drawn: this vessel is an AI or a remote replica`, which means
  `IsLocalPilot` answered false for his own ship. He had a ship he could not fly. He dropped again 20 s later, after
  "Baselib failed to send" warnings, so the second leave looks like his network again, not this bug.
- Ownership and the flag land first: `InitializePair` set the pair up as his own, and the claim's second `Initialize` was a
  harmless error line.

**The fix.** The claim no longer calls `Initialize` on a live vessel. `ClaimReclaimedPair` does nothing when the roster
already set the pair up as this machine's own (it remembers the vessel it initialised as the local user's), and otherwise
hands the live hull to the local pilot through `VesselController.ChangePlayer`, the path the arena pilot swap uses
(`PilotSwap.ApplyLocal`): it stops a local autopilot if one runs, re-binds input, HUD, camera and the platform laws, and
`AdoptCurrentMotion` so the local transformer takes over from the replicated kinematics. The claim now also waits for the
VESSEL's ownership, not only the Player's. A vessel nobody initialised still takes the full `Initialize` path. The
double-initialization guard is unchanged for every caller, and the vessel swap path (`ReInitializePair` on a fresh vessel)
is unchanged.

**The missing name (B46) is not explained.** What is proven: the Bug Ledger stack (`E-376e5a6f8d`) runs
`MultiplayerHUD.OnMiniGameTurnStarted` > `RebuildDomainPanels` > `CreateDomainPanel` > `ResolveAIAvatarSprite`, and that call
reads `Player.Name` from `gameData.Players`, not `RoundStats.Name`. The key was `null`, not empty: `NetName.ToString()` is
never null, so this Player was never named on Garrett's machine at all. `Player.Name` is set only by pair-init and by a
`NetName` change; a Player joins `gameData.Players` in its `OnNetworkSpawn` (and in `ReRegisterPersistentPlayers`) before
either. So it was a Player in Garrett's roster that was never paired there and whose `NetName` arrived with its spawn.
What is not proven: which pilot it was, or that the rejoin caused it. `NetName` survives `ConvertPlayerToAI` and
`TryReclaimSeat` on the host (ownership changes do not write it, and nothing in either writes it), and the rejoin makes no
new Player (`CreatePlayerObject = !rejoin`). The timing does not settle it either: the console times put Garrett's first
exception at 1298.8 s, after the rejoin, but the Bug Ledger's `createdUtc` (17:59:26) matches the host's turn start at
1251 s, before it. **Next time:** `MultiplayerHUD` now logs one warning per unnamed pilot (net id, AI flag, hull, domain);
the next test log names it. A candidate fix if it proves to be the spawn gap: mirror `Name` from `NetName` in
`Player.OnNetworkSpawn`, as `PrepareForNewScene` already does on the server. Not made, because the cause is not proven.

## B39-B45 - the four-player session of 2026-10-30 (Yash, Caleb, Shombith, Garrett)

**Seen in.** `net_logs.py show` of `yskha+belac+shombith+gradi-20261030_234256` (8 logs; gradi's first Play has load
reports only). Kyoki = Garrett, RedshirtBrownpants = Caleb, Dragon = Shombith, ys1 = Yash.

**What happened.**
- ThresherTime (host Garrett) ended cleanly; everyone came back to the menu as a client.
- Maelstrom (host Garrett, four humans): after round 1 the cell swap to Skein froze Garrett's machine for one 82.6 s
  frame (B45). Relay dropped him; Caleb and Shombith bounced "Host disconnected" about 13 s in and were offered REJOIN.
  Shombith's press was ignored because his bounce was still running (B42); Caleb's failed "join code not found" because
  the host's allocation was gone but every online row still advertised it (B41). Garrett's own host died with a
  transport failure and Skein ran with one human and three AI, so the shuffle was lost for everyone.
- 00:00-00:04: joins into Kyoki kept failing (B41), each one also leaving the joiner listed in the dead lobby so the
  next join said "already a member" (B40); Caleb, hosting, pressed Spectate and Join and ended his own party twice
  (B43), with a NullReferenceException each time (B44).
- Regatta (host Caleb, four humans) ended cleanly. Back on the menu Garrett froze 39.6 s (B45), Relay dropped him,
  his re-host froze 14.6 s and died, and the drop was ignored inside his own bounce (B42), so he sat in a dead party
  and the replay never formed.
- Throughout: each player showed as online 7-24 s before their menu was up (B39).

**What was fixed (2026-10-31, `claude/intelligent-turing-aw29so`).** The rows above. None of these is proven on two
machines yet; `Docs/UNITY_VERIFICATION_CHECKLIST.md` holds the steps.

**What was not.** The freezes (B45). Every drop in this session followed one on Garrett's machine, so B39-B44 make the
game recover from a drop; they do not stop it. The boot-order decision (start the Relay host after the menu is up, B36)
also stays open.

### B45 investigated (2026-10-31): what the freezes are not, and what the next one will say

Read from Garrett's load reports (`origin/bugledger/gradi:BugLedger/shared/reports/gradi/load/`) and the merged console.

- **82.6 s, Maelstrom cell swap to Skein** (`load_Maelstrom_20261031_000016`). Rails RAIL000-RAIL014 laid in 23-161 ms
  each. RAIL015 (464 prisms, one async clone batch) began at 1.22 s; the frame that froze began at 1.59 s and ended at
  84.18 s. The pool's clone watchdog forces completion only after 4 s of waiting, so it could not have fired 0.4 s in:
  the batch's forced completion did not cause this frame, and neither did the lay's per-prism work (5,104 prisms cost
  0.4 s in total across the whole load). Load Insights pins a frame to whatever span is open, so "Streamed prism lay"
  is where the frame was, not proof of what it spent.
- **6.0 s, Regatta to menu** (`load_Menu_Main_20261031_000906`). The frame came FIRST and the watchdog's "not
  integrated after 4s - forcing WaitForCompletion" warning AFTER it: the long frame used up the watchdog's 4 s. The
  warning is a symptom of a freeze, not its cause. (A 4.3 s frame in the client scene load came 7 s earlier.)
- **39.6 s on the menu, 14.6 s during the re-host.** No load ran. The console is silent from a crystal collect at
  1610 s to the stall at 1652 s; nothing recorded what ran.
- **Ruled out:** the "Unity Remote requirements check failed" (adb) errors on that machine come only at Play start
  (1267 s, 1876 s), never beside a freeze.
- **Not ruled out, and now recorded:** the Editor losing focus or being minimised (all four played in the Editor while
  on a call), memory pressure paging the machine (one host holding the server, a 5,000-prism arena and the Editor), and
  Editor-side work in the frame (asset import, shader or Burst compilation). Every stall is now followed by a
  `stallContext` mark: `focused yes/no; Unity reserved N MB, managed N MB, of N MB RAM; async prism clones waiting N`
  (`FrameStallWatch.DescribeContext`; the pool counts its batches). `net_logs.py show` prints it beside the stall.

**Next:** the next multiplayer test sends the context by itself. If it says `focused no`, the fix is the Editor's
run-in-background behaviour (or testing in a player build); if reserved memory is near the RAM, it is memory; if
clones are waiting and neither of those, a Profiler capture of that swap on that machine (Garrett, Editor, Deep Profile
off) is what decides it. Changing the prism pool or the lay budgets before that is guessing (CLAUDE.md, Debugging
Methodology); that work is Yash's (`EnvironmentPrismPool`) and the perf branch's.

### B45 measured (2026-11-15): the frozen frame is a Single scene load, and it grows with the prisms alive

Editor and MPPM Player 2 in one party on `Ys-bleeding-edge` `3ae828d03b`, one Play of 70 minutes, driven by scripts
(`mp-drive/`: `run_match.sh`, `run_prof.sh`, `run_idle.sh`). Frame times are from `FrameStallWatch` and Load Time
Insights; the split is the editor Profiler's hierarchy of that frame on the host, `ProfilerRecorder`s on Player 2,
and a stopwatch around every `sceneLoaded` / `activeSceneChanged` subscriber.

| Load | Prisms alive when it began (host / guest) | Longest frame, host | Longest frame, guest |
|---|---|---|---|
| Menu to Bloomrush, fresh Play | about 1,500 | 2.1 s | 2.2 s |
| Menu to Bloomrush, right after a return | 9,600 / 8,900 | 2.6 s (3.8 s with the Profiler) | 2.2 s |
| Menu to Switchback, menu idle 16 min | 30,600 / 19,400 | 5.3 s | 4.4 s |
| Menu to Switchback, menu idle 17 min | 64,400 / 48,300 | **13.4 s** (stall 11.8 s) | not recorded; **the guest was dropped** ("Host disconnected", host `clientLeft`, `leaverToAI`) |
| Menu to Switchback, menu idle 21 min | 50,900 / 57,100 | 8.3 s | **11.6 s** (stall 11.3 s, no drop) |
| Bloomrush (90 s) to menu, twice | 71,100 / 65,700 and 68,100 / 67,900 | 9.4 s, **10.4 s** | 9.0 s, **11.1 s** |
| Switchback to menu | 6,700 / 5,500 | 5.0 s | 4.8 s |

**What the frame is.** Every one is the frame in which Unity activates a Single-mode load
(`EarlyUpdate.UpdatePreloading` > `Application.LoadLevelAsync Integrate`): destroy the old scene, collect, wake the
new one, run the `sceneLoaded` handlers. No one step owns it. It is a sum, and each part grows with the number of
prism GameObjects alive at that moment:

- Bloomrush to menu, 10.4 s on the host: destroying the old scene 4.4 s (68,000 prisms: 2.1 s native destroy, 1.9 s
  their `OnDisable`), `GC.Collect` 1.1 s, the rest of the integrate 1.9 s, `sceneLoaded` handlers 0.6 s, the menu's
  first `Start`s 1.1 s and its first UI layout 0.7 s. The menu's own load is about 5 s of it (the Switchback return,
  with 6,700 prisms, is 5.0 s).
- Menu to Switchback after 21 idle minutes, 8.3 s on the host: `sceneLoaded` handlers 2.5 s
  (`UIThemeLive.OnSceneLoaded` 1.96 s, `WorldColorTrace.OnSceneLoaded` 0.35 s, `TouchDragThreshold` 0.19 s; the same
  handlers total 0.27 s on a fresh menu), integrate self time 1.5 s, `GC.Collect` 1.15 s, destroy 0.7 s, the load's
  completion callback 0.6 s, the HUD's first `Start`s 0.8 s. On the guest also
  `InteractivePrismPoolManager.HandleActiveSceneChanged` 1.15 s (a client releases the whole trail in one go; the
  host releases it 100 a frame) and `UIThemeLive` 2.28 s.

**Where the menu's prisms come from.** The menu vessel's trail. `SquirrelPrismPool` (DontDestroyOnLoad) held 2,300
active prisms a few minutes after a return and 24,200 nine minutes later, about 2,500 a minute, with no ceiling;
flora adds 1,000-2,300. So the launch freeze grows by roughly half a second for every minute a player sits on the
menu, and reaches Relay's 10 s after about 20 minutes on this machine. The 17.9 s guest freeze of 2026-11-15 was a
Player 2 that had been in Play for over an hour.

**What it is not.**
- Not focus: the same Bloomrush return froze the guest 9.0 s focused and 11.2 s unfocused, the host 10.0 s focused.
- Not memory and not a leak per match: Unity reserved 3.0-4.4 GB of 32 GB throughout, and a launch right after the
  third match took 2.6 s. It follows the time spent on the menu, not the matches played.
- Not only the freezing player's problem: in the 13.4 s case the HOST froze and the GUEST lost the connection.

**Real or editor-only.** Real: the work is the game's and Unity's, and it scales with a count a build has too. The
editor adds to it (its heap makes the collect about 1.1 s; `UIThemeLive` also repaints prefab assets in memory and
runs only when a colour set other than Photic is worn), so a build should be shorter. No build has been measured.

**Nothing was changed.** No step is both the owner of the frame and small. The levers, by what they would take off:
1. Bound the menu vessel's trail, or drain it behind the launch veil before the load (the cell swap's 12 ms slices,
   `Cell.ReleaseRetiredWorld`). This removes the long-menu launch freeze on both players. A menu / vessel decision.
2. Bloomrush's teardown: drain the prisms in slices behind the return veil before the Single load (lever L14 (b) in
   `Docs/PERFORMANCE_OPTIMIZATION.md` §3.3; its go/no-go, a return frame over 5 s, is now met: 9.4-11.1 s).
3. `UIThemeLive.RepaintAll` on every scene load: eleven `FindObjects` passes, 2.0-2.3 s with 50,000 prisms alive.
4. The menu's own 5 s load frame is left after 1-3; under Relay's limit, but half of it.

**A measuring trap.** The editor Profiler with a 2,000-frame buffer on both players took 30 GB of commit and crashed
both editors. `prof_on.cs` now keeps the default 300 frames, on one player, switched on just before the load and off
after it; `rec_on.cs` / `rec_get.cs` (ProfilerRecorders, the worst frame's markers) cost nothing and run on both.

**Still to confirm:** the same loads in a development build (two machines or two builds on one), and the same on a
second machine, to learn how much of each frame the editor adds.

### B45 in a Maelstrom (2026-11-17): the round no longer lays the arena a second time

A Maelstrom is where B45 costs most: every round is two full arena lays on the host with Relay live (the hub's
preview, then the round, "Prisms reused from the environment pool 0" both times) plus two Single loads, and a host
drop ends the tournament for everyone. Seen: the 82.6 s frame of 2026-10-30, Garrett bounced "Host disconnected"
about 20 s after round one of a Maelstrom on 2026-11-13 (`gradi-20261113_200642`; the host's log was never sent, so
the cause is inferred from timing), and a 72 s host freeze on two Cleave draws in the driven runs of 2026-11-16
(`Docs/Reports/MAELSTROM_MULTIPLAYER_RUNS.md`).

**Change** (`claude/maelstrom-preview-reuse`): lever 2 above, applied to the hub. At the countdown's zero every
machine hands the hub's arena to `EnvironmentPrismPool` in 24 ms slices, after a 0.5 s suction and after waiting for a
preview still being laid (`Cell.RetireWorldIntoPoolForSceneExit`, called through
`MaelstromPreviewHost.ParkArenaForRound`), the host holds the load until its own hand-over finishes (5 s at most,
`MaelstromLobby.ShouldLaunchNow`), and the round re-issues those prisms. One lay a round instead of two, and the hub's 13-15 thousand prisms are no longer destroyed inside the
load's activation frame. Details: `Docs/MaelstromSystem/ARCHITECTURE.md` §1.5.1.

**What it does not do.** It does not find the 72 s frame's cause: no Profiler capture of that frame exists. The hub's
own preview lay is unchanged and is still a full lay with Relay live. The round's world is still destroyed on the way
back to the hub. Reviewed by three independent readers before any run (Cell, launch flow, pool); their findings are
in the code: the world eases away because nothing opaque covers the hub at launch, a preview still building is waited
for, life retires with the world, the drain runs newest first. Held by `MaelstromArenaHandOverTests` (11: the
launch-hold rule and the wires). **Not compiled or run
in Unity**; the checklist entry has the two-player steps and the marks to read.

### B45 on the return to the menu (2026-11-20): the match's world is taken down before the load

Solo online host in the editor (unfocused), Bloomrush for 90 s, return to the menu. `Ys-bleeding-edge`, measured with
ProfilerRecorders on the worst frame and a per-frame log; six returns before and after.

**Before** (two returns): the load's frame was **10.5 s and 9.5 s**. 73,500 prisms were alive at the end: 60,700 are
plant prisms under 493 plants in the match scene, 5,700 the Manta's trail (in its pool, which outlives the scene).
In the 10.5 s frame: destroying the match scene 3.4 s (1.6 s of it `GameObject.Deactivate`), waking the menu about
2.7 s, `GC.Collect` 1.1 s, scene-load handlers 1.1 s (`UIThemeLive.OnSceneLoaded` 0.85 s).

**Change.** On a scene load out of a match, every machine retires each cell's world behind the splash and the host
holds the load for it, 8 s at most (`SceneLoader.DrainSceneForExitAsync`; a guest starts its own at the veil RPC,
`MultiplayerMiniGameControllerBase.ShowReturnToMenuVeil_ClientRpc`). It is the Maelstrom hub's
`Cell.RetireWorldIntoPoolForSceneExit`, with two additions: a world that is plants only is retired too
(`requireEnvironment: false`), and plants are destroyed a whole root at a time (`ReleaseRetiredWorldByRoot`).
Leaving the menu is not drained. A `sceneExitDrain` mark goes in the test log.

**After** (three returns with the by-root drain): the load's frame was **6.4 s, 5.7 s and 6.5 s**, and the scene
destroy is out of it (`Destroy` no longer among the frame's markers). The drain's own frames are 0.5-3 s.

**What it costs.** A destroy during play is dearer than the same destroy inside the unload: about 150 microseconds a
prism against 57. So the 60,700 plant prisms take about 10 s to drain where the unload spent 3.4 s on them, and the
drain is cut short at its 8 s limit (the mark reads `cut short at 8.0s`; what is left dies in the load's frame at the
cheap rate). From the button to the menu is about 17 s where it was about 10.5 s. A lighter match pays in proportion.

**What was tried and dropped.**
- Destroying prism by prism (the hub's way): 13 s for the plants, ending in one 4.1 s frame when the emptied plants
  went, and the load's frame got worse (12.3 s, 11.4 s) because the 6 s limit cut it off half done.
- Small slices: 2,000 prisms' worth a frame left a 7.8 s load frame; 15,000 a 6.4 s one; 30,000 a 5.7 s one.
- Draining the menu on a launch: it held every launch about 5 s for nothing (a launch's frame is 2.1-2.6 s).

**Not found:** why a destroy during play costs nearly three times the unload's. The editor Profiler was switched on
to look at one such frame and the editor crashed (native fault, 21:35); do not profile these frames on this PC.

**Two players (editor + MPPM Player 2, the same evening):** the load's frame was 5.7 s on the host and 4.5 s on the
guest, with 74,000 prisms on each at the end; the drain's frames were 1.4-3.5 s and 0.5-1.8 s. Both reached the menu
still in the party. In a gate race (Breakwater, inside a Maelstrom) the drain found nothing to take and cost 2.1 s:
a course's own prisms are not the cell's plants or environment, so they still die in the load's frame.

**Not measured:** two machines, a build, the hold on a focused editor, and any heavy mode other than Bloomrush.
The second freeze on the menu a minute after a return (6.9-21.9 s, B45 of 2026-11-20) is untouched.

### B45 on the return to the menu, built players (2026-11-22): reproduced with four on one PC

Four development players on one PC (`mp_auto.py --players 4 --extra "-csMpLaunch Bloomrush"`, build of 17:42 from
`de57912782`): party, launch and a running turn were fine. On the host's return to the menu every player froze while
leaving Bloomrush (host 9.0 s, joiners 10.2, 11.0 and 11.4 s; `[Net] The game froze for ... in MinigameBloomrush`),
Relay dropped the three joiners and each bounced to its own solo menu. With two players the host froze 9.3 s and the
party survived. One joiner's load report (return to menu, 46.3 s, worst frame 13.4 s): scene exit drain 9.0 s, streamed
prism lay of the menu's garland (4,259 prisms) 11.7 s, scene load to activation 6.6 s.

**Read with care.** Four development players share one PC, so the times are inflated; the build carries the never-played
flora limb pool (`e2a0bb1783`) and the trail release of this morning, and no older build is left to compare. Not yet
known: which of the drain, the garland lay and the scene activation is the frozen frame. Logs: the run's folder is in
the session scratchpad (`mpauto/m_run4`), not in the repo.

### B45 on a launch from the menu (2026-11-22): the trail goes back to its pools before the load

**Cause.** At a scene exit the host's trail pools handed their prisms back 100 a frame
(`InteractivePrismPoolManager.HandleSceneTransition`), and the load began 0.1 s later, so the load's frame carried
nearly every trail prism still active and the rest trickled back during the next scene. A guest never gets that
event: its pools released the whole trail in one go inside the load's frame (`HandleActiveSceneChanged`, 1.15 s for
57,000 prisms in the measurement of 2026-11-15).

**Change.** The pools hand the trail back on a time budget, 12 ms a frame per pool
(`GenericPoolManager.ReleaseAllActiveBudgetedAsync`), and the host holds the load until they are done, 4 s at most
(`SceneLoader.WaitForTrailReleaseAsync`, `trailReleaseMaxSeconds`; a `trailRelease` mark when it had to wait). A
guest starts the same release when the host's scene load arrives (`MultiplayerSetup.OnSceneEventTrace`). This is not
a trail cap: nothing is removed during play, only the scene exit's own work is moved out of the load's frame.

**Measured** (solo online host in the editor, unfocused, Photic colour set, Bloomrush launch, the menu's time scale
raised to grow the trail; one launch each):

| | Trail prisms / active in all | Load's frame | Menu frames before it | Trail still out 14 s into the match |
|---|---|---|---|---|
| Old rate (about 32 a frame, no wait) | 19,700 / 30,900 | 3.2 s | 1.5 s, 2.0 s | 10,300 |
| New (12 ms a frame, wait up to 4 s) | 19,500 / 25,600 | 1.7 s | 1.2 s, 0.8 s | 0 |

**What this does not show.** One launch each, and the two differ by 5,300 active prisms. The 8-13 s launch frames of
2026-11-15 were NOT reproduced: the trail in these pools stopped near 19,700 prisms here, against 50,000-64,000 then,
and that run wore a colour set other than Photic (`UIThemeLive.RepaintAll`, about 2 s a scene load). A first try with
the new release and no wait, at 50,800 active prisms in all, had a 3.4 s load frame. Not measured: a guest, two
machines, a build, a real 20-minute idle. The 21.9 s freeze on the menu after a return and the 72 s Cleave freeze are
untouched; their cause is still unknown.

**Superseded 2026-12-30:** the 12 ms a frame and the 4 s limit did not hold for a 40-minute menu; see the next section.

### B45 on a launch after a long menu (2026-12-30): the trail is cleared by frame length, not 12 ms a frame

**Seen** (`belac-20261229_172836`, Caleb hosting in his editor, `bleeding-edge` `8c817a6c97`, Skim Race after about 40
minutes in the menu): `trailRelease cut short at 4.0s with 161322 of 171973 left`, then a 9.6 s frame. No guest was
connected by then (`clientLeft 1` 19 s earlier), so nobody was dropped; a guest or Relay would have been at the limit.

**Why the release of 2026-11-22 could not keep up.** It worked 12 ms a frame. Its stopwatch also missed the dear part:
the pool keeps 300 prisms, so nearly all of a long trail is destroyed, and `Destroy` runs at the end of the frame.

**Change.**
- `SceneExitReleasePacer`: one allowance a frame for all trail pools, resized from the length of the frame before so
  that a frame behind the splash lasts about 250 ms. Once the next scene is active, what is left goes at 64 a frame.
- `GenericPoolManager.ReleaseAllActivePacedAsync`: overflow is destroyed directly, not reparented, deactivated and then
  destroyed; newest first; its render entities go in one structural change a slice (`PrismRenderService.DestroyBatch`).
- `trailReleaseMaxSeconds` 4 -> 25. It is a ceiling: a trail that is gone earlier holds nothing.
- A guest starts clearing its own trail when its launch splash goes up (`SceneLoader.LaunchGame`), so it uses the host's
  hold; before, it started when the host's load arrived. Nothing new crosses the wire.
- The `trailRelease` mark now ends with the hold's worst frame.

**What it should do, by arithmetic only.** At the two costs measured for a destroy on 2026-11-20 (57 and 150
microseconds a prism) 171,973 prisms are 10 to 26 s of work, so about 12 to 32 s of hold; the dear end would still be
cut at 25 s with roughly a fifth left. A 20,000-prism trail is 2 to 4 s. Not measured: there was no Unity editor.

**How much of the 9.6 s is prisms.** Not known; no marker in that frame names them. Its markers nest, so they do not
add up: `UpdatePreloading` 7756 ms holds the 6058 ms integrate, and `AwakeFromLoad` 1206 ms and the 1507 ms of first
`Start`s are the new scene's own. That leaves at most about 6.5 s that could grow with the prisms alive, `GC.Collect`
(1166 ms) included. The same machine's return to the menu four minutes later, with 3,319 trail prisms, had a worst load
frame of 1.1 s, but that is a different scene.

**The menu's trail itself is not capped, on purpose** (a design decision: LOCKED, Yash 2026-11-27 and Caleb 2026-11-19).
By code reading the trail that reached 162,627 is most likely FREESTYLE's: on Desktop the lava lamp already waits at
20,000 prisms in the cell (`lavaLampCellPrismBudget`), while freestyle never waits (`freestyleCellPrismBudget` 0). That
session grew from 15,984 prisms at 495 s to 162,627 at 2,378 s, about 4,700 a minute. The options for the owners:

| Option | What the player sees | Effect on the launch |
|---|---|---|
| A. Leave it | Nothing changes | The hold grows with time spent flying, up to 25 s; past that the load's frame grows again |
| B. The freestyle pen waits at a budget (the field exists; 20,000 was tried 21-26 Nov and taken out: the trail stopped for good away from the cell) | The trail stops until something grazes it | At 20,000: a 2 to 4 s hold |
| C. The oldest trail fades once the trail is long | The near trail always lays; the far end of a long flight is lost | At 40,000: a 3 to 8 s hold, and the menu's frame rate stops falling with time |
| D. The oldest trail leaves only out of view or far from the pilot | The same as C, seldom noticed; flying back finds it gone | As C |

### B45 on the menu after a return (2026-11-21): not reproduced on one PC; the next freeze names its work

**Seen** in the two-machine test of 2026-11-20 (`gradi+yskha-20261120_004226`, Garrett hosting, Yash a guest, both on
`bleeding-edge` `99f24a9bb8`, from before the return drain): a second freeze on the menu after a return, on top of the
return's own load frame.
- Garrett (host) 6.9 s, about 10 s after a Regatta return. Yash (guest) 8.2 s, about 11 s after a Brood Rush return.
  Both with an async prism-clone batch waiting, and right after each, `[EnvironmentPrismPool] Async clone batch (163
  prisms) not integrated after 4s - forcing WaitForCompletion`.
- Garrett (host) **21.9 s**, about 62 s after the Brood Rush return, with nothing waiting. Relay dropped him and the
  party ended. Nothing in either log says what that frame did.

**Not reproduced** (2026-11-21, `Ys-bleeding-edge` `923711842b`, editor + MPPM Player 2 on one PC, every slow frame
logged for 100 s after the return, no probe running in that window):
- solo, Bloomrush (73,000 prisms) and back: nothing over 0.4 s once the load frame and the menu's first seconds were
  past;
- two players, Brood Rush and back: the menu's arena (the Garland, about 4,300 prisms) was laid within 5 s of arriving
  in frames of 0.4-1.0 s, then nothing over 0.4 s for 80 s on either player; no clone-batch warning;
- the same with the return drain switched off on both players (the code path of 2026-11-20): the same.

**What the evidence says, and what it does not.**
- The clone-batch warning is logged AFTER each of the two shorter freezes, not before (the stall mark comes first), so
  the forced `WaitForCompletion` was not the frozen frame: the frame froze with a batch waiting, and the watchdog,
  past its 4 s, fired as soon as the frame ended.
- The batch is the menu's Garland being laid. `Cell.DeferredEnvironmentBuild` waits for the local player (up to 12 s)
  before it builds on the menu. On one PC that is under a second; on two machines over the internet it can be the
  10-11 s the freezes came at. A lead, not a finding: what made those frames seconds long is not known.
- The 21.9 s frame had no clone waiting: its cause is not known.

**Added** so the next freeze names itself: a `stallFrame` mark one frame after every `stall`, with the engine work
the frozen frame was made of (`StallFrameMarkers`: about 120 profiler-marker recorders, started the first time the
game is online, read only around a stall; never the editor Profiler window). Measured on a return's load frame:
`PlayerLoop 5076 ms; EarlyUpdate.UpdatePreloading 2959 ms; Loading.UpdatePreloading 2959 ms; Application.Integrate
Assets in Background 2959 ms; Application.LoadLevelAsync Integrate 2737 ms; EarlyUpdate.ScriptRunDelayedStartupFrame
1291 ms; Loading.AwakeFromLoad 932 ms; GC.Collect 806 ms`. A release player has no recorders and says so.

**Also fixed:** `FrameStallWatchTests` left the stall record switched off ("offline") for the next Play in the same
editor (the tests restored a provider that always answered false). It now restores the real check.

**Next:** the next two-machine test. A freeze on the menu then carries its `stallFrame` line in `net_logs.py show`.

## B48 - a reaped party session rebuilt in place leaves the pilot unpaired, and the next match seats them on the wrong domain (2026-11-07)

**Seen.** Yash, solo in the editor, opened Thresher Time and placed himself on Jade with AIs on Ruby and Gold
(`launch_preferences.data` recorded exactly that: Domain 1, AIDomains [2, 4], DomainCount 3). In the match the
scoreboard showed two columns: Gold with him and an AI, and Ruby with the other AI. No Jade column. Seconds before
the launch the editor log reads, in order:

1. `[HostConnectionService] The presence lobby removed us or was deleted - rejoining at once`
2. `[HostConnectionService] Party session gone server-side (SessionException): Player is not part of an active lobby. - auto-recovering to solo session.`
3. `[FLOW-5] [ServerVesselInit] FindUnprocessedPlayerByOwnerClientId(0) returned NULL`
4. `[AppState] Invalid transition: None → LoadingGame`, then the Thresher Time load.

**Root cause.** `HostConnectionService.HandleDefiniteSessionGoneAsync` cleared the dead session and called
`EnsurePartySessionAsync`, which shuts the NetworkManager down and starts a new host IN PLACE, on the live Menu_Main
with the old `gameData`. The leave path and the failed-join bounce were rewritten long ago (B3.b, the "architectural
fix" above) to tear down first and reload Menu_Main BEFORE the solo session, precisely so the scene's
`ServerPlayerVesselInitializer` catches the new host Player exactly once. The session-gone recovery never got that
rewrite. So the spawner found no unprocessed Player for owner 0 (line 3), nothing paired the pilot, and the menu
launched a match from a lobby whose local player and roster were the dead session's. The match spawner itself is
right (a Jade human is always in the active set, and the placed AIs keep their domains). What the scoreboard drew is
what that unpaired state hands it: `MultiplayerHUD` draws `gameData.LocalPlayer`'s domain first and groups by
`Player.Domain`. Which of the two was wrong on that machine (the human's `Player.Domain`, or `LocalPlayer` pointing at
the Gold AI that shares the host's client id) the log cannot say, because the launch channels are off by default.
The fix removes the unpaired state both come from.

**Fix.** `HandleDefiniteSessionGoneAsync` now calls `PartyInviteController.RecoverFromSessionGoneAsync`, which runs
`RecoverFromFailedTransitionAsync`: destroy the player and vessel, reset the runtime data, leave, shut down, reload
Menu_Main, then create the solo session. It is silent for a solo player, lands on Home (`MenuReturnCard.Clear`), and
stands down when a join or leave is already running (that transition makes its own session). The
host-connection-lost notice for a real party is raised AFTER the recovery, so the reloaded menu's listeners get it.
In place is kept only for a scene with no `PartyInviteController`.

**Not verified.** No editor compile result and no repro run: a session can only be reaped by UGS itself. Repro for
the owner (live UGS): `Docs/UNITY_VERIFICATION_CHECKLIST.md`, "B48".

## B50 - a rejoiner lands on READY in a running match and waits for good (2026-11-10)

**Seen.** Yash dropped out of a party match and rejoined it (MatchRejoin, Docs/MENU_REDESIGN_B.md section 103). They
came back to their old seat, but with the READY button up. Pressing it showed "Waiting for others..." and nothing else
happened: the others were already racing and had no Ready button to press. (B50, not B49: `claude/mp-plan-p0` uses
B48-B49 for the invite fixes, and this branch's B48 is a different bug.)

**Root cause.** The rejoining client loads the game scene from scratch, after the countdown's
`OnCountdownTimerEnded_ClientRpc` (SetPlayersActive + `GameDataSO.StartTurn`) has gone out to everybody else, so on
that machine `IsTurnRunning` stays false. `ServerPlayerVesselInitializer.TryReclaimSeat` handed the seat back with
`SeatReclaimed_ClientRpc(playerNetId)` and nothing about the match. The claim's "a match already under way: unpause
input" branch read `gameData.IsTurnRunning`, which could never be true there. `MiniGameHUD.HandleClientReady` then did
what it does for a new match: intro cinematic, then `ToggleReadyButton(true)`. The press went to
`OnReadyClicked_ServerRpc`; the ready set had been cleared when the countdown started, so `EvaluateReadyGate` read
1/N for the rest of the match (and, had it ever filled, would have started a second countdown for pilots mid-race).

**Fix.**
- `TryReclaimSeat` sends the turn state with the seat: running or not, seconds since the turn started, and
  `RoundsPlayed` / `TurnsTakenThisRound`.
- `ClientPlayerVesselInitializer`: after the claim, raise ClientReady (the HUD clears its score and cards first thing)
  and then, if the turn is running, join it: the counters, `SetPlayersActive`, the new `GameDataSO.JoinRunningTurn`
  (IsTurnRunning, `TurnStartTime` set back by the elapsed seconds, the flight clock from now, the turn-started event;
  no stat zeroing, the scores carried on through the drop), and input unpaused. Net log mark `rejoinedRunningTurn`.
- `MiniGameHUD`: when the turn is already running after the connecting panel, no intro (not even prepared) and no
  READY; the vessel HUD and the score show.
- `MultiplayerDomainGamesController.OnReadyClicked_ServerRpc` ignores a press while the turn runs (warning, no toast),
  and `EvaluateReadyGate` returns while it runs, so a stale button can never start a second countdown.

**Not covered.** A mode's own per-pilot state that is not replicated (a race's gate progress, a local timer started on
turn start) starts from the rejoin on that machine; each mode's rejoin is worth a look. A rejoin during the countdown
itself still shows READY, as before; the countdown's end reaches the rejoiner and starts the turn there.

**Verified.** Assembly-CSharp and Assembly-CSharp-Editor compiled with the editor's Roslyn and today's response files
(0 errors); `check_console_logging.py` and `check_conditional_compilation.py` pass. Not run: the EditMode tests
(`GameDataSOTests.JoinRunningTurn_*`, 3 new) and a two-player rejoin: `Docs/UNITY_VERIFICATION_CHECKLIST.md`, "B50".

**Run 2026-11-15** (editor + MPPM Player 2, Switchback, `4b414df525`). `GameDataSOTests` 41/41 in the real editor. The
rejoin held: host `clientLeft` -> `leaverToAI` -> `clientApproved 2 rejoin` -> `seatReclaimed`; Player 2
`rejoinedRunningTurn 344.8s in`, flying with no intro and no READY, stats intact, one `readyGate` press on the host for
the whole match. Stays 🟡: input by hand, the match's end and a multi-turn mode (does the rejoiner get READY for the
next turn?) are not checked; the checklist entry has the detail.

### B45 on the return to the menu, Release builds (2026-12-01): four players stay together

The four-player failure of 2026-11-22 above was measured on the editor-made build in `Builds/Windows64`. Until
`56b9ada61e` (2026-11-27) a development build made without `-il2cppRelease` was compiled IL2CPP **Debug**
(`GameAssembly.dll` 1.26 GB against 511 MB), and a Debug player runs the menu at 8-19 s a frame: the bisect of
2026-11-27 passed every commit from `4cc6f120c6` to `1e790e7f` as a Release build and failed the Debug build of the
same commit. Whether the 22 Nov build was Debug was not checked at the time (its files are gone); the note of that day
records "the built player is about four times slower than the editor, not explained".

Re-run with four built **Release** players on one PC, Bloomrush match then return
(`mp_auto.py run --players 4 --extra "-csMpLaunch Bloomrush -csMpPartyLog -timestamps"`):

| Build | Result | Host: return pressed to back on the menu | Frames of 3 s or more |
|---|---|---|---|
| Ys-bleeding-edge `5c5affcecf` (`win_lavays1127`), run b | PASS, party together 20 s after the return | 3.6 s | none, any player |
| Ys-bleeding-edge `5c5affcecf`, run c | PASS | 5.7 s | none |
| bleeding-edge `1d24d23c13` (`win_lavabe1127`) | PASS | 5.6 s | none |
| Ys-bleeding-edge `5c5affcecf`, run a | FAIL before the match: B51, the joiners never finished joining | - | none |

So on a Release build the return no longer drops anyone on this PC, and the two branches behave the same. The only
"Host disconnected" in these logs is the host quitting after its own PASS. **Read with care:** one PC, a 10 s turn, so
few prisms are alive at the return, and B45's other half (the frame grows with the prisms alive; Garrett's 82.6 s
frame in a Maelstrom swap) is not exercised by this run. B45 and B36 stay open until a long match on two or more
machines returns cleanly.

### B45 in Cleave (2026-12-02): a 9.4 s frame in script Update on the editor host, not reproduced with AI alone

**What happened.** Caleb's editor host (bleeding-edge `9df939b50c`, Release code) froze **9.4 s** in Cleave I4 at
about 23:22 UTC on 2026-12-01, with Yash's editor as the guest. The record says `PlayerLoop 9499 ms;
Update.ScriptRunBehaviourUpdate 9340 ms`. Lining the record's clock up with the console's (they differ by 14.87 s, the
same on both stall marks), the frame began about 7.3 s after the ready gate passed, so about 3.3 s into the turn, not
at the countdown's end. Earlier, during the same scene's load, the host spent **3.8 s** in
`FixedUpdate.PhysicsFixedUpdate`. The guest froze in neither (no stall in its record), so both are host-side.

**What a one-PC rerun showed** (2026-12-02, batchmode editor, `ModeSmokeLauncher`, Cleave I4, x1, 4 Legendary AI
seats, offline host, `-nographics`, non-deep Profiler with a probe dumping every frame over 300 ms; records in
`B:\CosmicShoreBuild\runs\cleave_freeze_1202\`): the match ran to a winner in 89 game seconds with **no frame over
0.55 s** after the scene finished loading and no physics stall. The heaviest gameplay frame was the countdown's end,
547 ms: the DOTween callback that runs `CleaveController.OnCountdownTimerEnded` (lances laid, 307 `Instantiate`,
288 ms self) and the AI sword hand. `SwordfishSwordAutopilot.Update` costs 45-55 ms a frame across 4 AIs (its
`QuerySphere` falls back to `PrismSpatialIndex.LinearScan` and its loop walks most of the arena), host only, every
frame of the match. Neither explains 9 s.

**So:** an AI-only host does not freeze. What the online test had and the rerun did not is two humans, one of them a
remote vessel on the host. Not run: an online two-machine Cleave with the Profiler, which this PC cannot afford beside
the editor (the first rerun with graphics ran out of commit memory on the scene load).

**What the next freeze will say.** The stall mark could only name the player-loop phase. In the editor, every online
session now also records each script's `Update()`, `FixedUpdate()`, `LateUpdate()`, `Start()` and trigger-callback
markers (`StallFrameMarkers.IncludeScriptMarkers`, previously only the automatic multiplayer run), and tops the set up
3 s after each scene opens (`StallFrameMarkers.Rescan`), so the next Cleave freeze on a tester's editor names its
script. Built players are unchanged.

### B45 in Tollway (2026-12-22): two frames of 82.5 s and 142.2 s in the GPU read-back, while the editor filmed the match

**What happened.** Soncub's editor (`owner`, bleeding-edge `064af1c440`, test `owner-20261222_040543`, hosting alone
with AI) froze twice in MinigameTollway, **82.5 s** and **142.2 s**, and Relay dropped the session both times
(`relayDrop after a 82.5 s freeze 0.3 s earlier`, `player timed out due to inactivity`, `Bouncing to solo menu:
Connection lost`). Both marks say the same thing and nothing else: `PlayerLoop 82593 ms;
EarlyUpdate.UpdateAsyncReadbackManager 82359 ms` and `PlayerLoop 142261 ms; EarlyUpdate.UpdateAsyncReadbackManager
142126 ms`. That is the engine step that finishes asynchronous GPU read-backs; no earlier B45 frame named it. Every
other freeze of that session is a scene load of 3.2-6.9 s (`Application.LoadLevelAsync Integrate`), under the 9 s that
drops Relay. The machine was focused, memory flat (8.4-8.6 GB reserved of 32 GB), no async prism clones waiting.

**What was reading the GPU back.** No script under `Assets/_Scripts` calls `AsyncGPUReadback`. Unity Recorder does, on
every frame it films, and from 2026-12-16 (`5eb0b744d4c`, "record a real MP4 while you play in the editor") to
2026-12-23 **every** editor filmed **every** match: `ReplayLiveRecorder` started Recorder on
`ReplayService.RecordingStarted` with `recordVideoWhilePlaying` defaulting to true. In this log the console line
`[Replay] recording Tollway` is that moment, and the two freezes began **10.7 s** and **15.0 s** after it. Tollway
was already limited by the GPU on that machine: the diagnostics captures taken just before read 71.0 and 86.6 ms a
frame on the main thread, 56.5 and 47 ms of it `GfxDeviceD3D12.WaitForLastPresentation.WaitForGPU`.

**The lengths.** 82.5 s and 142.2 s are 22.5 s and 22.2 s plus one and two minutes: the wait looks like a 60 s
timeout hit once, then twice. Garrett's first B45 frame (2026-10-30, a Maelstrom cell swap to Skein, "outside anything
the game measures") was **82.6 s**. That one predates the live film, so it is not the same reader; whether it is the
same engine wait is not known.

**Not proven.** No capture of the frozen frames exists (the Tollway captures of that session were not pushed), and
it was not reproduced: this needs a GPU. What stands is the marker, the only read-back user in the editor's Play
path, and the timing against the film's start.

**What already changed (2026-12-23, `e44d1386bb6`).** A match is filmed live only on an editor with the upload server
and key set, and not on a built-in GPU (`ReplayLiveRecorder.RecordsLive`). An editor that was never set up no longer
films at all, which removes this for most testers. A set-up editor with its own GPU still films.

**Fix (2026-12-28, `claude/awesome-edison-92t0hw`; ref-compiled, not compiled in Unity, not played).**
- `LiveVideoFrameFloor` (new, `Editor/ReplayUploads/`): while a match is filmed, the frame rate is averaged over 3 s
  windows after a 2 s grace; a window under the floor stands the film down. `ReplayLiveRecorder.StandDown` stops
  Recorder, throws the part away and reports it, so the replay has no video and is rendered after Play like any replay
  that was not filmed. A paused editor is not a slow match. At Tollway's 13 fps the film stops 5 s in; the freezes came
  at 11 and 15 s.
- The floor is `ReplayUploaderSettings.LiveVideoMinFps` (20, 0 = never stop), on the Replay Uploader window as "Stop
  live video under (fps)".
- Every stall's `stallContext` now ends `match video filming yes|no` (`FrameStallWatch.VideoCaptureRunning`, set by
  the recorder), so the next frame in `UpdateAsyncReadbackManager` proves or clears the film.
- Held by four tests in `ReplayUploaderAutoRenderTests` (a slow match stops before the freeze, a match that holds its
  frame rate keeps its film, one slow frame and the load decide nothing, a floor of 0 and a pause) and one in
  `FrameStallWatchTests`.

**Hand test.** A set-up editor (server and key), "Record video while I play" on, a match that runs under 20 fps
(Tollway at intensity 3 with eight AI on a slow GPU, or the floor raised to 60): within about 5 s the Replay Uploader
says "live video stopped", no part is left in `Recordings/Videos`, and the replay is rendered after Play. A match
above the floor keeps its film. To prove the cause: the same slow match with the floor at 0; a freeze in
`UpdateAsyncReadbackManager` whose `stallContext` says `match video filming yes` settles it.

### B45 on the return from Skim Race (2026-12-28): 11.8 s in one script LateUpdate, and why the record could not name it

**What happened.** Garrett's editor host (`7ebae61754b`, net record `net_20261228_203052_main`) froze **11.8 s** on the
return to the menu and both guests left. The mark: `PlayerLoop 11836 ms; PreLateUpdate.ScriptRunBehaviourLateUpdate
11761 ms`. The same shape twice more, so it is not one machine:

| Return | Exit drain | Then | LateUpdate frame |
|---|---|---|---|
| Garrett, 28 Dec, 1st | 2211 destroyed, 1548 parked | +0.3 s | 5.0 s |
| Garrett, 28 Dec, 2nd | 319 destroyed, 2822 parked | - | none of 3 s |
| Garrett, 28 Dec, last | 370 destroyed, 2822 parked | +0.5 s | **11.8 s** |
| Bidipta, 29 Dec (`net_20261229_172122_main`) | 2265 destroyed, 1548 parked | about 0 s | 3.0 s |

The length does not follow the prisms destroyed or parked: the same 2822 parked gave no freeze and the longest one.

**Why no script was named.** Garrett's build had the 2 Dec change. Its test asked for a marker name ending in
`.LateUpdate()`; Unity's names end in ` [Invoke]` (`Assembly-CSharp.dll!CosmicShore.Gameplay::CrystalRaceRing.LateUpdate()
[Invoke]`: all 31 distinct Update-family names in one shared Skim Race capture, none without it). It never matched.

**A lead, not a finding.** `SceneLoader` starts the menu's asynchronous load as soon as the drain and the trail release
finish, which is where all three freezes begin. A script that then loads an asset synchronously, or completes a job
while the workers are busy loading, would stand still for a time that depends on the load and not on the prisms.
Nothing recorded shows either; no such call was found in the LateUpdates that captures show running in Skim Race.

**What the next freeze says** (`StallFrameMarkers`, 2026-12-30):
- Unity's callback markers, matched by their real names and printed as `CrystalRaceRing.LateUpdate()`. Whether Unity
  offers these to recorders at all is undocumented and unchecked.
- So also every `ProfilerMarker` of our own, by its category. These do record on Garrett's editor (935 of 935 frames in
  his diag of 28 Dec). Fifteen shared scripts without one got one: the camera, flora pump, race ring, fauna sync, limb
  driver, vessel animation, scene cover, settings, third eye, pilot, occlusion and vision shading `LateUpdate`s, and the
  theme, voyage board and input `Update`s.
- What the main thread waited in: `JobHandle.Complete`, `Loading.ReadObject`, `Mono.JIT` and the like.
- `no script marker named most of it (recording ...)` when the recorders missed it.
- A `stallMarkers` mark after a scene opens counts what is being recorded, so a gap shows without a freeze.

**Still unnamed:** a script outside those groups if Unity does not list its callbacks, and a class that first runs in
the frozen frame itself. **The freeze is not fixed.**

### B45 in the Toy Box (2026-12-28): previewing Volvox loaded nearly every creature in one frame (2026-12-30, fixed in code, not compiled in Unity, not played)

**Seen in:** `gradi-20261228_215328` (Garrett, editor, `bleeding-edge` `7ebae61754b`, hosting alone, Debug code
optimization). A variant tile is pressed at 49.3 s; `stall 16.5s in Menu_Main` ends at 65.9 s, `stallFrame
Update.ScriptRunBehaviourUpdate 16462 ms; Loading.AwakeFromLoad 9873 ms`; `Cell swap -> Volvox` at 68.3 s.

**Cause (likely; the link to Volvox is inferred).** Not the page: its rows are drawn from the catalog and load nothing. A
PRESS on a world's tile builds its preview at once (`ToyConfigureModal.Select` > `CellSelectorToy.BuildShellPreview` >
`Cell.ConfigAt` > `Resources.Load`), and that loads the world with everything it references. Volvox's colony names
`Shapeshifter Shapes.asset`, which held 2,028 creature configs by reference. Counted by following references from the
files, against what `Menu_Main` already holds:

| World picked | Before | After |
|---|---|---|
| Volvox | 29,742 files, 2,279 MB | 112 files, 14 MB |
| the other 566 worlds of the menu's list | at most 587 files, 49 MB | unchanged |

Six worlds reached that asset (Shapeshifter, Showcase, Kraken, Moth Court, Siphonophore, Volvox). That the frozen press
was on Volvox is read from the swap: its load report has a worst frame of 0.47 s, so Volvox was already in memory, and no
other stall was recorded. The 6.6 s outside `AwakeFromLoad` is most likely the reading of the same files; no marker says so.

**Not the cause:** the diagnostics capture. `PerfAutoCapture` starts it after a slow spell, and it logged its start at
65.8 s, as the frame ended.

**A built player** follows the same references, so it had the same load; how long it took there was never measured.

**Fix.** The species are named by key (`Species.ElementKeys`, Docs/ON_DEMAND_ASSETS.md) and one is loaded when a
shapeshifter becomes it. `ShapeshifterFixer` asked for the species every frame; it now asks `IsConvertible`, which loads
nothing. The preview, the worlds and what a shapeshifter can become are unchanged.

**The lobby loss at 193.2 s: possible, not proven.** The service removes a player 120 s after it marks them disconnected
(B65), and a frozen editor can be marked so (B66). The removal was noticed 127 s after the freeze ended, from both lobbies
at once, which fits. But no `lobbySocketLost` or `relayDrop` was recorded, so nothing shows a connection died in the freeze.

**Held by:** `ShapeshifterTests.TheShapesLoadNoSpeciesUntilOneIsMade` and `AskingWhetherThereIsASpeciesAgreesWithTheSpecies`
(not run), `author_shapeshifter_cell.py --check`, `on_demand.py --check`.

## B51 - three simultaneous joins hang in `JoiningParty` for good (2026-12-01)

Run a of the table above. Timeline (UTC, 2026-11-30): all four players created their solo party at 19:43:21-35, three
of them after one or two `request_rate_limited` answers to `party:create`. The three joiners pressed Join at
19:43:37.756, .767 and .792. Each shut its NetworkManager down, left its own session by 19:43:38.9 and called
`HostConnectionService.JoinPartyDirectAsync` -> `PartySessionService.JoinByIdAsync`. The host logged
`Member joined` for all three at 19:43:39.4-41.4, so the lobby join reached UGS. No joiner ever logged
`Joined party session`: the await never came back, with no exception and no retry, until the harness's 360 s limit.
The host logged one `Curl error 28: Operation timed out after 10000 milliseconds` at 19:43:53. The next run,
7 minutes later with the same build and the same simultaneous presses, joined in 5.6 s.

Not known: which step inside the SDK's join stayed pending (the Relay join or the Netcode client start), and whether
the rate limiting a few seconds earlier matters. What is certain is the missing limit: a pilot in this state sees a
join that never ends and never fails. Logs: session scratchpad `mp/r1201/ys4_a` (not in the repo).

**Time limit added 2026-12-01.** `UgsRequestPolicy.WithDeadlineAsync` runs one call under a limit, and
`PartySessionService.JoinByIdAsync` puts the SDK's join inside it (`UgsRequestPolicySettings.joinTimeoutSeconds`, 30 s
by default, on `HostConnectionDataSO`; 0 switches it off). Every join goes through that method: the direct Join, the
invite accept and a spectate. At the limit:
- the join fails with `UgsCallTimedOutException`, classified Fatal so the policy does not retry it (a second join would
  run beside the one still pending in the SDK);
- `StaleLobbyMembership` removes the pilot from the lobby the SDK did join, as after any failed join;
- `PartyInviteController` bounces to the solo menu with the authored `joinFailedToast` (the same sentence the
  never-connected and never-ready bounces showed from five string literals, now one field);
- if the SDK's join answers later after all, the session nobody holds is left (`LeaveLateJoin`).

Proof so far: `UgsRequestPolicyTests` 82 of 82 in the open editor (8 new `Deadline_*` tests: answer at once, answer in
time, no answer, late result, late failure, no limit, not retried, the default), and 185 of 186 across eleven party
fixtures; the one failure, `PresencePushTests.Update_PollsOnlyOnTheSafetyTick_InAnyScene`, is in presence polling,
which this change does not touch, and is not explained. **Not proven:** the limit firing in a real hung join. The
hang came once in four runs and cannot be made on demand, and no player build carries the change yet. Why the SDK's
join stays pending is still not known. Stays 🟡 until a built four-player run shows either no hang or the bounce.

## B52 - editor host + built guest: the guest never gets the scene's network objects (2026-11-22; root-caused 2026-12-20, fixed 2026-12-01, not retested)

Seen every time the editor hosts and a built player joins and a match launches: 22 Nov (`b45guest2/3`), 26 Nov
(`ed1126b/c/d`) and 27 Nov with a Release guest built from the editor's own commit (`5c5affcecf`, `ed1127r`). The
guest logs `[Netcode] NetworkPrefab hash was not found! In-Scene placed NetworkObject soft synchronization failure!`
twice at the scene load (the host receives the same line from client 1), then `[Deferred OnSpawn]` timeouts for
messages addressed to objects 6, 7 and 12. On 26 Nov the guest also logged size mismatches (64/58 and 137/121).
The party, the launch, the return to the menu and a second Play all work on the host's side.

Ruled out: a Debug-compiled guest (the Release guest does the same), a commit mismatch, and the `GlobalObjectIdHash`
values of the scene file (they match the scene, 26 Nov). Never seen between two built players (the four-player runs
above log 0 such lines) or between the editor and an MPPM virtual player. Not known: which two in-scene objects,
and why the editor's hash for them differs from the player's. It blocks only editor + exe testing, which is how a
session checks a multiplayer change without two builds.

**Root cause (found 2026-12-20, by reading the scenes as they were on 27 Nov).** The two objects are every match
scene's in-scene NetworkObjects, `Game` and `Cell`. Netcode keys them on `GlobalObjectIdHash`, which
`NetworkObject.OnValidate` derives from the scene's GUID and the object's file id
(`"GlobalObjectId_V1-2-<scene guid>-<file id>-0".Hash32()`, Netcode 2.13.3) but recomputes only outside Play; a build
reads the value committed in the scene file. The mode scenes are CLONED from a donor scene on disk
(`arcade_mode_lib.committed_scene`), so they carried the donor's values: on `bleeding-edge` of 27 Nov (`a180769f19`),
154 of the 183 in-scene NetworkObjects in the 95 build scenes held a hash that was not their own, dozens of scenes
sharing the same pair (`832162383` for `Game`, `1184899663` for `Cell`). An editor and a build then computed
different keys for those two objects, which is exactly the two `NetworkPrefab hash was not found` lines per launch,
and the guest never received `Game` and `Cell`. Two builds read the same committed values and agree; an MPPM virtual
player shares the editor's project and agrees too. Both match what was seen.

**Already fixed, but never recorded here.** On 2026-12-01 the committed hashes were rewritten to each scene's own and
the generators were changed to stamp them (`ff3062afe2`, `arcade_mode_lib.own_scene_hashes`), and
`Tools/Build/check_network_prefab_hashes.py` learned to flag a stale scene hash. On today's `bleeding-edge`, 188 of 188
in-scene NetworkObjects in 97 scenes hold their own hash.

**Guard (2026-12-20, `claude/awesome-edison-92t0hw`).** That check ran only inside the generators, so a scene copied by
hand, or by a generator that does not use `arcade_mode_lib`, would have brought B52 back silently. It is now a ship gate
(`network_prefab_hashes` and its self-test in `Tools/Build/ship_gates.py`, about 0.5 s); a planted stale hash in
`MinigameBreakwater.unity` fails it with the scene and object named. It is not in CI's static validation (that would
change a workflow under `.github/`, which needs a code owner).

**Hand test.** The editor hosts, a built player of the same commit joins, a match launches: the guest logs no
`NetworkPrefab hash was not found` and no `[Deferred OnSpawn]` timeout, and gets `Game` and `Cell` (its HUD and the
cell's world appear).

## B53 - the host's `[Deferred OnSpawn]` timeout at every scene change (2026-12-03, fixed, not played)

**Seen in:** `belac+yskha-20261201_224501` (2026-12-02; Caleb hosting in his editor, Yash the guest in his, both on
`bleeding-edge` `9df939b50c`). The host logged 16 of these, each 10.0-10.9 s after a LoadInsights "Recording load"
(a launch, a return to the menu, a Maelstrom hub launch), and none after the guest had left:
`[Netcode] [Deferred OnSpawn] Messages were received for a trigger of type NetworkVariableDeltaMessage associated with
id (7), but the NetworkObject was not received within the timeout period 10 second(s).` (13 of them
`NetworkVariableDeltaMessage`, 3 `NetworkTransformMessage`). Also seen on 2026-12-01.

**Symptom:** a warning on the host once per scene change while a guest is in the party. Nothing visible breaks.

**Root cause:** a guest owns its vessel and writes to it every network tick: the owner-write variables
(`VesselController.n_Speed`, `n_Course`, `n_BlockRotation`, `InputStatus`, `R_VesselActionHandler`) and the
owner-authoritative `ClientNetworkTransform`. At a scene change the host despawned every vessel at once
(`SceneLoader.ClearPlayerVesselReferences`, first thing in `LoadSceneAsync`; the same in the Play Again reload,
`MultiplayerMiniGameControllerBase.ExecuteSceneReloadReplay`). The guest kept writing until that despawn reached it,
so what it sent in the last round trip reached a host that no longer had the object. Netcode cannot tell "already
despawned" from "not spawned yet": it parks such messages as early arrivals (`DeferredMessageManager`) and, after
`NetworkConfig.SpawnTimeout` (10 s), drops them with this warning. NGO 2.13.3's own source names the race
(`NetworkVariableDeltaMessage.Handle`, "When a client-spawned NetworkObject is despawned by the owner client, the
owner client will still get messages for deltas"). Only messages FROM a guest (the host never receives its own),
only for objects the host had just despawned, and the warning's ids are low recycled ids: the guest's vessel.

**Not B52.** B52's `[Deferred OnSpawn]` timeouts are on the GUEST, for host messages to in-scene objects whose soft
synchronization failed (`NetworkPrefab hash was not found!`), and only with an editor host and a built guest. B53 is
on the host, for the guest's own vessel, between two editors; no hash error is logged. Different direction and cause.

**Fix (`SceneExitDespawn`, `Assets/_Scripts/Controller/Multiplayer/`):** the write is taken away before the object.
At the scene exit the host first takes each guest-owned vessel back (`ChangeOwnership` to the server, the hand-over
the leaver-to-AI path already uses), and despawns it only after twice the guest's round trip plus 0.2 s (0.3 s at
least, 2 s at most; the transport's `GetCurrentRtt`). A write that lands in that window finds the object still
spawned and owned by the server, and Netcode drops it there without a log (a variable write without permission is
logged only at `LogLevel.Developer`; a transform update from a former owner is ignored). Vessels the host owns (its
own, the AI's) have no remote writer and go at once, as before. `SceneLoader.LoadSceneAsync` awaits the despawn
before the load, alongside the splash cover, the scene exit drain and the trail release it already waits for, so
the wait adds at most what is left of it (measured as "Guest vessels' last writes landing before their despawn" in
the load report). No wire change: no protocol bump.

**What it does not cover:** a guest whose frame is frozen for longer than the wait at the very moment the hand-over
reaches it sends its last writes after the frame ends, possibly after the despawn: one warning, as before. The other
despawns of a guest-owned object outside a scene change (none were seen) still despawn at once.

**Held by:** `SceneExitDespawnTests` (11): a guest-owned vessel is taken back and a host- or AI-owned one is not; the
wait covers the last write in flight for round trips 0-0.85 s; its bounds; and both scene-exit despawns go through
`SceneExitDespawn` (fails on the old source, negative control run 2026-12-03).

**Hand test:** two machines (or two editors), host + guest, three launches and three returns to the menu, and one
Play Again. Expect: the host's log has no `[Deferred OnSpawn]` line; the load report of each launch has the
"Guest vessels' last writes landing" wait (about 0.3-1 s); the guest flies normally until the splash.
## B54 - a read of ours in the same second as one of the SDK's own lobby reads (2026-12-03, fixed, not played; B31 family)

**Seen in:** `belac+yskha-20261201_224501` (2026-12-02; Caleb hosting, Yash the guest, both on `bleeding-edge`
`9df939b50c`). Host, +2070.9 s: `[HostConnectionService] Party session refresh rate-limited - backing off`, 10.4 s
after the guest left (`clientLeft 1` at +2060.5 s); the host backed off and the next read went through. The guest's
record also counts one (`rateLimited 1`). One each in 75 minutes; the B31 pacing otherwise held (922 and 605 reads).

**Symptom:** one refused party read; the host backs off 3 s. Nothing visible, but each one is a read that did not
happen, and four players make four times the reads.

**Root cause:** `LobbyReadPacer` spaces every lobby GET of OURS and, since 2026-12-01, the read the SDK makes inside a
session create or join. Two reads of the Sessions SDK (2.3.3) still went out beside it, on the same one-GET-a-second
budget per player:
1. `SessionManager.RegisterSession` schedules `session.RefreshAsync()` **2 s after** every create or join returns.
   The pacer released the slot 1.05 s after the call, so a read of ours from 1.05 s to 3 s after it shared that
   second.
2. A pushed change whose version is not the next one makes the SDK read the lobby before it applies the change
   (`LobbyChannel`), at any time, for every session we hold.

The host made no create or join near +2070.9 s, so its 429 was case 2: the guest was re-hosting then (its own Relay
host came up at +2070.6 s, `party HostingParty->InParty` at +2071.9 s) and republished its presence, which reached the
host as pushes to the presence lobby. Which SDK read it was is not in the log (the reads are on a verbose channel); a
refused read's warning now names how long ago the SDK last did something that reads a lobby.

**Fix:**
- a create or join that returns a session reserves the read slot for the SDK's refresh 2 s later
  (`SDK_REFRESH_AFTER_CALL_SECONDS`): our next read goes no sooner than 3.05 s after the call (a refused call
  registers nothing, so it keeps 1.05 s);
- every `ISession.Changed` of the presence lobby (`PresencePushChannel`) and the party session
  (`PartySessionService`) claims the slot (`LobbyReadPacer.NoteSdkSessionChanged`): the SDK's re-read ends in
  `Changed`, and a read of ours waits a second after it. `Changed` is raised from the SDK's continuation, so it only
  sets a flag; the main thread claims it the next time it asks for a turn;
- both rate-limit warnings of the refresh say `(last SDK lobby activity N.Ns ago)`.

**Cost:** the first read after a create or join waits up to 3.05 s instead of 1.05 s (the joined-party write a guest
makes right after its join, which reads first, included). A read right after a push waits up to 1.05 s.

**Held by** `PartyRefreshRecoveryTests`: `ReadPacer_NoReadOfOursSharesTheSdksRefreshTwoSecondsAfterAJoin`,
`ReadPacer_ASessionChangeClaimsTheReadSlot_FromAnyThread`, `EverySessionWeRead_TellsThePacerWhenItChanges` (a source
gate on both services), and the two pacer tests updated for the reservation. Run under Unity's Mono through a
reflection runner (12 pass); with both fixes switched off, four fail (negative control, 2026-12-03).

**Hand test:** START_HERE §5.2 row 8 (idle 5 min in the menu, two players), then a guest leaves and re-hosts and joins
again. Expect `429s 0` on both in `net_logs.py show`; if one appears, its warning names the SDK activity next to it.

## B55 - a Rejoin pressed during the boot's session create ends as a host listed in the other party (2026-12-03)

Seen once, in a three-PC editor test on `bleeding-edge` (Yash, Caleb, Will; 2 Dec 20:47-21:10 UTC, 3 Dec in India).
After Yash stopped Play and pressed Play and Rejoin, his screen said he was a host with Caleb under him, and Caleb's
said Caleb hosted a party of three. All three logs are on the Bug Ledger (`bugledger/belac`, `bugledger/will`) and in
Yash's `Logs/NetSessions`; the `Party`, `NetworkFlow` and `Boot` channels were off on all three.

Timeline (UTC), from the three logs merged:
- 20:55:01 Yash's Play stops. Caleb's host hands his seat to the AI. The match moves on to another game.
- 20:55:28 Yash presses Play. 20:55:38 `party InPresenceLobby->HostingParty`: the boot's session create starts.
  20:55:43.6 the boot's Relay host is up; the create has not returned yet.
- **20:55:44.1 Rejoin pressed** (the menu loads before the Relay host since B36). The join asks for
  `HostingParty -> JoiningParty`, the state machine answers `Illegal transition`, and the join carries on.
- 20:55:46.8 the joining client starts toward Caleb's session. 20:55:47.2 a second Relay create starts.
  20:55:49.4 Yash's NetworkManager is a host again. 20:55:50.0 Caleb's host marks `rejoinRefused`.
- 20:55:52 `StartAsync: NetworkManager is already connected`, `Illegal transition: InParty -> InParty`. No `bounce`,
  no toast. The Rejoin "succeeded".
- 20:56:51 Will's next join to Caleb answers "already a member" (B40's shape), and works on the retry at 20:57:19.
- 20:57:13 Yash logs `NetworkManager was started outside of the session` and rehosts; 20:57:35 Caleb rehosts;
  from 20:57:51 the three screens agree.

**Root cause, three parts, each needed:**
1. **The join ignored its refusal.** `AcceptInviteAsync`, `JoinPartyDirectAsync` and `JoinAsSpectatorAsync` called
   `TryTransition(JoiningParty)` and did not read the answer. A join pressed while this machine's own session was
   still being created left the half-made session and joined the other one anyway.
2. **The create did not know a join was running.** `EnsurePartySessionAsync` finished after the join and wrote the
   host flag, a roster of one and `InParty` over the join's; the boot's Relay retry called it once more on top.
3. **"Connected" and "ready" were satisfied by this machine's own host.** `WaitForClientConnectionAsync` accepted
   `IsConnectedClient`, which is also true for a host, and `WaitForClientReadyAsync` accepts any local vessel, the
   pilot's own menu vessel included. So the flow reported success and nobody left the other party's session: the
   pilot stayed in its member list.

**Fix (2026-12-03, direction B of the diagnosis; Yash's go-ahead).**
- `PartyJoinTurns` (new, owned by `PartyStateMachine.Turns`) holds whose turn the party layer is: a join, this
  machine's own session create, or nobody. `PartyJoinGate` (new) holds the decisions as pure functions.
- **A join is binding.** Each of the three joins starts with `Turns.BeginJoinOrThrow`: refused while a create runs,
  while another join runs, or from a state the table does not let reach `JoiningParty`. It throws
  `PartyJoinRefusedException` before any session is left or joined, and marks
  `refused <flow>: party layer <State>, own session still being created`.
- **The pre-flight asks first.** `PartyInviteController.PartyLayerBusyToast` runs after the existing pre-flight and
  before any teardown in Accept, Join, Spectate and Rejoin. A busy party layer costs the authored `joinFailedToast`
  and nothing else: nothing is shut down, the invite is not declined, and the remembered match is not forgotten, so
  Home offers the Rejoin again a few seconds later.
- **A create stands down for a join.** `EnsurePartySessionAsync` returns at its entry and again when it gets its turn
  if a join is in flight (`createStoodDown`), and after the create it claims the host flag and the roster only if no
  join began meanwhile. The failed join's own recovery recreates the solo session, as before.
- **A join lands only as a real client.** `WaitForClientConnectionAsync` returns false when the NetworkManager is a
  server. `PartyInviteController.LandedAsClientOf` asks after the connection wait and again after the ready wait:
  a connected client, not a server, holding the session it asked for. A no marks `joinNotLanded` and bounces with
  `joinFailedToast`; the bounce leaves the session held and returns the pilot to a solo party.
- **Three starts that worked only because the refusal was ignored are now legal**, so they keep working:
  `Inviting -> JoiningParty` (a join made while an invite of ours is out), `Reconnecting -> JoiningParty`, and
  `HostingParty -> JoiningParty` when no create is running (our own create failed, the manual retry is on screen,
  and the pilot accepts an invite instead). `InPresenceLobby -> JoiningParty` stays illegal.

**Checked and left alone:** rematch and Maelstrom rounds use no party join; `MultiplayerAutoPilot` retries a
refused join attempt. The Amoebius copy of the party layer (`Port/`) is not changed.

**What a pilot sees that they did not before.** A join or Rejoin pressed while their own session is still being
created shows the failed-join toast instead of going on. An invite with no session id, which used to end in a quiet
solo host and a "completed" log line, now bounces with the toast.

**Not covered.** If the session this machine holds after a join is not the one it asked for, the bounce leaves the
session held; the asked-for session's reference is gone, so a membership there would wait for B40's stale-membership
clear. With the turns in place no path is known to reach that state. Will's "already a member" at 20:56:51 is B40
again, from the same test; it is not changed here.

Held by: `PartyJoinGateTests` (36 cases). Outside Unity, against a Roslyn build of this commit: 28 of the 28 pure
cases pass. The 8 that drive a real `PartyStateMachine` need the editor and have not run. Marks to read in the next
test: `refused <flow>: party layer ...`, `createStoodDown`, `joinNotLanded`; a good run has no `Illegal transition`
line. Hand test: `Docs/UNITY_VERIFICATION_CHECKLIST.md`, "B55". Stays 🟡 until that two-PC run.

## B40 again - the first party join after a stale membership still went red (2026-12-03, fixed, not played)

**Seen in.** `net_logs.py show` of `yskha+gradi-20261202_225332` (Garrett's join into Yash's party, +1984.7 s) and
`belac+yskha+will-20261202_195146` (Will's join into Caleb's party, +3905.2 s). Bug Ledger E-9a3e719250, E-cb21d2ebc1,
E-d75fe6a25e.

**What happened, the same both times.** Press 1: `InParty->JoiningParty`; the join was refused "already a member";
`Still listed in ... leaving it and joining again`; the rejoin, about 3 s later, was refused "already a member" again;
`[HostConnectionService] JoinPartyDirect error` and `[PartyInviteController] direct-join ... failed` (red); back to a
solo host. Press 2, about 20 s later: refused, cleared, joined. So the first clear did not take before its rejoin, and
the failure path left the membership in place: the second try's catch skipped "already a member" on purpose.

**Where the memberships came from.** Will had left Caleb's party 44 s before (`InParty->HostingParty` at 3860.9 s);
his next join into it was refused, so that leave had not removed him from the lobby. `PartySessionService.LeaveAsync`
logs a failed leave only on the Party channel, which was off, so the cause of the failure is not in the log. Garrett's
was from before his Play (Yash's session had run since 22:53); the earlier Play is not in the logs.

**Why the first clear did not take is not proven.** The removal logs only on the Party channel. Two shapes fit: the
removal itself did not go through, or the rejoin's first attempt joined the lobby and failed later in the SDK's setup
(the join starts while this machine's own host is still stopping: `NetworkManagerSession.StopAsync: Called after
dispose`), and the policy's Conflict retry was then refused "already a member". The fix covers both.

**Fix (2026-12-03, `claude/b40-first-join-clean`).**
- `StaleLobbyMembership.JoinAsync`: on "already a member", clear and rejoin up to `MaxClears` (2) times; a clear after
  the first waits `SettleMs` (1.5 s, unscaled) first. A refusal that outlives both clears, on a party join
  (`leaveOnFailure`), removes us before it is thrown, so the next press starts clean. Each clear is marked
  `staleMembership <tag>: clear n/2, removed=<bool>` in the test log, and a final refusal
  `staleMembership <tag>: still listed after 2 clears, removed=<bool>`, so the next test shows which step did not take
  with every channel off.
- `UgsRequestPolicy`: "already a member" stays a Conflict for every reader of the class, but the policy no longer
  spends its one Conflict retry on it (`IsAlreadyLobbyMember`): no wait cures it, and `StaleLobbyMembership` retries it
  after the removal. A join round now costs one join request, not two.
- `PartySessionService.LeaveAsync`: a client whose leave fails removes itself from that lobby (one request, only on a
  failed leave) and marks `staleMembership PartySessionService: client leave failed, removed=<bool>`.
- The red errors in `HostConnectionService.LogJoinFailure` and `PartyInviteController` are unchanged: they now fire
  only when a join fails after both clears, which is a real failure.

**Rate limits.** At worst a press makes three join requests and three removals in about 5 s, where it made four joins
and one removal before; a refused (429) request is backed off by the policy as before.

**Held by.** `PartyRecoveryTests` `StaleJoin_*` (5 cases; the 2026-12-02 shape,
`StaleJoin_StillListedAfterTheFirstClear_ClearsAgainAfterASettle_AndJoins`, threw before the fix) and
`UgsRequestPolicyTests.Execute_AlreadyAMember_IsNotRetried` (2 calls before the fix). Not run in Unity. Hand test:
`Docs/UNITY_VERIFICATION_CHECKLIST.md` "B40 again". Marks to read: `staleMembership`; a good run has no
`JoinPartyDirect error ... already a member`.

## B56 - one pilot's game floods UGS with player-record saves, and their presence row goes stale (2026-12-04, fixed, not played)

**Seen in.** `net_logs.py show` of `yskha+belac+gradi+shombith-20261203_235353` (Dragun: 2,754 refused requests, 336
`UpdateLocalPlayerProperties failed ... request_rate_limited`, 821 errors) and `shombith-20261204_002244` (2,701
refused, 456 refused saves bursting at +500-520 s). Another of Dragun's logs in the same test: 6,894 refused. Every
other player of those tests: 0-4.

**Symptom.** In a four-player try, Dragun's row on the others' Online lists read "PARTY FULL" with no JOIN while Dragun
was in nobody's party, and was missing from the party tree; Dragun's own joins into Caleb's party were approved and then
bounced "Couldn't join" about 30 s later.

**Root cause.** `PlayerDataService.OnProfileChanged` fires on every crystal picked up and every spend.
`HostConnectionService.HandleProfileChanged` answered each one with two UGS saves: a republish of name and avatar to the
presence lobby, and `PartySessionService.UpdateLocalPlayerPropertiesAsync` to the party session. Neither checked whether
anything had changed. A crystal-heavy minute is hundreds of saves; UGS refused them (429), the 10/min retry budget was
spent, and the presence state writes that carry `partyCount` and the party session id had no budget left, so the
others kept reading an old value. The flood fell in the same seconds as Dragun's long freezes (15-16 s), after which the
Relay dropped.

**Fix (2026-12-04, `claude/party-save-flood`).**
- `IdentitySaveCoalescer` (new, `Controller/Party/Services/`): the party player record is saved only when the name,
  avatar or session differs from the last save that landed; one save at a time, with requests made meanwhile merged so
  only the latest follows; a refused save of the same values waits `RetryAfterFailure` (15 s) before a profile change
  may try it again. A rename is never held back.
- `HostConnectionService.HandleProfileChanged`: the presence republish runs only when `IdentityDiffersFromLobby` (the
  check the post-join path already used); the per-tick reconciler stays the fallback.

**Not yet explained.** Whether Dragun's "never became ready within budget" joins were caused by this flood or by the
freezes: the Party and NetworkFlow channels were off on that machine. The next four-player test with those channels on
answers it.

**Held by.** `IdentitySaveCoalescerTests` (5 cases; `ACrystalBurst_WithTheSameIdentity_SavesOnce` sent 300 saves before
the fix). Not run in Unity. Hand test: `Docs/UNITY_VERIFICATION_CHECKLIST.md` "B56". Read in the next test: `429s` near
0 on every player, and no `UpdateLocalPlayerProperties failed` burst.

## B57 - a joiner's party tree misses every member but the host for 17-20 s (2026-12-07, fixed, awaiting its retest)

**Played (2026-12-13 read of the 8 and 11 Dec logs).** In all eight joins the joiner's `partyAdd` lines for every member carry the timestamp of its `JoiningParty->InParty`. See `Docs/Reports/MULTIPLAYER.md` §3.

**Seen in.** `net_logs.py show` of `yskha+belac+owner+gradi-20261205_194756`, with the roster marks (#2584). Soncub
joined Caleb's party at 439.5 s with `partyAdd Soncub (you)` and `partyAdd RedshirtBrownpants`; `partyAdd Lion` came at
459.3 s. Kyoki joined at 488.3 s; Lion and Soncub came at 505.8 s. In the later party Soncub missed Lion for 17.0 s and
Lion missed Soncub for 19.5 s. The members already there saw each joiner within 0-5 s, often before the joiner's own
`JoiningParty->InParty`.

**Root cause.** `HostConnectionService.JoinPartyDirectAsync` seeds `PartyMembers` with the local player and the pilot
clicked, "SyncFromSession fills in the rest of that party ... on the next refresh tick". The party session raises no
`PlayerJoined` for players who were in it before us, so the next fill is the safety poll, 20 s
(`LobbyRefreshScheduler.SAFETY_POLL_SECONDS`).

**Fix (2026-12-07, `claude/b57-joiner-tree`).** `PartyMemberService.SeedFromJoinedSession` seeds the local player and
then syncs the roster from the joined session's own player list, the snapshot `JoinByIdAsync` already holds: no extra
GET, and it runs inside the join, so the lobby mutex and the `IsTransitioning` guard of the push path do not apply.
`AcceptInviteAsync` and `JoinPartyDirectAsync` both call it in place of seeding two rows by hand. If the snapshot
does not hold the pilot we joined through it is short: that pilot is seeded as before and the next safety poll comes
5 s after the join (`FOLLOW_UP_POLL_AFTER_JOIN_SECONDS`) instead of a whole interval later. A spectator join and a
host's own create seat only the local player, as before. There is no separate rejoin path in the party layer: a
rejoin goes through one of these two joins.

**Held by.** `PartyJoinRosterSeedTests` (6): a four-player snapshot seats four members at the join; the roster of the
party we left is replaced; a spectator is not seated; a short or missing snapshot still seats the pilot clicked and
reports it; both join paths call the one seam. Not compiled in Unity and not run in the Test Runner yet.

**Hand test.** Two PCs in a party, a third joins. In `net_logs.py show`, the joiner's `partyAdd` marks for every
member come within 2 s of its `party JoiningParty->InParty`.

## B58 - a bounced member advertises the dead party until it re-hosts (2026-12-07, fixed, awaiting its retest)

**Retest state (2026-12-13).** Two host drops (8 Dec 501.6 s, 11 Dec 2083.9 s), no refusal, but the only observers were bounced members, whose lists refresh after their own re-host, and nobody pressed Join in the gap. The hand test below is still owed.

**Seen in.** The same test. Caleb's Play ended at about 2328 s and the other three were bounced "Host disconnected" at
2329.6-2330.9 s. Their rows still read "4/4 ours" on each other's lists until 2348.8-2351.3 s. Kyoki pressed Join on
Soncub at 2348.7 s and was refused "Soncub's party is full."; Soncub's row turned "1/4" on Kyoki's list 0.2 s later.
Soncub's re-host took 17 s (bounce 2329.6 s, `InParty` 2347.0 s).

**Cause.** The bounce publishes nothing; the presence row changes only when the new solo party is up and
`PublishPartyStateIfChangedAsync` runs. The Join pre-flight (`JoinTargetValidator`) then reads the stale count.

**Fix (2026-12-07, `claude/b58-bounce-publish-6cd7bf`; not compiled in Unity, not played).**
- `DroppedPartySession` (new, `Controller/Party/Services/`) records the session a bounce just left.
  `PartyInviteController.AdvertiseSoloNow` sets it and fires the usual presence publish
  (`PublishPresenceImmediateAsync`: the lobby mutex, `LobbyPropertyWriter.SaveAsync`, `UgsRequestPolicy`) before the
  recovery starts, from both routes where our party ends under us: `HandleHostLossAsync` ("Host disconnected") and
  `RecoverFromSessionGoneAsync` (the session reaped server-side).
- At that moment the roster still holds 4 and the session reference is still the dead one, so the publish reads both
  through the record: `PublishPartyStateIfChangedAsync` takes its count from `AdvertisedCount` (1) and
  `ResolvePublishedPartySessionId` returns `Advertised` (empty). The row stays so while the recovery holds no session,
  and follows the new solo session as soon as it exists. One extra presence write per bounce, change-gated.
- The Join pre-flight: for 60 s after the bounce, a row that still shows that session as full answers
  "<name>'s party is no longer available." (`SessionChanged`), never "full". A row with a free seat is not touched,
  so a member whose own link dropped can still Join or Rejoin the party it left.
- A failed-join bounce is not changed: the session held there is the target's, not ours.

**Not covered.** A pilot who was NOT in the dropped party still sees the old row until the bounced member's write
reaches them (the write plus one presence push or poll, about 1-3 s), and is told "full" in that gap.

**Held by.** `JoinTargetValidatorTests`, nine `B58_` tests: the row is 1 and no session at the bounce and while no
session is held, the new session is advertised, a same-session rejoin is advertised after the recovery, the stale full
row says ended, a full party we did not see end still says full, a party with a seat stays joinable.

**Hand test.** Four in a party; the host stops Play. A Join on any other member within 30 s seats or says the party
ended, never "full". In `net_logs.py show`, each bounced member's `onlineRow <name> 1/4` comes within about 3 s of its
`bounce Host disconnected`.

**Second half, the leaver (2026-12-19, `claude/awesome-edison-92t0hw`; ref-compiled, not compiled in Unity, not
played).** The first fix covered a member the party ended under, not a pilot who LEAVES. On 8 Dec
(`shombith+belac-20261208_194050`) Dragun, the host, left his party of four at 501.6 s; his own new solo party was up
at 519.1 s, and for those 17.5 s nothing re-published his row, so it kept the party he had left (the refresh tick that
would publish is paused for a whole transition, `RefreshAsync` returns while `IsTransitioning`).
- `PartyInviteController.LeavePartyAndReturnToMenuAsync` (every Leave: the friends panel, the pause menu, the
  scoreboard, Maelstrom, spectating) now calls `AdvertiseSoloNow(dropped: false)` as it starts: the row goes to a
  party of one with no session at once, and follows the new solo session when it is live (`RecoveryEnded` in the
  leave's `finally`).
- `DroppedPartySession.MarkVacated` (new) changes only our own row; it does NOT feed the Join pre-flight's memory,
  because the party a guest leaves usually goes on and may be joined again ("full" stays "full" there).
- Every vacate, bounce or leave, now marks the test log: `advertiseSolo bounce` / `advertiseSolo leave`.
- Held by three more `B58_` tests in `JoinTargetValidatorTests`.

**Still not covered:** the 1-3 s for a pilot outside the party (above), and a host whose Play stops or whose game
crashes (no code of ours runs; the presence lobby removes the row).

**Hand test, the leaver.** Four in a party; the host presses Leave. A fifth pilot outside the party sees the host's
row go to 1/4 within about 3 s (`advertiseSolo leave` on the host, then `onlineRow <host> 1/4` on the fifth pilot), and
a Join on it in the next 15 s seats or says "no longer available", never "full".

## B59 - Netcode RPC permission errors on a guest's vessel at a scene exit (2026-12-07, fixed, not played)

**Played (2026-12-13 read).** Not seen again on 8 and 11 Dec: Caleb hosted 9 launches and returns with guests, four guests left, 0 errors.

**Seen in:** `yskha+belac+owner+gradi-20261205_194756`, Kyoki hosting Lion and Soncub.
`[Netcode] [Handle][Stoat(Clone)][NetworkBehaviourId:3] Rpc message received from a client without permission to perform
this operation!. Dropping RPC message` four times at 5397.1-5397.2 s and ten times at 5509.5-5509.6 s.

**Symptom:** a burst of errors on the host at a scene change while a guest is in the party. Nothing visible breaks.

**Root cause:** not the leaver. Both bursts are at a scene exit on the host: the launch of Slingshot (load recorded
at 5396.8 s) and the return to the menu (5509.3 s). The guest that left (`clientLeft 2`, 5396.7 s) only happened to go
0.1 s before the first one; at the second, nobody left. Behaviour 3 on a vessel is `R_VesselActionHandler` (after
`NetworkRigidbody`, `ClientNetworkTransform` and `VesselController`, in the prefab's component order, which is how
Netcode numbers them). Its `SendButtonPressed_ServerRpc` / `SendButtonReleased_ServerRpc` were owner-only by Netcode's
check, and a pilot's vessel sends them every few frames (idle and gesture presses included). B53's fix
(`SceneExitDespawn`, 2026-12-03) takes each guest-owned vessel back for the server at the scene exit and despawns it
0.3-2 s later. The presses the guest had already sent arrive in that window at a host that now owns the ship; Netcode
checks an owner-only RPC against the owner at arrival (`RpcMessages.Handle`), drops it and logs an error for each.
B53's entry said writes in that window drop silently: true for variables and transforms, not for RPCs. The ship here
was Lion's Stoat both times (despawned on Lion's machine 1.5 s after the others at the launch, its hand-over wait).
Any vessel does it; Lion flew a Stoat.

**Fix:** the vessel's owner-only ServerRpcs keep the rule and lose Netcode's check. `SendButtonPressed_ServerRpc`,
`SendButtonReleased_ServerRpc`, `AutopilotAction_ServerRpc` (`R_VesselActionHandler`) and `SetPose_ServerRpc`
(`VesselController`) are `[ServerRpc(RequireOwnership = false)]`, take `ServerRpcParams`, and begin with
`if (!OwnerOnlyRpc.Accept(this, rpc)) return;` (`Assets/_Scripts/Controller/Multiplayer/OwnerOnlyRpc.cs`): a call from
anyone but the current owner never runs, as before, and is dropped without a log. Senders still check `IsOwner`.
The three action RPCs gained a parameter, which changes their Netcode method ids: `ProtocolVersion` 43 -> 45. No
vessel's abilities change.

**What it does not cover:** the same shape on rarer owner-only vessel RPCs (`VesselRearmOnPrismDestruction.PublishAmmo`,
`ScarabJukeController.NotifyJukeFired`), which would log one error if sent in that window; none was seen. Amoebius's
copy of the handler (`Port/`) is unchanged.

**Held by:** `OwnerOnlyRpcTests` (8): the owner's call runs, a call after the hand-over and another player's call are
dropped; each of the four RPCs has Netcode's check off and `OwnerOnlyRpc.Accept` as its first statement, and the
action handler has no bare `[ServerRpc]` (the regex checks fail on the old source, run outside Unity 2026-12-07).

**Hand test:** host + guest on a Stoat (two editors or machines), the guest keeps steering and pressing through three
launches and three returns to the menu; then three players, one leaves in the lobby as the host launches. Expect: no
`Rpc message received from a client without permission` on the host, and no `[Deferred OnSpawn]` either (B53).

**Second half (2026-12-20, `claude/awesome-edison-92t0hw`, protocol 57; ref-compiled, not compiled in Unity, EditMode
tests not run, not played).** The first half covered only `R_VesselActionHandler` and `VesselController.SetPose`. The
Bug Ledger has the same error on four hulls; matched to Netcode's `NetworkBehaviourId` (each hull's NetworkBehaviours
in `GetComponentsInChildren` order, read from the prefab, a package component `f6c0be61` first on every hull):

| Ledger | Hull, date | Behaviour | Covered by the first half |
|---|---|---|---|
| E-a6db1959e2 | Stoat, 3 Dec | 3 = `R_VesselActionHandler` | yes |
| E-3de7043c0e | Grizzly, 4 Dec | 2 = `R_VesselActionHandler` | yes |
| E-9e181c28f7 | Sparrow, 10 Nov | 6 = `VesselRearmOnPrismDestruction` | no |
| E-50783a381f | Serpent, **8 Dec 00:15 UTC on `0b34a1e5aa`, which has the first half** | 5 = `NetworkVesselImpactor` | no |

(The Serpent's 5 assumes its second package component, `da52bf8b`, is a NetworkBehaviour; without it the hull has no
behaviour 5.) Every owner-only ServerRpc on a vessel component now checks its sender itself and drops a late call
silently: `NetworkVesselImpactor` (`ExecuteJoust`, `ExecuteCrystalImpact`, `ExecuteElementalCrystalImpact`,
`PublishEject`, `PetalsTaken`), `VesselRearmOnPrismDestruction.PublishAmmo`, `StoatLatchNetworkRelay` (`BiteFauna`,
`BiteRival`), `MantaBombNetworkRelay.ReportBloom` and `ScarabJukeController.NotifyJukeFired`. Six gained a
`ServerRpcParams`, so `ProtocolVersion` 56 -> 57. Only the `Player` object's owner-only RPCs are left on Netcode's
check (the host does not take a `Player` back at a scene exit). `OwnerOnlyRpcTests` holds every one of them and fails
on a bare `[ServerRpc]` in any vessel component file.

## B60 - a dropped client waits out 10 s of Relay "not connected" errors (2026-12-08, fixed, not played)

**Seen in.** Bug Ledger `E-5fa838820d` ("Received error message from Relay: not connected.", 835 sightings on
Shombith's ledger, last 2026-12-05). Two test logs hold almost all of them: `gradi` 2026-11-23 17:11 (a spectator in
Regatta, 811 lines) and `shombith` 2026-12-04 00:03 (a guest in the menu, 803 lines); `shombith` 2026-12-04 00:22 has 31.
Read with the other four signatures of the task (`E-0a098d80df` "Relay allocation is invalid", `E-e5ff2abb8c`
"Transport failure! Relay allocation needs to be recreated", `E-e0844806c9` "allocation ID not found",
`E-625609559e` "Client is shutting down due to network transport failure").

**Symptom.** The same order each time: one frame of 15-16 s on the client, then the error about 80 times a second
for 10 s, then `Bouncing to solo menu: Host disconnected`. For those 10 s the party looks alive and is not.

**Root cause.** The freeze is B36: nothing is sent during a frozen frame, so the host's transport times the client out
(`m_DisconnectTimeoutMS` 10000) and Relay unlinks the two. The client is not told. Its own allocation is still
valid, so its Relay status stays `Established` and Netcode raises nothing; it keeps sending, Relay answers each packet
with error 5, and Unity Transport 2.7.4 only logs that answer (`RelayMessageError.LogError`). The client learns it is
out when its own 10 s disconnect timeout runs down.

**The other four signatures are the same event seen from the dropped side.** 30 test logs hold a transport failure,
with 38 `relayDrop` marks between them: 30 name a freeze of 10 s or more just before (several are an editor paused for
minutes), 4 name a shorter one (3.2-8.1 s), and 4 name none in the 30 s before (Garrett 12 Nov, the owner's boot of
30 Nov with "server didn't answer any BIND message", two of Yash's on 20 Nov). Those 8 are not explained here. The
game already recovers every one (`OnTransportFailure`, B10). None is logged after a deliberate leave or a Play exit,
so nothing is silenced.

**Fix.** `RelayNotConnectedWatch` (`Assets/_Scripts/Utility/`) counts the exact error line; three inside 2 s report a
drop once (later errors are that same drop until 5 s pass without one). `MultiplayerSetup.Update` acts on it only on a
connected client that is not the server: one warning, a `relayDrop` mark ending "client, Relay answered 'not
connected'", and `HandleHostLossAsync("Connection lost")`, the recovery the timeout reached anyway. A host ignores it:
it gets the same answer for a guest that has just left. The errors are not filtered; a drop now logs a handful, not 800.
Nothing crosses the wire differently: `ProtocolVersion` is unchanged.

**What it does not cover.** The freeze. The four 4 Dec freezes (15.1-16.5 s, Menu_Main, Shombith's machine) were all
`EarlyUpdate.ExecuteMainThreadJobs`, the step where the engine integrates async instantiates, beside
`EnvironmentPrismPool`'s "Async clone batch (2048 prisms) not integrated" warning: a lead for B45, not proven. Garrett's
23 Nov freeze was `Update.ScriptRunBehaviourUpdate` 15.8 s in Regatta. A pause shorter than the host's 10 s timeout
still drops nobody. A keep-alive from another thread is not possible without changing Unity Transport (the allocation
is bound to the transport's own socket).

**Held by:** `RelayNotConnectedWatchTests` (10): the exact line and type, the line against the package's own source
(fails if a transport update rewords it), a flood reports once, scattered errors report nothing, a later drop reports
again, a new Play forgets an old one, only a connected client leaves. 9 of the 10 ran outside Unity on 2026-12-08
(the package-source one needs the editor); no negative control was run.

**Hand test:** two machines (or editor + MPPM Player 2), the guest in the host's party. Freeze the guest for 15-20 s
(pause its editor, or hold its window's title bar in a build). Expect on the guest: a few `not connected` errors, the
warning `Relay answers 'not connected'`, and the bounce to its own menu within about a second of the freeze ending,
not 10 s later; its log has a `relayDrop` mark ending `client, Relay answered 'not connected'`. Then a guest leaves a
three-player party normally: the host stays in its party (no bounce on the host).
## B61 - Play stopped while a party session was being created (2026-12-08, fixed, not played)

**Seen in:** Bug Ledger E-81100c14a5 (`SessionException: Cannot start when Singleton is not set.`; five machines, 14
sightings from 18 Oct to 5 Dec, every one logged in edit mode), E-56cc81fb44 (`There is no allocation`, edit mode,
3 Dec) and E-cd8ad9dbfe on Yash's machine (edit mode, 5 Dec, 14 s before a "Singleton" one). None is in a net test
record: a record ends when Play stops, and these come after it.

**Symptom:** a red exception in the console after pressing Stop. Nothing in the game is affected.

**Root cause:** a party session create takes seconds (Relay allocation, lobby, events subscription, NetworkManager
start). It is started at boot, after every bounce and after every leave, and three of its callers do not await it
(`.Forget()`). When Play stops while one runs, UniTask's editor loop still resumes it: Wire has closed the events
connection and the NetworkManager is destroyed, so the SDK throws, the policy retries once (it reads "NetworkManager
not initialised" as a host still shutting down) and the second failure reaches the console with nobody to catch it.
B38's shape (a flow that runs on after Play), in the one flow B38 did not cover.

**Fix:** `EnsurePartySessionAsync` runs the create through `PartySessionCreateGuard.RunAsync`
(`Controller/Party/Services/`): no create starts once Play has stopped, a failure after the stop is dropped (one
verbose `Party` line), and a session made after the stop is not claimed (no host flag, no `InParty`). A failure while
Play runs is thrown as before. A built player never stops Play, so nothing changes there.

**What it does not cover:** the policy's own retry inside `CreateAsync` still makes one more attempt in edit mode
before the guard sees the failure. A session created after the stop stays in the lobby until the next Play's start
drops it (B33's reset).

**Held by:** `PartySessionCreateGuardTests` (6): a failure after the stop is dropped, a failure during Play is thrown
(negative control), a session made after the stop is not claimed, no create starts after the stop.

**Hand test:** press Play and press Stop while the menu is still coming up (before the vessel appears), ten times.
Expect: no `SessionException` in the console after any Stop.

## B62 - the Lobby SDK's own event errors, and a lost events subscription that was never retried (2026-12-08, fixed, not played)

**Seen in:** `yskha+belac+owner+gradi-20261205_194756`, Yash at 2394.9 s: `[Multiplayer]: LobbyServiceException: lobby
not found` 0.1 s after `Left party session` (E-0a427c50aa). E-cd8ad9dbfe (`Subscription to lobby events was lost
while it was busy trying to subscribe`; Garrett four times in Play up to 3 Nov) and E-dc45515190 (`Failed to connect
to lobby events ... Error Code[23006]`; Yash 1 Dec, Shombith twice on 3-4 Dec) are in no test record's kept lines.

**Symptom:** red errors with the SDK's `[Multiplayer]:` tag. For "lost while busy" in Play, a create or join that
failed once and was not tried again.

**Root cause:** three logs the SDK writes itself.
- *lobby not found*: a change event was queued when we left a party; the SDK re-reads the lobby for it
  (`LobbyChannel`), the lobby is gone (we left it, or its host deleted it), and the SDK logs the exception from its
  event task. Nothing of ours awaits that task. A lobby that vanishes under us is found by our own next read.
- *lost while busy* and *failed to connect*: the SDK logs the line and then throws the same failure to the create or
  join (`LobbyHandler.SubscribeToLobbyEventsAsync`). The thrown copy is ours to handle. "Failed to connect" (23006)
  was already Transient. "Lost while busy" was not: as an unconverted `LobbyServiceException` neither its reason nor
  its words were known to `UgsRequestPolicy.Classify`, so it was Fatal and the create or join was not retried.

**Fix:** `UgsRequestPolicy.Classify` reads both subscription reasons (and the "lost or dropped while attempting to
subscribe" words) as Transient. `BenignLobbyLogFilter` shows the SDK's own copies as one warning line each, with the
SDK's words kept, and the SDK's re-read of a gone lobby as one warning line (`IsSdkLobbyRereadLobbyGone`: the
not-found words and the SDK's `LobbyChannel` frame; a 404 on a read of ours has no such frame and is unchanged).
The filter exists in the editor and development builds only, as before.

**What it does not cover:** why a Wire connection drops (network, or the 429 floods of B56 on Shombith's machine on
3-4 Dec; not established). The same event task also logged `ArgumentException: An item with the same key has already
been added. Key: 9` from `LobbyChannel.HandleLobbyChanges` 0.4 s earlier in that test: the SDK's own queue, not
filtered, not in the ledger list this fix worked from.

**Held by:** `UgsRequestPolicyTests`: `Classify_LobbyEventsSubscriptionFailure_IsTransient` (2),
`SdkLobbyRereadLobbyGone_MatchesOnlyTheSdkEventReadOfAGoneLobby`, `LobbyLogFilter_TurnsTheSdkRereadOfAGoneLobbyIntoOneWarning`,
`LobbyLogFilter_TurnsTheSdkEventsSubscribeErrorIntoOneWarning` (2), and `LobbyLogFilter_LeavesEveryOtherErrorAsItWas`
(a 404 of ours stays an error).

**Hand test:** three players party up, play one game, and each leaves the party from the menu in turn; repeat three
times. Expect: no red `[Multiplayer]: ... lobby not found`; at most a `[Lobby SDK]` warning line.

## B63 - an invite pressed while the party session is being replaced fails with two errors and no word (2026-12-08, fixed, not played)

**Seen in:** `belac+yskha-20261203_195237`, Yash: joined Caleb's party at 102.7 s, the session ended at 112.0 s
(`NetworkManagerSession.StopAsync: Called after dispose`), invite pressed at 115.7 s: `[INVITE-SEND] ABORT - party
session creation failed; cannot send invite.` and `[INVITE-SEND] ERROR: Party session unavailable.` (E-b61b021245,
E-30eeaa1351). The `Party` channel was off in that record, so which stand-down inside `EnsurePartySessionAsync`
answered is not recorded.

**Symptom:** the invite row flips back and nothing is said; two errors in the console.

**Root cause:** for the seconds between a party ending and the solo session coming up, there is no session to name
in an invite. `SendInviteAsync` asks `EnsurePartySessionAsync` for one, which stands down when a recovery or a join
owns the party layer (B55's turns) and returns with none. No create failed; the session arrives by itself. The same
shape as B37 (no presence lobby yet), which already warns and tells the player.

**Fix:** that state throws `PartySessionNotReadyException`, warned once with the party state in the line; the
invite's catch no longer logs it as an error. `FriendsListPanel` shows its authored `serviceNotReadyLine` when there
is no party session (`HostConnectionService.HasPartySession`), as it does for no presence lobby. A create that
really fails still throws its own exception and is still an error.

**What it does not cover:** the invite is not queued and sent when the session arrives; the pilot presses again.

**Held by:** `PartySessionCreateGuardTests.NoPartySessionYet_IsItsOwnException_SoTheInviteWarnsAndTheUiStillResets`
(the type and its message). The path through the panel is by hand.

**Hand test:** two players; the guest joins, the host leaves the party, and the guest presses Invite on a friend
within 3 s of the bounce. Expect: the "not ready" toast, one `[INVITE-SEND] ABORT - no party session yet` warning, no
error; a second press a few seconds later sends the invite.

## B64 - a crystal respawn RPC while the host's NetworkManager restarts (2026-12-08, fixed, not played)

**Seen in:** `yskha+belac+gradi+shombith-20261203_235353`, Caleb hosting: `bounce party session gone server-side`
at 238.8 s, `party InParty->HostingParty` at 241.4 s, `Rpc methods can only be invoked after starting the
NetworkManager!` at 241.8 s (E-b616bf230d), the menu reloaded at 246.2 s.

**Root cause:** the recovery shuts the NetworkManager down before it reloads the menu. For those seconds the menu's
lava lamp still flies, and a vessel that takes a crystal calls `NetworkCrystalManager.RespawnCrystal`, which sent a
ServerRpc with no session. `ExplodeCrystal` and `ReportRingThreaded` already checked `IsSpawned`; `RespawnCrystal`
and `RelocateCrystal` did not.

**Fix:** both return when the manager is not spawned. The crystal stays where it is until the scene reloads. No RPC
signature changed; the protocol version is unchanged.

**Held by:** no test (a `NetworkBehaviour` with no session; by hand).

**Hand test:** host a party of two in the menu, let the vessels collect crystals, and have the guest's network cut so
the host bounces. Expect: no `Rpc methods can only be invoked` line on the host.

## B65 - the host is removed from its own party 120 s after its lobby websocket dies (2026-12-08, fixed, not proven, not played)

**Played (2026-12-13 read).** `gradi+belac+will-20261211_231425`: `lobbySocketLost` at 1493.8 s (Kyoki, a guest) and 9367.3 s (Kyoki hosting alone); each time `lobbyReconnect party/presence ok` 1/3-3/3, and nobody was removed. The Reconnect does stop the removal. Not yet seen on a host mid-match.

**Seen in:** `gradi-20261207_225232`, Garrett hosting, Yash the guest, two Undertow matches (the Scarab).

| | websocket failure line on the host | host removed | gap |
|---|---|---|---|
| 1 | 2092.6 s, in the menu | 2212.1 s, 56 s into the match | 119.5 s |
| 2 | 2337.0 s, 16 s into the match | 2481.9 s | 145 s |

The failure line is the websocket library's own: `[Wire - ws#]: ... FATAL ... startReceiving`, the second time with
`The header part of a frame could not be read.` Those are the only two such lines in the 2,500 s record. At each removal
the guest's editor got the push "the host left the party" and then lost its game connection; the host logged
`clientLeft`, `Party session gone server-side (SessionException): Player is not part of an active lobby.` and
`The presence lobby removed us or was deleted`, and both players landed in the menu. Until the removal the match ran
normally for both: the Relay link was never the problem. The guest's log has no websocket failure.

**Root cause:** every lobby a player sits in (the party session and the presence lobby) shares one websocket to the
lobby service (the Wire package). When it drops, the service marks the player disconnected and removes them from every
lobby after its "disconnect removal time", 120 s by default
(`Docs/MultiplayerArchitecture/REVIEW_INVITE_AND_RESILIENCE.md`). The first gap is that time exactly; the second is that
time plus what a server needs to notice a socket that did not close cleanly. Read in the SDK (multiplayer 2.3.3,
wire 1.5.1):
- Wire reconnects the socket by itself with a back-off and subscribes its channels again.
- Nothing tells the lobby service the player is back. The Sessions layer does not listen to the lobby's
  connection-state event, so `ISession.State` stays `Connected` and `ISession.ReconnectAsync()` returns at once.
- No public event tells game code that the socket dropped. The only sign is the log line above.

Why the socket died on the host's machine is not known (his network, or the service).

**Fix:** `LobbySocketRecovery` (`Assets/_Scripts/Controller/Party/Services/`). It reads the log for a line under the
websocket library's tag that is an error or `FATAL`, and then calls the lobby service's own Reconnect
(`LobbyService.Instance.ReconnectToLobbyAsync`, through `UgsRequestPolicy`) for the party session and the presence
lobby 5, 40 and 80 s after the failure (`HostConnectionService.lobbySocketReconnectDelays`; empty switches it off). Three
tries because the service may not have marked the player yet when the first one lands. A lobby the service says we are
no longer in ends the tries for it. The test record gets `lobbySocketLost` and one `lobbyReconnect` mark per call
(`party ok (2/3)`, `presence refused Gone (1/3)`), and the console one warning. Nothing on the wire changed.

**What it does not cover.**
- **Not proven:** that the Reconnect call stops the removal. It is what the service's API is for, but only a live drop
  shows it. The next record with a `lobbySocketLost` mark answers it: `lobbyReconnect ... ok` and no removal 120 s
  later means it works; `ok` and a removal anyway means the service needs something else.
- A socket the server closes cleanly logs nothing in a build (Wire's own logs are compiled out), so this does not
  see it.
- The cause of the drop itself.

**Held by:** `LobbySocketRecoveryTests` (12): the trigger matches the logged line and an error under the tag and
nothing else, its own warning included; each delay calls both lobbies once; a new failure restarts the tries; no lobby
and no delays do nothing; a refused call does not stop the next try; "not in the lobby" for every lobby ends them.

**Hand test:** two machines, a party of two in a match. On the host, cut the network for about 5 s (pull the cable or
switch Wi-Fi off and on) so the websocket fails, then play on for three minutes. Expect: the host's console has the
`[LobbySocketRecovery]` warning, `net_logs.py show` has `lobbySocketLost` and `lobbyReconnect party ok`, and nobody is
sent to the menu.

## B66 - a pilot removed from the presence lobby during a freeze never notices: one-way invite (2026-12-28, fixed, not compiled in Unity, not played)

**Seen in:** `bidipta-20261227_223018` (`Ys-work` `027b047861`, the editor signed in as beautiful B; the second instance on the
same PC, Zendria_Guest1, sent no log). Yash's report: beautiful B shows Invite for the guest, the guest shows none for beautiful B.

**Symptom.** One side lists the other with a live Invite that does nothing; the other side does not list the first at all.

**Timeline (beautiful B).** 136 s `onlineAdd Zendria_Guest1`. About 685 s to 1796 s: one frame of 1110.9 s, the editor not
focused. 1796.2 s the lobby websocket is already closed; 1797.4 s the Relay drops, bounce, re-host by 1814 s. From 1799 s
`PublishPartyState error: Object reference not set` on every tick (24 times). 1854 s to 1938 s five Invite presses, each
`[INVITE-SEND] ERROR` at `PublishInvitePayloadsToCurrentPlayer` (`CurrentPlayer` is null). 2068 s the read at last answers
`SessionNotFound` (most likely the guest closed and the lobby went with it) and the presence layer rejoins.

**Root cause.** The service removes a player it has not heard from. The news comes by push (`RemovedFromSession`,
`HandlePresenceMembershipLost`), and the websocket was dead. The presence lobby is public, so the safety read of a lobby we
are no longer in still succeeds: `Players` holds the others, `ISession.CurrentPlayer` (a lookup of our id in `Players`) is
null. `RefreshAsync` never compared the roster with ourselves, so the online list stayed live, every write threw, and the
other pilot, reading the same lobby, had no entry for us. Not a guest-account rule, not the Friends service, not the
load-on-demand merge (it touches no party file and no party object in `Menu_Main.unity`).

**Fix.** `PresenceLobbyService.RefreshAsync`: after a server read, a roster with players and no entry of ours
(`LocalPlayerMissing`) throws a `SessionException` with `NotInLobby`, what the service would have said. The refresh
classifies it Gone and runs the recovery it already has (forget the lobby, rejoin, republish through
`LivePropertySource`). The window drops from "until the lobby is deleted" to one safety read.

**Held by:** `PartyRefreshRecoveryTests.PresenceRead_WithoutOurOwnEntry_IsALostMembership`. In a log: after a long `stall`,
one `Refresh error (SessionException)` naming `NotInLobby`, then `Presence lobby is gone - rejoining at once`, and no `PublishPartyState error` / `[INVITE-SEND] ERROR` after it.

**The 1110 s frame (read 2026-12-28, not proven).** Most likely the laptop went to sleep; nothing in the record points at
the game. The record is from a laptop (Ryzen 5 7530U, 16 GB, plugged in, Balanced plan), Windows user Bidipta, at 04:11
local time, with a scripted performance capture running and nobody at the keyboard. Its own capture 90 s before the freeze
(`diag_Menu_Main_S2_20261228_041008`) shows 59 fps, the CPU at full speed, 11.8 GB of commit free, no second game among the
busiest processes, and `DirectorUpdateAnimationBegin` at 0.25 ms a frame. No C# of ours runs in that phase (no animation
job, playable or animator callback in `Assets/_Scripts`). The freeze ended by itself with the editor still unfocused, and
the first press came 57 s later. Of the 37 stalls in every shared record it is the only one in that phase; the next longest
unfocused one is 27 s. That phase is where the main thread first waits on worker threads, which is where a process being
suspended stops. Proof is on that laptop only: Windows Event Viewer, System log, `Kernel-Power` and `Power-Troubleshooter`
events at 04:11:44 and 04:30:15 IST on 28 Dec. 

**Kept awake while played (2026-12-28, Yash: "PC / laptop should always be awake when the game is played"; not compiled in
Unity, not played).** `PartyStayAwake` holds the PC and its display awake on Windows from the first scene until Play ends,
alone in the menu included, so the freeze of this record (a solo host whose laptop slept) is covered too. The first version
held it only in a party with others; that rule and its test are gone.

**Hand test.** Two instances on one PC, both in the menu and listing each other. Leave one unfocused until it has frozen for
over two minutes, then click back into it. Expect: within about 15 s each lists the other again with Invite, and the Invite
arrives. Before the fix: Invite on the frozen side fails silently and the other side has no row.

## B67 - back from a menu flight, a JOIN press does nothing and leaves nothing in the log (2026-12-28, mitigated, cause not proven, not compiled in Unity, not played)

**Seen in:** `bidipta+gradi+eaashita-20261228_203022` (three players, all on `bleeding-edge` `7ebae61754b`: Yash's laptop
editor as beautiful B, its second instance as Zendria_Guest1, Garrett as Kyoki). Yash's report: flew the Stoat in the lava
lamp, came back to the menu, saw Garrett in the online list, pressed JOIN, nothing happened.

**Symptom.** A listed, joinable pilot; a JOIN press; no connecting cover, no toast, no join.

**What the record proves.** The laptop joined Kyoki's party twice earlier in the same Play (150.7 s, 1491.1 s), left at
1929 s and was alone in its own party (`InParty`) from 1944.0 s. Kyoki's row read `Kyoki 1/4`, joinable, from 3222 s to
4129 s and from 4228.8 s to the end (4587 s). From 1944 s to the end the laptop's record holds no `refused`, no
`party InParty->JoiningParty`, no warning and no error from the party layer; the console dropped 0 lines. Every refusal in
`PartyInviteController` writes a `refused` mark and every join that starts writes the state change, so the press never
reached `PartyInviteController.JoinPartyAsync`. It stopped in the menu, where nothing was recorded.

**What the record cannot say.** Which menu exit took the press. The candidates that write nothing, all read from the code:
1. The friends drawer was drawn but took no input. Its host (`UI_Refactored/Safe Area/FriendsDrawerHost`) is the one live
   entry of `MenuCrystalClickHandler.menuCanvasGroups`, the groups faded out for a flight. The exit blend lerped alpha only
   and gave input back on its last line; a blend cancelled part-way (`_cts`, cancelled in `OnDisable`; the cancel is silent
   in an `async UniTaskVoid`) left the group visible with `interactable` and `blocksRaycasts` false, and nothing re-applied
   them. Nothing else in `Menu_Main.unity` writes that group.
2. The row dropped the press: inside its 0.4 s action cooldown, or its join mode no longer live.
3. The profile card's row had been rebuilt under it.
4. A refusal that was told to nobody: `PartyInviteController.bounceToastChannel` was unassigned on `PartyServices.prefab`,
   and its only listener (`ToastHolder`) is on five vessel prefabs, never in `Menu_Main`. Ruled OUT for this press (a
   refusal writes `refused`, and there is none), but it made every refusal and every bounce notice silent.

**Fix (each closes one of the above; none is proven to be the one).**
- `MenuCrystalClickHandler`: both blends apply their end state in a `finally`, so a blend that is cut short still lands.
  Once a second, with the menu settled (no flight, no blend), a menu group that is drawn but takes no input is given it
  back, with one warning and a `menuGroupHealed <n>` mark (`DrawnButUnusable`, `HealUnusableGroups`).
- `PartyInviteController`: the dead `bounceToastChannel` is gone; refusals and bounce notices go through
  `ToastNotificationAPI` (what the friends panel already uses). The wait behind another transition, when it gives up after
  20 s, now writes `refused` and shows the join-failed line instead of only a warning.
- `FriendsListPanel.OnJoinClicked` / `OnSpectateClicked`: a press that comes back without joining (refused, or asked to
  confirm leaving a party) gives the row's button back; it stayed greyed until the next list rebuild, so the confirming
  second press had nothing to land on.
- The record: `joinPress <name>: <outcome>` from every way out of a press (`sent to the party layer`, `accepts their
  invite`, `asked to confirm leaving the party`, `no joinable party on the row`, `no party controller`, `dropped, inside
  the row's press cooldown`, `dropped, the row offers no join (<mode>)`, `profile card: dropped, its row is gone`).

**Held by:** `MenuGroupRestoreTests` (the planted defect: a group at alpha 0.6 with input off is named, healed, and a hidden
panel is left alone; the end of a blend leaves nothing to heal; `PartyInviteController` holds no `ToastChannel`).

**Reading the next one.** A press with `joinPress ...: sent to the party layer` and no `party InParty->JoiningParty` or
`refused` after it is the party layer. A press with no `joinPress` at all never reached the row: the pointer did not land
on the button (look for `menuGroupHealed` near it; if there is none, another surface was over the drawer).

**Hand test.** In the menu with another pilot listed and joinable: fly (double tap), come back, hover their avatar, press
JOIN on the card. Expect the connecting cover and a join; in the log `joinPress <name>: sent to the party layer`, then
`party InParty->JoiningParty`. `menuGroupHealed` should not appear; if it does, the heal caught the defect and the press
after it works.

## B68 - a guest dropped just before the launch, with no reason in either log (2026-12-30, cause likely, reasons now recorded, not played)

**Seen in:** `bugledger/belac` `net_20261229_172836_main` (host, `bleeding-edge` `8c817a6c976`) and `bugledger/bidipta`
`net_20261229_172122_main` (guest, `Ys-work` `37d8de1ea23`). Same `netConfig` hash on both.

**Timeline** (seconds after the guest's Play start, from the UTC stamps; the two PC clocks disagree by about 1-3 s, so the
order ACROSS machines inside those seconds is not evidence, the order within one machine is):

| t | Machine | What |
|---|---|---|
| 2933.4 | guest | the launch lobby closes (`open=False`), 22.9 s before the host launches |
| 2940.1 | host | `partyRemove beautiful B` |
| 2941.9 | host | `clientLeft 1` |
| 2943.2 | guest | both vessels despawn |
| 2943.7 | guest | the disconnect callback ("Host left/disconnected"), `bounce Host disconnected` |
| 2943.8 | guest | `Clearing session reference`; the SDK warns `Failed to stop session: session was never started` |
| 2956.3 | host | the Skim Race launch |

**Proven.** The guest's own NetworkManager was shut down on the guest's machine. In Netcode 2.13.3 a client whose link is
closed by the other end gets its disconnect callback first and despawns after (`DisconnectEventHandler`: callback, then
`Shutdown(true)`); one that shuts itself down despawns first (`ShutdownInternal`: despawn, then the connection). Here the
despawn came 0.5 s before the callback. The same log holds the opposite order at 3168 s, a drop from the other end. None
of our code did it: the guest's Party channel was on and no shutdown, leave or transition line precedes it, and
`ActiveSession` was still set. That leaves the Sessions SDK, which closes the link when it learns this player is no
longer in the session (the SDK's source could not be read here, so that step is by elimination).

**Every path that can remove a player, against this record:**

| Path | Verdict |
|---|---|
| Host ✕ (party slot, friends row), `party kick`: `KickPartyMemberAsync` | **Fits.** It takes the row off first and calls the service second, so `partyRemove` precedes `clientLeft` by a round trip. It logged only on the Party channel, which was off on the host |
| The lobby service removes the guest (dead websocket, 120 s, B65) | Unlikely. It removes the player from every lobby, and the host kept the guest's Online row (no `onlineRemove`) and the guest kept its presence lobby |
| Fair-play check (`CheckJoinedMemberPoolAsync`) | Out: it runs when a member joins; the guest had been in for 32 minutes |
| Two short party reads (`AbsenceStrikes`) | Out as the cause: it only takes the row off, nothing in the game disconnects a client for it |
| Guest's Leave, quit, a new join, offline, region change | Out: each writes a mark or clears the session before the link closes; none did |
| Relay drop, transport failure, freeze (B36, B45, B60) | Out: no `relayDrop`, no `stall`, and the guest closed the link itself |
| Session deleted (the host left) | Out: the guest joined the same session id again at 3168 s |
| Arcade lobby close and launch | Out: the lobby sync carries no removal, and the launch came 16 s later |

So: a kick is the likely cause, not a proven one. Only the host's player can say whether the ✕ was pressed.

**Changed (the record, not the behaviour).** Marks, one per event: on the host `partyKick <name>: by <method>`
and `partyGone <name>: <why>`; on the guest `sessionLost <why>` and `linkClosed by this machine | by the
host, or timed out; <Netcode's reason>`; on either `sessionLeft host|guest`
(`PartyDropReasons.cs`; the words are in `net_scenarios.py` MARKS). Nothing on the wire changed.

**Reading the next one.** `partyKick` on the host: a kick, and which button. `partyGone ... said they left` with
`sessionLeft guest` on the guest and no `sessionLost` or `linkClosed` before it: the guest left. The same with `sessionLost` and no `partyKick`: the lobby service did it.
`linkClosed by the host, or timed out` with no `sessionLost`: the link, not the party.

**Open, for a decision:** neither ✕ asks for confirmation, and a removed guest is told "Host disconnected", which is wrong.

**Held by:** `PartyDropReasonsTests` (7), run headless on Amoebius, not in Unity.

**Hand test:** `Docs/UNITY_VERIFICATION_CHECKLIST.md`, "Why a guest left the party".

## B69 - a join whose host has just left waits out its whole connection timeout (2026-12-30, fixed, not compiled in Unity, not played)

**Seen in:** `bidipta-20261229_172122` (`bleeding-edge` `37d8de1ea2`), Bug Ledger `E-1a19b98b0d`.

**Symptom.** Join on a pilot who is closing the game: the cover stays up for about 30 s more, then the menu comes back.

**Timeline (the joiner).** 3160.7 s Join pressed. 3165.0 s the Netcode client starts, 3167.6 s it is connected. 3168.0 s
`Host left/disconnected`, `HandleHostLoss queued - a transition is running`; 3168.1 s the network has stopped. 3168.3 s the UGS
join call returns. 3168.4 s the connection wait begins, with nothing running. 3198.4 s `Client connection not confirmed after
30s`, then the bounce.

**Root cause.** `NetworkTransitionService.WaitForClientConnectionAsync` ends early when it sees the client run and then stop.
Here both had happened before it began, so it treated the client as not started yet and used its whole limit (30 s in
`Bootstrap.unity`). The host loss was known all along, but a queued loss was read only when the transition ended
(`EndTransition`, B42). The ready wait (30 s) and the spectate wait (45 s) did not listen for it either.

**Fix.** `PartyInviteController`, both join paths (Accept; Join, Spectate and Rejoin): the three waits run through
`WaitUnlessHostLostAsync`, which ends them once a host loss was reported since the join began AND Netcode has stopped
(`PartyJoinGate.JoinLostItsHost`). The record is cleared after the join's own shutdown, so the disconnect that shutdown raises
does not count, and a loss from an attempt the join has replaced does not count while the new client runs. One bounce with the
join-failed line; it takes the queued loss with it, so no second bounce follows. The limit on queued bounces is unchanged.

**Held by:** `PartyJoinHostLossTests`. In a log: a `joinHostLost <flow>: Host disconnected` mark, then `bounce`, within a second
of the UGS join call returning.

**Hand test.** `Docs/UNITY_VERIFICATION_CHECKLIST.md`, B69.
