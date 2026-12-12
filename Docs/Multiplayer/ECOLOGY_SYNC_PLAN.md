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

**Protocol numbers are pre-claimed** (49-53, checked on every origin branch 2026-12-12). A slice that does not change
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
- **Opted in:** every `LightFauna` and `Boid` config, 248 in all (76 LightFauna, 128 GrownFauna, 40 Boid,
  4 BeeFauna). The WL, Dogfight and Bee generators now author the opt-in. The audit (Audit Stray Network Objects)
  errors on a dead opt-in: a config missing from the catalog, or a class `StreamFlies` rejects.
- **Protocol 50**, history entry in `Docs/claude/MULTIPLAYER_AND_SOCIAL.md`. S1 holds 49. On the merge keep 50 and
  both entries.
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
  Handle your channel and call `base`; the base handles LeashMark (1), StolenDomain (2) and ShieldBody (3).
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

**S1, what Menu_Main's Cell needs, and the seam this stream uses:**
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
