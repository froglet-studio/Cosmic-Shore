# Multiplayer: where it stands (report for Yash)

**From:** every multiplayer test log sent 8-12 Dec 2026, read with `python3 Tools/Build/net_logs.py collect` and
`show <n>`, against `Docs/PartySystem/BUGS.md`. Written 2026-12-13. The tests ran on `bleeding-edge` `7bf311c346`
(8 Dec) and `ce530747aa` (11 Dec), which carry the 7-8 Dec fixes B57, B58, B59 (protocol 45), B60-B64 and B65. The
report on the 2-5 Dec tests (2026-12-07) and the one before it (2026-10-24) are in this file's git history.

## 1. In one minute

- **Four players, three sessions, eleven games, nobody fell out of a match.** 8 Dec: Caleb, Dragun, Lion and Kyoki
  formed and re-formed parties of four and played Flitstrike, Shockfront, Pod Hunt, Undertow, Tapestry and Glasshouse.
  11 Dec: Kyoki, Caleb, "medium child" (will) and Lion played a Maelstrom (Skim Race, Breach, Switchback, Redline,
  Breakwater) in Caleb's party.
- **B57 is fixed in play.** In all eight joins the joiner's party tree listed every member at the moment it was seated,
  against 17-20 s on 5 Dec.
- **B56 now holds on Dragun's machine.** 0 refused (429) requests in both of his 8 Dec sessions, against 2,700-6,900 on
  3-4 Dec; his joins seated on the first press and he readied for Undertow, Tapestry and Glasshouse.
- **B65's lobby reconnect worked twice live.** Kyoki's lobby websocket failed twice on 11 Dec; both times the game told
  the lobby service it was still there (`lobbyReconnect ... ok (3/3)`) and nobody was removed from the party.
- **B59 did not come back:** no Netcode RPC permission error on any host, across 11 launches and returns with guests
  and four guests leaving. Corrected 2026-12-20: the Bug Ledger has it on a Serpent on 8 Dec 00:15 UTC on a build with the fix (`NetworkVesselImpactor`, not covered by it); the second half covers the vessel's seven other owner-only RPCs (protocol 57), not played.
- **B58 is not proven yet.** Two host drops, no "party is full" refusal, but nobody pressed Join in the gap.
- Joins are faster: press to seated 3.7-6.9 s (5 Dec: 6.0-13.8 s).

## 2. The tests read

| Test (`net_logs.py` id) | Who (logs from) | What happened |
|---|---|---|
| `shombith+belac-20261208_194050` | Dragun (host), Caleb, Lion, Kyoki (Dragun, Caleb) | Party of four; Lion left at 403.8 s and was invited back at 474 s; at 501.6 s Dragun's party ended (his log shows the leave path, `ClearJoinedParty did not complete within 3s - proceeding with leave`), Caleb was bounced "Host disconnected" and re-hosted in 11.6 s; the four re-formed by joins in 4.4-6.9 s; Tapestry and Glasshouse played |
| `belac+shombith-20261208_201751` | Caleb (host), Dragun, Lion, Kyoki (Caleb, Dragun) | Party of four in under two minutes; Dragun left at 159 s (`leaverToAI`), re-joined in 6.9 s; Flitstrike, Shockfront, Pod Hunt, Undertow played |
| `gradi+belac+will-20261211_231425` | Caleb (host), Kyoki, medium child, Lion (Kyoki, Caleb, will) | Party of four; a Maelstrom of five games; Lion and medium child left cleanly; Caleb's party ended (his log stops at 1876 s; Kyoki was bounced "Host disconnected" at 2083.9 s) and Kyoki re-hosted in 12.4 s; Kyoki then stayed in the menu to 9448 s |
| `yskha-20261212_*`, `gradi-20261212_213056` | Lion, Kyoki alone | Solo; nothing multiplayer |

Per player: Dragun 0 refused requests in both sessions, longest freeze 3.5 s and 4.0 s; Caleb 0-4; Kyoki 7 over 2.6 hours,
longest freeze 6.2 s (scene loads: `Application.Integrate Assets in Background` 2.6-5.1 s); will 3. Every freeze was
under the 9 s that drops a Relay connection; no `relayDrop`. Lion's and Kyoki's 8 Dec logs and Lion's 11 Dec log
did not arrive. Only Caleb picked **multiplayer** in the test-purpose picker on 8 Dec; everyone else picked **play**,
so their Party and NetworkFlow channels were off (errors are logged either way).

## 3. What these tests proved

| Item | Evidence |
|---|---|
| B57: the joiner's tree is complete at the join | Every joiner's `partyAdd` lines for all members carry the same timestamp as its `JoiningParty->InParty`: will 297.8 s, Kyoki 346.6 s (four members), Caleb 386.0 s and 568.2 s, Dragun 51.0 s, 195.9 s, 536.3 s, 597.1 s |
| B56 on Dragun's machine | 429s 0 and 0; no `UpdateLocalPlayerProperties failed` burst; `readyGate ... Dragungungungun pressed Ready` for Undertow, Tapestry, Glasshouse |
| B65: the lobby websocket reconnect | Kyoki, a guest: `lobbySocketLost` at 1493.8 s, `lobbyReconnect party/presence ok` at 5, 40 and 80 s, still in the party 590 s later; again at 9367.3 s while hosting alone |
| B59: no permission errors | Caleb hosted 9 launches and returns with guests: 0 errors in both logs |
| B21: a leaver's ship flies on under AI | `leaverToAI Dragungungungun` at 159.1 s, re-joined at 195.9 s |
| B40 again | will cleared a stale membership (`staleMembership clear 1/2`) and joined on the first press |
| Ready gates | 11 `readyGate` passes, one per game |

Press to seated: will 5.8 s (with a clear), Kyoki 3.7 s, Caleb 4.4 s and 4.9 s, Dragun 6.0-6.9 s.

## 4. Open bugs, by priority

| # | What | Evidence | State |
|---|---|---|---|
| B58 | After a host drop, a Join on a bounced member is refused "party is full" | Not exercised: in both drops the only observers were bounced members themselves, whose lists refresh after their own re-host (rows turned 1/4 at 519.5-523.6 s, 4 s after each re-host); nobody pressed Join in the gap | 🟡 fixed 7 Dec; the leaver's half (a host or guest who presses Leave kept advertising the party for up to 17.5 s) fixed 19 Dec; hand tests owed |
| B45 / B36 | Relay drops after a long freeze | Seen again 22 Dec: Soncub's editor froze 82.5 s and 142.2 s in Tollway, both in the GPU read-back (`UpdateAsyncReadbackManager`) while the editor filmed the match; both dropped Relay. Scene loads on current logs are 3-7 s | 🔴 a filmed match under 20 fps now stops its film (28 Dec), not played; cause not proven on a GPU. 30 Dec: a party now outlasts a freeze of up to 20 s (the transport's disconnect timeout, 10 s before; Relay itself keeps a frozen party member), not played; a solo host frozen past 10 s is still dropped |
| B52 | Editor host + built guest: in-scene NetworkObject sync failure | Root-caused 20 Dec: cloned scenes carried their donor's network ids for `Game` and `Cell` (154 of 183 stale on 27 Nov); corrected 1 Dec, now a ship gate | 🟡 fixed, not retested (all tests since were editors only) |
| B60-B64 | Relay "not connected" flood, Play stopped during a create, Lobby SDK event errors, an invite during a session swap, a crystal RPC during a restart | None of these situations came up | 🟡 fixed 8 Dec, not played |

Not explained yet, from these tests:
- **394 `No projectile factory found to release projectile!` warnings** in the 11 Dec test, in seven bursts of 32-74:
  five on Caleb's machine (scene changes, and medium child's leave at 1733 s), one on will's (a scene change) and one on
  Kyoki's (the host drop, 2084.7 s). Corrected 2026-12-19: the first read put all 394 on Kyoki's machine at the host
  drop. Cause: a round in the air outlives its shooter; the vessel and the projectile factory on it are destroyed, and
  each round then ends its flight with no pool to go back to. **Fixed 2026-12-19** (`claude/awesome-edison-92t0hw`,
  `ProjectileHome`): such a round leaves the scene without a word; a round never given a factory still warns.
  Ref-compiled, not compiled in Unity, not played.
- **Vivox `HTTP/1.1 403 Forbidden`** on Kyoki's machine again (11 Dec, 4729.5 s): not party code; for whoever owns
  voice.
- Why Dragun's party ended at 501.6 s: his log shows a leave, not a crash; if he did not press Leave, the next log with
  his Party channel on will say.

## 5. Next TODOs, in order

1. **B58 hand test**: four in a party, the host stops Play, a fifth pilot who was NOT in the party presses Join on a
   bounced member within 30 s (and one bounced member presses Join on another). Expect a seat or "that party has
   ended", never "full".
   And the leaver's half (fixed 2026-12-19): the host presses Leave instead; the fifth pilot sees the host's row go
   to 1/4 within about 3 s (`advertiseSolo leave` in the host's log).
2. **Play the projectile fix**: one multiplayer Maelstrom with a Sparrow in it; expect no `No projectile factory`
   warning at a scene change, a leave or a host drop (fixed 2026-12-19, not played).
3. **B52 retest**: one match with a built guest and an editor host of the same commit; expect no `NetworkPrefab hash was not found` (root-caused and fixed, see `Docs/PartySystem/BUGS.md` B52).
4. **B60-B64** stay "fixed, not played" until their situations come up; read for them in every log.
5. Ask testers to pick **multiplayer** in the test-purpose picker, so the Party and NetworkFlow channels explain the next
   unexplained drop.

## 6. Tests for the next session

Everyone pulls `bleeding-edge`, picks **multiplayer** in the test-purpose picker, plays, and stops Play normally so
the logs send themselves. Then `net_logs.py show 1` is read for the marks named here.

| # | Test | Expect | Marks to read |
|---|---|---|---|
| 1 | Four in a party; the host stops Play; a fifth pilot presses Join on a bounced member within 30 s | A seat or "no longer available", never "party is full" | `bounce Host disconnected`, `onlineRow <name> 1/4` within 3 s on the fifth pilot, `refused` |
| 2 | A built guest joins an editor host and plays one match | No `NetworkPrefab hash was not found` on the guest | guest errors at the launch |
| 3 | A guest leaves mid-match | Its ship flies on under AI; no RPC permission error and no projectile warnings on the host | `leaverToAI`, host errors and warnings |
| 4 | Idle 5 min in a party of four in the menu | 429s 0-2 per player, no row changes without a cause | `429s`, `onlineRow` count |

### Pending hand test: the arcade launch seats each pilot where their chip showed (#2894, not yet done)

On bleeding-edge since 2026-12-13 ([#2894](https://github.com/froglet-studio/Cosmic-Shore/pull/2894)); not tested in
Unity yet. Pull `bleeding-edge`, play **SkimRace** solo with your chip on **Ruby**, go back to the menu, open
**Slingshot** with your chip on Ruby and press Start. Expect: you fly Ruby, and the end screen lists **three pilots, one
per domain** (the ladder, not the two-team Gold-vs-Jade board). If a red `[ArcadeLaunch] ... was moved to ... by:` line
shows in the console, press Send to Claude: its stack names the code that moved you. The full list, with Play Again and
a party guest, is "Arcade launch: a pilot flies the domain they pressed Start on" in `Docs/UNITY_VERIFICATION_CHECKLIST.md`.
