# Networked Ecology — server-authoritative fauna, replicated flora placement

**Status: CODE COMPLETE + WIRED. In-editor MPPM verification is owed (the human gate).**

The rule this implements, stated by the prompter:

> *Flora should spawn synced — the same species in the same place — but **how it grows is
> random for each player**. Fauna are not that case: fauna should be network synced.*

Those are two different contracts and the split is the whole design. A plant is a growth RULE
and its form is emergent from the peer it grows on; a creature is a thing that MOVES and eats,
and two peers disagreeing about where it is means they disagree about the food web.

Read first: `CLAUDE.md ▸ Ecosystem Design Principles (LOCKED)`, `Docs/ECOSYSTEM.md` (§6–§7 the
food web, §26 the wither, §40 element-as-identity), `Docs/SPATIAL_INDEX.md` (the movers
contract).

---

## 0. What this adds, and what it deliberately does not

**Replication transport only.** Every ecology DECISION — seeding, goals, feeding, starvation,
predation, reproduction, death — is the same code it was, computed once on the server instead of
N divergent times. Mass conservation, no-imposed-death, wither-to-crystal, controlling-colour
spawn, volume-as-the-spine and endogenous selection are untouched.

Continuity of existence gains one new obligation: **a replicated death withers on every peer
before the object despawns** (§3.4). Collider budget: **zero new colliders** — the bodies already
existed on every peer.

---

## 1. Why fauna are the harder half

Fauna are the platform's only legal down-force on accumulating mass. Today every peer simulates
its own divergent swarm, which is why `ECOSYSTEM.md` §7.2 caveat 4 blocks using them in
competitive play at all — and why, in **Wildlife Liberation**, whose entire objective is *killing
creatures*, two players are scoring against two different populations.

The catch that decides the architecture: if clients only RENDER fauna, nothing consumes the
client's local prisms, so the perf win lands on the host alone and mass conservation loses its
only sink on every client. So a puppet keeps **two** duties and drops everything else —
see §3.2.

---

## 2. Authority — one rule, one implementation

`FaunaNetworkSync.IsSimAuthority` ⇔ `!networkSessionLive || isServer`.

Under the locked EAGER-Relay design the NetworkManager is **always** listening, so a naive
`IsServer` test would stand the ecology down in every offline and tool scene. Solo play, offline
mode and a party host all simulate exactly as before; only a party **client** becomes a puppet
renderer. `FloraNetworkSync.IsSimAuthority` delegates to it rather than restating it — "who
simulates the ecology" is ONE question, and a second copy is a second thing to forget to update
(`EcologyNetworkAuthorityTests` is what fails if somebody re-implements it).

---

## 3. Fauna — server-authoritative creatures

### 3.1 Transport

Per creature: `NetworkObject` + stock **server-authoritative** `NetworkTransform`
(`AuthorityMode: 0`, position + rotation, **no scale** — body prisms scale in locally per peer;
half floats, position threshold 0.1, rotation threshold 1°, unreliable deltas) +
`FaunaNetworkSync`. Birth = `Spawn()`, death = `Despawn()`; late joiners get the live population
from NGO's own synchronization pass with no bespoke catch-up code.

### 3.2 What a puppet still does

- **The movers contract.** `NotifyBodyPrismsMoved()` every frame — the body prisms are
  registered, MOVING mass, so their spatial-index entries must follow the replicated transform
  or this peer's AOE and fauna senses target the spawn point forever.
- **Grazing.** `LightFauna.UpdatePuppetGraze` / `Boid.UpdatePuppetGraze` run the authority
  path's own mouthful — same diet predicates, same cluster query, same suction — against THIS
  peer's local mass. Same active force, applied to each peer's own representation, so the
  prism-count reduction lands everywhere and mass conservation keeps its sink.

It does **nothing** else: no goal coroutine, no steering, no starvation, no predation, no
reproduction, no velocity integration (the NetworkTransform owns the pose). Net client CPU is
**lower** than before — the decision half of every tick is gone.

### 3.3 Identity is replicated, because identity is gameplay

`FaunaIdentity` (domain, species index, palette index, element) is written **before** `Spawn()`,
so the whole identity rides the spawn payload — no Blue-then-recolour flicker, no wrong-element
heart for a frame, and a late joiner reads it straight out of the sync pass.

This is not cosmetic. A lifeform is its species and its ELEMENT and nothing else
(`ECOSYSTEM.md` §40), and the element decides the body scale, the variant tuning and the
**heart's world scale** — which IS the collect reward. A client that re-rolled its own element
would pay a different price for the same kill.

The species travels as an **index into the host cell's own spawn profile**, because a
ScriptableObject reference does not cross the wire and both peers resolve the same cell config
for a scene (the intensity that picks it is itself synced through `GameDataSO.GameConfigSynced`).
The palette index is carried separately because with `SpreadElements` the tuning comes from a
palette SIBLING, and the sibling is what states the body scale and the heart size — element
alone does not name it.

### 3.4 Death — the wither replicates, the husk is removed by its owner

1. Server: the sealed `Fauna.Die` runs as always (crystal drop + `OnDeath`), and flips
   `NetLifeState → Dying` carrying the **death STYLE**, because the style IS the animation
   (`ECOSYSTEM.md` §26): jousted unravels outward from the heart, starved inward from the
   extremities, devoured suctions into a mouth. Replicating only "it died" plays the wrong death
   on every client.
2. Clients: run the same sealed `Die` locally — each peer drops its own crystal and withers its
   own body, so mass is conserved per peer and nothing pops out.
3. Server: despawns only after its own wither **plus `despawnGraceSeconds` (0.5 s)**, so a
   client whose wither started ~RTT later is never clipped.
4. A client never destroys a replicated fauna itself (an NGO error); `Fauna.DespawnOrDestroy`
   routes the two husk-removal points (`LightFauna.RemoveHusk`, `Boid.FadeOutAndRemove`), never
   `Die`, which must keep running everywhere the death is *decided*.

**Attribution is authority-gated.** `Fauna.ReportKill` early-outs on a puppet. Without that, a
networked kill would be counted **twice** for the shooter: once by the server crediting
directly, and again by the client's replicated death re-entering `StatsManager`'s client branch
and firing `Player.ReportFaunaKill_ServerRpc`.

### 3.5 Combat damage — the one thing a client originates

**Projectiles are not networked.** A bullet is a pooled local object on whichever machine fired
it, which is exactly why `Player.ReportFaunaKill_ServerRpc` exists for the SCORE. Damage needs
the same owner-detects / server-decides round trip, or a client's kill is a kill on the client's
screen alone — the creature dies there and swims on for everyone else. In Wildlife Liberation,
where shooting creatures IS the mode, that is worse than not syncing at all.

So: the shooter destroys its own local copy of the body prism immediately (the hit has to read
instantly) and calls `ReportBodyPrismDestroyed_ServerRpc(prismIndex, killerName)`. The server
applies the same loss to the ONE simulation and fans it out to the other peers with
`DestroyBodyPrism_ClientRpc`, so a creature that SURVIVES the hit (a worm colony losing 1 of 26)
looks the same everywhere. If it was the last prism, the server's own `OnBodyPrismExploded` runs
the sealed death and the wither replicates back.

The prism is named by its **index in `Fauna.BodyPrisms`** — `GetComponentsInChildren` order over
an identical prefab hierarchy, so it names the same prism on every peer with nothing new to keep
in sync.

### 3.6 The spawn seam

`CellLifeSpawnerBase.SpawnFaunaBanded` — the one spawn call BOTH spawners share — calls
`FaunaNetworkSync.ServerSpawn` **after** `AssignLineage`, because the lineage bind is what rolls
this individual's element and the element is the identity the payload carries. Reproduction
(`Fauna.SpawnOffspring`) does the same. The same helper carries the **client gate**: a client
never originates a replicated species, or it would be running a second, invisible swarm.

It goes there and not in the loops for the reason the banded placement does: `IntensityWise`
silently swaps which spawner a cell runs, so a gate implemented in one of them is dead code in
exactly the modes that asked for it.

---

## 4. Flora — replicated PLACEMENT, local growth

Flora carry **no NetworkObject at all**. A forest is thousands of plants and one NetworkObject
each is not affordable; one slot list on the Cell is a few bytes per plant, paid once at
planting. That is the structural difference from fauna, which MOVE and each need a transform
stream.

`FloraNetworkSync` (on the Cell, beside `CellNetworkSync`) holds a
`NetworkList<FloraSlotData>` of planting DECISIONS — species index, root pose, domain, element,
state. The server registers a slot when it plants and flips it to `Withered` when the plant
dies; a client plants the same species at the same pose in the same domain carrying the same
element, and then **grows it locally**. Late joiners read the whole list on connect, so they
reconstruct the standing population **without the host's world being torn down**. Slots are
REUSED after a wither so an hours-long session cannot grow the late-join payload without bound.

**The fidelity contract is deliberate and is the whole point:** same species, same place, same
domain, same element — **not** the same shape. Growth consults the LOCAL `PrismSpatialIndex`
(it reserves against this peer's own occupancy, which includes this peer's own trails), so a
plant's form is emergent per peer by construction. A shared seed could not make two peers'
forests identical and is not attempted. That is also why there is no growth mirror on the wire:
replicating a growth rule's output would cost continuously for a fidelity nobody asked for.

`fromReplication` is a distinct parameter from `domainOverride` on purpose — **reproduction also
pins a domain**, and an offspring IS a new decision that must replicate. Keying the seam off
`domainOverride` would have silently excluded every offspring from the wire.

### 4.1 The slot on the wire (protocol 51, 2026-12-12)

`FloraSlotData` is packed: the root position as three 21-bit fixed-point offsets from the cell centre (1/32 unit,
±32,768 units; a root past that is warned once and stays local to the host), the attitude as smallest-three at 15 bits
a component (under 0.01°), the planting site's UP as an 8+8 bit octahedral normal (a plant rooted in a garden bed grows
away from the bed on every peer), whether the plant was BORN of a parent, the domain, the element, the state, the
palette sibling and the species. **21 bytes a slot, against 33** for the raw floats it replaced
(`FloraSlotDataTests` measures it through `NetworkSerialize`). The species is a `ushort` with a source bit: an index into
the host cell's profile today, or into the global species catalog once S2's `EcologySpeciesCatalog` merges.

**The late-join payload is priced at the slot list's peak**, the sum of the profile's per-species caps
(`python3 Tools/Build/author_flora_sync_assets.py --measure`). The biggest authored forest is the Lattice cell's: 1,080
slots, **22.7 KB** (35.6 KB before the pack). Rampage I1 is 500 slots, 10.5 KB. Every forest replicates whole: the
pack made it cheaper, and no plant was cut to make it smaller (performance never changes the design, LOCKED).

### 4.2 Every flora family against the seam (the S3 audit, 2026-12-12)

The questions, per class: does it plant through the Cell's seam (`CellLifeSpawnerBase.SpawnFlora`) with
`fromReplication` honoured; does a birth register a new slot; does its death flip the slot to Withered; does it plant
anything outside the seam; is it safe on a puppet client. **Every family passes**, so every flora config replicates:
`FloraConfigurationSO.NetworkSynced` defaults to ON, and `Tools/Build/author_flora_sync_assets.py --check` (a ship gate)
fails on a config turned off without a written reason, or on a flora class this table does not list.

| Class | Seam, `fromReplication` | Birth registers | Death withers the slot | Plants outside the seam | Puppet client | Fixed in S3 |
|---|---|---|---|---|---|---|
| `Flora` (base) | `SpawnOffspring` → `SpawnFlora`; a reconstruction passes `fromReplication` and is not re-published | yes, and is now marked a birth (`IsOffspring`) | `Die` → `ServerOnDied`; a client withers through `KillReplicated` | no | its own births are refused by the client gate; a LOCAL death (grazed bare by this peer's grazers) withers its copy and publishes nothing | `IsOffspring`, `ApplyReplicatedPlanting` (the attitude pin and the birth), `TryGetPlantUpOverride` |
| `BranchingFlora` (Branching, Cacti, Pine, Nerve, SecondaryNerve) | yes | yes (per-plant quota) | yes | **the secondary lifeform**: one `Instantiate` of `SecondarySpawn` (the plant itself, or SecondaryNerve) parented under the plant, with no lineage. It is growth: it never registers, never reproduces and leaves with its parent, so each peer grows its own | yes | none needed |
| `PhyllotacticFlora` (Arbor, Coral, Frond, Lantern, Reed, Rosette, Spire, Tendril) | yes | yes | yes | no | yes | grows along the replicated site UP (was the radial on a peer that was not told the bed's normal) |
| `MandelbulbFlora` (Mandelbulb, Coral Bloom, Watershed, Apollonia) | yes | yes | yes | no | yes | as phyllotactic: the site UP |
| `AssembledFlora` (gyroid, Schwarz P, quasicrystal) | yes | yes: every colony cycle (octagon, tile, star) births through `TrySpawnOneOffspring` | yes | no | yes: a client's colony cycle is refused by the client gate and releases its claims (wasted work each period, no state left behind). **A replicated daughter rebuilds as a FOUNDER**: her parent's seed growth, adopted octagon centre, tile or heart are set by `ConfigureOffspring` on the server and not carried, so a client colony's seams differ from the host's. That is shape, which is local by the contract; carrying the seed would be the first step of a growth mirror and is not done | none |
| `BorromeanFlora` | yes | yes | yes | no | yes | **stands in the replicated face**: `Plant` drew `Random.rotationUniform` on every peer, so each showed a different face of the same plant |
| `NestedGyroidFlora` | yes | yes (the colony's open tiles) | yes | no | yes: a replicated plant is pinned, so it founds its own frame where the server's tile stood | **founds the frame at the replicated attitude** (was random per peer); the tile's octagon stays local (shape) |
| `BreathingCrystalFlora` | yes; `TryBud` → `TrySpawnOneOffspring` | yes | yes | no; the `BreathingCrystals` driver plays each peer's own crystals | yes | the replicated pose is read explicitly, so a server crystal standing at identity is not re-aimed along the site's up |
| `BeeHiveFlora` | yes, `SeedAt` included (the Ratel's raid, the Honeyguide's hive) | yes | yes | **its bees**: `TryHatch` instantiates them, gated to the sim authority, and hands them to `FaunaNetworkSync.ServerSpawn` (the fauna stream, S2) | yes. The comb past the seed is built from what the bees carry home, which happens on the authority only, so a client's hive keeps its seed comb; an adopted comb (the raid) is the server's | **stands in the replicated attitude** (was random per peer) |
| `SnapTrapFlora` | yes; `TryBud` → `TrySpawnOneOffspring` | yes | yes | no; the `ThreatGrove` core lays the slots per peer | yes | **a replicated daughter is paid from the rhizome** (`_budded`; she minted a body of her own on every client), and stands on the replicated axis (a seeded trap's site picks its own) |
| `PhysarumSclerotium` | yes | yes | yes | no; the network's tubes are each peer's own | yes; the heart's climb up the trail gradient is local, the planting pose is what replicates | **a replicated daughter is paid from the network's reserve** (`_budded`) |

**What still stays local** (the documented divergence, each with the slice that closes it):
- **Flora no profile names**: the Spawn Matrix toy's plantings, a vessel's planting (the Angler's, the Honeyguide's hive
  where the cell does not list it). (A world the Cell Selector swaps into the lava lamp is NOT one of them: since S1 the
  host decides the config, so its profile names its species on every peer.) The server does not register them
  (no index); the slot is ready to carry a catalog index the day S2's `EcologySpeciesCatalog` merges
  (`FloraNetworkSync.TryCatalogIndex` / `CatalogConfigAt`).
- **A client's planting gate declines every synced species**, including one the cell cannot name, so a guest's Spawn
  Matrix plants no synced flora at all until the catalog lands. `FloraNetworkSync.CanReplicate(host, config)` is the
  precise question; the gate in `CellLifeSpawnerBase` (S2's file) should ask it (the S3 hand-off).

---

## 5. Rollout — one species at a time, and the reason the gate is DATA

The gate is `FaunaConfigurationSO.NetworkSynced` / `FloraConfigurationSO.NetworkSynced`, authored
per species, **not** inferred from the prefab. Affordability is a property of the POPULATION, not
of the prefab: the same shark prefab is 32 creatures in one biome's profile and could be 900 in
another.

That matters here more than the original plan assumed. **Wildlife Liberation's roster is 519
seed / 1,198 cap** — two orders of magnitude past the ~14 creatures the first design was sized
against. One NetworkObject + NetworkTransform per creature is not free at that count, especially
for a client on a long link.

| Species | Seed | Cap | Class | Networked? |
|---|---|---|---|---|
| Shark | 32 | 68 | `LightFauna` | **YES — step 1** |
| Brittlestar | 99 | 228 | `LightFauna` | not wired (rig removed 2026-11-02) |
| QuadFish | 383 | 893 | `LightFauna` | not wired (rig removed 2026-11-02) — the count to be careful about |
| Worm colony | 5 | 9 | `WormFauna` + `WormSegmentFauna` | **excluded, see below** |

**Shipped ON: Shark only.** It is the smallest population in the roster, so it is the honest
first measurement of what replication costs per creature, and the other three species are the
control — if sharks match across screens and quadfish do not, the mechanism is working. Turning
the next wired species on is one field on four assets. Brittlestar and QuadFish must first get
their rig back: revert the commit that removed it, or re-add `NetworkObject`, `ClientNetworkTransform`
and `FaunaNetworkSync`, register the prefab, and raise the protocol version.

**The worm colony is excluded deliberately, not forgotten.** It is a colony: the root grows its
members at runtime as separate `WormSegmentFauna` objects, each carrying its own heart. Networking
the root alone would give clients a headless worm. Replicating a colony means replicating its
TOPOLOGY (which segments exist, in what chain, after which splits), which is its own slice.

Prefabs wired with `NetworkObject` + `NetworkTransform` + `FaunaNetworkSync` and registered in
`DefaultNetworkPrefabs.asset`: `MassSharkFauna`, `TadPoleFauna`. A species whose prefab is wired
but whose config is off is fully local — a half-wired species degrades to local, never to broken.
`MassBrittlestarFauna` and `QuadFish` lost the rig on 2026-11-02 (Yash): no config opted in, and every
birth paid to strip it. Opting one of them in without the rig is the audit's dead opt-in error.

`FloraNetworkSync` is on the Cell in every networked minigame scene (88 on 2026-12-12) and on Menu_Main's lava lamp
(S1). **Every flora species replicates** since S3 (§4.2): `FloraConfigurationSO.NetworkSynced` defaults to ON.
Note Wildlife Liberation authors **no flora at all** (`SupportedFloras: []`), so flora sync is not testable there —
Rampage's cactus belt is the place to try it.

---

## 6. Test matrix (MPPM)

| # | Scenario | Expect |
|---|---|---|
| F1 | Solo / offline | Behaviour identical to pre-change (authority rule = offline simulates) |
| F2 | Party of 2, WL | The **same sharks** in the same places on both screens; quadfish/brittlestar still diverge (the control) |
| F3 | Late joiner | Live sharks appear correctly; one mid-wither withers rather than popping |
| F4 | **Client shoots a shark** | It dies on EVERY screen, withers, drops its crystal, then despawns |
| F5 | Client shoots a shark once (survives) | The same body prism is gone on every screen |
| F6 | Scoring | The kill credits the shooter **once** — check the client's score does not double |
| F7 | Starvation / predation | Same shark dies on all peers, wither + crystal, no pop-out |
| F8 | Launch a game mid-spawn | No fauna leak, no `[Invalid Destroy]` on any peer |
| F9 | Tool scene | No NGO errors; fully local behaviour |
| F10 | Bandwidth | Watch the NetDiag overlay with 68 sharks live — this is the number that decides whether Brittlestar and QuadFish can follow |

---

## 7. Key files

| Concern | File |
|---|---|
| Fauna replication (the ONLY fauna file importing `Unity.Netcode`) | `Controller/Environment/FloraAndFauna/FaunaNetworkSync.cs` |
| Flora placement replication | `Controller/Environment/FloraNetworkSync.cs` |
| Authority flag, puppet entry, replicated identity/death/damage, husk routing | `.../FloraAndFauna/Fauna.cs` |
| Puppet graze + gated movement + husk routing | `.../FloraAndFauna/LightFauna.cs`, `Boid.cs` |
| Spawn seams + client gates | `.../Environment/CellLifeSpawnerBase.cs` |
| Per-species rollout gate | `Utility/DataContainers/FaunaConfigurationSO.cs`, `FloraConfigurationSO.cs` |
| Authority truth table | `_Scripts/Tests/Editor/EcologyNetworkAuthorityTests.cs` |
| Cell phase/domain replication (already shipped) | `.../Environment/CellNetworkSync.cs` |

## 8. Known gaps (open, not hidden)

The plan that closes every gap below, the lava lamp included: [`Multiplayer/ECOLOGY_SYNC_PLAN.md`](Multiplayer/ECOLOGY_SYNC_PLAN.md) (2026-12-12).

- **The worm colony is not replicated** (§5) — colony topology is its own slice.
- **Flora replicate placement, not shape** (§4.2): lattice colonies' seams, a hive's comb past its seed and a
  sclerotium's climb are each peer's own. Flora that no profile names stay local until S2's species catalog merges.
- **Fauna spawned outside a cell's spawn profile stay peer-local** — the freestyle conveyor and
  the Spawn Matrix toy release creatures that no profile lists, so there is no species index
  to name them by.
- **Crystal collection stays local per peer**, as it is for every crystal outside
  `NetworkCrystalManager`'s modes. An authoritative collect channel is a separate slice.

## An un-opted species must not leave its NetworkObject behind (2026-09-01)

The per-species opt-in (`FaunaConfigurationSO.NetworkSynced`) is authored on the CONFIG while
the NetworkObject lives on the PREFAB, so an un-opted species instantiates creatures that each
carry a live, never-spawned NetworkObject. That is not merely dead weight: Netcode adopts every
un-spawned NetworkObject as an in-scene placed object when a server starts, and two instances of
one prefab collide in its scene-object index — which threw inside
`NetworkSceneManager.PopulateScenePlacedObjects` and stopped every guest from joining any host
that had restarted in place (`Docs/PartySystem/BUGS.md` B16).

`TadPoleFauna` and `MassSharkFauna` carry the full staged rig - NetworkObject **and**
`FaunaNetworkSync` - and only the shark's configs opt in; `QuadFish` and `MassBrittlestarFauna` lost
theirs on 2026-11-02. A staged rig is the documented pre-rollout state and is not a defect: the audit
reports it as INFORMATION, per prefab rather than per config. It warns only about a prefab with a
NetworkObject and NO rig (liability with no rollout behind it), and errors on a config that is
opted IN whose prefab cannot honour it.

`FaunaNetworkSync.ServerSpawn` therefore calls `NetworkSceneObjectGuard.NeutralizeStray` on both
of its declining branches — the species is not opted in, or this peer is not a live server — so
a creature that will never replicate loses its network layer at birth. Opting a species IN is
unchanged: set `NetworkSynced` and the same seam spawns it. The shipped opt-in state is OFF for
every fauna config, so today every creature takes the strip.
