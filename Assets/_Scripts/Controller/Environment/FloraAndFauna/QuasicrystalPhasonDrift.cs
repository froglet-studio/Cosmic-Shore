using CosmicShore.ScriptableObjects;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The quasicrystal flora's PHASON DRIFT (Docs/ECOSYSTEM.md 37.13): the runtime half of
    /// <see cref="QuasicrystalPhasonWindow"/>. The lattice's acceptance window slides, slowly and
    /// without end, along a closed path, and the structure RE-TILES to follow it:
    ///
    /// <list type="bullet">
    /// <item><b>A strut whose end has left the window is destroyed</b>, by the ordinary
    /// <see cref="Prism.Damage"/> - the same death a weapon or a grazer deals, so its collider
    /// goes, whatever rode it drops into space, its debris flies and its plant's books are
    /// kept by the code that always keeps them. Nothing here writes a transform.</item>
    /// <item><b>A strut the window now allows is grown</b> by its plant, through the growth
    /// path that already heals a grazed wound: the assembler's territory test asks
    /// <see cref="Admits"/> instead of the static window, and that is the whole of it.</item>
    /// <item><b>The crystals do not move.</b> No heart can leave the window at any radius the
    /// config allows (<see cref="QuasicrystalPhasonWindow.TwelveCoordinatedDepth"/>), so the
    /// heart rule, the territories and the seats stay the shipped lattice's; the struts
    /// between the crystals are what rearranges. No plant is killed by it either: the drift
    /// leaves a strut standing when losing it would be the plant's death.</item>
    /// </list>
    ///
    /// <para><b>Why it is cheap.</b> The same three budgets as the star shields
    /// (<see cref="QuasicrystalPhasonDriftConfigSO"/>): a fixed number of struts tested per
    /// frame from a round-robin cursor over the registry the star shields already keep; a window
    /// that holds still for a whole sweep and moves a bounded step only when one ends; and a
    /// ration on dissolves, one per frame at most, which a sweep WAITS for - so a larger colony
    /// or a tighter ration slows the loop and never costs a frame more. Most struts cost one
    /// compare, because a strut deeper in the shipped window than the window has moved cannot
    /// be outside it. No allocation.</para>
    ///
    /// <para><b>Off means home.</b> Switched off, the window walks back to where it shipped at
    /// the same bounded step, the sweep clears what the shipped lattice does not hold, and then
    /// <see cref="IsActive"/> falls and growth reads the static window again, to the bit.</para>
    ///
    /// <para><b>Who drifts.</b> Every colony when the switch is on (the config's, or the
    /// session override); otherwise only the colonies whose own config asked for it
    /// (<see cref="QuasicrystalLatticeFrame.PhasonDrift"/>), so one cell can hold a colony that
    /// re-tiles beside one that stands as shipped. There is one window, so they all ride the
    /// same path. Once the switch has carried everyone out, everyone stays with the window
    /// until it has come home to rest - a colony is never dropped from a window that is away.</para>
    ///
    /// <para>Flora grow on each client separately, so the drift is local too: every player sees
    /// a valid quasicrystal re-tiling, not necessarily the same one.</para>
    /// </summary>
    public static class QuasicrystalPhasonDrift
    {
        public const string ConfigResourcePath = "QuasicrystalPhasonDriftConfig";

        /// <summary>
        /// The name a dissolved strut's destruction is attributed to. It is no player's, so the
        /// stats credit nobody and no weapon re-arms on it.
        /// </summary>
        public const string DissolverName = "Phason";

        static int _cursor;
        static double _phase;
        static Vector3 _offset;
        static float _offsetLength;
        static float _layMargin = 0.004f;
        static bool _active;
        static bool _everyone;
        static bool _phaseHeld;
        static float _sinceAdvance;
        static float _ration;
        static int _sweeps;
        static int _dissolved;
        static int _strays;
        static int _lastStrays;
        static uint _noise = 0x9E3779B9u;

        static QuasicrystalPhasonDriftConfigSO _config;
        static bool _configResolved;

        /// <summary>
        /// Overrides the config's master switch for this session (the <c>quasiphason</c> console
        /// command, a test, a mode that wants the drift regardless of the asset). Null follows
        /// the config.
        /// </summary>
        public static bool? EnabledOverride { get; set; }

        /// <summary>
        /// Gameplay's dial, multiplied onto the config's weight and so onto the radius: 1 is the
        /// authored drift, 0 brings the window home. Reset when a play session starts.
        /// </summary>
        public static float RuntimeWeight { get; set; } = 1f;

        /// <summary>
        /// True when the window should be out on its path: the override says so, or else the
        /// config's switch is on or some colony here asked for the drift itself.
        /// </summary>
        public static bool IsOn =>
            EnabledOverride ?? (Config.Enabled || QuasicrystalStarShields.DriftColonistCount > 0);

        /// <summary>
        /// Whether the window carries a colony right now: every colony while the switch has them
        /// all out, otherwise only one that asked (<paramref name="colonyAsked"/>). False at rest.
        /// </summary>
        internal static bool Carries(bool colonyAsked) => _active && (_everyone || colonyAsked);

        /// <summary>
        /// True while the window is away from home or still settling there. False means the
        /// lattice is the shipped one and <see cref="Admits"/> is the static window test.
        /// </summary>
        public static bool IsActive => _active;

        /// <summary>Where the window's centre is, from where it shipped, in edge lengths.</summary>
        public static Vector3 Offset => _offset;

        /// <summary>Where the window is on its loop, 0 to 1.</summary>
        public static double Phase => _phase;

        /// <summary>Whole sweeps of the population completed this session.</summary>
        public static int SweepCount => _sweeps;

        /// <summary>Struts the drift has dissolved this session.</summary>
        public static int DissolvedCount => _dissolved;

        /// <summary>
        /// Struts the last whole sweep found outside the window and left standing: still being
        /// born, carried, sealed, super-shielded, or the strut its plant cannot lose.
        /// </summary>
        public static int StrayCount => _lastStrays;

        /// <summary>
        /// Tuning. Falls back to the SO's own defaults (which are OFF) when no
        /// <c>Resources/QuasicrystalPhasonDriftConfig</c> asset exists.
        /// </summary>
        public static QuasicrystalPhasonDriftConfigSO Config
        {
            get
            {
                if (!_configResolved)
                {
                    _config = Resources.Load<QuasicrystalPhasonDriftConfigSO>(ConfigResourcePath);
                    if (_config == null)
                        _config = ScriptableObject.CreateInstance<QuasicrystalPhasonDriftConfigSO>();
                    _configResolved = true;
                }
                return _config;
            }
        }

        /// <summary>Forget the cached config so the next read reloads it (editor tooling, tests).</summary>
        public static void InvalidateConfig() => _configResolved = false;

        /// <summary>
        /// Pins the path at one point of its loop. The window does not jump there: it walks, at
        /// the same bounded step per sweep as ever, and then holds.
        /// </summary>
        public static void HoldPhase(double phase01)
        {
            _phase = phase01 - System.Math.Floor(phase01);
            _phaseHeld = true;
        }

        /// <summary>Lets a held window drift again from where it stands.</summary>
        public static void ReleasePhase() => _phaseHeld = false;

        /// <summary>True while <see cref="HoldPhase"/> is pinning the path.</summary>
        public static bool PhaseHeld => _phaseHeld;

        /// <summary>
        /// Whether a lattice vertex exists RIGHT NOW, for the purpose of laying a strut on it:
        /// the one question the assembler's territory test asks. With the drift at rest this is
        /// the static window test exactly. With it active the vertex must lie inside the shifted
        /// window by the lay margin; the shipped margin (memoised) settles all but the vertices
        /// near a face without touching the shifted window at all. A colony the window does not
        /// carry (<see cref="Carries"/>) is asked the static test whatever the window is doing.
        /// </summary>
        public static bool Admits(QuasicrystalVertex v, bool colonyAsked = false)
        {
            double depth = QuasicrystalLatticeData.AcceptMargin(v);
            if (!Carries(colonyAsked)) return depth > 0.0;

            // A window moved by |u| changes no vertex's depth by more than |u|.
            if (depth > _offsetLength + _layMargin) return true;
            if (depth <= _layMargin - _offsetLength) return false;
            return QuasicrystalPhasonWindow.Margin(QuasicrystalLatticeData.VertexPerp(v), _offset) > _layMargin;
        }

        /// <summary>
        /// One frame of the sweep. Public so a test or a headless run can step it; in play the
        /// hidden driver calls it once per frame.
        /// </summary>
        public static void Tick(float deltaTime)
        {
            bool on = IsOn;
            // At rest and switched off: the whole system is this one branch.
            if (!_active)
            {
                if (!on) return;
                _active = true;
                _everyone = false;
                _cursor = 0;
                _strays = 0;
                _sinceAdvance = 0f;
                _layMargin = Config.LayMargin;
            }

            var config = Config;
            _sinceAdvance += deltaTime;
            // The switch carries every colony, and keeps them until the window is home and at rest.
            if (EnabledOverride ?? config.Enabled) _everyone = true;

            // The ration banks half a second at most, and a frame spends one dissolve at most.
            float rate = config.MaxDissolvesPerSecond;
            _ration = Mathf.Min(_ration + deltaTime * rate, Mathf.Max(1f, 0.5f * rate));
            bool spent = false;

            int count = QuasicrystalStarShields.StrutCount;
            if (count == 0)
            {
                EndSweep(config, on);   // nothing to re-tile: the window still keeps its place on the path
                return;
            }

            int budget = Mathf.Min(config.StrutsPerFrame, count);
            for (int n = 0; n < budget; n++)
            {
                if (!QuasicrystalStarShields.TryReadStrut(_cursor, out var prism, out var perp, out int axis,
                                                          out float slack, out bool colonyAsked))
                {
                    EndSweep(config, on);   // past the end: this picture of the window is fully drawn
                    if (!_active || QuasicrystalStarShields.StrutCount == 0) return;
                    continue;
                }

                // Destroyed outright (a dissolved or eaten strut's object goes once its limb has faded): the
                // slot is dropped, and the strut swapped into it is read next.
                if (!prism)
                {
                    QuasicrystalStarShields.ForgetStrut(_cursor);
                    continue;
                }

                // Deeper in the shipped window than the window has moved: it cannot be outside. This is most
                // of the lattice, and it is decided on two floats already in hand. For a colony the window does
                // not carry the window has not moved at all, and its shipped depth is the whole answer.
                bool carried = _everyone || colonyAsked;
                if (slack > (carried ? _offsetLength : 0f))
                {
                    _cursor++;
                    continue;
                }

                // Shattered in place, pooled, switched off with its plant, or a dead plant's skeleton (food on
                // its way out, which re-tiles nothing): not the drift's.
                if (prism.destroyed || !prism.LifeForm || !prism.gameObject.activeInHierarchy)
                {
                    _cursor++;
                    continue;
                }

                if ((carried ? QuasicrystalPhasonWindow.StrutMargin(perp, axis, _offset) : slack) >= 0f)
                {
                    _cursor++;
                    continue;
                }

                // An end of this strut is no longer in the tiling.
                if (!MayDissolve(prism))
                {
                    _strays++;
                    _cursor++;
                    continue;
                }

                if (_ration < 1f || spent) return;   // wait here: the next frame resumes at this strut
                _ration -= 1f;
                spent = true;

                // The ordinary death. Devastating, so a shield goes with the strut instead of standing in for
                // it: the strut is not being attacked, it has stopped existing.
                prism.Damage(NextDirection(), prism.Domain, DissolverName, devastate: true);
                if (prism.destroyed) _dissolved++;
                else _strays++;
                _cursor++;
            }
        }

        /// <summary>
        /// Whether the drift may take this strut now. Not while it is still being born or
        /// something is carrying or sealing it (it is looked at again next sweep); not through a
        /// super shield, which nothing ambient breaks; and never when its plant would die of the
        /// loss - the drift rearranges plants, it does not kill them.
        /// </summary>
        static bool MayDissolve(HealthPrism prism)
        {
            if (!prism.IsCreationComplete || prism.IsCarried || prism.IsSealed) return false;
            var props = prism.prismProperties;
            if (props == null || props.IsSuperShielded) return false;
            return !prism.LifeForm.OneLossFromDeath;
        }

        static void EndSweep(QuasicrystalPhasonDriftConfigSO config, bool on)
        {
            _cursor = 0;
            _sweeps++;
            _lastStrays = _strays;
            _strays = 0;
            _layMargin = config.LayMargin;

            float step = config.MaxStepPerSweep;
            float radius = on ? config.DriftRadius * config.Weight * Mathf.Clamp01(RuntimeWeight) : 0f;
            bool sweptAtHome = _offsetLength == 0f;

            var target = radius > 0f
                ? QuasicrystalStarField.OffsetAt(_phase, radius, config.PathFrequencies, config.PathPhases)
                : Vector3.zero;

            // The path's point moves on only while the window is keeping up with it, and only as far as leaves
            // the window within one step of it. Coming from home, from a held phase or to a new radius, the
            // point waits and the window walks to it.
            float lag = (target - _offset).magnitude;
            if (radius > 0f && !_phaseHeld && lag < step)
            {
                double share = _sinceAdvance / config.LoopSeconds;
                double most = (step - lag) /
                              Mathf.Max(1e-6f, QuasicrystalPhasonWindow.PathSpeedBound(radius, config.PathFrequencies));
                _phase += System.Math.Min(share, most);
                _phase -= System.Math.Floor(_phase);
                target = QuasicrystalStarField.OffsetAt(_phase, radius, config.PathFrequencies, config.PathPhases);
            }
            _sinceAdvance = 0f;

            // The window moves only here, once the picture it showed has been fully drawn, and by a bounded
            // step: under half the lay margin, so what left the window is dissolved before its successor is laid.
            _offset = Vector3.MoveTowards(_offset, target, step);
            _offsetLength = _offset.magnitude;

            // Off, home, and a whole sweep at home found nothing left outside the shipped window: at rest.
            if (!on && sweptAtHome && _offsetLength == 0f && _lastStrays == 0)
            {
                _active = false;
                _everyone = false;
            }
        }

        /// <summary>A unit direction for a dissolved strut's debris, from a private generator so that nothing
        /// else's random stream is disturbed.</summary>
        static Vector3 NextDirection()
        {
            float z = NextUnit() * 2f - 1f;
            float turn = NextUnit() * 2f * Mathf.PI;
            float ring = Mathf.Sqrt(Mathf.Max(0f, 1f - z * z));
            return new Vector3(ring * Mathf.Cos(turn), ring * Mathf.Sin(turn), z);
        }

        static float NextUnit()
        {
            _noise ^= _noise << 13;
            _noise ^= _noise >> 17;
            _noise ^= _noise << 5;
            return (_noise & 0xFFFFFF) / 16777216f;
        }

        /// <summary>One line for the console and the logs: what the drift is doing right now.</summary>
        public static string Describe()
        {
            var config = Config;
            string switchText = EnabledOverride.HasValue
                ? (EnabledOverride.Value ? "ON (forced)" : "OFF (forced)")
                : (config.Enabled ? "ON (config)"
                    : QuasicrystalStarShields.DriftColonistCount > 0
                        ? "ON for the colonies that asked (config off)" : "OFF (config)");
            string stateText = _active ? (_offsetLength > 0f ? "drifting" : "settling at home") : "at rest";
            string whoText = !_active ? string.Empty : _everyone ? ", carrying every colony" : ", carrying only the colonies that asked";
            return $"quasiphason {switchText}, {stateText}{whoText}; window " +
                   $"({_offset.x:0.0000}, {_offset.y:0.0000}, {_offset.z:0.0000}) |u| {_offsetLength:0.0000} of " +
                   $"{config.DriftRadius * config.Weight * Mathf.Clamp01(RuntimeWeight):0.000}; " +
                   $"loop {_phase:0.0000}{(_phaseHeld ? " (held)" : string.Empty)}; " +
                   $"struts {QuasicrystalStarShields.StrutCount} ({QuasicrystalStarShields.DriftColonistCount} in colonies " +
                   $"that asked), dissolved {_dissolved}, left standing {_lastStrays}; " +
                   $"budget {config.StrutsPerFrame} struts/frame, {config.MaxDissolvesPerSecond:0.##} dissolves/s; " +
                   $"sweeps {_sweeps}";
        }

        /// <summary>
        /// Returns the window home at the start of a play session (this project's Enter Play Mode
        /// options skip the domain reload, so statics survive one) and installs the driver.
        /// </summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void ResetOnLoad()
        {
            ResetState();

            // HideInHierarchy (NOT HideAndDontSave - that exempts the object from play-mode-exit
            // cleanup), the same pattern the star shields' driver uses.
            var go = new GameObject("[QuasicrystalPhasonDrift]") { hideFlags = HideFlags.HideInHierarchy };
            Object.DontDestroyOnLoad(go);
            go.AddComponent<Driver>();
        }

        /// <summary>Puts the window home, at rest, at the start of its loop (session start, tests).</summary>
        public static void ResetState()
        {
            _cursor = 0;
            _phase = 0.0;
            _offset = Vector3.zero;
            _offsetLength = 0f;
            _layMargin = 0.004f;
            _active = false;
            _everyone = false;
            _phaseHeld = false;
            _sinceAdvance = 0f;
            _ration = 0f;
            _sweeps = 0;
            _dissolved = 0;
            _strays = 0;
            _lastStrays = 0;
            _noise = 0x9E3779B9u;
            _configResolved = false;
            EnabledOverride = null;
            RuntimeWeight = 1f;
        }

        sealed class Driver : MonoBehaviour
        {
            // Named so the Profiler and `diag`'s marker budget can tell this driver from the other nested ones.
            static readonly Unity.Profiling.ProfilerMarker s_sweep = new("QuasicrystalPhason.Sweep");

            void Update()
            {
                using (s_sweep.Auto()) Tick(Time.deltaTime);
            }
        }
    }
}
