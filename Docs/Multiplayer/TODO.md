# Multiplayer to-do list and roadmap

The one live list. Updated 2026-12-07 (the "Now" block) from the 5 Dec test; the rest 2026-11-02 from the code on `Ys-bleeding-edge`. Per-system detail lives in the linked TODO files; this list says what state each item is in.

## Now: from the 5 Dec four-player test (2026-12-07, [`../Reports/MULTIPLAYER.md`](../Reports/MULTIPLAYER.md))

1. **Fix B57**: fill a joiner's party tree from the joined session right after the join (today 17-20 s late).
2. **Fix B58**: a "Host disconnected" bounce publishes party size 1 at once, so nobody is refused "party is full".
3. **Diagnose B59** (Stoat RPC permission errors after a guest left) from a log with the multiplayer channels on.
4. **A four-player test with Dragun** on current `bleeding-edge`, picker on **multiplayer**: B56 on his machine, his
   30 s ready timeout of 3 Dec.
5. **Run the report's §6 tests** after each fix; the roster marks give the seconds.

## Earlier: verify what landed

1. **Run [`TEST_CHECKLIST.md`](TEST_CHECKLIST.md) in MPPM with 4 players** (not run yet). It covers the four lobby fixes, RTT, transform tuning, the score guard and rejoin.
2. **Fix or triage `OfflineSessionTests.Case4`** (the one failing multiplayer EditMode test, [`TESTS.md`](TESTS.md)).
3. **Two-machine retest of B39-B44** and the B46 / B47 rejoin faults (B47 fix `b6c5ad826` landed; needs the retest) ([`BUGS.md`](BUGS.md)).
4. **B36 / B45 boot order**: owner decision to start the Relay host after the menu is up.

## Next: test automation

5. **MPPM play-mode scenarios** (4 virtual players, scripted) so the checklist runs without a person.
6. **Auto host/join harness**: a dev build or MPPM entry point that hosts or joins from the command line and logs presence, converge, ready, RTT and roster drift, so a multi-instance smoke test can run headless. **Built 2026-11-21** on `Ys-bleeding-edge` (`MultiplayerAutoPilot`, `Tools/Build/mp_auto.py`): it hosts or joins and reports each step; 2 and 4 built players passed on one PC on 2026-11-22 (checklist "Automatic host and join"); a launched match is covered since 2026-11-22 (`-csMpLaunch <mode>`: 2 players pass, 4 fail on the return to the menu, B45); `-csMpPartyLog` switches the Party channel on. Two machines are not covered. RTT and roster drift are not logged yet.
7. **Two-client party accept play-mode test**: `PartyAcceptFlowPlayModeTests` is a placeholder (TODO at line 83) no longer: `TwoStandalonePlayers_HostAndJoin_BothReachTheParty` runs two built players when `CS_MP_PLAYER` names one (2026-11-21), and skips otherwise. Plan Tests 2 and 3 are still manual.
8. **`NetworkMonitor.BoostPolling`**: `PartyInviteController.cs:182` TODO, poll faster right after an invite; not built.
9. Rebuild the Amoebius edit-mode suite (fill the 102 engine APIs).

## Then: netcode roadmap ([`MULTIPLAYER_ARCHITECTURE.md`](MULTIPLAYER_ARCHITECTURE.md) §4 / §5)

| Item | State |
|---|---|
| RTT sampling, overlay Network section, poor-connection badge | ✅ Done 2026-11-01 |
| RTT on the party panel and the scoreboard | ⬜ Not started |
| NetworkTransform tuning, time resync | ✅ Done (needs the simulator check, checklist §5) |
| `HitReportGuard` on prism reports | ✅ Done |
| `ServerScoreGate` / Cloud Code `weekly-score` | 🟡 Built, gated off until the script and Access Control policy are deployed ([`../../Tools/UGS/README.md`](../../Tools/UGS/README.md)) |
| Mid-match rejoin | ✅ Exists; B47 double init fixed `b6c5ad826`; B46 missing name open |
| Party-level reconnection grace period | ⬜ Not started |
| Host migration | ⬜ Not started (listen server; a host loss ends the match) |
| Party-wide Relay region selection | ⬜ Not started |
| NGO message/profiling metrics off on release builds | ✅ Done `d731a3142` (~1.7 KB GC/frame saved) |
| Packed inputs / bandwidth beyond transform settings | ⏸ Skipped, not needed at 4 players |
| Movement anti-cheat beyond observe-only | ⏸ Later ([`../AntiCheat/README.md`](../AntiCheat/README.md)) |

## Per-system backlogs

- Presence: [`../PresenceSystem/TODOS.md`](../PresenceSystem/TODOS.md) (P1, P2, P4-P7 open; P3 done)
- Party: [`../PartySystem/TODOS.md`](../PartySystem/TODOS.md) (TODO-1 re-scoped; 5-8, 10-12 open; 2, 3, 9 done)
- Network diagnostics: [`../NetworkDiagnostics/TODOS.md`](../NetworkDiagnostics/TODOS.md) (TODO-1 to 8 open)
- Refactors: [`../PartySystem/REFACTOR.md`](../PartySystem/REFACTOR.md), [`../PresenceSystem/REFACTOR.md`](../PresenceSystem/REFACTOR.md)
- Launch hardening blocks: [`../MULTIPLAYER_START_HERE.md`](../MULTIPLAYER_START_HERE.md) §4, [`../MultiplayerArchitecture/HARDENING_PLAN_STEAM_LAUNCH.md`](../MultiplayerArchitecture/HARDENING_PLAN_STEAM_LAUNCH.md)
