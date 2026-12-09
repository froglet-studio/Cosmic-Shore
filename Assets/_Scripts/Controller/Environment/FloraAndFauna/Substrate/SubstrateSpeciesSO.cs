using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Round 11b (Docs/SUBSTRATE_FAUNA.md §4): ONE SPECIES of the Living Ecology substrate, as data. The species is
    /// <see cref="Species"/> - every number <see cref="SubstrateCore"/> reads (two regimes, drives, the quorum rule and
    /// the bestiary primitives); nothing in the core branches on which species it is stepping. The rest of this asset is
    /// the glue's: how agents are seeded, drawn, made real near a vessel and fed.
    ///
    /// The shipped assets (Pack Hunter, Locust, Lurker; round 11-11 Stampede, Mobber, Leech, Leviathan) are written by <c>Tools/Build/author_substrate_fauna.py</c> from
    /// <c>Tools/Build/substrate_harness/game_params.json</c>, which the harness asserts is the research parameter set plus
    /// the documented game deltas (harness test F). Edit a number in the inspector to tune; re-run the author script to
    /// return to the proven set.
    /// </summary>
    [CreateAssetMenu(fileName = "SubstrateSpecies", menuName = "ScriptableObjects/Fauna/Substrate Species")]
    public class SubstrateSpeciesSO : ScriptableObject
    {
        [Header("Species (the substrate's numbers - Docs/SUBSTRATE_FAUNA.md §2)")]
        [Tooltip("Every parameter the substrate core reads for this species: the solitary and gregarious regimes (each " +
                 "steering weight is lerp(solitary, gregarious, phase)), metabolism and stomach, the quorum rule, and the " +
                 "bestiary primitives (closure quorum, posture clock, gaze, mimicry, prey). Name is what a predator's " +
                 "PreyName matches.")]
        [SerializeField] SubstrateSpeciesParams species = new();

        [Header("Seeding")]
        [Tooltip("Agents a new population is seeded with (each paid for at the species' Stock0 - a spawner is a seeder). " +
                 "0 = the species' own N0.")]
        [SerializeField, Min(0)] int seedCount;
        [Tooltip("World spread (one sigma) of the seed cloud around the anchor's spawn point.")]
        [SerializeField, Min(0f)] float seedSpread = 60f;
        [Tooltip("Seed each agent AT a living flora heart in the population's band instead of around the anchor - an " +
                 "ambusher that mimics crystals is seeded among them (research anchor=\"mass\").")]
        [SerializeField] bool seedAtFlora;
        [Tooltip("Round 11-11: seed the population as this many CLUSTERS at random points of its band (and sector) - " +
                 "a herd's six groups, a mobber colony's five roosts - each cluster seedSpread wide. 0 or 1 = one cloud " +
                 "around the anchor (or, with a sector, at the sector's centre).")]
        [SerializeField, Min(0)] int seedClusters;

        [Header("Placement - round 11-11 sector pen (Docs/SUBSTRATE_FAUNA.md §9.5)")]
        [Tooltip("The axis (cell-local direction from the cell centre) of the SECTOR this population is penned in, " +
                 "inside its radial band - so species sharing a band hold apart. Ignored when sectorHalfAngle is 0.")]
        [SerializeField] Vector3 sectorAxis = Vector3.right;
        [Tooltip("Half-angle (degrees) of the sector pen around sectorAxis. 0 = no sector (the whole band shell).")]
        [SerializeField, Range(0f, 180f)] float sectorHalfAngle;

        [Header("Contact - round 11-11 (Docs/SUBSTRATE_FAUNA.md §9)")]
        [Tooltip("The danger-prism effect a contact WITHOUT a collision is applied through - a leech's sip from the hull " +
                 "it rides lands as one danger contact of the species' SipWeight (burn rules: a drain is 0.25), sharing " +
                 "the effect's per-vessel cooldown. Unassigned: such contacts are not applied (the warning names the asset).")]
        [SerializeField] VesselElementalDebuffByDangerPrismEffectSO contactEffect;

        [Header("Drawing")]
        [Tooltip("The agent's proxy prefab (a SubstrateAgentFauna: one body prism and a heart). Its body prism's mesh is " +
                 "also what the GPU draws for every agent, so an agent looks the same drawn or real.")]
        [SerializeField] SubstrateAgentFauna agentPrefab;
        [Tooltip("The instanced member shader (Assets/_Graphics/Materials/Graphs/SwarmMemberInstanced.shader) - the " +
                 "swarm's own; agents publish the same 80-byte SwarmInstance. Referenced here so a build includes it.")]
        [SerializeField] Shader memberShader;
        [Tooltip("The palette agents wear (plain / danger tier pairs of their domain, the neutral living-heart pair).")]
        [SerializeField] ThemeManagerDataContainerSO theme;
        [Tooltip("The body at this multiple of the research body (Docs/ECOSYSTEM.md 64.4): 3.55 / the retired heart " +
                 "size, so the body keeps its proportion to the one elemental crystal size. Stocks go by its cube and " +
                 "contact radii by it (SubstrateSpeciesParams.WithBodyScale); speeds and senses stay world units. 1 = the research body.")]
        [SerializeField, Min(0.01f)] float bodyScale = 1f;
        [Tooltip("RETIRED, not read (2026-10-26): every heart is the one elemental crystal size, " +
                 "ElementalCrystalSetSO.CrystalWorldScale. Still written by author_substrate_fauna.py.")]
#pragma warning disable CS0414 // kept serialized so the shipped assets and their generator stay in step
        [SerializeField] Vector4 heartWorldScale = new(2.298f, 1.737f, 2.298f, 1.737f);
#pragma warning restore CS0414
        [Tooltip("World gap between the heart and the front of the body prism.")]
        [SerializeField, Min(0f)] float heartPrismGap = 0.6f;
        [Tooltip("A body prism is w wide, Thin*w tall and aspect*w long, with volume = the agent's stock (mass).")]
        [SerializeField, Range(0.1f, 1f)] float bodyThin = 0.6f;

        [Header("Proxies (the collider budget - Docs/SUBSTRATE_FAUNA.md §5)")]
        [Tooltip("World radius around a vessel inside which an agent is given a PROXY: a real heart and body prism with " +
                 "colliders, so rams, guns, jousts and its DANGER plate all act. Outside it an agent is data and pixels.")]
        [SerializeField, Min(0f)] float engageRadius = 160f;
        [Tooltip("Most proxies this population holds at once (nearest to a vessel first). Two colliders each - this " +
                 "number is the population's share of the cell's collider ceiling (author_swarm_fauna.py checks it).")]
        [SerializeField, Min(0)] int maxProxies = 12;
        [Tooltip("Seconds a proxy outlives its vessel leaving before it is given back to the simulation.")]
        [SerializeField, Min(0f)] float proxyLingerSeconds = 2f;
        [Tooltip("Proxy Instantiates per frame this population may make (a hit, a predation or a starvation is never " +
                 "deferred).")]
        [SerializeField, Min(1)] int maxSpawnsPerFrame = 6;
        [Tooltip("World radius of a vessel as the substrate senses it (closure, bites, gaze).")]
        [SerializeField, Min(0.5f)] float vesselRadius = 6f;

        [Header("Feeding (mass is conserved: a bite becomes body 1:1)")]
        [Tooltip("World radius around a hungry agent in which it can take a bite of a flora prism.")]
        [SerializeField, Min(0.5f)] float biteRadius = 24f;
        [Tooltip("Bites this population may take per tick (the main-thread cost that scales with appetite).")]
        [SerializeField, Min(1)] int maxBitesPerTick = 12;

        [Header("Tick")]
        [Tooltip("Agent slots the cell's substrate reserves when THIS species is the first to arrive (every population " +
                 "of every species in the cell shares one core).")]
        [SerializeField, Min(64)] int cellCapacity = 1024;
        [Tooltip("Run the cell's substrate tick on a worker thread (WebGL always runs it inline).")]
        [SerializeField] bool simulateOffMainThread = true;
        [Tooltip("Seconds an empty population lingers before its anchor is despawned (the seeder may hatch a new one).")]
        [SerializeField, Min(0f)] float extinctLingerSeconds = 8f;
        [Header("Round 11f-2 - ecology LOD (Docs/ECOLOGY_LOD.md §6.1)")]
        [Tooltip("Far from every pilot and unseen, a population FREEZES: the cell's substrate skips it in every pass " +
                 "(its agents hold still, keep their stock and index entries, so LiveVolume does not move) except " +
                 "metabolism - each agent still gets hungry at the species' rate. It thaws on the research prefetch " +
                 "radii (280 u, 450 u ahead) before a pilot can see it, when hit or hunted, or before its hungriest " +
                 "agent's reserve runs out (starvation is decided only by individuals).")]
        [SerializeField] bool macroLod = true;
        [Tooltip("Seconds of reserve the hungriest agent must have left: below it a frozen population thaws (twice it " +
                 "is needed to freeze), so an agent always starves - or eats - as an individual.")]
        [SerializeField, Min(0.5f)] float thawReserveSeconds = 5f;

        public SubstrateSpeciesParams Species => species;
        public string SpeciesName => species != null ? species.Name : "";
        public int SeedCount => seedCount > 0 ? seedCount : (species != null ? species.N0 : 0);
        public float SeedSpread => seedSpread;
        public bool SeedAtFlora => seedAtFlora;
        public int SeedClusters => seedClusters;
        public bool HasSector => sectorHalfAngle > 0f && sectorAxis.sqrMagnitude > 1e-6f;
        public Vector3 SectorAxis => sectorAxis;
        public float SectorHalfAngle => sectorHalfAngle;
        public VesselElementalDebuffByDangerPrismEffectSO ContactEffect => contactEffect;
        public SubstrateAgentFauna AgentPrefab => agentPrefab;
        public Shader MemberShader => memberShader;
        public ThemeManagerDataContainerSO Theme => theme;
        /// <summary>The heart's world scale per element (x Charge, y Mass, z Space, w Time): the one
        /// elemental crystal size in all four.</summary>
        public Vector4 HeartWorldScaleByElement => Vector4.one * CosmicShore.ScriptableObjects.ElementalCrystalSetSO.CrystalWorldScale;
        public float HeartPrismGap => heartPrismGap;
        public float BodyThin => bodyThin;
        public float EngageRadius => engageRadius;
        public int MaxProxies => maxProxies;
        public float ProxyLingerSeconds => proxyLingerSeconds;
        public int MaxSpawnsPerFrame => maxSpawnsPerFrame;
        public float VesselRadius => vesselRadius;
        public float BiteRadius => biteRadius;
        public int MaxBitesPerTick => maxBitesPerTick;
        public int CellCapacity => cellCapacity;
        public bool SimulateOffMainThread => simulateOffMainThread;
        public float ExtinctLingerSeconds => extinctLingerSeconds;
        public bool MacroLod => macroLod;
        public float ThawReserveSeconds => thawReserveSeconds;

        /// <summary>True when this species assembles its members into ONE body (the research's BodyPlan: the leviathan).
        /// Read by <see cref="IGiantBody.IsGiant"/>; no copy is made.</summary>
        public bool HasBodyPlan => species != null && species.BodyK > 0;

        /// <summary>A private copy for one population (a tuned asset never changes a live core under it).</summary>
        public SubstrateSpeciesParams ToParams() => (species ?? new SubstrateSpeciesParams()).WithBodyScale(bodyScale);

        /// <summary>The heart's world scale: the one elemental crystal size, whatever the element.</summary>
        public float HeartWorldScale(Element e) => CosmicShore.ScriptableObjects.ElementalCrystalSetSO.CrystalWorldScale;

        /// <summary>Research element index (0 Charge, 1 Mass, 2 Space, 3 Time) - the member shader's and the core's.</summary>
        public static int ToIndex(Element e) => e switch
        {
            Element.Charge => 0, Element.Mass => 1, Element.Space => 2, Element.Time => 3, _ => -1,
        };

        public static Element ToElement(int index) => index switch
        {
            0 => Element.Charge, 1 => Element.Mass, 2 => Element.Space, 3 => Element.Time, _ => Element.Mass,
        };
    }
}
