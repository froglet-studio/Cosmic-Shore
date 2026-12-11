using CosmicShore.ScriptableObjects;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The quasicrystal flora's STAR SHIELDS (Docs/ECOSYSTEM.md 37.12): the runtime half of
    /// <see cref="QuasicrystalStarField"/>. Where the field is bright a strut ARMS - the ordinary
    /// shield state, in every respect a rule can read (<see cref="PrismStateManager.SetAmbientShield"/>) -
    /// and where it fades the strut drops it, so icosahedral stars of armour light up round the
    /// lattice's local symmetry centres, dissolve, and light up round others. Nothing moves:
    /// no transform, no collider and no lattice address is written here.
    ///
    /// <para><b>Why it is cheap.</b> The state change is real, so it cannot live in a shader;
    /// what keeps it off the frame is that the field is SLOW and the work is budgeted three
    /// ways (<see cref="QuasicrystalStarShieldConfigSO"/>):</para>
    /// <list type="bullet">
    /// <item><b>A fixed number of struts is evaluated per frame</b>, across every colony, from a
    /// round-robin cursor: twelve cheap cosines each, on one bounded vector and an axis recorded
    /// at growth. Cost per frame does not depend on how much quasicrystal exists.</item>
    /// <item><b>The offset holds still for a whole sweep</b> and advances only when a sweep
    /// ends, by at most a fixed share of the loop. One sweep is therefore one still picture of
    /// the field (no smear across a sweep), and a bigger population slows the loop instead of
    /// costing more.</item>
    /// <item><b>Shield changes are rationed</b>: one per frame at most, and a rate per second on
    /// average. A sweep that needs a change it cannot yet afford waits at that strut, and the
    /// field waits with it, so a spike in transitions cannot happen by construction.</item>
    /// </list>
    ///
    /// <para><b>It only drops what it raised.</b> A strut the field armed is marked; a shield
    /// that came from anything else (an ability, a plant's own regen, a tier it was born
    /// with) is never touched. If something takes a star shield off - a grazer gnaws it, a
    /// pilot breaks it - the strut stays bare until the field has left it, so armour that was
    /// earned off does not snap back on the next sweep.</para>
    ///
    /// <para><b>The armour law is respected, not overridden</b> (Docs/ECOSYSTEM.md 65): a
    /// plant that runs its own shield regen (Mass) is left to it, and a danger prism (Charge)
    /// is never armed, because a shield would clear the danger.</para>
    ///
    /// <para><b>Who is in the field.</b> Every colony when the switch is on (the config's, or
    /// the session override); otherwise only the colonies whose own config asked for it
    /// (<see cref="QuasicrystalLatticeFrame.StarShields"/>), so one cell can hold a colony that
    /// wears the stars beside one that does not. An override of OFF silences those too.</para>
    ///
    /// <para>No allocation after the registry's array has grown to the population's size.</para>
    /// </summary>
    public static class QuasicrystalStarShields
    {
        public const string ConfigResourcePath = "QuasicrystalStarShieldConfig";

        const byte Idle = 0;    // bare, and free to arm
        const byte Raised = 1;  // armed by the field; the field may drop it
        const byte Spent = 2;   // its star shield was taken off; bare until the field leaves
        const byte Stale = 3;   // its life ended wearing a star shield; settled when it lives again

        struct Strut
        {
            public QuasicrystalAssembler Assembler;
            public HealthPrism Prism;
            public PrismStateManager StateManager;
            public Vector3 Perp;
            public float Slack;
            public byte Axis;
            public byte State;
            public bool Stars;    // its colony asked for the star shields itself
            public bool Drifts;   // its colony asked for the phason drift itself
        }

        static Strut[] _struts = new Strut[512];
        static int _count;
        static int _cursor;
        static int _raised;
        static int _starColonists;
        static int _driftColonists;

        static double _phase;
        static Vector3 _offset;
        static Vector3 _offsetDrifted;
        static bool _offsetResolved;
        static float _sinceAdvance;
        static float _ration;
        static int _sweeps;
        static bool _phaseHeld;

        static QuasicrystalStarShieldConfigSO _config;
        static bool _configResolved;

        /// <summary>
        /// Overrides the config's master switch for this session (the <c>quasistars</c> console
        /// command, a test, a mode that wants the stars regardless of the asset). Null follows
        /// the config.
        /// </summary>
        public static bool? EnabledOverride { get; set; }

        /// <summary>
        /// Gameplay's dial, multiplied onto the config's weight: 1 is the authored field, 0 arms
        /// nothing. Not reset between scenes on purpose - whoever sets it owns it - but it is
        /// reset when a play session starts.
        /// </summary>
        public static float RuntimeWeight { get; set; } = 1f;

        /// <summary>Struts currently registered (live quasicrystal prisms).</summary>
        public static int StrutCount => _count;

        /// <summary>Struts currently wearing a shield the field raised.</summary>
        public static int RaisedCount => _raised;

        /// <summary>Where the field is on its loop, 0 to 1.</summary>
        public static double Phase => _phase;

        /// <summary>
        /// The field's current offset in perp space, in edge units, from the centre of the
        /// SHIPPED window. A strut whose colony is under the phason drift reads the field from
        /// the centre of the window where it stands, which is this plus the drift's offset.
        /// </summary>
        public static Vector3 Offset => _offset;

        /// <summary>Registered struts whose colony asked for the star shields by its own config.</summary>
        public static int StarColonistCount => _starColonists;

        /// <summary>Registered struts whose colony asked for the phason drift by its own config.</summary>
        public static int DriftColonistCount => _driftColonists;

        /// <summary>Whole sweeps of the population completed this session.</summary>
        public static int SweepCount => _sweeps;

        /// <summary>
        /// True when the field has anything to light: the override says so, or else the config's
        /// switch is on or some colony here asked for the stars itself.
        /// </summary>
        public static bool IsOn => EnabledOverride ?? (Config.Enabled || _starColonists > 0);

        /// <summary>
        /// Tuning. Falls back to the SO's own defaults (which are OFF) when no
        /// <c>Resources/QuasicrystalStarShieldConfig</c> asset exists.
        /// </summary>
        public static QuasicrystalStarShieldConfigSO Config
        {
            get
            {
                if (!_configResolved)
                {
                    _config = Resources.Load<QuasicrystalStarShieldConfigSO>(ConfigResourcePath);
                    if (_config == null)
                        _config = ScriptableObject.CreateInstance<QuasicrystalStarShieldConfigSO>();
                    _configResolved = true;
                }
                return _config;
            }
        }

        /// <summary>Forget the cached config so the next read reloads it (editor tooling, tests).</summary>
        public static void InvalidateConfig() => _configResolved = false;

        /// <summary>
        /// Holds the field at one point of its loop (a still to inspect or film) or lets it run
        /// again. While held the sweep still arms and drops toward that picture.
        /// </summary>
        public static void HoldPhase(double phase01)
        {
            _phase = phase01 - System.Math.Floor(phase01);
            _phaseHeld = true;
            _offsetResolved = false;
        }

        /// <summary>Lets a held field run again from where it stands.</summary>
        public static void ReleasePhase() => _phaseHeld = false;

        /// <summary>True while <see cref="HoldPhase"/> is pinning the field.</summary>
        public static bool PhaseHeld => _phaseHeld;

        /// <summary>
        /// A strut joins the field. Called by <see cref="QuasicrystalAssembler"/> the moment it
        /// learns its lattice address (grown, seeded or founding), which is the one time the
        /// strut's two constants - its minus end's perp coordinate and its axis - are computed.
        /// A pooled prism re-issued to another edge registers again and is simply re-addressed.
        /// </summary>
        public static void Register(QuasicrystalAssembler assembler)
        {
            if (!assembler) return;
            var prism = assembler.Prism as HealthPrism;
            if (!prism || !prism.TryGetComponent(out PrismStateManager stateManager)) return;

            stateManager.AmbientDropsFold = Config.FoldDrops;
            var edge = assembler.Edge;
            var fresh = new Strut
            {
                Assembler = assembler,
                Prism = prism,
                StateManager = stateManager,
                Perp = QuasicrystalLatticeData.VertexPerp(edge.MinusEnd),
                // The shallower end's depth in the SHIPPED window: a window shifted by less than this cannot
                // put the strut outside, which is the phason drift's one-compare skip for most of the lattice.
                Slack = (float)System.Math.Min(QuasicrystalLatticeData.AcceptMargin(edge.MinusEnd),
                                               QuasicrystalLatticeData.AcceptMargin(edge.PlusEnd)),
                Axis = (byte)edge.Axis,
                State = Idle,
                Stars = assembler.Frame is { StarShields: true },
                Drifts = assembler.Frame is { PhasonDrift: true }
            };
            if (fresh.Stars) _starColonists++;
            if (fresh.Drifts) _driftColonists++;

            int slot = assembler.StarSlot;
            if (slot >= 0 && slot < _count && ReferenceEquals(_struts[slot].Assembler, assembler))
            {
                // Re-addressed: it may have been issued to a colony that chose differently.
                if (_struts[slot].Stars) _starColonists--;
                if (_struts[slot].Drifts) _driftColonists--;
                // Same component, a new life. A prism that went back to the pool wearing a star shield still
                // carries the flag, and Initialize (which runs after this) raises a shield from it: that shield
                // is still the field's, so the field keeps it on its books and drops it when it should.
                byte last = _struts[slot].State;
                if (last == Raised) _raised--;
                if ((last == Raised || last == Stale) && prism.prismProperties is { IsShielded: true })
                {
                    fresh.State = Raised;
                    _raised++;
                }
                _struts[slot] = fresh;
                return;
            }

            if (_count == _struts.Length)
                System.Array.Resize(ref _struts, _struts.Length * 2);
            assembler.StarSlot = _count;
            _struts[_count++] = fresh;
        }

        /// <summary>
        /// The registry, read by index: the phason drift (<see cref="QuasicrystalPhasonDrift"/>)
        /// sweeps the same struts with its own cursor instead of keeping a second book of every
        /// quasicrystal prism. False only for a slot past the end; the prism handed back may be
        /// one that is gone for good, which the caller tests when it comes to need it. Nothing
        /// is written; the two sweeps share the constants and nothing else.
        /// </summary>
        internal static bool TryReadStrut(int index, out HealthPrism prism, out Vector3 minusEndPerp,
                                          out int axis, out float slack, out bool colonyDrifts)
        {
            if (index < 0 || index >= _count)
            {
                prism = null;
                minusEndPerp = default;
                axis = 0;
                slack = 0f;
                colonyDrifts = false;
                return false;
            }
            ref var strut = ref _struts[index];
            prism = strut.Prism;
            minusEndPerp = strut.Perp;
            axis = strut.Axis;
            slack = strut.Slack;
            colonyDrifts = strut.Drifts;
            return true;
        }

        /// <summary>
        /// Drops a slot whose prism the caller found destroyed outright. The phason drift meets
        /// these first when it runs with the stars off (a dissolved strut's object is destroyed
        /// once its limb has faded), and a registry nobody prunes would grow by one dead wrapper
        /// per dissolve until the scene unloads.
        /// </summary>
        internal static void ForgetStrut(int index)
        {
            if (index < 0 || index >= _count || _struts[index].Prism) return;
            RemoveAt(index);
        }

        /// <summary>
        /// One frame of the sweep. Public so a test or a headless run can step it; in play the
        /// hidden driver calls it once per frame.
        /// </summary>
        public static void Tick(float deltaTime)
        {
            if (_count == 0) return;

            var config = Config;
            bool on = IsOn;
            // Off with nothing of ours standing: the whole system is this one branch.
            if (!on && _raised == 0) return;

            // Every colony (the override, else the config's switch), or - with no override - only those that asked.
            bool everyone = EnabledOverride ?? config.Enabled;
            bool colonists = !EnabledOverride.HasValue;
            float weight = config.Weight * Mathf.Clamp01(RuntimeWeight);
            float armAt = config.ArmAt;
            float dropAt = config.DropAt;

            if (!_offsetResolved) ResolveOffset(config);

            // The ration banks half a second at most, and a frame spends one change at most: the rate is an
            // average over seconds, and no frame ever pays for two shield transitions.
            float rate = config.MaxChangesPerSecond;
            _ration = Mathf.Min(_ration + deltaTime * rate, Mathf.Max(1f, 0.5f * rate));
            bool spent = false;
            _sinceAdvance += deltaTime;

            int budget = Mathf.Min(config.StrutsPerFrame, _count);
            for (int n = 0; n < budget; n++)
            {
                if (_cursor >= _count)
                {
                    EndSweep(config, on);
                    if (_count == 0) return;
                }

                ref var strut = ref _struts[_cursor];
                var prism = strut.Prism;

                // Gone for good: destroyed with its scene.
                if (!strut.Assembler || !prism || !strut.StateManager)
                {
                    RemoveAt(_cursor);
                    continue;
                }

                // This life is over (shattered in place, or back in the pool, which belongs to nobody). The
                // entry stays, dormant: the prism registers into the same slot when it is issued again.
                bool active = prism.gameObject.activeInHierarchy;
                if (prism.destroyed || (!active && !prism.LifeForm))
                {
                    if (strut.State == Raised)
                    {
                        strut.State = Stale;
                        _raised--;
                    }
                    else if (strut.State == Spent) strut.State = Idle;
                    _cursor++;
                    continue;
                }

                // Switched off in place with its plant: exactly as it stands until it is back.
                if (!active)
                {
                    _cursor++;
                    continue;
                }

                var state = prism.CurrentState;

                // Restored in place (a ride can bring a shattered prism back): ours again if it still wears it.
                if (strut.State == Stale)
                {
                    strut.State = state == BlockState.Shielded ? Raised : Idle;
                    if (strut.State == Raised) _raised++;
                }

                // Someone else changed a shield of ours. Taken OFF: bare until the field leaves.
                // Turned into anything else (a super shield, danger): theirs now, and not our business.
                if (strut.State == Raised && state != BlockState.Shielded)
                {
                    strut.State = state == BlockState.Normal ? Spent : Idle;
                    _raised--;
                }

                // A dead plant's skeleton is food on its way out: it sheds a star shield and takes no new one.
                bool skeleton = !prism.LifeForm;
                if (skeleton && strut.State != Raised)
                {
                    strut.State = Idle;
                    _cursor++;
                    continue;
                }

                // Outside the field (its colony did not ask and the switch is off) reads as dark, so a shield the
                // field raised there comes down by the same ration as any other.
                bool lit = !skeleton && (everyone || (colonists && strut.Stars));
                float field = lit
                    ? weight * QuasicrystalStarField.AtStrut(strut.Perp, strut.Axis,
                          QuasicrystalPhasonDrift.Carries(strut.Drifts) ? _offsetDrifted : _offset)
                    : 0f;

                switch (strut.State)
                {
                    case Raised:
                        if (!QuasicrystalStarField.Armed(field, true, armAt, dropAt))
                        {
                            if (_ration < 1f || spent) return;   // wait here: the next frame resumes at this strut
                            _ration -= 1f;
                            spent = true;
                            strut.StateManager.SetAmbientShield(false);
                            strut.State = Idle;
                            _raised--;
                        }
                        break;

                    case Spent:
                        if (!QuasicrystalStarField.Armed(field, true, armAt, dropAt)) strut.State = Idle;
                        break;

                    default:
                        if (QuasicrystalStarField.Armed(field, false, armAt, dropAt) &&
                            state == BlockState.Normal && MayArm(prism))
                        {
                            if (_ration < 1f || spent) return;   // wait here: the next frame resumes at this strut
                            _ration -= 1f;
                            spent = true;
                            strut.StateManager.SetAmbientShield(true);
                            strut.State = Raised;
                            _raised++;
                        }
                        break;
                }

                _cursor++;
            }
        }

        /// <summary>
        /// Whether the field may arm this bare strut. The answer is no while it is still being
        /// born, while something is carrying it, while it is danger (a shield would clear the
        /// danger: Charge is dangerous by law), and while its plant runs its own shield regen
        /// (Mass is armoured by law, on its own cadence).
        /// </summary>
        static bool MayArm(HealthPrism prism)
        {
            if (!prism.IsCreationComplete || prism.IsCarried || prism.IsSealed) return false;
            var props = prism.prismProperties;
            if (props == null || props.IsDangerous || props.IsShielded || props.IsSuperShielded) return false;
            return !prism.LifeForm.RunsShieldRegen;
        }

        static void EndSweep(QuasicrystalStarShieldConfigSO config, bool on)
        {
            _cursor = 0;
            _sweeps++;

            // The field moves only here, once the picture it showed has been fully drawn (a sweep waits at a
            // strut for its ration), and by a bounded step: that bounds the work a sweep can ever ask for.
            if (!on || _phaseHeld) return;

            double step = System.Math.Min(_sinceAdvance / config.LoopSeconds, config.MaxLoopSharePerSweep);
            _sinceAdvance = 0f;
            _phase += step;
            _phase -= System.Math.Floor(_phase);
            ResolveOffset(config);
        }

        static void ResolveOffset(QuasicrystalStarShieldConfigSO config)
        {
            // A colony under a phason drift reads the field from the window's centre WHERE IT IS NOW: its window
            // has moved, and the twelve-coordinated vertices the stars form round have moved with it
            // (Docs/ECOSYSTEM.md 37.13). A colony the drift does not carry reads it from the shipped centre, and
            // at rest the drift's offset is zero and the two are one.
            _offset = QuasicrystalStarField.OffsetAt(_phase, config.PathRadius, config.PathFrequencies, config.PathPhases);
            _offsetDrifted = _offset + QuasicrystalPhasonDrift.Offset;
            _offsetResolved = true;
        }

        /// <summary>
        /// Drops every entry whose prism was destroyed outright. The sweep does this as it goes, but it stands
        /// still while the field is off, so a scene unload prunes in one pass: otherwise a session that never
        /// switches the field on would keep the wrappers of every quasicrystal it ever unloaded.
        /// </summary>
        static void PruneDestroyed()
        {
            for (int i = _count - 1; i >= 0; i--)
                if (!_struts[i].Assembler || !_struts[i].Prism || !_struts[i].StateManager)
                    RemoveAt(i);
            if (_cursor > _count) _cursor = _count;
        }

        static void OnSceneUnloaded(UnityEngine.SceneManagement.Scene _) => PruneDestroyed();

        static void RemoveAt(int index)
        {
            ref var gone = ref _struts[index];
            if (gone.State == Raised) _raised--;
            if (gone.Stars) _starColonists--;
            if (gone.Drifts) _driftColonists--;
            if (gone.Assembler) gone.Assembler.StarSlot = -1;

            int last = --_count;
            if (index != last)
            {
                _struts[index] = _struts[last];
                if (_struts[index].Assembler) _struts[index].Assembler.StarSlot = index;
            }
            _struts[last] = default;
        }

        /// <summary>One line for the console and the logs: what the field is doing right now.</summary>
        public static string Describe()
        {
            var config = Config;
            string switchText = EnabledOverride.HasValue
                ? (EnabledOverride.Value ? "ON (forced)" : "OFF (forced)")
                : (config.Enabled ? "ON (config)"
                    : _starColonists > 0 ? "ON for the colonies that asked (config off)" : "OFF (config)");
            return $"quasistars {switchText}; struts {_count} ({_starColonists} in colonies that asked), " +
                   $"star-shielded {_raised}; " +
                   $"loop {_phase:0.0000}{(_phaseHeld ? " (held)" : string.Empty)}, offset " +
                   $"({_offset.x:0.000}, {_offset.y:0.000}, {_offset.z:0.000}) |u| {_offset.magnitude:0.000}; " +
                   $"weight {config.Weight * Mathf.Clamp01(RuntimeWeight):0.00}, arm {config.ArmAt:0.00} drop {config.DropAt:0.00}; " +
                   $"budget {config.StrutsPerFrame} struts/frame, {config.MaxChangesPerSecond:0.#} changes/s; sweeps {_sweeps}";
        }

        /// <summary>
        /// Drops the bookkeeping at the start of a play session (this project's Enter Play Mode
        /// options skip the domain reload, so statics survive one) and installs the driver. The
        /// prisms of the previous session are gone, so nothing of theirs is touched.
        /// </summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void ResetOnLoad()
        {
            ResetState();
            UnityEngine.SceneManagement.SceneManager.sceneUnloaded -= OnSceneUnloaded;
            UnityEngine.SceneManagement.SceneManager.sceneUnloaded += OnSceneUnloaded;

            // HideInHierarchy (NOT HideAndDontSave - that exempts the object from play-mode-exit
            // cleanup), the same pattern PrismCradle's driver uses.
            var go = new GameObject("[QuasicrystalStarShields]") { hideFlags = HideFlags.HideInHierarchy };
            Object.DontDestroyOnLoad(go);
            go.AddComponent<Driver>();
        }

        /// <summary>Forgets every strut and returns the field to the start of its loop (session start, tests).</summary>
        public static void ResetState()
        {
            System.Array.Clear(_struts, 0, _count);
            _count = 0;
            _cursor = 0;
            _raised = 0;
            _starColonists = 0;
            _driftColonists = 0;
            _phase = 0.0;
            _offset = Vector3.zero;
            _offsetDrifted = Vector3.zero;
            _offsetResolved = false;
            _sinceAdvance = 0f;
            _ration = 0f;
            _sweeps = 0;
            _phaseHeld = false;
            _configResolved = false;
            EnabledOverride = null;
            RuntimeWeight = 1f;
        }

        sealed class Driver : MonoBehaviour
        {
            // Named so the Profiler and `diag`'s marker budget can tell this driver from the other nested ones.
            static readonly Unity.Profiling.ProfilerMarker s_sweep = new("QuasicrystalStars.Sweep");

            void Update()
            {
                using (s_sweep.Auto()) Tick(Time.deltaTime);
            }
        }
    }
}
