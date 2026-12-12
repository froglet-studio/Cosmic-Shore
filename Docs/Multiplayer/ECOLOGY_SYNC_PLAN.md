# Every flora and fauna networked, the lava lamp included: the plan

Yash, 2026-12-12: "Garrett just created good shape shifting faunas, we need to make all floras and faunas of the
game networked ... even the lavalamp need to be synced. So when someone joins the host, the lavalamp of client gets
recreated with host's flora / fauna infos. It's a hard task, so go step by step in new session, sub sessions."

This file is the work plan: the slices, their order, which files each one owns, and the shared numbers each one claims.
The design that already shipped, and that every slice builds on, is [`../ECOSYSTEM_NETWORK_SYNC.md`](../ECOSYSTEM_NETWORK_SYNC.md).
Read it first. Integration branch: `claude/gracious-johnson-apjdmy`. Each slice is built on its own branch and merged
there. The integration branch goes to `bleeding-edge` only when Yash says GO.

## 0. Where it stood on 2026-12-12 (bleeding-edge `8e1c680a`)

| Part | State |
|---|---|
| The authority rule (`FaunaNetworkSync.IsSimAuthority`: `!networkSessionLive \|\| isServer`) | Shipped, held by `EcologyNetworkAuthorityTests` |
| Fauna transport | One `NetworkObject` + `NetworkTransform` + `FaunaNetworkSync` per creature. Wired only on `MassSharkFauna` and `TadPoleFauna` prefabs |
| Fauna opted in | **8 of 310** `FaunaConfigurationSO` assets (the Wildlife Liberation shark configs) |
| Flora transport | `FloraNetworkSync` on the Cell: a `NetworkList<FloraSlotData>` of planting decisions; growth stays local by design |
| Flora opted in | **12 of 320** `FloraConfigurationSO` assets (Thresher Time cacti, spires, gyroids) |
| Cell phase/domain | `CellNetworkSync`, in 20 multiplayer minigame scenes |
| **Menu_Main (the lava lamp)** | **No `CellNetworkSync`, no `FloraNetworkSync`, no NetworkObject on the Cell.** The cell's config (`CellTypeChoiceOptions.Random` roll, or a Cell Selector swap through `Cell.RequestCellSwap`) is chosen per peer. A guest who joins the host's party loads Menu_Main through Netcode scene sync and grows its own unrelated cell |
| Shapeshifters (`ShapeshifterFauna`, `ShapeshifterMember`, `ShapeshifterColony`, Garrett #2853) | Local only. Their body (the current form, the form in transit, the prism count) is decided by local timers and local feeding |
| Colonies (worm colony, the shapeshifter kaiju) | Excluded: a colony's TOPOLOGY (which members exist, in what layout) is not replicated |
| Virtual-body fauna (`SwarmFauna`, `BuilderColonyFauna`, `SubstrateFauna`, `NcaCreatureFauna`) | Local only, no rig |
| Toy-released life (the Spawn Matrix, the freestyle conveyor) | Local only: no spawn-profile index names the species |
| Protocol version | 48, and no origin branch claims a higher one |

Classes in play. Fauna: `LightFauna` (+ `GrownFauna`, `ShapeshifterFauna`), `Boid` (+ `BeeFauna`), `WormFauna` +
`WormSegmentFauna`, `SwarmFauna`, `SwarmTadpoleFauna`, `BuilderColonyFauna`, `SubstrateFauna` +
`SubstrateAgentFauna`, `NcaCreatureFauna`, `ShapeshifterMember`, `ShapeshifterColony`, and the managers
(`BoidManager`, `LightFaunaManager`). Flora: `AssembledFlora`, `BeeHiveFlora`, `BorromeanFlora`, `BranchingFlora`,
`BreathingCrystalFlora`, `MandelbulbFlora`, `NestedGyroidFlora`, `PhyllotacticFlora`, `PhysarumSclerotium`,
`SnapTrapFlora`.

## 1. The decisions this plan takes (and their tradeoffs)

1. **Fauna move to ONE batched stream per cell, not one NetworkObject each.** Wildlife Liberation alone seeds 519
   creatures (cap 1,198), and QuadFish is 893 at cap. A NetworkObject + NetworkTransform each does not scale to that,
   and every un-spawned NetworkObject is a B16 risk. The stream:
   - A `FaunaPopulationSync` NetworkBehaviour sits on the Cell, beside `CellNetworkSync`.
   - Birth and death travel as reliable events carrying a per-cell net id and the existing `FaunaIdentity`.
   - Poses travel as unreliable, quantized, batched snapshots at a few Hz, interpolated on the client.
   - Late joiners get a full snapshot.
   The puppet contract (`Fauna.EnterPuppetMode`, puppet graze, the replicated death style, the damage round trip) stays
   exactly as it is today. Only the transport changes.
   - **Tradeoff:** custom serialization code is ours to keep, in place of the stock NetworkTransform.
   - **What the stream must NOT do:** keep two paths. Once sharks fly on the stream, the per-creature rig retires.
2. **Species are named by a global catalog, not by an index into the host cell's spawn profile.** An
   `EcologySpeciesCatalog` ScriptableObject lists every fauna and flora config with a stable index, and is generated
   and checked by a gate. That is what lets toy-released life and the lava lamp's swapped cells replicate.
   - **Tradeoff:** one more generated asset, regenerated whenever a config is added.
3. **Flora keeps its contract:** the same species, the same place, the same element. How it grows stays random per
   peer (`ECOSYSTEM_NETWORK_SYNC.md` §4, the prompter's rule). "All flora networked" means every species opts in to
   placement replication and every flora class honours `fromReplication`, not a growth mirror.
4. **The lava lamp is a networked cell.** Menu_Main's Cell gets a NetworkObject, `CellNetworkSync`,
   `FloraNetworkSync` and `FaunaPopulationSync`. The host decides the cell CONFIG (the Random roll and every Cell
   Selector swap), and a replicated config id makes every guest swap to it.
   - **On join**, the guest tears down its own local population and rebuilds the host's: the config, then the flora
     slots, then the fauna snapshot.
   - A swap on the host replays the same teardown and rebuild on every guest.
   - A guest's Cell Selector asks the host, through a ServerRpc, and never swaps locally.
5. **Shapeshifters replicate their FORM, not their mesh.** The host decides drift, step down, step up and convert.
   Each decision travels as a small per-creature form event (the form index, its start time and the prism count) on
   the fauna stream. Every peer decodes the same genome from the same library, so the skin matches with no
   vertices on the wire.
6. **Colonies replicate their topology:** the member list and the layout for the current count. One mechanism serves
   the kaiju and the worm colony.
7. **The authority rule is unchanged** and stays ONE function (`IsSimAuthority`). Solo play, offline and the tool
   scenes behave exactly as before.

## 2. The slices

A slice is one session, one branch and one PR into the integration branch. The **owns** column is the set of files
only that slice edits. A slice that needs a change in another slice's files asks for it in its hand-off; it does not
make the change itself.

| # | Slice | Wave | Branch | Owns | Protocol |
|---|---|---|---|---|---|
| S1 | **Lava lamp: a networked cell.** NetworkObject + `CellNetworkSync` + `FloraNetworkSync` on Menu_Main's Cell; a replicated config id; `RequestCellSwap` routed through the host; guest teardown and rebuild on join and on swap; the guest's Cell Selector asks the host | 1 | `claude/ecosync-s1-lavalamp` | `Cell.cs` (config choice and swap only), `CellNetworkSync.cs`, `CellSelectorToy.cs`, `Menu_Main.unity`, Cell prefab(s) | 49 |
| S2 | **The fauna stream + the species catalog.** `FaunaPopulationSync`, `EcologySpeciesCatalog` + its generator and gate, the spawn seam moved onto the stream, `LightFauna` and `Boid` species flown on it, sharks migrated, the per-creature rig retired. Then opt in every `LightFauna`/`Boid` species | 1 | `claude/ecosync-s2-fauna-stream` | `FaunaNetworkSync.cs` (retire), new `FaunaPopulationSync.cs`, `Fauna.cs`, `LightFauna.cs`, `Boid.cs`, `CellLifeSpawnerBase.cs`, fauna prefabs, `DefaultNetworkPrefabs.asset`, `FaunaConfigurationSO.cs` + fauna config assets | 50 |
| S3 | **All flora.** An audit of every flora class against `fromReplication`; fixes; every flora species opted in; flora planted outside a profile (the Spawn Matrix, the breathing crystal, the quasicrystal colony) named through S2's catalog once that merges | 1 | `claude/ecosync-s3-flora` | `FloraNetworkSync.cs`, every `*Flora.cs`, `FloraConfigurationSO.cs` + flora config assets | 51 (only if the wire changes) |
| S4 | **Shapeshifters and colonies.** Form events on S2's stream; the kaiju's and the worm colony's topology; Garrett's three prefabs | 2 (after S2) | `claude/ecosync-s4-shapeshifters` | `Shapeshifter/**`, `WormFauna.cs`, `WormSegmentFauna.cs`, `ShapeshifterTests.cs`, `Tools/Build/author_shapeshifter_cell.py` | 52 |
| S5 | **The virtual-body fauna and toy-released life.** `SwarmFauna`, `SwarmTadpoleFauna`, `BuilderColonyFauna`, `SubstrateFauna`, `NcaCreatureFauna`; the Spawn Matrix and the conveyor through the catalog | 2 (after S2) | `claude/ecosync-s5-virtual-fauna` | those classes, the toy spawn sites | 53 |
| S6 | **Integration.** Merge the slices; one consistent protocol version; the gates; the MPPM checklist; `ECOSYSTEM_NETWORK_SYNC.md` brought up to date; START_HERE §4/§6 | 3 | this branch | the docs | final |

**Protocol numbers are pre-claimed** (49-53; re-dealt 2026-12-12 after S3 took 51: S2 52, S4 53, S5 54; checked on every origin branch 2026-12-12). A slice that does not change
the wire leaves its number unused. On a merge conflict, keep the higher number and both history entries (the
multiplayer rule).

## 3. Rules every slice keeps

- Read `Docs/ECOSYSTEM_NETWORK_SYNC.md`, `Docs/claude/ECOSYSTEM_DESIGN_PRINCIPLES.md` (LOCKED) and the `/multiplayer`,
  `/ecology` and `/fauna` skills (`/shapeshifter` for S4, `/flora` for S3) before the first edit.
- **The ecology's decisions do not change.** Mass conservation, no imposed death, the wither to crystal, the
  controlling-colour spawn and endogenous selection stay as they are. Replication is transport only. A puppet keeps
  the movers contract and puppet grazing.
- **Performance never changes the design** (LOCKED, Yash): no fewer creatures, prisms or effects to make the stream
  affordable. Make the stream cheaper instead (quantize, batch, lower the pose rate, interest-manage).
- **Never leave an un-spawned NetworkObject** (B16, `ANTI_PATTERNS.md:13`). A wire DTO field lands in all five places
  plus the round-trip test (`ANTI_PATTERNS.md:75`). `.AsMainThread()` before touching Unity in a continuation.
- **The verify rule:** `bash Tools/Build/unity_refcompile/run.sh`, `bash .claude/skills/ship/gates.sh`,
  `python3 Tools/Build/check_agent_first.py`, `python3 Tools/Build/check_console_logging.py`. A cloud session has no
  editor: say so in the commit, and add an entry with MPPM steps to `Docs/UNITY_VERIFICATION_CHECKLIST.md`.
- Edit-mode tests that plant the defect: one per new wire struct (round trip), one per authority branch.
- Before committing: `python3 Tools/Build/approvals.py check --me Yash`. Run `approvals.py add --to Garrett` when a
  change re-tunes or replaces his shapeshifter work (S4), and `--to <owner>` for any other owner's area.
- Commit messages: `type(scope): summary`, `Affects: <person>'s <area>`, `Plan: Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md S<n>`.
- Leave a hand-off note at the end of this file's §5 for your slice: what landed, what is untested, and what the next
  slice needs.

## 4. Hand tests the slices add (MPPM, two players: P1 hosts, P2 joins)

| # | Test | Expect |
|---|---|---|
| E1 | P1 in the lava lamp for 2 min, then P2 joins | P2's lava lamp shows P1's cell: the same config, the same flora species in the same places, the same creatures swimming where P1 sees them |
| E2 | P1 swaps the cell with the Cell Selector while P2 is in | P2's cell swaps to the same config; the old population leaves on both screens the same way |
| E3 | P2 uses the Cell Selector | The swap happens on P1 and P2 together, decided by P1 |
| E4 | A shapeshifter drifts, steps down when shot, steps up when it eats | Each change shows on both screens at the same time, to the same form |
| E5 | The kaiju circles; P2 kills a member | The colony closes ranks the same way on both screens |
| E6 | Wildlife Liberation, the full roster at cap | Every species matches on both screens; NetDiag bandwidth recorded (the number S2 tunes against) |
| E7 | Solo and offline | Behaviour identical to before |

## 5. Hand-off notes (one per slice, newest last)

### S1, the lava lamp (`claude/ecosync-s1-lavalamp`, 2026-12-12)

**What landed.**
- **Menu_Main's Cell is networked.** It is a `Cell.prefab` instance, so the `NetworkObject`, `CellNetworkSync` and
  `FloraNetworkSync` are SCENE-ADDED components on that instance (`m_AddedComponents`), not on the shared prefab:
  `Cell.prefab` is also used by Voyage, the tool scenes and `RacingCellVariant`, and a NetworkObject there would be
  one more un-spawned stray in each (B16). The NetworkObject's `GlobalObjectIdHash` is the scene formula's
  (2453043716, `check_network_prefab_hashes.py` OK). dbrutus's in-flight Menu_Main edit (`prototype-level`) does not
  touch the Cell instance; the scene diff here is the instance's added-components list and five new documents.
- **The config is the host's** (`CellNetworkSync.hostDecidesConfig`, on for Menu_Main only; every other scene's
  sync carries the variable and ignores it). Wire: `CellNetworkSync.CellConfigChoice` (index into `CellConfigs`,
  swap epoch, clear-trail flag) and `RequestConfigSwap_ServerRpc`. Protocol 49, history entry written.
- **Guest boot** waits for the host's config (`Cell.ConfigReplication.cs`, `HoldBootForHostConfig`; falls back to a
  local choice after `hostConfigWaitSeconds`, 10 s). **Guest join over a world it grew itself, and every host swap**
  (the reset included, by the epoch): `Cell.ApplyHostConfigSwap` retires the guest's world and whole population
  through the normal swap (suction, continuity law) and becomes the host's config.
- **A guest's swap asks the host.** `Cell.RequestCellSwap` routes by `Cell.ComputeSwapRoute`: an authority swaps
  locally (the body is now `BeginLocalSwap`), a guest of a host-decided cell sends the ServerRpc, and refuses when its
  sync is not spawned. This covers the Cell Selector and also Wanderway / Arkway's bare-canvas revert on a guest (it
  becomes the host's world for everyone; whether a guest's wander should do that is an open question for the toy).
- **Flora** (an additive block in `FloraNetworkSync.cs`, S3's file, kept to its own region plus two lines): the
  server empties its slot list when a swap starts; a client ignores slot events while the cell cannot hold life
  (`Cell.CanPlaceReplicatedLife`: no config, life not started, or mid-swap) and replays the whole list on
  `Cell.PopulationReady`. S3: keep both hooks when you rework the file.

**The seam S2 must call** (`Cell.ConfigReplication.cs`):
- `cell.ConfigChosen += (CellConfigChange c) => ...` - raised on EVERY peer when the config is decided: the boot
  choice (`IsSwap` false) and the START of every swap (`IsSwap` true), before the old world retires. On the SERVER,
  on `IsSwap`, `FaunaPopulationSync` empties its population book (the creatures retire with the old world, and a
  species index into the old profile means nothing in the new one). Clients do nothing here; their creatures
  retire with their own swap.
- `cell.PopulationReady += (Cell cell) => ...` - raised when the cell can hold life for its current config: once
  when life first starts, and at the END of every swap. On a CLIENT, `FaunaPopulationSync` applies its full snapshot
  here (idempotently: it may already hold some creatures).
- `cell.CanPlaceReplicatedLife` - check it before placing a creature from a birth event; if false, drop the event
  and rely on the `PopulationReady` replay.
- Subscribe in `OnNetworkSpawn`, unsubscribe in `OnNetworkDespawn`, as `FloraNetworkSync` does. Add the
  `FaunaPopulationSync` component to Menu_Main's Cell the same way (a fourth `m_AddedComponents` entry; the stripped
  GameObject stub is `&1490282485947835047`, the stripped Cell stub `&3397805542362590645`).

**Untested.** No editor here: not compiled in Unity, the edit-mode suite not run, nothing played. The MPPM steps
(E1-E3, E7) are in `Docs/UNITY_VERIFICATION_CHECKLIST.md`. Risks to watch first: the in-scene NetworkObject
surviving `NetworkSceneObjectGuard.Sweep` on a host restart in place (it is the first of its hash group, so it should
be kept); the guest's join-time teardown on the rare join where Netcode does not reload Menu_Main; the boot cover
(`EnvironmentLoadVeil`) on a guest, which now skips the boot-world cover while it waits.

### S3, all flora (`claude/ecosync-s3-flora`, 2026-12-12)

**What landed.**
- **Every flora species replicates its placement.** `FloraConfigurationSO.NetworkSynced` defaults to ON, so all 320
  flora configs are opted in without touching a generator-owned asset (a missing key reads as the C# default). The four
  Garland configs that said `0` with no reason now say `1`, at their generator too (`author_garland_cell.py`). A config
  turned off needs a reason in `Tools/Build/author_flora_sync_assets.py`'s `OPT_OUT`, which is empty: no class failed.
- **The audit** (every family, five questions) is the table in `Docs/ECOSYSTEM_NETWORK_SYNC.md` §4.2. Fixes: a
  replicated copy stands in the server's ATTITUDE (`Flora.ApplyReplicatedPlanting`; the Borromean, the hive, the nested
  gyroid and the snap trap turned themselves at random per peer, a breathing crystal at identity was re-aimed); a
  replicated snap-trap or sclerotium DAUGHTER is paid from her colony (`IsOffspring` replicates; she minted a body on
  every client); a plant rooted in a planting site grows along the replicated site UP.
- **The slot is packed, protocol 51**: 21 bytes instead of 33. The biggest authored forest (the Lattice cell, 1,080
  slots at its caps) is 22.7 KB on a late join, was 35.6 KB; Rampage I1 is 10.5 KB. No plant was cut.
- **The species field is ready for the catalog**: `ushort Species` plus a source bit (`SpeciesSource.Profile` /
  `Catalog`).
- Gate: `author_flora_sync_assets.py --check` (in the ship gates' `author_*_assets.py` glob). Tests:
  `FloraSlotDataTests` (12).

**Untested.** The edit-mode tests were compiled, not run; nothing was compiled in Unity or played (no editor here).
The MPPM steps are in `Docs/UNITY_VERIFICATION_CHECKLIST.md` (Rampage's cactus belt, a breathing crystal, a late joiner).

**What the next slices need.**
- **S1 is merged into this branch** (2026-12-12, `a24e8bc5b8`): S1's additions to `FloraNetworkSync` (the
  `CanPlaceReplicatedLife` gate, the swap clear, the population-ready replay) are kept as written, over the packed slot.
  With every flora synced a party guest plants none of them itself (the client gate), so a networked cell WITHOUT
  `FloraNetworkSync` would leave a guest's forest bare; every networked minigame scene and now Menu_Main has one.
  The lava lamp is in the MPPM steps (a late joiner, a Cell Selector swap, the Spawn Matrix).
- **S6:** on a swap the server empties the whole slot list because profile indices name the OLD world's species. Once
  slots can carry catalog indices that reason is gone for them, but their plants still retire with the old world, so the
  clear stays right.
- **S2 (`CellLifeSpawnerBase`, its file):** the client gate in `SpawnFlora` (line 176) declines every synced species
  on a client, including one the host cell cannot NAME (the Spawn Matrix toy, a vessel's planting outside the profile).
  The server keeps those local, so the guest gets nothing. Ask the precise question instead:
  `config && FloraNetworkSync.CanReplicate(host, config) && !fromReplication && !FloraNetworkSync.IsSimAuthority && !host.IsSatellite`.
  The same applies to `AnglerCommandExecutor` line 564.
- **Switching to S2's `EcologySpeciesCatalog` once it merges:** fill the two bodies in `FloraNetworkSync`,
  `TryCatalogIndex(config, out index)` (the config's catalog index) and `CatalogConfigAt(index)` (the config at it).
  Nothing else changes: `TryNameSpecies` already falls back to the catalog when the profile does not list the species,
  and the slot already carries `SpeciesSource.Catalog` with a `ushort` index. No protocol bump is needed for that
  switch. Then flora planted outside a profile (the Spawn Matrix, the breathing crystal and quasicrystal colony
  stations) replicate too.
- **S4/S5 and the bee hive:** a hive's bees are hatched on the authority and handed to `FaunaNetworkSync.ServerSpawn`;
  once they fly on the stream, a puppet bee is not bound to its hive (`BeeFauna.BindHive`) and deposits nothing, so a
  client's comb stays at its seed. That is growth (local by the contract), recorded, not fixed.
- **Protocol:** S3 took 51. When the slices merge, keep the highest number and every history entry.
