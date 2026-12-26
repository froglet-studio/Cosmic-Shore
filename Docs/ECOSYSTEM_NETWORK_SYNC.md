# Networked Ecology — server-authoritative fauna, replicated flora placement

**Status: CODE COMPLETE + WIRED; fauna moved to ONE batched stream per cell on 2026-12-12 (§3). In-editor MPPM verification is owed (the human gate).**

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

## 3. Fauna — server-authoritative creatures, on ONE stream per cell

Rewritten 2026-12-12 for the fauna stream (`Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md` S2). Until then each
creature carried its own `NetworkObject` + `NetworkTransform` + `FaunaNetworkSync`. That rig is retired:
**no creature prefab carries a NetworkObject**, and the transport is `FaunaPopulationSync`, one
NetworkBehaviour on the Cell beside `CellNetworkSync`. The puppet contract (§3.2), the replicated
identity (§3.3), the death style (§3.4) and the damage round trip (§3.5) are unchanged in meaning. Only
the transport moved.

### 3.1 Transport — the stream

Three named messages per cell (`CS.FaunaStream.<cell NetworkObjectId>.evt | .pose | .req`), written and
read by `FaunaStreamWire.cs` (pure structs, each round-tripped by `FaunaStreamWireTests`):

| What | Delivery | Wire |
|---|---|---|
| **Birth**: a per-cell net id (`ushort`), `FaunaIdentity`, the pose and the server time | reliable, in order | 1 + 23 bytes |
| **Death**: net id + the death STYLE | reliable | 1 + 3 |
| **Remove**: net id (destroyed WITHOUT dying: a teardown, a cell swap) | reliable | 1 + 2 |
| **PrismLoss**: net id, body-prism index, killer name | reliable, both ways | 1 + 4 + the name |
| **Extra**: net id, channel, up to 255 bytes (§3.7) | reliable | 1 + 4 + payload |
| **Reset**: drop every puppet (a full snapshot follows) | reliable | 1 |
| **Pose batch**: server time + count, then 12 bytes a creature | **unreliable** | 6 + 12 n |

- **Reliable events** are queued during the frame and flushed in `LateUpdate`. Each message stays
  under `maxMessageBytes` (1,100), below Netcode's non-fragmented limit, so nothing ever fragments.
- **Poses** are quantized (`FaunaPoseQuantizer`). Position is relative to the cell, 16 bits an axis over
  ±`poseExtent` (4,096; worst error 0.0625 u). Rotation is "smallest three" in 32 bits (worst error under
  a quarter degree; `FaunaStreamWireTests` holds both bounds). They are batched 91 to a message at
  `poseRateHz` (4). A creature whose quantized pose has not changed is resent only every
  `keepAliveSeconds` (1). A puppet renders `interpolationDelaySeconds` (0.35 s) behind the newest pose
  (`FaunaPoseBuffer`). It refuses a stale or overtaken sample, and any pose older than its birth, so a
  recycled id never takes a dead creature's pose. Past the newest sample it extrapolates for at most
  0.5 s, then holds.
- **Joining.** A client subscribes once its cell is post-initialized (`Cell.IsPostInitialized`). The
  server flushes what it has queued, then sends that client Reset plus a full snapshot: every live
  creature's birth at its current pose, followed by its extra state. After that the client gets every
  event and pose. `FaunaPopulationSync.RequestFullSnapshot()` re-subscribes a client that tore its
  cell down.
- **A config swap** (S1's lava lamp) has two entry points:
  - `NotifyConfigSwapStarted()`: the server empties its book silently, and a client lets its puppets
    retire with its own swap and takes no birth meanwhile;
  - `NotifyPopulationReady()`: a client re-subscribes for the new world's snapshot.
  They are wired to S1's `Cell.ConfigChosen` (`IsSwap`) and `Cell.PopulationReady`. A client takes
  a birth only while `Cell.CanPlaceReplicatedLife`, and subscribes only once it holds.
- **Ids** are per cell and allocated round-robin over 1-65,535, so an id is reused only after 65,535 births.

**Bandwidth, measured from the wire at the shipped rate.** A pose is 12 bytes; a batch adds 6 bytes per
91 poses. At 4 Hz that is **48.3 bytes of payload per creature per second**. Netcode's named-message
header (~11 B a message), its batch header and UDP/IP (~40 B a packet) bring it to **about 51 bytes per
creature per second on the wire** when every creature moves.

| Population | Per guest (down) | Host upload, 3 guests |
|---|---|---|
| Wildlife Liberation at seed (519) | 26 KB/s (≈ 212 kbit/s) | 79 KB/s (≈ 0.64 Mbit/s) |
| **Wildlife Liberation at cap (1,198)** | **61 KB/s (≈ 489 kbit/s)** | **183 KB/s (≈ 1.47 Mbit/s)** |
| One creature on the old rig (an ESTIMATE, not measured: half-float NetworkTransform deltas at the ~30 Hz tick) | — | ~600 B/s each, ~12x the stream |

Events cost little beside that. A birth is 24 bytes once, and a death 4. Still creatures (a boid latched
on a mound) cost one pose a second.

**Performance never changes the design** (LOCKED, Yash): the population stays at its cap. If the E6
hand test shows the host's upload is the limit, the levers, in order, are:
- lower `poseRateHz` (2 Hz halves it; the 0.35 s delay still covers it);
- interest-manage (poses near each guest's vessel at the full rate, the rest at 1 Hz);
- 24-bit rotations (11 bytes a pose).

None of them changes a creature.

### 3.2 What a puppet still does

A puppet is made by the stream on a client: `EnterPuppetMode` BEFORE `Initialize`, then the species
data, the domain, the body and the identity (§3.3). It does exactly two things:

- **The movers contract.** `NotifyBodyPrismsMoved()` every frame. The body prisms are registered,
  MOVING mass, so their spatial-index entries must follow the streamed pose. Otherwise this peer's AOE and
  fauna senses target the spawn point forever. `FaunaPopulationSync` runs at execution order -100, so the
  pose lands before the creature's own `Update` files the prisms.
- **Grazing.** `LightFauna.UpdatePuppetGraze` / `Boid.UpdatePuppetGraze` run the authority path's own
  mouthful (the same diet predicates, cluster query and suction) against THIS peer's local mass. It is
  the same active force applied to each peer's own representation, so the prism-count reduction lands
  everywhere and mass conservation keeps its sink.

It does **nothing** else. It has no goal coroutine, steering, starvation, predation, reproduction or
velocity integration: the stream owns the pose.

### 3.3 Identity is replicated, because identity is gameplay

`FaunaIdentity` is the species (an index into **`EcologySpeciesCatalog`**), the palette index, the element
and the domain. It rides the birth event, so the puppet is built as the right individual from its first
frame. There is no Blue-then-recolour flicker and no wrong-element heart. A late joiner reads it from the
snapshot.

A lifeform is its species and its ELEMENT and nothing else (`ECOSYSTEM.md` §40). The element decides the
body scale and the variant tuning, so a client that re-rolled its own would build a different creature.

**The species is named by the global catalog**, no longer by an index into the host cell's spawn profile.
`Assets/_SO_Assets/Lifeforms/EcologySpeciesCatalog.asset` lists every fauna and flora config at a stable
index. `Tools/Build/author_ecology_species_catalog.py` generates it append-only: new configs are
appended, nothing is reordered, and a deleted config keeps its slot. `--check` is a ship gate and fails
on a missing config, a hand edit, or a slot that changed against the committed catalog. Run the script
whenever a config is added; on a branch with new species run it with `--wait`, which leaves the file
alone and drops a marker, so two branches never meet in it (`cell_kit/cell.py list` appends the waiting
ones, and until then a guest releases them locally). This is what lets a creature from outside the profile (a toy release, a
swapped lava-lamp cell) replicate. The palette index is still carried, because with `SpreadElements` the
tuning comes from a palette SIBLING.

**A list that names every species never references one** (2026-12-26). Unity loads everything a scene references, and the
menu reaches three such lists: this catalog, the Spawn Matrix and the shapeshifters' library. When they held the configs
themselves, Menu_Main reached 23,225 creature meshes. They now hold `SpeciesRef`s (shelf, asset name, guid as plain text).
The configs stand on `Assets/Resources/Species/<species>.asset` (`SpeciesShelf`), and `FaunaAt`, `FloraAt` and a matrix row's
`ElementConfigs` load that species' shelf the first time they are asked. So ask only for a species that is wanted:
`IndexOf`, `ConfigName`, `IsSet`, `HasConfigs` and `ConvertibleRef` load nothing. `Tools/Build/author_species_shelves.py`
writes the shelves, and the three lists' generators run it. The catalog's `--check` fails on a stale shelf and on any
asset that references more than 150 species configs.

### 3.4 Death — the wither replicates, each peer removes its own husk

1. Server: the sealed `Fauna.Die` runs as always (crystal drop + `OnDeath`). Before that it sends the
   **Death** event with the death **STYLE**, because the style IS the animation (`ECOSYSTEM.md` §26):
   jousted unravels outward from the heart, starved inward from the extremities, devoured suctions into
   a mouth. The creature leaves the stream at that moment.
2. Clients run the same sealed `Die` locally (`ApplyReplicatedDeath`). Each peer drops its own crystal
   and withers its own body, so mass is conserved per peer and nothing pops out.
3. **Every peer removes its own husk after its own wither.** There is no NetworkObject, so there is no
   despawn to wait for and no grace to tune: the old 0.5 s `despawnGraceSeconds` is gone.
   `Fauna.DespawnOrDestroy` now always returns false, and the husk-removal points run their ordinary
   `Destroy`.
4. A creature destroyed WITHOUT dying on the server (a teardown) sends **Remove**, and the puppet goes
   with it.

**Attribution is authority-gated.** `Fauna.ReportKill` early-outs on a puppet, so a networked kill is
credited once, by the server.

A late joiner does not see a creature that was already mid-wither when it joined: the dying left the
stream at its death. This is a known small gap (§8).

### 3.5 Combat damage — the one thing a client originates

**Projectiles are not networked**, so damage is an owner-detects / server-decides round trip:

1. The shooter destroys its own local copy of the body prism immediately (the hit has to read at once).
2. `Fauna.OnBodyPrismExploded` on the puppet sends a **PrismLoss** request (the net id, the prism's index
   in `Fauna.BodyPrisms` and the killer name).
3. The server applies the same loss to the ONE simulation (`ApplyReplicatedBodyPrismLoss`, devastating).
4. `HealthPrism.Explode` calls the server creature's `OnBodyPrismExploded`, which fans the loss out to
   every subscriber. A creature that SURVIVES the hit looks the same everywhere.
5. If it was the last prism, the server's sealed death runs and replicates (§3.4).

A loss applied from the stream is flagged (`_applyingReplicatedLoss`) so a puppet never reports it back.
The shooter's own echo is a no-op, because the prism is already gone.

The prism is named by its **index in `Fauna.BodyPrisms`**: `GetComponentsInChildren` order over an
identical prefab hierarchy, the same prism on every peer.

### 3.6 The spawn seam

`FaunaNetworkSync` is now a **static seam**. It holds the authority rule (`IsSimAuthority`), the leash-mark
packing, and **`ServerSpawn`**, which every producer reaches AFTER `AssignLineage` (the lineage bind rolls
the element the birth carries). These producers reach it:
- `CellLifeSpawnerBase.SpawnFaunaWithDomain`, the one Instantiate both spawners and the toys share;
- `Fauna.SpawnOffspring`;
- the managers and the colonies.

`ServerSpawn` puts the creature on its cell's stream when `ComputeShouldStream` holds: the species is
opted in, the cell is not a peer-local satellite, this peer is the live server, and the cell has a stream.
It still strips a stray NetworkObject if a prefab ever regains one (B16).

The client gate is its exact mirror, `ComputeClientSkipsSeeding` in `SpawnFaunaBanded`: a client skips
seeding a species only when its cell streams it. A cell with NO stream (a tool scene; the lava lamp until
S1 makes it a networked cell) keeps seeding on every peer, so it never shows an empty cell.
`FaunaStreamAuthorityTests` asserts that the two rules agree on every input. If they disagreed, a species
would show twice or not at all.

### 3.7 Per-creature extra state — the API S4 and S5 build on

A creature's state beyond its pose and identity rides **extra-state channels** (`FaunaExtraChannel`, one
byte, claimed numbers, never reused): a payload of up to 255 bytes per creature per channel. The server
keeps the latest payload for each channel and sends it to late joiners right after the birth.

- **Publish** (on the simulating peer, after applying the state locally):
  `protected internal bool Fauna.PublishExtraState(FaunaExtraChannel channel, ReadOnlySpan<byte> payload)`.
  It returns false and sends nothing when the creature is not streamed or this peer is not its authority,
  so a caller needs no network check of its own.
- **Receive** (on a puppet): override `protected virtual void Fauna.OnReplicatedExtraState(FaunaExtraChannel channel, ReadOnlySpan<byte> payload)`.
  Handle your own channel and call `base` for the rest. An unknown channel is ignored, so an older build
  reads a newer one's state as nothing.
- **Shipped channels:** `LeashMark` (1, 4 bytes, `FaunaNetworkSync.PackLeashMark`), `StolenDomain` (2, 1 byte),
  `ShieldBody` (3, 0 bytes; its presence is the state), `HeartPassedOn` (4, 0 bytes; protocol 55): the
  host's `Fauna.PassHeartOn()` puts a creature's own heart away when it passes into another body (a
  shapeshifter merging into a colony, being absorbed, or converting), and every peer puts its copy away.
- `ShapeshifterMinted` (19, 2 + 1 byte a token; protocol 59, 2026-12-25): the crystals a free shapeshifter minted by
  eating and still carries (`ShapeshifterMintedWire`). The host publishes the set each time it changes, and BEFORE any
  death that should free some of them (a swarm merging into a colony leaves only the spares on the body; a pairwise
  merge leaves only what the eater has no room for), on the same ordered event stream as the death, so every peer's
  `OnDeath` frees the same lime crystals (Garrett, 2026-12-19: "spare crystals drop as lime"). Collection stays local
  per peer, as for every heart.
- **Shipped by S4 (2026-12-13, protocol 53):**
  - `ShapeshifterForm` (16): `ShapeshifterFormState`, 16 bytes - version, epoch, the form it rests at or
    is leaving, the form it is going to, its live prisms, the change's start (server time) and seconds.
    The host publishes each drift / step down / step up; a puppet applies it through the same
    `ApplyChange` path, joins a change mid-line, queues one that arrives mid-change, reseats on its
    first event, and decides nothing itself (`ShapeshifterFormReplica.MayDecide`). A PrismLoss past
    the last event's prisms is dropped (the body re-indexes at every change).
  - `ColonyTopology` (17), first byte the kind: `KaijuTopologyState` (53 + 1 byte a member + 1 byte a
    leaver since protocol 56, 41 at 55: a merged colony's size now, the size its mass has paid for and the size it was
    born at, resent when the paid-for size rises (56), the colony, the member id at each station of the layout for its count,
    the orbit, the last closing of ranks, the death style, flags (inside the membrane, departing,
    swims a path), the radius it is easing to, and the ids of members that LEFT ALIVE since the last
    topology: a puppet lets those swim free, and kills every other member the host stops naming.
    Member ids are the host's (`NextMemberId`, 0-127), not the layout index, so an absorbed member
    and a daughter colony's members keep one id on every peer) and `WormTopologyState` (9 + 3 bytes a segment: the chain as host
    segment ids and roles, the death style, the tail whip). Members are not streamed: a member's or
    segment's prism loss rides the colony's stream id (`ColonyMemberPrism`: 7-bit member, 9-bit
    prism, through the virtual `Fauna.ApplyReplicatedBodyPrismLoss`). The largest colony (100
    members) and the longest worm (16) fit one channel, so no further channel was claimed.
- **`VirtualBody` (18, S5, §3.8):** its first byte names the payload - `VirtualBodyCensus` (1, a swarm) or
  `NcaScarSet` (2, an NCA creature). S5 does not use 17: no class it networks has a colony topology.

A colony that needs more than 255 bytes splits across channels.

### 3.8 Virtual bodies - the anchor on the stream, the decisions on channel 18 (S5, protocol 54)

A virtual-body fauna's body is DATA in a simulation, not a prefab hierarchy: a swarm's ~1,000 members, an NCA
creature's voxel network. Streaming that state member by member is ~48 KB/s per swarm per guest (12 bytes, 4 Hz,
1,000 members), and an NCA network is kilobytes a step. So the stream carries what DECIDES the body, and every peer
runs the body itself - the flora rule (§4: same species, same place, same element; the shape is each peer's) applied
to a population. Members per swarm are unchanged (Performance never changes the design, LOCKED).

**The swarm** (`SwarmFauna.Replication.cs`; its members, `SwarmTadpoleFauna`, are its body and are never streamed):
- Its ANCHOR rides the stream as one creature; the pose is the body's centre. A puppet swims to it (`Goal` = the
  streamed pose) and never writes its own anchor into the transform.
- The host publishes its census on channel 18 (`VirtualBodyCensus`, 13 bytes: live members, per element, the form),
  on change, at most twice a second: ~4 messages a second per swarm at worst, under 100 B/s per guest.
- A puppet hatches the host's count; grazes its own peer's mass (the sink) but banks nothing; SHEDS a member while it
  holds more than the host (the ordinary victim path: a proxy and a sealed starvation - its own crystal, its own
  skeleton, no credit); and is FUNDED to lay while it holds fewer (exactly the eggs it lacks, per element:
  `VirtualCensusRules.Funding`). It runs no director, no starvation clock, no extinction.
- A member a GUEST's weapon kills dies on the guest at once (the proxy is the guest's) and credits the guest's pilot
  there (a local proxy's `Fauna.ReportKill` runs; its client branch reaches the server's stats). The host is told
  (`FaunaStreamRequest.VirtualLoss`: the anchor, the member's element, the point) and sheds its own member nearest the
  point, of that element, WITHOUT credit - so the kill counts once.
- What is each peer's own: every member's individual path inside the body (like a plant's shape).

**The NCA creature** (`NcaCreatureFauna.Replication.cs`):
- Its pose rides the stream; steering, sensing, feeding, re-arming and death are already the simulating peer's only.
- Every peer runs the same trained rule growing the same animal. The host publishes its OPEN WOUNDS on channel 18
  (`NcaScarSet`: 4 + 7 bytes a wound, up to 35, oldest first, plus the network's age), on change, at most 4 times a
  second. A puppet cuts each wound it does not hold yet and holds exactly the host's set open, so it heals when the
  host's creature has eaten the wound's volume. A late joiner pre-grows its network to the host's age (capped at
  the grown animal) before the wounds.
- A guest's weapon bites its own copy at once and tells the host (`VirtualLoss`: the segment and the killer); the
  host takes the same bite, the creature dies of its wounds there, credited to whoever bit it last, and the death
  replicates (§3.4).

**Kept local, and why** (their configs stay `NetworkSynced: 0`; every peer simulates its own, as before):
- **`BuilderColonyFauna`** (fortress, thief nest, wearers): its body IS the prisms it steals - a vessel's trail and the
  cell's mass, each peer's own instances, with no network identity. Its walls, hoards and worn bodies are a mapping onto
  those instances. What it would take: a network identity for environment and trail prisms (a per-cell prism id the
  host can name), or builders that steal only replicated mass.
- **`SubstrateFauna` + `SubstrateAgentFauna`**: every population of a cell is a block of ONE cell-wide core
  (`SubstrateCellHost`), coupled through shared stigmergy fields, and the core decides predation between agents
  inside its own step. A puppet population cannot follow a host census while the core kills and splits its agents on
  its own. What it would take: a "follow" mode of the core (no in-core catches, no starvation, no split - births by
  `Seed` and deaths by the host's census, per population), then the swarm's census on channel 18 per population.
- **`BoidManager`, `LightFaunaManager`**: no multiplayer consumer (`SO_Mission_Protect` and two Recording Studio tool
  scenes), and their members have no config to name. A cell that seats one in a party first gives its members a
  species config; the stream then flies them as `Boid` / `LightFauna`.
- **Tandava's two swarm configs**: a director (the arcade mode) names their forms on the peer that runs it; they
  stay off until the director itself is the host's.

### 3.9 Toy-released life (S5)

A guest never originates a streamed species, so a guest's toy ASKS the host (`EcologyToyRelay`, on the stream's
request channel: `FaunaStreamRequest.ToyRelease`, `EcologyToyRelease`, 11 bytes) and the host releases it through the
same toy code and the same spawn seam; the stream (fauna) and the slot list (flora) carry it to every peer.
- **The Spawn Matrix**: a guest's press sends the species (by catalog index) and the guest's colour; the host's Spawn
  Matrix runs the same population release (`IEcologyPopulationRelease`). Its runtime lineage CLONE is named on the
  wire by the config it was cloned from (`EcologySpeciesCatalog.RegisterLineageClone`).
- **The freestyle conveyor** (`Microscene`): each peer's belt follows its own camera; a guest's scene asks the host
  for each creature (at the scene's point) and each plant.
- The rule (`EcologyToyRelay.ComputeGuestAsksHost`) is the mirror of the spawner's client gate (held by a test):
  solo, offline, a host, a satellite cell and a cell with no stream release locally, exactly as before.
- **Flora outside a profile**: `FloraNetworkSync` names a plant its cell's profile does not list by the catalog
  (`TryCatalogIndex` / `CatalogConfigAt`, S2: read through the cell's `FaunaPopulationSync.Catalog`), so the Spawn
  Matrix's plants (its lineage clone named by the catalog alias) and the conveyor's replicate. No slot change.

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
| `FigureFlora` | yes | yes | yes | no | yes | stands in the replicated pose as it is: `Plant` lifts a plant so its crystal clears the ground and gives it a random turn, and a copy that is handed both takes neither again |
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

## 5. Rollout — the gate is DATA, and the stream flies two classes

The gate is still `FaunaConfigurationSO.NetworkSynced` / `FloraConfigurationSO.NetworkSynced`, authored per
species. A config that is off means every peer simulates that species for itself, as before.

**2026-12-12 (S2): every `LightFauna` and `Boid` species is ON.** That is 247 configs (every one a cell or a toy can spawn; the orphan Skim Race shark config, which nothing lists, is left off):
- 75 `LightFauna` (the 8 Wildlife Liberation shark configs, on since step 1, among them);
- 128 `GrownFauna`;
- 40 `Boid`;
- 4 `BeeFauna`.

The stream made that affordable (§3.1: about 51 bytes a creature a second against the old rig's
NetworkObject + NetworkTransform each), and the per-creature rig is gone. `MassSharkFauna`, `TadPoleFauna`
and `BeeFauna` lost their NetworkObject, NetworkTransform and FaunaNetworkSync, and left
`DefaultNetworkPrefabs`. A species needs no prefab surgery to opt in: one field on its config, plus its
class being one the stream flies.

**The classes the stream flies** are `FaunaNetworkSync.StreamFlies`: `LightFauna` and `Boid` and their
subclasses, except `ShapeshifterFauna`; and since S5 (2026-12-13) `SwarmFauna` and `NcaCreatureFauna` (§3.8),
opted in on 17 configs: the Swarm cell's three swarms, the 13 Spawn Matrix bench swarms (cloned from the Swarm cell's
by `author_spawn_matrix_roster.py`) and the NCA lizard. Not yet:
- **Shapeshifters** (S4): their FORM must ride an extra-state channel first.
- **Colonies**, the worm colony and the shapeshifter kaiju (S4): their TOPOLOGY must ride the stream.
  Networking the root alone would give clients a headless worm.
- **Kept local** (§3.8 says why and what it would take): `BuilderColonyFauna`, `SubstrateFauna`, the managers and
  Tandava's two directed swarms. A slice that teaches the stream a new class widens
`StreamFlies` in the same commit as its opt-ins.

**The audit** (FrogletTools ▸ Utilities ▸ Audit Stray Network Objects, `StrayNetworkObjectValidator`):
- it **warns** on any fauna prefab that carries a NetworkObject, which is now always a stray;
- it **errors** on a DEAD opt-in: `NetworkSynced` on a config missing from the species catalog, or on a
  class `StreamFlies` rejects. Either would make guests skip a species their puppets cannot show.

`FaunaPopulationSync` is on the Cell of all 89 scenes that carry `CellNetworkSync`, and on Menu_Main's lava lamp
(added on merging S1, wired to its config seam, §3.1).

`FloraNetworkSync` is on the Cell in every networked minigame scene (88 on 2026-12-12) and on Menu_Main's lava lamp
(S1). **Every flora species replicates** since S3 (§4.2): `FloraConfigurationSO.NetworkSynced` defaults to ON.
Note Wildlife Liberation authors **no flora at all** (`SupportedFloras: []`), so flora sync is not testable there —
Rampage's cactus belt is the place to try it.

---

## 6. Test matrix (MPPM)

Retargeted to the stream 2026-12-12; the steps are in `Docs/UNITY_VERIFICATION_CHECKLIST.md` (the S2 entry).

| # | Scenario | Expect |
|---|---|---|
| F1 | Solo / offline | Behaviour identical to before (the authority rule: offline simulates; no subscriber, so no pose is ever written) |
| F2 | Party of 2, Wildlife Liberation | The SAME sharks, brittlestars and quadfish in the same places on both screens, gliding (no 4 Hz stepping) |
| F3 | Late joiner | Every live creature appears at once, at the host's poses, with its leash mark / steal / shield |
| F4 | **Client shoots a shark** | It dies on EVERY screen, withers in the same style, drops its crystal, its husk goes |
| F5 | Client shoots a creature once (it survives) | The same body prism is gone on every screen |
| F6 | Scoring | The kill credits the shooter **once** |
| F7 | Starvation / predation / reproduction | The same creature dies or is born on all peers; no pop-out |
| F8 | Launch a game mid-spawn | No fauna leak, no error on any peer (there is no NetworkObject left to race) |
| F9 | Tool scene | No errors; fully local behaviour |
| F11 | Menu_Main (E1-E3): P2 joins P1's lava lamp; P1 swaps the cell | P2 sees P1's creatures; on a swap the old ones retire on both screens and the new world's swim in on both |
| F10 | Bandwidth | NetDiag with Wildlife Liberation at cap: about 61 KB/s per guest (§3.1). The number S2 sized against |

## 7. Key files

| Concern | File |
|---|---|
| The stream (the ONLY fauna transport; on the Cell) | `Controller/Environment/FloraAndFauna/FaunaPopulationSync.cs` |
| The wire: events, poses, quantization, interpolation | `.../FloraAndFauna/FaunaStreamWire.cs` |
| The seam: authority rule, `ServerSpawn`, `StreamFlies`, leash-mark packing | `.../FloraAndFauna/FaunaNetworkSync.cs` (static) |
| Puppet entry, replicated identity/death/damage, extra-state API | `.../FloraAndFauna/Fauna.Replication.cs` (partial of `Fauna`) |
| Puppet graze + gated movement + husk removal | `.../FloraAndFauna/LightFauna.cs`, `Boid.cs` |
| Spawn seams + the client gate | `.../Environment/CellLifeSpawnerBase.cs` |
| Virtual bodies (S5): channel 18 payloads, the loss and toy requests | `.../FloraAndFauna/VirtualBodyWire.cs`, `FaunaPopulationSync.S5.cs`, `Swarm/SwarmFauna.Replication.cs`, `NcaCreature/NcaCreatureFauna.Replication.cs` |
| Toy-released life in a party (S5) | `Controller/Toys/EcologyToyRelay.cs`, `SpawnMatrixToy.cs`, `Microscene.cs` |
| The species catalog + its generator / gate | `Utility/DataContainers/EcologySpeciesCatalog.cs`, `Assets/_SO_Assets/Lifeforms/EcologySpeciesCatalog.asset`, `Tools/Build/author_ecology_species_catalog.py` |
| Per-species rollout gate | `Utility/DataContainers/FaunaConfigurationSO.cs`, `FloraConfigurationSO.cs` |
| Flora placement replication | `Controller/Environment/FloraNetworkSync.cs` |
| Cell phase/domain replication | `.../Environment/CellNetworkSync.cs` |
| The audit | `Editor/StrayNetworkObjectValidator.cs` |
| Tests | `Tests/Editor/VirtualBodyWireTests.cs` (S5), `Tests/Editor/FaunaStreamWireTests.cs`, `FaunaStreamAuthorityTests.cs`, `EcologySpeciesCatalogTests.cs`, `EcologyNetworkAuthorityTests.cs` |

## 8. Known gaps (open, not hidden)

The plan that closes every gap below, the lava lamp included: [`Multiplayer/ECOLOGY_SYNC_PLAN.md`](Multiplayer/ECOLOGY_SYNC_PLAN.md) (2026-12-12).

- **Shapeshifters and colonies (the kaiju, the worm colony) are not on the stream yet** (§5): S4.
- **Builder colonies and substrate populations stay local** (§3.8: why, and what it would take).
- **A swarm's members follow the host's census, not its members' paths** (§3.8); a guest's kill sheds the host's
  nearest member of that element, which withers (a starvation style) on the host rather than unravelling.
- **A late joiner does not see a creature that was mid-wither when it joined** (it left the stream at its death).
- **Flora replicate placement, not shape** (§4.2): lattice colonies' seams, a hive's comb past its seed and a
  sclerotium's climb are each peer's own.
- **Crystal collection stays local per peer**, as it is for every crystal outside
  `NetworkCrystalManager`'s modes. An authoritative collect channel is a separate slice.
- **Untested in Unity**: everything in §3 compiles against the reference assemblies, the tests included,
  but no editor, EditMode run or MPPM run has happened yet (`UNITY_VERIFICATION_CHECKLIST.md`).

## An un-opted species must not leave its NetworkObject behind (2026-09-01; HISTORICAL since 2026-12-12)

*Since the fauna stream no creature prefab carries a NetworkObject, so this hazard is closed at the source. The
text below is why the seam still strips one (`FaunaNetworkSync.ServerSpawn`) if a prefab ever regains it.*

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
