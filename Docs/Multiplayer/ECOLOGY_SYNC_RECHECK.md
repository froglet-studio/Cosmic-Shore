# Ecology sync: the recheck before the first editor session

Yash, 2026-12-13: "run a recheck session which gonna test our task and solution once more, and catch the issues
beforehand I try it in unity editor".

Branch `claude/ecosync-recheck`. It started on the integration branch `claude/gracious-johnson-apjdmy` at `16c3fd2bd3`
(S1-S4, protocol 53) and, once Yash said go on S5, merged that branch again at `6c4ab50b0c` (S5 merged, protocol 54).
S5 is rechecked here as part of the whole. No wire struct, variable or RPC was changed by the recheck. The plan is
[`ECOLOGY_SYNC_PLAN.md`](ECOLOGY_SYNC_PLAN.md); the design is [`../ECOSYSTEM_NETWORK_SYNC.md`](../ECOSYSTEM_NETWORK_SYNC.md).

**The short version.** The merged work had two blockers and thirteen smaller seam bugs. All fifteen are fixed here, each
with a headless case that fails without the fix. Eight things are left open because they are design decisions (§4).
Nothing was compiled in Unity, run as an EditMode test in Unity, or played: there is no editor in a cloud session. What
did run is in §2, with exact counts. The one ordered editor run that replaces the S1-S5 hand tests is in
[`../UNITY_VERIFICATION_CHECKLIST.md`](../UNITY_VERIFICATION_CHECKLIST.md) (the first entry), and the risks only the
editor can close are ranked in §5.

## 1. Findings

Severity: **blocker** = the headline test (E1, "P2 joins P1's lava lamp") fails for every player; **high** = a visible
wrong world on a normal path; **medium** = wrong on a less common path, or visible but self-healing; **low** = hardening.

| # | Severity | Slice, where | The scenario | State |
|---|---|---|---|---|
| 1 | **Blocker** | S2, `FaunaPopulationSync` | A host's lava lamp is alive before its session is: the boot loads Menu_Main and grows the cell BEFORE the Relay host starts (B36), and so do the leave-party and bounce paths. The stream heard of a creature only at its birth, so everything born before the session started was on no stream. A guest who joined was sent only later births and skipped seeding the rest. Measured on the unfixed branch: 9 of the host's 9 networked creatures missing on the guest | Fixed `b9fc0df8`: the stream adopts the standing population when it spawns |
| 2 | **Blocker** | S3, `FloraNetworkSync` | The same for the forest: a planting was registered only while the slot list was spawned. Measured on the unfixed branch: 0 to 2 of the host's 8 plants on the guest | Fixed `5e476de8`: the list is rebuilt from the standing forest when it spawns |
| 3 | High | S1, `CellNetworkSync.OnNetworkSpawn` | The guest reconciled with the host's config inside `OnNetworkSpawn`, which runs before `FloraNetworkSync` and `FaunaPopulationSync` spawn on the same object. A boot resumed from there seeded the world while the flora gate still read "not replicated": the guest planted the whole forest itself, then received it again (8 extra plants of 8). A swap started from there raised `ConfigChosen` before either population sync had subscribed | Fixed `39cdd28c`: the guest reconciles on its next `Update` |
| 4 | High | S1, `Cell.CanPlaceReplicatedLife` | A guest that joins with a world of its own still standing (no scene reload, or after the 10 s fallback) took the host's forest and fauna into that world for a frame, with profile indices resolved against its own config, just before retiring it. Found by `/code-review` on this branch's own fix for #3 | Fixed `39cdd28c`: nothing replicated is placed into a world the host did not choose |
| 5 | High | S1, `CellNetworkSync` | The host's session starts while its cell is mid-swap (the player picked a world before the Relay host came up). The swap's `ConfigChosen` was raised to nobody and `OnNetworkSpawn` published the config that was leaving. Guests stood on the old world for good | Fixed `39cdd28c`: the host publishes the config it stands on when a swap ends |
| 6 | Medium | S1, `Cell.ReleaseHostConfig` | A latch on replay: `_configFromHost` outlived the host. A guest that lost its host and met another on the same config, without a scene reload, "adopted" it and kept the first host's world | Fixed `39cdd28c` |
| 7 | Medium | S2, `FaunaPopulationSync.Streams` | The fauna client gate asked only whether the stream component is enabled; the flora gate asks whether its list is spawned. A guest whose cell's NetworkObject never arrived grew its flora after the fallback and none of its networked fauna (3 creatures of 12) | Fixed `b9fc0df8`: both gates ask "spawned" |
| 8 | Medium | S2, the pose stream | A creature that stopped was not sent again until the keep-alive, a second later. The puppet kept the old velocity, swam past the stop and snapped back. Measured: 15 u past a 30 u/s stop | Fixed `b9fc0df8`: one more sample at rest; 0 u on a clean link |
| 9 | Low | S2, `OnRequest`, `Send` | A guest's shot report carries a killer name the host sent on to every guest unbounded (1,249 bytes in a stream that promises 1,100), and a send that threw left its message in the buffer to be thrown again on every flush | Fixed `b9fc0df8`: a name over 64 characters credits nobody; `Send` empties its buffer in a `finally` |
| 10 | Medium | S4, `ShapeshifterFauna`, `ShapeshifterColony`, `WormFauna` | Latches on replay: each published its form or topology "once". With #1's adoption, and with a host that restarts its session in place, a creature taken onto a stream a second time never sent its state. Measured: the guest's shapeshifter rested in form 3, the host's in 7. The leash mark had the same gap | Fixed `b9fc0df8` (`Fauna.OnStreamBound`, the leash mark) and `ba57d52f` (the three classes) |
| 11 | Medium | S4, `WormFauna.Replication` | A segment's member key is the low 7 bits of an id that comes from one counter for every worm. An old segment and a regrowth 128 ids later shared a key, and a prism loss on either was dropped on every peer, in both directions | Fixed `ba57d52f`: an id is chosen whose key is free in its own chain. No wire change |
| 12 | Low | S3, `TryNameSpecies` | A plant that buds during a swap's suction was named by its index in the profile that was leaving; every peer resolved it against the new one (a cactus on the host, a gyroid on the guest) | Fixed `5e476de8`: named by the catalog while the cell is swapping |
| 13 | Medium, older than this work | S3, `ServerRegister` | A plant destroyed without dying (a replay's `Cell.ResetCell`) kept its slot Alive: the list grew by a forest a round, and a guest joining in round 3 planted 32 plants for the host's 8. It matters now that all 320 species replicate | Fixed `5e476de8`: such a slot is released on the next planting |
| 14 | Medium | S5, `SwarmFauna`, `NcaCreatureFauna` | The same latches as #10. A swarm publishes its census only when it changes, an NCA creature its wounds and age only while it grows or is hurt. One that stood before the host's session, or through a second session, sent nothing: the guest's swarm hatched its authored 40 members against the host's 55 and followed no census; the guest's lizard stayed a newborn body | Fixed in the S5 commit: both clear their published state in `OnStreamBound`. Proven on the harness's models of the two classes (the real ones are Unity-bound) |
| 15 | Low | S5, `ServerOnS5Request` | A guest's bite on an NCA creature is credited to the name the guest sends; the rule of #9 was not applied to this request | Fixed in the S5 commit: the same 64-character rule |

Each fix was reverted alone and the harness run again; the case named in its commit message turned red each time.

**Not bugs, checked.** The reliable event order (birth, extra state, prism loss, death) cannot be reordered against
itself. A pose ahead of its birth is dropped and the next one lands. A second swap asked during a swap is refused on the
host and nothing is left half-done. Kill attribution runs once, on the host. A late joiner is sent nothing of a creature
that is already withering. Solo, offline, a solo host, a tool scene and a guest in a cell with no stream all keep
seeding and swapping locally (the authority, stream, seeding, swap-route and boot-wait rules were run over every input).
Menu_Main's four added components have unique fileIDs, their `m_AddedComponents` entries match, the NetworkObject's
hash passes `check_network_prefab_hashes.py`, and all 90 scenes and prefabs with a `CellNetworkSync` carry one
`FloraNetworkSync` and one `FaunaPopulationSync` with the catalog and the cell assigned. No fake-null (`??`, `?.` on a
Unity object), no `await`, no null guard on a SOAP event and no un-spawned NetworkObject was added by the slices.

## 2. What ran, and what did not

| Route | Result |
|---|---|
| `Tools/Build/ecology_sync_harness` (new) | **117 cases ran, 117 passed, 0 failed; 7 could not run; 4 open findings measured.** `--self-test`: 6 of 6 planted defects caught |
| The same harness on the unfixed integration branch (`--base`, before S5 and before the later cases were added) | 78 of 90 passed, **12 failed** (every join scenario: findings 1 and 2) |
| `unity_refcompile`, player and editor | 0 errors in project code (not a Unity compile) |
| `prisma_edit_mode_tests` (Amoebius) | **Does not build**: 40 compile errors, all in the engine's Netcode surface, none in game logic (§6). 0 tests ran |
| `verify_unity.sh` | No editor here ("no Unity editor for 6000.3.17f1"). 0 tests ran. It exits 0 when it finds no editor |
| Ship gates | Five red, all red on the base branch too and none in this work: `doc_summaries` (StoatSlingExecutor), `card_short_lines` (Fulmen), `colour_trace` (SwarmFauna), `colour_grade`, the pilot portrait drift. `generated_assets`, red in S4's hand-off, is green. The two new gates (`ecology_sync_harness`, its self-test) are green |

**The slices' EditMode test files**, compiled unmodified and run through an NUnit stand-in:

| File | Ran | Passed | Could not run |
|---|---|---|---|
| `FaunaStreamWireTests` | 15 | 15 | 0 |
| `FaunaStreamAuthorityTests` (7, plus 3 added here) | 10 | 10 | 0. One case checks `StreamFlies` against stand-in classes; the harness checks their inheritance against the shipped declarations |
| `EcologyNetworkAuthorityTests` | 4 | 4 | 0 |
| `CellConfigReplicationTests` | 17 | 17 | 0 |
| `FloraSlotDataTests` (12, plus 1 added here) | 9 | 9 | 4: they run `Plant` on the real `BorromeanFlora`, `BeeHiveFlora`, `BreathingCrystalFlora`, and read `SnapTrapFlora` / `PhysarumSclerotium` |
| `VirtualBodyWireTests` (S5) | 15 | 15 | 0. Its `StreamFlies` case runs against stand-in classes, as above |
| `EcologySpeciesCatalogTests` | 0 | 0 | 3: they load assets through `AssetDatabase`. `author_ecology_species_catalog.py --check` holds the same facts and is green |
| `ShapeshifterTests`, the 7 S4 cases | 6, ported | 6 | The file needs `UnityEditor`, so the pure cases were copied into the harness: the form, kaiju and worm round trips, member-prism packing, the puppet rule, the prism-loss bound. The kaiju case reads the shipped library. `TheShapeshiftersFlyOnTheStream` and the worm case's config scan need assets and did not run |

**The harness's own cases.** 16 wire cases (the truth tables over every input, quantization clamps, a NaN pose, the
catalog's None, an oversized extra payload, worm segment keys). 8 fuzz cases (20,000 random round trips each of the
stream's structs, the flora slot, the form, kaiju and worm payloads; every truncation of a topology refused; 15,000
random and truncated messages into the real `OnEvents`, `OnPoses` and `OnRequest`, S5's two requests included). 23 two-peer scenarios over an
in-memory network with delay, 15 to 30% loss on the pose lane and reordering:

- **a**: a late join over a host whose world predates its session; the guest's three boot orders; the 10 s fallback and
  a config that arrives after it; a join over a world the guest grew itself; a cell whose network objects never spawn;
  a host whose session starts mid-swap.
- **b**: a guest's Cell Selector asks the host; a second ask mid-swap; a plant that buds during the suction; the reset;
  the host swapping again while a slow guest is still in the first swap.
- **c**: offline, a solo host, a tool scene on a party guest, a guest of a streamed cell.
- **d**: leave and rejoin; a host that stops and starts again over the same standing world; a host that leaves.
- **e**: a form change racing a guest's shot, a refused second change, a late joiner mid-change, a step up.
- **f**: a guest's shot, two guests landing the last two prisms in one frame, the wither and the crystal on each peer,
  a late joiner during the wither, a teardown that is not a death, a replay that destroys the forest.
- **g**: a killer name the size of a message.
- **s5**: a swarm and an NCA creature that stood before the session, then a second session and a late joiner; a
  guest's kill of a swarm member and bite of an NCA creature (the host decides, once); a guest's toy asking the host
  for a creature at a point and for a plant, the cap, an unnameable species, solo and offline.
- **poses**: a moving creature and its stop on a clean lane and under 30% loss; 1,198 creatures (Wildlife
  Liberation's cap) joining and streaming.

**Measured in the harness** (from the real wire code, not from a link): 48.3 B per creature per second with all 1,198
swimming (the plan states about 51), 12.1 at rest, a late-join snapshot of 69.7 KB, the largest stream message 1,100
bytes.

**The S4/S5 seam, `FaunaNetworkSync.StreamFlies`** (resolved by hand at the merge). It admits `LightFauna` (so
`GrownFauna` and `ShapeshifterFauna`), `Boid` (so `BeeFauna`), `ShapeshifterColony`, `WormFauna`, `SwarmFauna` and
`NcaCreatureFauna`, and refuses the members, the segments, the swarm's tadpoles, the builders and the substrates. Both
slices' cases pass on it: `FaunaStreamAuthorityTests` (10 of 10) and `VirtualBodyWireTests` (15 of 15), against
stand-in classes whose inheritance the harness checks against the shipped declarations. `ShapeshifterTests.
TheShapeshiftersFlyOnTheStream` reads prefabs and did not run.

**What the harness is not.** It compiles the shipped `FaunaStreamWire`, `VirtualBodyWire`, `FaunaPopulationSync` (both
parts), `EcologyToyRelay`, `FaunaNetworkSync`,
`Fauna.Replication`, `Cell.ConfigReplication`, `CellNetworkSync`, `FloraNetworkSync`, `ShapeshifterWire`,
`ShapeshifterNetClock`, `EcologySpeciesCatalog` and the shapeshifter library. `Cell.cs`'s boot and swap, `Fauna.cs`'s
death and damage, the shapeshifter's body, the swarm, the NCA creature and every flora class are **models** (`Stubs/GameStubs.cs` names the lines
each one mirrors). `UnityEngine` and `Unity.Netcode` are stand-ins. The kaiju's and the worm's topology are proven on
the wire only: applying one (`ShapeshifterColony.ApplyTopology`, `WormFauna.ApplyTopology`) is Unity-bound and never ran.

## 3. S5, now merged and part of the recheck

First read as a side branch, then merged (`6c4ab50b0c`) and rechecked with the rest.

| What I flagged on the side branch | Now |
|---|---|
| The `StreamFlies` conflict would take the shapeshifters off the stream if resolved S5's way | Resolved correctly at the merge; checked above |
| The swarm's and the NCA creature's "published once" latches | Finding 14, fixed |
| `FaunaVirtualLoss.Killer` is an unbounded client string | Finding 15, fixed |
| A guest's Spawn Matrix press is dropped when the host has no Spawn Matrix registered | Open decision 7; the harness measures it |
| Kill credit for a swarm member runs on the guest | Open decision 8 |
| A guest can ask for any catalog species, at any point, as often as it likes, up to the cap; `s_lineageSource` keeps every Spawn Matrix clone for the session | Low; not changed |

Traced and found sound: a guest's toy asks the host only where the spawner would stand that species down, and
releases locally offline, solo, for an un-networked species and for one the catalog cannot name; the host re-checks
the cap; a single release lands at the guest's point in the guest's colour and reaches every peer on the stream; a
guest's swarm kill makes the host shed exactly one member of that element; an unknown request kind is ignored. The four
executor gates (`AnglerCommandExecutor`, `JacksExecutor`, `JewelWaspExecutor`, `VesselSpawnFaunaByCrystalEffectSO`)
use the same mirror rule as the spawner, and after finding 7 they too stand a guest down only for a SPAWNED stream.

## 4. Open: decisions for Yash (the code is left alone)

1. **A guest's Arkway or Wanderway strips everyone's world, and its own Ark can be swept away** (`/code-review`).
   `Cell.RequestCellSwap` returns true on a guest once it has ASKED the host. `ArkwayRun` (line 479) then waits on
   `IsSwappingConfig`, which is still false, lays its Ark, and a round trip later the host's swap arrives with
   `clearLooseTrailMass` and suctions it away. Every other peer loses its world too. `WanderwayRun` (line 165) has the
   same call. Two decisions: should a guest's toy revert the host's world at all, and should `RequestCellSwap` tell a
   caller "asked" apart from "started". S1's hand-off raised the first half. It touches the toys (Shombith's lane).
2. **A late joiner sees every wounded creature whole.** The snapshot carries births and extra state, not past prism
   losses (measured: 5 prisms on the guest, 3 on the host). The death still replicates. Replaying the losses at join
   would run their explosions on the joiner; carrying a "lost" mask in the birth is a wire change (protocol 54). The jousted members a colony carries are
   there since protocol 61 (2026-12-30), whole in the same way.
3. **Under pose loss a puppet overshoots a stop and pops back.** `FaunaPoseBuffer` extrapolates for 0.5 s and then
   holds there. When the at-rest sample of finding 8 is lost, the puppet rests past the stop until a keep-alive
   (measured: up to 12 u at 30 u/s under 30% loss; 0 on a clean link). Options: ease back to the newest sample after the
   extrapolation window, send the at-rest sample twice, or leave it.
4. **A client's stream that despawns leaves frozen, unkillable puppets** if the scene is not reloaded
   (`DropAllPuppets(destroy: false)`). Every leave path I read reloads Menu_Main, so this should not show. If one does
   not: destroy them (they pop), or give them their brain back (no API exists for that).
5. **A puppet shapeshifter bounds a prism loss by the NEXT form's prism count while its body is still the previous
   form** (the event is recorded before the queued change is applied). S4 listed the visible effect: a different prism
   of the same body flies off, and the count is right again after the next form event.
6. **Two smaller ones.** A guest whose swap request arrives during a swap gets no answer (the host logs it). One
   creature whose `Initialize` throws inside `ClientBirth` drops the rest of that message's births (Netcode logs the
   exception); a `try` around each birth would keep the others.

7. **A guest's Spawn Matrix press does nothing unless the host has its own Spawn Matrix open** (S5).
   `EcologyToyRelay.ServerRelease` hands a population release to a toy the host registered for that cell; with none it
   is dropped and the guest is told nothing. Should the host release it without the toy, or should the guest be told?
   It touches Shombith's toy lane.
8. **A guest's creature-spawning abilities spawn nothing, and a swarm member's kill is credited on the guest.** The
   four executor gates decline on a guest ("born on the ecology's peer") and nothing asks the host, so a guest's
   Angler, Jacks or Jewel Wasp ability, and a crystal that hatches a creature, do nothing in a streamed cell. Toys got
   a request path in S5 (`ToyRelease`); abilities did not. Separately, S5 credits a swarm member's kill on the
   shooter's peer and has the host shed without credit, where every other kill is credited on the host.

Also not fixed: a creature shielded by the Jacks' net BEFORE the host's session started shows unshielded on guests
(the shield has no stored flag to re-publish; the leash mark does and is re-sent).

## 5. What only the editor can close, ranked (look here first)

1. **Does a guest's Menu_Main cell ever start life?** Everything a guest shows waits on `Cell.CanPlaceReplicatedLife`,
   which needs the first-crystal event (`OnCellItemsUpdated`) on the guest. If it never fires there, the guest's cell
   is empty with no error. The proof is one log line on the HOST seconds after the join:
   `[FaunaPopulationSync] client N subscribed: snapshot of M creature(s).` No line: this is why.
2. **It has to compile in Unity.** `unity_refcompile` is not a Unity compile, and Netcode's code generation
   (`NetworkVariable<CellConfigChoice>`, `NetworkList<FloraSlotData>`, the ServerRpc) only runs there.
3. **Netcode's real ordering and limits.** The harness assumes: a sibling behaviour's `IsSpawned` is false inside an
   earlier sibling's `OnNetworkSpawn`; in-scene objects spawn before `Cell.Start`; a named message of 1,100 bytes plus
   headers never fragments; a 22 KB `NetworkList` rides the scene sync. The fixes do not depend on the first two any
   more, but nothing here ran on the real package.
4. **Real creatures as puppets.** `EnterPuppetMode` before `Initialize`, on every class the stream flies, the swarm and
   the NCA creature included (a puppet swarm following a census never ran outside a model). The harness's
   creatures are models; a class that starts a coroutine or registers with a manager in `Awake` is invisible to it.
5. **The kaiju's and the worm's topology on a guest** (wire-tested only): closing ranks, a split, a regrown head.
6. **The swap at its real length**, with the load veil on a guest and a world that takes seconds to lay.
7. **The host's frame when its session starts**: the adoption registers the whole standing population in one frame
   (no message is sent; it should be free). And the snapshot for a joiner at cap.
8. **Bandwidth on a real Relay link at cap** (E6) and the interpolation delay against real jitter (0.35 s covers a
   0.25 s pose interval plus 0.08 s of jitter, no more).
9. **Every leave path reloads Menu_Main** (open item 4), and the in-scene NetworkObject survives
   `NetworkSceneObjectGuard.Sweep` on a host restart (it is the only object of its hash in the scene, so it should).

## 6. For the "Headless bug hunt" session (`claude/headless-bug-hunt`)

- **`prisma_edit_mode_tests` is 40 compile errors from running these suites**, all in the engine's Netcode surface:
  `FastBufferWriter.Truncate`, `GetWriteSize`, `WriteBytesSafe`; `FastBufferReader.ReadBytesSafe` and the typed
  `ReadValueSafe(out ushort / sbyte / uint / float)` overloads (it resolves every one to `out byte`);
  `SendNamedMessage(string, IReadOnlyList<ulong>, ...)`. 32 of the errors are in `FaunaStreamWire.cs` and 8 in
  `FaunaPopulationSync.cs`. Fill those and the wire, authority, config and slot suites build. It also needs the
  .NET 10 SDK at `~/.dotnet10`; with only .NET 8 it stops before building.
- **`verify_unity.sh` exits 0 when there is no editor.** A caller that reads only the exit code reads "no Unity" as a pass.
- **`ship_gates.py` runs gates side by side.** Two gates that build into one fixed temp directory race (the harness's
  plain and `--self-test` gates did); build into `mktemp -d`.
- **`FastBufferReader` and `FastBufferWriter` are handles**: a copy reads on from the same position, and the game's
  wire code relies on it (`FaunaBirth.Read(reader)` takes the reader by value). A stand-in that is a plain struct
  silently reads every field from offset 0.
- **Reusable**: `ecology_sync_harness/Sim/SimNet.cs` (peers, lanes, loss, delay, fault hooks, NetworkVariable and
  NetworkList replication), `Stubs/NetcodeStubs.cs`, the NUnit stand-in that runs unmodified test files, `--base
  <checkout>` to run today's cases against an older commit, and the "open finding" probe that measures a known gap
  without failing the run.
- **The pattern that found the blockers**: start the host's world BEFORE its session, as the real boot does. Every
  slice's own reasoning started with the session already up.
