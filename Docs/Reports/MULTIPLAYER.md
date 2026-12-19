# Multiplayer: where it stands (report for Yash)

**From:** every multiplayer test log sent 2-5 Dec 2026, read with `python3 Tools/Build/net_logs.py collect` and
`show <n>`, against `Docs/PartySystem/BUGS.md`. Written 2026-12-07. The newest test ran on `bleeding-edge`
`a167109b56` and its neighbours, which carry B40 again (#2566), the save-flood fix B56 and the roster marks (#2584),
and the test-purpose picker (#2585). The earlier report (2026-10-24) is in this file's git history.

## 1. In one minute

- **Four players formed one party and played a full session.** On 5 Dec Lion (Yash), RedshirtBrownpants (Caleb),
  Soncub and Kyoki (Garrett) joined Caleb's party within four minutes of his hosting it and played nine games in a row (Waystation,
  Slingshot, Thresher Time, Decoy Run, Skein, Reefbuild, Gorge, Ice Shelf, Den Builder), then re-formed under Kyoki
  as three and played Dustup, Snap and Slingshot. Nobody fell out of a match.
- **The UGS flood is gone for these four.** 0-6 refused (429) requests per player over up to 90 minutes, against
  2,700-6,900 for Dragun's machine on 3-4 Dec. Dragun was not in this test, so B56 is not proven on his machine.
- **B40 again holds.** Kyoki's three joins hit a stale lobby membership, cleared it (`staleMembership clear 1/2`,
  `2/2`) and joined on the first press every time. No red join error.
- **The roster marks answer "the UI is late".** Members already in a party see a joiner within 0-5 s, often before
  the joiner's own screen says InParty. **The joiner** sees only itself and the host for **17-20 s** (B57). After a
  host drop, the others keep showing the dead party as "4/4" for about 20 s, and a join in that window is refused
  "party is full" (B58).
- **New:** after a guest left a match, the host logged 14 Netcode RPC permission errors on a Stoat (B59).

## 2. The tests read

| Test (`net_logs.py` id) | Who | What happened |
|---|---|---|
| `yskha+belac+owner+gradi-20261205_194756` | Lion, Caleb (host), Soncub, Kyoki | Four-player party in four minutes, nine games, host left at 38.8 min; re-formed under Kyoki (three players), three more games; Lion left mid-Snap, his ship flew on under AI, he rejoined |
| `gradi-20261204_225441`, `gradi-20261204_222854` | Kyoki with Lion | Two-player party; one host drop, re-hosted and re-joined in 27 s; one Thresher Time match |
| `yskha-20261204_205711` | Lion alone | Solo for 30 minutes, then `party session gone server-side` (B48 shape) and a clean re-host |
| `yskha+belac+gradi+shombith-20261203_235353` | Lion, Caleb, Kyoki, Dragun | The save flood on Dragun's machine (B56), his five joins dropped after 30 s each |

Per player in the 5 Dec test: Lion 1 refused request, 774 lobby reads, longest freeze 3.6 s; Caleb 2, 263, none over 3 s;
Soncub 0, 584, 7.8 s; Kyoki 6, 740, 4.2 s. Every freeze was a scene change and under the 9 s that drops a Relay
connection; no `relayDrop`. Three of the four had picked **multiplayer** in the test-purpose picker; Kyoki picked
**play**, so his Party and NetworkFlow channels were off.

## 3. What the 5 Dec test proved

| Item | Evidence |
|---|---|
| B40 again: a stale membership no longer breaks the first join | Kyoki at 479.5 s, 2355.5 s; on 4 Dec at 103.3 s: cleared, joined, no `JoinPartyDirect error` |
| B56: no save flood | 429s 0-6 per player; no `UpdateLocalPlayerProperties failed` burst |
| B21: a leaver's ship flies on under AI | `leaverToAI Lion` at 4955.7 s, his rejoin seated at 5020.7 s |
| Ready gates across a long session | 11 `readyGate` passes, one per game |
| Roster marks and the test-purpose picker | `partyAdd`, `onlineRow`, `testPurpose` on every player |

How long a join takes, press to seated: Lion 7.0 s, Soncub 9.7 s, Kyoki 8.8 s (with two clears), Kyoki into Lion's
party 13.8 s (two clears), Lion into Soncub's 6.0 s.

## 4. Open bugs, by priority

| # | What | Evidence | State |
|---|---|---|---|
| B57 | A joiner's party tree shows only itself and the host for 17-20 s | Soncub missed Lion for 19.8 s (439.5 -> 459.3 s), Kyoki missed Lion and Soncub for 17.5 s, Soncub missed Lion 17.0 s, Lion missed Soncub 19.5 s | 🟠 root-caused: `JoinPartyDirectAsync` seeds the roster with the joiner and the host only and leaves the rest to "the next refresh tick", which is the 20 s safety poll |
| B58 | After a host drop the others advertise the dead party ("4/4 ours") until their new solo party is up; a join then is refused "party is full" | Caleb left at about 2328 s; Kyoki pressed Join on Soncub at 2348.7 s and was refused "Soncub's party is full."; Soncub's row turned 1/4 0.2 s later | 🔴 open: the bounce does not publish the new state before the 6-20 s re-host |
| B59 | After a guest left a match, the host logged `[Netcode] Rpc message received from a client without permission` on `Stoat(Clone)` 14 times | Kyoki's log, 5397 s and 5509 s, right after `clientLeft 2` | 🔴 open, not root-caused (Kyoki's channels were off) |
| B45 / B36 | Relay drops after a long freeze | Dragun's machine, 3-4 Dec (15-16 s freezes) | 🔴 / 🟠 as before |
| B52 | Editor host + built guest: in-scene NetworkObject sync failure | not seen in these tests (all editors) | 🔴 as before |

Not explained yet, from the 5 Dec test (no log channel says why):
- At 2366.4 s Lion's Join on Soncub was refused "Soncub's party is no longer available" while Soncub's row showed 1/4 and joinable.
- At 2393.7 s Lion's party with Kyoki ended (`ClearJoinedParty did not complete within 3s`, Kyoki bounced "Host
  disconnected"), followed by two SDK exceptions on Lion's machine: `An item with the same key has already been
  added` and `lobby not found`.
- While Kyoki's join cleared its stale membership (479-489 s), Soncub's and Lion's trees showed Kyoki join, leave and
  join again within 4 s.
- Two `HTTP/1.1 403 Forbidden` errors (Kyoki, 4 and 5 Dec) and a Vivox `'server' is null or empty` exception at boot:
  not party code; worth one look by whoever owns voice and cloud data.

## 5. Next TODOs, in order

1. **Fix B57**: right after a join, fill the party tree from the joined session's own player list (no extra GET), on
   the direct-join, invite-accept and rejoin paths. Expect: the joiner's tree complete in under 2 s.
2. **Fix B58**: when a guest is bounced "Host disconnected", publish party size 1 and no session at once, before the
   re-host; the join pre-flight says "that party has ended" for a session it saw drop, not "full".
3. **Diagnose B59** from the next log with the Party, NetworkFlow and ArcadeMatch channels on (pick **multiplayer** in
   the test-purpose picker): which RPC on the Stoat, sent by whom, after which leave.
4. **Lion's party ending at 2393.7 s** and the "no longer available" refusal: the same log will say why.
5. **Dragun's machine**: a test with him on current `bleeding-edge`, picker on **multiplayer**, to prove B56 there and
   to see why his ship never readied in 30 s on 3 Dec.

## 6. Tests for the next session

Everyone pulls `bleeding-edge`, picks **multiplayer** in the test-purpose picker, plays, and stops Play normally so
the logs send themselves. Then `net_logs.py show 1` is read for the marks named here.

| # | Test | Expect | Marks to read |
|---|---|---|---|
| 1 | Three players in A's party; a fourth joins | On the joiner, every member listed within 2 s of seating (after the B57 fix; today 17-20 s) | the joiner's `party JoiningParty->InParty`, then its `partyAdd` lines |
| 2 | Four in a party; the host stops Play | The other three re-host; a Join on any of them within 30 s seats, never "party is full" | `bounce Host disconnected`, `refused`, `onlineRow <name> 1/4` |
| 3 | A guest leaves mid-match (Stoat in the match) | Its ship flies on under AI, no RPC permission error on the host | `leaverToAI`, host errors |
| 4 | Dragun joins a three-player party | Seated on the first press, his ship ready in under 30 s, 429s under 10 | his `testPurpose`, `party`, 429s, `stall` |
| 5 | Idle 5 min in a party of four in the menu | 429s 0-2 per player, no row changes without a cause | `429s`, `onlineRow` count |

### Pending hand test: the arcade launch seats each pilot where their chip showed (#2894, not yet done)

On bleeding-edge since 2026-12-13 ([#2894](https://github.com/froglet-studio/Cosmic-Shore/pull/2894)); not tested in
Unity yet. Pull `bleeding-edge`, play **SkimRace** solo with your chip on **Ruby**, go back to the menu, open
**Slingshot** with your chip on Ruby and press Start. Expect: you fly Ruby, and the end screen lists **three pilots, one
per domain** (the ladder, not the two-team Gold-vs-Jade board). If a red `[ArcadeLaunch] ... was moved to ... by:` line
shows in the console, press Send to Claude: its stack names the code that moved you. The full list, with Play Again and
a party guest, is "Arcade launch: a pilot flies the domain they pressed Start on" in `Docs/UNITY_VERIFICATION_CHECKLIST.md`.
