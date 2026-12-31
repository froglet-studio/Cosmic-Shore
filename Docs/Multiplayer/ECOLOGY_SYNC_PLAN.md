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

## 0.1 Where it stands at integration (2026-12-13, `claude/gracious-johnson-apjdmy`, S1-S5 and `bleeding-edge` at `75937fa20f` merged, protocol 55)

| Part | State |
|---|---|
| **The lava lamp** | Menu_Main's Cell is a networked cell (S1): NetworkObject, `CellNetworkSync` (host decides the config, `hostDecidesConfig`), `FloraNetworkSync`, `FaunaPopulationSync`. A guest waits for the host's config at boot (10 s fallback) and rebuilds its cell's life from the host's on join and on every swap; a guest's Cell Selector asks the host |
| Fauna transport | ONE batched stream per cell (S2, `FaunaPopulationSync`): reliable births/deaths/losses/extra state, 12-byte poses at 4 Hz, a full snapshot for a late joiner. No creature prefab carries a NetworkObject |
| Species naming | `EcologySpeciesCatalog` (310 fauna, 320 flora at stable indices), generated append-only and gated |
| Fauna opted in | **336 of 339** configs (2026-12-19; every config the stream can carry but three listed local with their reasons in `Tools/Build/ecology_opt_in.py`, which the ecology sync gate runs; 287 of 310 on 2026-12-13): every `LightFauna`, `GrownFauna`, `Boid`, `BeeFauna` species (S2), the shapeshifters' cell configs and the worm colony (S4), the swarm and NCA configs (S5), and the five canonical shapeshifter configs `Shapeshifter Shapes.asset` names (the colony a swarm merges into, the free shapeshifter a member becomes), which the shapeshifter code spawns at runtime since 2026-12-13 |
| Flora opted in | **All 320** (S3: `NetworkSynced` defaults on). Placement, domain and element replicate; growth stays each peer's own |
| Shapeshifters | Form on channel 16, decided by the host, applied by puppets through the same code (S4) |
| Colonies | The kaiju's and the worm colony's topology on channel 17 (S4) |
| Virtual-body fauna | The swarm (its anchor streamed, its census on channel 18) and the NCA creature (its pose, wounds and age) fly on the stream (S5, merged 2026-12-13 on Yash's go). Kept local, with the reason in `ECOSYSTEM_NETWORK_SYNC.md` §3.8: builder colonies, substrate populations, the two managers, Tandava's directed swarms |
| Toy-released life | A guest's Spawn Matrix press and the conveyor's releases ask the host (`EcologyToyRelay`); a lineage clone is named through the catalog (S5). Edits Shombith's Home hub and Toybox lane: approval queued |
| Bandwidth | About 51 B per creature per second; ~61 KB/s per guest at Wildlife Liberation's cap of 1,198 (computed from the wire structs, not measured) |
| Verified | `unity_refcompile` 0 errors in project code; catalog, shapeshifter, generated-asset and scene generator checks; the shapeshifter harness. **Not run: a Unity compile, the EditMode suites, any MPPM test** (`Docs/UNITY_VERIFICATION_CHECKLIST.md`, the S1-S4 entries) |
| **Rechecked 2026-12-13** (`claude/ecosync-recheck`) | Two blockers and thirteen smaller seam bugs found and fixed, S5 included; the replication code now runs headless (`Tools/Build/ecology_sync_harness`, 117 of 117, a ship gate). Still not compiled in Unity or played. Report: [`ECOLOGY_SYNC_RECHECK.md`](ECOLOGY_SYNC_RECHECK.md). The one editor run: the first entry of `Docs/UNITY_VERIFICATION_CHECKLIST.md` |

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
| E8 | (2026-12-24) The kaiju circles; P1 jousts a member off it; THEN P2 joins | P2 sees the jousted member riding the colony like P1 does, and its prisms vanish on both screens when P1 breaks them (fixed 2026-12-30, protocol 61, `BUGS.md`; not played) |
| E9 | (2026-12-24) A swarm swims near both; P2 (guest) shoots one member | Both screens lose one member and P2 sees no extra egg laid then a second member die; the count then holds on both (fixed 2026-12-30, `BUGS.md`; not played) |
| E10 | (2026-12-24) Solo or host, a cell with NO flora: a Big or Giant forms from kin and grazes | No `NullReferenceException` from `ShapeshifterFauna.ReportEaten`; the colony keeps posing while it grows (fixed `9086cbd2d9`) |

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

### S2, the fauna stream (`claude/ecosync-s2-fauna-stream`, 2026-12-12)

**What landed** (commits in order: catalog, stream, seam, migration, scene fileID fix, opt-ins, config-swap entry
points; design in `Docs/ECOSYSTEM_NETWORK_SYNC.md` §3, §5, §7):
- **`EcologySpeciesCatalog`** (`Assets/_SO_Assets/Lifeforms/EcologySpeciesCatalog.asset`): 310 fauna and 320 flora
  configs at stable indices. `Tools/Build/author_ecology_species_catalog.py` generates it append-only. Its
  `--check` is a ship gate (missing config, hand edit, a slot changed against the committed catalog) and its
  `--self-test` plants each of those.
- **`FaunaPopulationSync`**, one NetworkBehaviour per Cell, on the Cell of all 89 scenes with `CellNetworkSync`
  (one constant component fileID, `186846094014784190`, so the scene generators' clones match).
  - Three named messages: births, deaths, removals, prism losses and extra state are reliable; 12-byte quantized
    poses go at 4 Hz, unreliable, batched 91 to a message.
  - A client interpolates 0.35 s behind. A late joiner subscribes when its cell is post-initialized and gets
    Reset plus a full snapshot.
  - The wire is `FaunaStreamWire.cs`.
- **The rig is retired, ONE path.**
  - `FaunaNetworkSync` is a static seam: the authority rule, `ServerSpawn` (routed onto the stream),
    `ComputeShouldStream` / `ComputeClientSkipsSeeding` (mirrors, held by a test), `StreamFlies` and the
    leash-mark packing.
  - The Shark, Tadpole and Bee prefabs lost NetworkObject, NetworkTransform and FaunaNetworkSync, and left
    `DefaultNetworkPrefabs`. No creature prefab carries a NetworkObject.
  - Fauna's replication code moved to `Fauna.Replication.cs` (partial; Fauna.cs is back under its size baseline).
  - Husks are removed by each peer after its own wither, with no despawn grace.
- **Opted in:** every `LightFauna` and `Boid` config, 247 in all (75 LightFauna; the orphan Skim Race shark config, which nothing spawns, left off, 128 GrownFauna, 40 Boid,
  4 BeeFauna). The WL, Dogfight and Bee generators now author the opt-in. The audit (Audit Stray Network Objects)
  errors on a dead opt-in: a config missing from the catalog, or a class `StreamFlies` rejects.
- **Protocol 52** (pre-claimed 50; raised to 52 on merging the integration branch, which holds S1's 49 and S3's 51;
  S4 moves to 53). The history entry is in `Docs/claude/MULTIPLAYER_AND_SOCIAL.md`.
- **Merged with the integration branch (S1 + S3), 2026-12-13:**
  - The stream is wired to S1's seam: `Cell.ConfigChosen` (`IsSwap`) calls `NotifyConfigSwapStarted`, and
    `Cell.PopulationReady` calls `NotifyPopulationReady`. A client takes births only while
    `Cell.CanPlaceReplicatedLife`, and subscribes only once it holds.
  - `FaunaPopulationSync` is on Menu_Main's Cell as a fourth `m_AddedComponents` entry (fileID `186846094014784190`).
  - The flora client gate in `CellLifeSpawnerBase.SpawnFlora` is now `FloraNetworkSync.CanReplicate`.
  - S3's two catalog bodies are filled: `FloraNetworkSync.TryCatalogIndex` and `CatalogConfigAt` read the catalog
    from the Cell's `FaunaPopulationSync.Catalog`. So flora no profile names (the Spawn Matrix, a vessel's planting)
    now replicate too.
- **Bandwidth** (measured from the wire structs at the shipped 4 Hz): about **51 B per creature per second**. At
  **Wildlife Liberation's cap of 1,198** that is **61 KB/s per guest**, and the host uploads ~183 KB/s for three
  guests. The levers, if E6 shows it is too much, are in `ECOSYSTEM_NETWORK_SYNC.md` §3.1; never fewer creatures.

**The per-creature extra-state API (what S4 and S5 build on)** (`ECOSYSTEM_NETWORK_SYNC.md` §3.7):
- Publish on the simulating peer, after applying the state locally:
  `protected internal bool Fauna.PublishExtraState(FaunaExtraChannel channel, ReadOnlySpan<byte> payload)`.
  - Up to 255 bytes per creature per channel.
  - It returns false when the creature is not streamed or this peer is not its authority, so no network check is
    needed at the call site.
  - The server keeps the latest payload per channel, and a late joiner gets it right after the birth.
- Receive on a puppet: override
  `protected virtual void Fauna.OnReplicatedExtraState(FaunaExtraChannel channel, ReadOnlySpan<byte> payload)`.
  Handle your channel and call `base`; the base handles LeashMark (1), StolenDomain (2), ShieldBody (3) and
  HeartPassedOn (4).
- Channels are claimed numbers, never reused: **16 `ShapeshifterForm` (S4), 17 `ColonyTopology` (S4/S5),
  18 `VirtualBody` (S5)**. A colony needing more than 255 bytes splits across channels.
- **Teach the stream a class in the same commit as its opt-ins:** widen `FaunaNetworkSync.StreamFlies`
  (it excludes `ShapeshifterFauna` today) and flip `NetworkSynced` on its configs.

**S4, before anything else:**
- `Tools/Build/author_shapeshifter_cell.py --check` is RED on this branch. It clones the shapeshifter configs from
  "QuadFish Fauna <element>", which this slice opted in, so its output now carries `NetworkSynced: 1`.
- The fix is in your file: force `NetworkSynced: 0` in `free_config` / `kaiju_config` until the form rides
  channel 16, then 1.
- A form change rebuilds the body prisms, so a `PrismLoss` index names a prism of the CURRENT form. Carry the
  form's prism count in the form payload, and drop a loss whose index is past it.

**S1, done on the merge (kept for the record):**
- Add `FaunaPopulationSync` as a fourth `m_AddedComponents` entry on the Cell instance:
  - the stripped GameObject stub is `&1490282485947835047`, the Cell stub `&3397805542362590645`;
  - fields `cell` (the Cell stub), `catalog` = `{fileID: 11400000, guid: d2b31f49d7077d251814f7542ed8dae9, type: 2}`,
    `poseRateHz: 4`, `keepAliveSeconds: 1`, `interpolationDelaySeconds: 0.35`, `poseExtent: 4096`,
    `maxMessageBytes: 1100`;
  - the component fileID `186846094014784190`, after checking it is absent from Menu_Main.
- In `FaunaPopulationSync.OnNetworkSpawn` / `OnNetworkDespawn`, subscribe and unsubscribe:
  - `cell.ConfigChosen += c => { if (c.IsSwap) NotifyConfigSwapStarted(); };`
  - `cell.PopulationReady += _ => NotifyPopulationReady();`
- Optionally, in `ClientBirth`, return when `!cell.CanPlaceReplicatedLife` (the stream already drops births
  between those two calls).
- Until then the guest's lava lamp keeps its own local fauna: the client gate only stands a client down in a cell
  that has a stream.

**Owners to tell (not changed here; approvals queued where the change is ours):**
- The client gates in `AnglerCommandExecutor`, `JewelWaspExecutor`, `JacksExecutor` and
  `VesselSpawnFaunaByCrystalEffectSO` read `cfg.NetworkSynced && !IsSimAuthority` without asking whether the cell
  streams. Every LightFauna and Boid species is now networked, so on a GUEST in a cell with no stream (Menu_Main
  before S1) they refuse for all of them.
- Their owners should use `FaunaNetworkSync.ComputeClientSkipsSeeding(cfg.NetworkSynced, IsSimAuthority,
  cell.IsSatellite, FaunaPopulationSync.Streams(cell))`, the mirror the spawner uses.

**Untested.** There is no editor here, so nothing was compiled in Unity, the EditMode suites were not run, and
nothing was played or MPPM'd.
- Not run: `FaunaStreamWireTests` 15, `FaunaStreamAuthorityTests` 7, `EcologySpeciesCatalogTests` 3.
- Proven headless: `unity_refcompile` in the player and editor configs (0 errors in project code), the catalog
  and seam gates with their self-tests, every scene and asset generator's `--check` that this branch touches
  (except the S4 one above), and `check_agent_first`, `check_console_logging` and `check_using_directives` on the
  changed files.
- Ship gates failing on this branch and on its base alike (not ours): doc_summaries (StoatSlingExecutor),
  card_short_lines (Fulmen), colour_trace (SwarmFauna), colour_grade, and the pilot portrait drift.
- The MPPM steps (F1-F10 retargeted, E6, E7) are the S2 entry in `Docs/UNITY_VERIFICATION_CHECKLIST.md`.
- Watch first:
  - the pose cube: anything swimming past ±4096 is clamped, and a verbose log says so once;
  - the interpolation delay against a real link's jitter;
  - a late joiner's first frames;
  - whether `Cell.IsPostInitialized` is true on a guest in every minigame (the subscribe waits on it).

### S4, shapeshifters and colonies (`claude/ecosync-s4-shapeshifters`, 2026-12-13)

**What landed** (three commits: the generator gate, the shapeshifters and the kaiju, the worm; design in
`Docs/ECOSYSTEM_NETWORK_SYNC.md` §3.7):
- **The red gate is green.** `author_shapeshifter_cell.py` states `NetworkSynced` itself (`NETWORK_SYNCED`, now 1)
  instead of inheriting QuadFish's.
- **A shapeshifter's form rides channel 16** (`ShapeshifterFormState`, 16 bytes: version, epoch, form, target, live
  prisms, start server time, seconds; `Shapeshifter/ShapeshifterWire.cs`, pure C#).
  - The host decides drift, step down, step up and convert as before. `Change` is now decide, then `ApplyChange`
    (the one change path), then publish.
  - A puppet applies each event through `ApplyChange` / `AddGrownPrism`. It joins a change mid-line
    (`ShapeshifterBody.Advance`), queues an event that arrives mid-change, and reseats on its first event.
  - On a puppet no timer, rest or meal decides the form (`ShapeshifterFormReplica`, pure and tested).
  - The body re-indexes its prisms at every change, and a `PrismLoss` past the last event's prisms is dropped.
- **The kaiju's topology rides channel 17** (`KaijuTopologyState`, 53 bytes plus 1 a member and 1 a leaver since
  protocol 56; 41 at 55, 35 plus 1 a member before; 56 added a merged colony's growth into its size): the colony, the member id at each station of the layout for its count, the
  orbit (tilt, heading, theta, radius, clock at a server time), the last closing of ranks, the death style, flags,
  the radius it eases to, and the members that left alive.
  - A puppet bears the members the host names, kills the ones it stops naming, closes ranks through the same
    `MoveSlot`, and eases into the host's orbit. The orbit is re-sent every `orbitResyncSeconds` (10).
- **The worm colony's topology rides channel 17 too** (`WormTopologyState`, 9 bytes plus 3 a segment): the chain head
  first as host segment ids and roles, the death style, the tail whip. The code is in `WormFauna.Replication.cs`.
  - On the stream the root carries the head's position and the steered heading.
  - A guest follows the head with the same follow-the-leader pass. It grows, kills and adopts exactly what the host
    names; a split's child sends its topology before its parent's, so it adopts the rear half by id.
  - A guest's worm still grazes through its head (puppet grazing). Its behaviour tick runs nothing else.
- **Members are never streamed on their own.** Each keeps its own heart. A member's or segment's prism loss rides
  the colony's stream id both ways (`ColonyMemberPrism`: 7-bit member, 9-bit prism), through the one Fauna hook:
  `ApplyReplicatedBodyPrismLoss` is now virtual.
- **No extra channel was claimed.** The library's largest colony (100) and the longest worm (16) fit one channel.
  Tests hold both against the shipped library and configs.
- **Opt-ins, each in the same commit as its `StreamFlies` widening:** 5 shapeshifter configs plus their 5 cell-data
  copies, and 13 worm configs (Wildlife Liberation through its generator; the Worm Colony element configs,
  `WormColonyFaunaConfig` and the Ark Escort Maw configs by hand, since no generator writes them).
- **Protocol 53**, history entry in `Docs/claude/MULTIPLAYER_AND_SOCIAL.md`. The streamed species set changed, so a
  52 guest would seed these species AND receive them.
- Tests in `ShapeshifterTests`: 7 new. `FaunaStreamAuthorityTests`: updated for the wider `StreamFlies`.

**Untested.** No editor here: not compiled in Unity, the EditMode suites not run, nothing played, no MPPM.
- Proven headless: `unity_refcompile` player and editor (0 errors in project code; a planted error was reported), the
  shapeshifter harness (PASS, 11 of 11), the wire structs round-tripped in a dotnet program and compiled against
  netstandard2.1, and the generators' `--check` (shapeshifter, Wildlife Liberation, Jacks, species catalog).
- Not run: `fauna_kit/shapeshifter/sync.py --check` (needs torch).
- The MPPM steps (E4, E5, the worm split, E7) are the S4 entry in `Docs/UNITY_VERIFICATION_CHECKLIST.md`. Run them in
  the Shapeshifters cell (picked with the Cell Selector while the guest is in) and in the lava lamp's own cell.
- Ship gates: the five base failures, plus `generated_assets`. It fails on the base too (the Skim Race shark config).
  This slice adds six "never spawns" findings on configs it opted in that no spawn profile lists: Garrett's five
  Lifeforms shapeshifter configs (only the catalog lists them) and `WormColonyFaunaConfig` (spawned by the Jacks
  ability, which the audit cannot see).
- `approvals.py check` exits 2, but only against this plan's own branches (the integration branch and S1-S3). Garrett
  has an approval queued for his shapeshifter behaviour.

**Watch first.**
- A guest's newborn shapeshifter shows a random body for one frame before the host's first form event replaces it
  (live births only; a late joiner gets both in one message).
- A prism the host destroyed but has not recycled yet can shift the body's prism indices. A guest may then lose a
  different prism of the same body; the count matches after the next form event.
- A guest's joust of a puppet member or segment does nothing (S2's rule: `Predated` is the host's).

**What the next slices need.**
- **S5:** use `ColonyMemberPrism` and the virtual `ApplyReplicatedBodyPrismLoss` for any body whose prisms live on
  members. Channel 17's first byte is a `ColonyTopologyKind`; add a kind rather than a channel if a virtual colony
  needs one. `ShapeshifterNetClock.Now` is the server-time stamp the payloads use.
- **S6:** keep 53 (or higher) and every history entry. The shapeshifter skill's rule 10 now describes the networked
  contract. `Docs/Studios/SHAPESHIFTERS.md` still says the shapeshifters are not replicated; it is Garrett's record,
  so ask him before editing it.
### S5, the virtual-body fauna and toy-released life (`claude/ecosync-s5-virtual-fauna`, 2026-12-13)

**What landed** (design: `Docs/ECOSYSTEM_NETWORK_SYNC.md` §3.8 virtual bodies, §3.9 toys; protocol **54**, history
entry written):
- **The swarm and the NCA creature ride the stream** (`FaunaNetworkSync.StreamFlies`, widened in its own
  `StreamFliesVirtualBody` helper so S4's line is untouched). Opted in, generators included: the Swarm cell's three
  swarms, the 13 Spawn Matrix bench swarms (cloned from them by `author_spawn_matrix_roster.py`), the NCA lizard.
  - A swarm's ANCHOR is a stream creature; its census (`VirtualBodyCensus`, 13 B) rides channel 18 on change, at most
    2 Hz. A puppet seeds the host's count, swims to the streamed anchor, grazes without banking, sheds through the
    ordinary victim path while it holds more and is funded to lay while it holds fewer. Members are each peer's own
    motion (the flora rule applied to a population); no member is dropped (LOCKED rule).
  - An NCA creature's pose is streamed; its open wounds (`NcaScarSet`, 4 + 7 B a wound) and the network's age ride
    channel 18. A puppet holds exactly the host's wounds; a late joiner pre-grows to the host's age.
  - A guest's kill (swarm) or bite (NCA) is reported to the host: `FaunaStreamRequest.VirtualLoss` (3). The swarm
    host sheds its nearest member of that element without credit (the guest's own kill credited once); the NCA host
    takes the bite with the killer's name.
  - `SwarmTadpoleFauna` is the swarm's body (proxies, never streamed). Channel 17 is not used by S5.
- **Kept local, written down with what it would take** (§3.8): `BuilderColonyFauna` (its body is each peer's own
  stolen prisms, which have no network identity), `SubstrateFauna` + `SubstrateAgentFauna` (one cell-wide core that
  decides in-core predation; needs a "follow" mode), `BoidManager` / `LightFaunaManager` (no multiplayer consumer,
  members have no config), Tandava's two directed swarms (a per-peer director).
- **Toy-released life through the host**: `FaunaStreamRequest.ToyRelease` (4), `EcologyToyRelay`. A guest's Spawn
  Matrix press runs the host's Spawn Matrix population release (`IEcologyPopulationRelease`) in the guest's colour; a
  guest's conveyor scene asks for each creature (at its point) and plant. The Spawn Matrix lineage clone is named on
  the wire by its authored config (`EcologySpeciesCatalog.RegisterLineageClone`). The guest-asks rule mirrors the
  spawner's client gate (a test holds it).
- **Flora outside a profile**: dropped from S5 on the parent's word; S2 filled `FloraNetworkSync.TryCatalogIndex` /
  `CatalogConfigAt` through the cell's `FaunaPopulationSync.Catalog`, with no scene wiring. S5 adds only the catalog
  alias that names a Spawn Matrix lineage clone, so the toy's plants replicate too.
- **The four client gates S2 named** now use `ComputeClientSkipsSeeding(..., FaunaPopulationSync.Streams(cell))`
  (fauna) and `FloraNetworkSync.CanReplicate` (the Angler's flora seeds). Approvals queued for Garrett.
- Files touched outside S5's own: `FaunaStreamWire.cs` (two enum members, a doc line), `FaunaPopulationSync.cs`
  (`partial`, one `default:` case; S5's code is in `FaunaPopulationSync.S5.cs`), `EcologySpeciesCatalog.cs` (the
  clone alias), `NcaVoxelCore.cs` (`ReplaceScars`), `FaunaNetworkSync.cs` (StreamFlies).

**Untested.** No editor here: not compiled in Unity, `VirtualBodyWireTests` (16) compiled but not run, nothing played.
Proven headless: `unity_refcompile` player and editor (0 errors in project code), the catalog, NCA, roster and flora
sync generator checks, `check_console_logging`, `check_using_directives`, `check_network_prefab_hashes`;
`check_agent_first` reports exactly the base's findings. `author_swarm_fauna.py --check` fails on four
`Swarm*FaunaConfig.asset` files on the base too (not the flipped configs). `ship/gates.sh` fails on the five base gates (doc_summaries, card_short_lines, colour_trace SwarmFauna, colour_grade, pilot portrait drift) plus two not S5's: `author_shapeshifter_cell.py --check` (S4's, S2's hand-off) and `generated_assets` (the Skim Race shark config no profile lists). MPPM steps: the S5 entry in
`Docs/UNITY_VERIFICATION_CHECKLIST.md` (a swarm cell with a guest, the Spawn Matrix by host and by guest, the
conveyor on a guest, a late joiner).

**What the next slices need.**
- **S4**: `StreamFlies` now ends in `|| StreamFliesVirtualBody(prefab)`; widen it for the shapeshifter on the
  `prefab is not ShapeshifterFauna` clause. Channel 17 is all yours. On the protocol merge keep the higher number
  (54) and both history entries.
- **S6**: a swarm whose host goes extinct removes its anchor after `ExtinctLingerSeconds`; a guest that still holds
  members then loses them without a wither (the census normally drains them first). If MPPM shows it, delay the
  Remove of a virtual-body anchor until its census is empty on every guest.
- **Builders / substrate** (whoever takes them): §3.8's "what it would take" is the brief.

### Recheck (`claude/ecosync-recheck`, 2026-12-13)

Report: [`ECOLOGY_SYNC_RECHECK.md`](ECOLOGY_SYNC_RECHECK.md). Built on the integration branch at `16c3fd2bd3`. Protocol
stays 53: no wire struct, variable or RPC changed.

**What landed** (one commit a slice, then the harness, then the docs):
- **S1** `39cdd28c`: a guest reconciles with the host's config on its next `Update`, not inside `OnNetworkSpawn`;
  nothing replicated is placed into a world the host did not choose (`Cell.ComputeWorldIsTheHosts`); the host
  publishes the config it stands on when a swap that began before its sync spawned ends; `ReleaseHostConfig` clears the
  from-host latch.
- **S2** `b9fc0df8`: **the stream adopts the cell's standing creatures when it spawns** (the blocker: a host's lava
  lamp is alive before its Relay session, B36); `Fauna.OnStreamBound`; one pose sample at rest; the killer-name rule;
  the fauna client gate asks "spawned".
- **S3** `5e476de8`: **the slot list is rebuilt from the standing forest when it spawns** (the same blocker); a plant
  that buds mid-swap is named by the catalog; a plant destroyed without dying releases its slot.
- **S4** `ba57d52f`: the shapeshifter, the kaiju and the worm clear their "published" latch in `OnStreamBound`; a worm
  segment's id is chosen so its 7-bit key is free in its own chain. An approval is queued for Garrett.
- **The harness** `8eb90f5d`: `Tools/Build/ecology_sync_harness` and its gate `check_ecology_sync.py` (plain and
  `--self-test`) in `ship_gates.py`.
- Three log marks on the Ecology channel, one line a subscribe, a slot replay and a guest's config action: they are
  what the editor run reads.

**What ran** (first pass, before S5 merged; the second pass is below). The harness: 99 cases ran and passed, 7 could not run (they need real flora classes or
`AssetDatabase`), 3 open findings measured. On the unfixed branch the same cases: 12 failed. `unity_refcompile` player
and editor: 0 errors in project code. `prisma_edit_mode_tests`: does not build (40 errors in the engine's Netcode
surface). `verify_unity.sh`: no editor. Nothing was compiled in Unity or played.

**Open, for Yash to decide** (`ECOLOGY_SYNC_RECHECK.md` §4): a guest's Arkway or Wanderway reverts everyone's world and
can lose its own Ark; a late joiner sees wounded creatures whole; a puppet overshoots a stop under pose loss; a client
stream that despawns without a scene reload leaves frozen puppets; two smaller ones.

**What the next sessions need.**
- **S5, before it merges:** `SwarmFauna` and `NcaCreatureFauna` need `OnStreamBound` overrides that clear
  `_censusEverPublished` and `_publishedSteps` / `_publishedScars` (the stream adopts standing creatures now). Its
  `StreamFlies` conflicts with S4's: keep S4's line and add the two virtual bodies. A guest's Spawn Matrix press is
  dropped when the host has no Spawn Matrix registered for the cell. The rest is `ECOLOGY_SYNC_RECHECK.md` §3.
- **Any slice that teaches the stream a class:** add its stand-in to `ecology_sync_harness/Stubs/GameStubs.cs` and a
  scenario; publish "once" state through `OnStreamBound`, never a private latch.
- **The first editor session:** the first entry of `Docs/UNITY_VERIFICATION_CHECKLIST.md`, twenty steps, cheapest
  first. Step 5 is the headline; its log marks say which seam failed.

**Review of Garrett's 2026-12-17/18 shapeshifter work against the sync (2026-12-19, protocol 56).** Two gaps, both fixed:
29 creature configs added after the merge (the Murmurations cell's four flocks, the Shifting Sea showcase cell's
shapeshifters and kaiju, the Swift and Dragonfly species) shipped off the stream, because `NetworkSynced` defaults to
false and their generators had cloned donors from before the opt-in; regenerated, they opt in, and the ecology sync
gate now fails on any creature config the stream can carry that is not opted in or listed as local by design
(`Tools/Build/ecology_opt_in.py`). And a colony a swarm merged into grows into its size on the host (paid for by eating
since Garrett's 2026-12-19 change), which a guest never heard: the topology now carries the size now, the paid-for size
and the birth size (53-byte header), resent when the paid-for size rises by 0.02. Reviewed and found to need nothing: the mimic
murmuration, the ecology's merge, split and break levers and the murmuration flocks run only where the creatures are
simulated (the host, for a streamed species); `BreakApart` names its freed members as left before the colony goes;
the ragdoll turn and the learned turn field are drawing only, each peer's own, and a shot names a prism by index.

**`bleeding-edge` merged in (2026-12-13, at `75937fa20f`, protocol 55).** Garrett's 51 commits since the branch point
gave the shapeshifters a life S4 did not sync: free shapeshifters school, tour and starve, a swarm converges and merges
into a colony, a colony absorbs a free shapeshifter, lets a member go free, buds daughters (the Volvox), leaves the
cell, and a serpent swims its own path. What the merge added so a guest sees the host's:
- **Free shapeshifters** stay host-decided: the new decision tick and `OnFed` sit behind `IsSimAuthority` and
  `ShapeshifterFormReplica.MayDecide`; a puppet follows the pose stream and the form events as before.
- **Born at runtime** (a merged colony, a member gone free, a daughter): spawned from the canonical configs
  `Shapeshifter Shapes.asset` names, which are now opted in (`author_shapeshifter_cell.py`), so they ride the stream
  like any birth. `check_generated_assets.py` counts that asset as a spawn list.
- **Hearts**: a heart that passes into another body is put away through `Fauna.PassHeartOn()` (channel 4).
- **The colony** (`ShapeshifterColony`): a merged colony's circle through its meeting point is sent as the lean and
  heading every colony already sends (`ShapeshifterOrbit.AsAround`); topology v2 carries inside/departing/path flags,
  the radius it eases to, and the members that left alive; member ids are the host's. Absorb, bud, go-free and depart
  are host-only decisions.
- **Known limits, by eye in the editor run:** a split's shed prisms are loose mass on a guest; an absorbed member
  appears at its station on a guest without the swim in; a puppet serpent's path can differ a little while its body
  is changing length; a member the host disbands at a full cell is shown as a death on a guest.
- **Checks:** refcompile 0 errors in project code; the sync harness 119 of 119 (two new cases: a heart passed on, on a
  guest and for a late joiner; a merged colony's circle rebuilt from its lean and heading), self-test 6 of 6; the shapeshifter harness PASS (B14-B19 included); generators and
  audits green. Not compiled or played in Unity.

**Recheck, second pass (S5 merged, 2026-12-13).** The branch merged the integration branch again at `6c4ab50b0c`
(protocol 54) and rechecked S5 with the rest. Two more fixes: `SwarmFauna` and `NcaCreatureFauna` clear their published
state in `OnStreamBound`, and a guest's NCA bite takes the killer-name rule. The S4/S5 seam (`StreamFlies`) passes
both slices' tests. The harness compiles S5's wire, relay and stream partial too: 117 cases ran and passed, 7 could
not run, 4 open findings. Two more decisions for Yash: a guest's Spawn Matrix press needs the host's Spawn Matrix
open, and a guest's creature-spawning abilities spawn nothing (the executor gates decline and nothing asks the host).
The editor run is twenty steps; steps 16-19 are S5's.
