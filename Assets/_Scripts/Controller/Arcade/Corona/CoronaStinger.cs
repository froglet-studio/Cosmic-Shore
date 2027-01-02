using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The AI pilot of Corona: a STINGER that runs the heart. It comes in through the shells, touches an omni crystal,
    /// runs out far enough to turn, and comes in again, grazing a bomb onto any rival it can really meet on the way.
    /// Server-only.
    ///
    /// <para><b>Steering only - the Manta's kit is untouched, and it presses nothing.</b> Every one of the Manta's
    /// Charge verbs is passive: the skimmer arms a bomb from any prism it brushes, a graze plants it, an omni crystal
    /// sets the board off (MANTA_STING_KABLOOM.md §0). The hull's own autopilot drive Soars on a straight stick
    /// (<c>MantaAnalogTurnBoostExecutor</c>). So the stinger only answers <see cref="AIPilot.SetExternalTargetProvider"/>
    /// with where to fly, and reads the bomb bay (<see cref="MantaStingActionExecutor"/>) to decide it.</para>
    ///
    /// <para><b>Why it never chases.</b> Every seat flies the same hull at the same speed, so a rival flying away is
    /// never caught, and at cruise the hull turns in a circle wider than the heart. Rivals come to the crystals, so the
    /// stinger does too, and takes only the passes <see cref="CoronaStingerPlan.TryIntercept"/> says it will
    /// meet.</para>
    ///
    /// <para><b>The loop</b> (<see cref="CoronaStingerGoal"/>; the decisions are <see cref="CoronaStingerPlan"/>'s).</para>
    /// <list type="number">
    /// <item><b>Heart / Cash</b>: at the omni crystal it can reach soonest, one a team-mate is not nearer to. The touch
    /// blooms round its own hull and sets off every bomb it has planted.</item>
    /// <item><b>Plant</b>: with a bomb held and room on the board, a pass off a rival's hull by the rung's graze offset,
    /// inside the leash round the heart.</item>
    /// <item><b>RunOut / Arm</b>: once the crystal is behind, straight out until there is a run-up to turn in; with no
    /// bomb, along the nearest shell at the rung's standoff so its tiles pay energy.</item>
    /// </list>
    ///
    /// <para><b>Shells.</b> A hull touching a tile sets off every bomb small. Coming in, the stinger takes one of the
    /// arena's own gates (<see cref="SpawnableCorona.GateDirection"/>) when one lies close to its line.</para>
    ///
    /// <para><b>Difficulty is the seat's AI level, never the intensity</b> (<c>AIDifficulty.cs</c>), and it changes what
    /// the pilot believes (where the crystal is, how far it notices a rival, how well it judges a lead), never how the
    /// stick is flown.</para>
    /// </summary>
    public sealed class CoronaStinger
    {
        /// <summary>What a stinger is doing, for a readout or a test. Read only.</summary>
        public readonly struct Diagnostics
        {
            public readonly CoronaStingerGoal Goal;
            public readonly Vector3 Aim;
            public readonly int Runs, Passes;

            public Diagnostics(CoronaStingerGoal goal, Vector3 aim, int runs, int passes)
            {
                Goal = goal;
                Aim = aim;
                Runs = runs;
                Passes = passes;
            }
        }

        sealed class Stinger
        {
            public IPlayer Player;
            public int Level;
            public IVesselStatus Status;
            public AIPilot Autopilot;
            public MantaStingActionExecutor Bay;
            public System.Random Rng;
            public float NoseLeadBefore;

            public Crystal Crystal;
            public Vector3 CrystalSeenAt;
            public Vector3 CrystalError;

            public IPlayer Rival;
            public int LiveRivals;
            public float NextRetargetAt;
            public Vector3 PassSide;
            public Vector2 GateJitter;

            public CoronaStingerGoal Goal;
            public Vector3 Steer;
            public bool RunningOut;
            public int Runs, Passes;

            public bool WasSilenced;
            public bool BreakingOff;
        }

        readonly List<Stinger> _stingers = new();
        CoronaSettingsSO _settings;
        GameDataSO _gameData;
        SpawnableCorona _arena;
        Transform _frame;

        public bool IsArmed => _stingers.Count > 0;
        public int Count => _stingers.Count;

        public Diagnostics DiagnosticsOf(int index)
        {
            var h = _stingers[index];
            return new Diagnostics(h.Goal, h.Steer, h.Runs, h.Passes);
        }

        /// <summary>Arms every AI Manta on the roster round <paramref name="arena"/> (its geometry), whose shells
        /// stand in <paramref name="frame"/>: the cell's transform when the arena is the cell config's prefab asset
        /// (the cell lays the shells from the prefab, with no instance in the scene).</summary>
        public void Arm(GameDataSO gameData, CoronaSettingsSO settings, SpawnableCorona arena, Transform frame)
        {
            Disarm();
            if (gameData == null || settings == null || !arena || !frame) return;
            _gameData = gameData;
            _settings = settings;
            _arena = arena;
            _frame = frame;

            var players = gameData.Players;
            for (int i = 0; i < players.Count; i++)
            {
                var p = players[i];
                if (p == null || !p.IsInitializedAsAI) continue;
                var status = p.Vessel?.VesselStatus;
                if (status == null || !status.Transform) continue;
                // TryGetComponent, not VesselStatus.AIPilot: that getter ADDS an autopilot to a hull without one.
                var autopilot = status is Component c && c && c.TryGetComponent(out AIPilot ai) ? ai : null;
                if (autopilot == null) continue;
                if (!MantaStingActionExecutor.TryGetFor(status, out var bay)) continue;   // the card seats only Mantas

                var stinger = new Stinger
                {
                    Player = p,
                    Level = (int)gameData.AIDifficultyFor(p),
                    Status = status,
                    Autopilot = autopilot,
                    Bay = bay,
                    Rng = new System.Random(unchecked((int)p.PlayerNetId * 7919 + 87)),
                    NoseLeadBefore = autopilot.NoseLeadGain,
                    Steer = _frame.position,
                };
                _stingers.Add(stinger);
                autopilot.NoseLeadGain = settings.aiNoseLeadGain;
                var captured = stinger;
                autopilot.SetExternalTargetProvider(() =>
                {
                    // The stinger flies its own run-outs, so the autopilot's orbit break must not add another.
                    captured.Autopilot.MarkAimAsPathLead();
                    return captured.Steer;
                });
            }
        }

        /// <summary>Hands every autopilot back. Safe to call twice.</summary>
        public void Disarm()
        {
            for (int i = 0; i < _stingers.Count; i++)
            {
                var h = _stingers[i];
                if (!h.Autopilot) continue;
                h.Autopilot.ClearExternalTargetProvider();
                h.Autopilot.NoseLeadGain = h.NoseLeadBefore;
            }
            _stingers.Clear();
        }

        public void Tick()
        {
            if (_settings == null || !_arena) return;
            float now = Time.time;
            for (int i = 0; i < _stingers.Count; i++)
            {
                var h = _stingers[i];
                var self = h.Player?.Vessel?.Transform;
                if (!self || !h.Autopilot || !h.Autopilot.AutoPilotEnabled || !h.Bay) continue;

                bool silenced = VesselSilence.IsSilenced(h.Status);
                if (silenced && !h.WasSilenced)
                    h.BreakingOff = h.Rng.NextDouble() <
                                    CoronaSettingsSO.Rung(_settings.aiBreakOffWhenSilencedChance, h.Level);
                if (!silenced) h.BreakingOff = false;
                h.WasSilenced = silenced;

                if (now >= h.NextRetargetAt || !IsLiveRival(h.Rival, h.Player)) Retarget(h, self, now);
                Fly(h, self.position);
            }
        }

        // ── What to fly at ──

        void Fly(Stinger h, Vector3 position)
        {
            Vector3 heading = h.Status.Course.sqrMagnitude > 1e-4f ? h.Status.Course : h.Status.Transform.forward;
            float speed = h.Status.Speed;
            var transformer = h.Status.VesselTransformer;
            float turnRadius = transformer ? transformer.MinTurnRadius : 0f;

            SeeCrystal(h, position, heading, turnRadius);
            Vector3 crystal = h.CrystalSeenAt + h.CrystalError;
            Vector3 toCrystal = crystal - position;

            if (h.RunningOut)
            {
                float silenced = h.BreakingOff ? VesselSilence.RemainingSeconds(h.Status.PlayerName) : 0f;
                if (CoronaStingerPlan.ShouldComeIn(toCrystal.magnitude, _settings.aiRunwayTurns * turnRadius,
                                                   _settings.aiFurthestTurns * turnRadius, turnRadius, speed, silenced))
                {
                    h.RunningOut = false;
                    h.Runs++;
                }
            }
            else if (CoronaStingerPlan.ShouldRunOut(toCrystal, heading, turnRadius, _settings.aiTouchRadius))
                h.RunningOut = true;

            if (TryPass(h, position, heading, speed, turnRadius, out Vector3 pass))
            {
                if (h.Goal != CoronaStingerGoal.Plant) h.Passes++;
                Set(h, CoronaStingerGoal.Plant, pass);
                return;
            }

            if (h.RunningOut)
            {
                if (h.Bay.ArmedBombs > 0)
                    Set(h, CoronaStingerGoal.RunOut, position + heading.normalized * _settings.aiSkimLookahead);
                else
                    Set(h, CoronaStingerGoal.Arm, SkimPoint(h, position, heading));
                return;
            }

            var goal = h.Bay.PlantedBombs.Count > 0 ? CoronaStingerGoal.Cash : CoronaStingerGoal.Heart;
            bool gated = TryGate(h, position, crystal, out Vector3 gate);
            Set(h, goal, gated ? gate : crystal);
        }

        static void Set(Stinger h, CoronaStingerGoal goal, Vector3 aim)
        {
            h.Goal = goal;
            h.Steer = aim;
        }

        /// <summary>
        /// Keeps the held crystal while it stands where it was; otherwise takes the omni crystal this hull reaches
        /// soonest. Elemental crystals - every creature's heart included - are skipped.
        /// </summary>
        void SeeCrystal(Stinger h, Vector3 position, Vector3 heading, float turnRadius)
        {
            if (h.Crystal && !h.Crystal.IsEmbedded &&
                (h.Crystal.transform.position - h.CrystalSeenAt).sqrMagnitude < 1f && !h.RunningOut) return;

            Crystal best = null;
            float bestCost = float.MaxValue;
            var active = Crystal.Active;
            for (int i = 0; i < active.Count; i++)
            {
                var c = active[i];
                if (!c || c.IsEmbedded || c.crystalProperties.IsElemental) continue;
                Vector3 to = c.transform.position - position;
                float cost = to.magnitude;
                if (PursuitReachability.IsInsideTurningCircle(to, heading, turnRadius, _settings.aiTouchRadius))
                    cost += 2f * Mathf.PI * turnRadius;   // out and round again
                if (TeamMateIsNearer(h, c, cost)) cost += turnRadius;
                if (cost >= bestCost) continue;
                bestCost = cost;
                best = c;
            }

            bool moved = best && (best != h.Crystal || (best.transform.position - h.CrystalSeenAt).sqrMagnitude >= 1f);
            h.Crystal = best;
            h.CrystalSeenAt = best ? best.transform.position : _frame.position;
            if (moved)
                h.CrystalError = RandomDirection(h.Rng) * CoronaSettingsSO.Rung(_settings.aiCrystalError, h.Level);
        }

        bool TeamMateIsNearer(Stinger h, Crystal crystal, float distance)
        {
            for (int i = 0; i < _stingers.Count; i++)
            {
                var o = _stingers[i];
                if (o == h || o.RunningOut || o.Crystal != crystal || o.Player.Domain != h.Player.Domain) continue;
                var tf = o.Player.Vessel?.Transform;
                if (tf && (tf.position - crystal.transform.position).magnitude < distance) return true;
            }
            return false;
        }

        /// <summary>The point to fly through to graze the chosen rival, when it can really be met.</summary>
        bool TryPass(Stinger h, Vector3 position, Vector3 heading, float speed, float turnRadius, out Vector3 aim)
        {
            aim = default;
            if (!CoronaStingerPlan.MayPlant(h.Bay.ArmedBombs, h.Bay.PlantedBombs.Count, h.LiveRivals,
                                            CoronaSettingsSO.Rung(_settings.aiCashAtBombs, h.Level), h.Bay.FuseRemaining,
                                            CoronaSettingsSO.Rung(_settings.aiCashAtFuseSeconds, h.Level), h.BreakingOff))
                return false;
            var rivalTf = h.Rival?.Vessel?.Transform;
            var status = h.Rival?.Vessel?.VesselStatus;
            if (!rivalTf || status == null || MantaBomb.IsBombed(rivalTf.gameObject)) return false;

            Vector3 velocity = status.Course * status.Speed;
            Vector3 to = rivalTf.position - position;
            if (!CoronaStingerPlan.TryIntercept(to, velocity, speed, _settings.aiPassSeconds, out float seconds)) return false;

            // How well it judges the lead is the rung's; whether the pass is on is judged with the same belief.
            Vector3 met = rivalTf.position + velocity * (seconds * CoronaSettingsSO.Rung(_settings.aiLeadFraction, h.Level));
            Vector3 toMet = met - position;
            if ((met - _frame.position).magnitude > _settings.aiLeashRadius) return false;
            if (Vector3.Angle(heading, toMet) > _settings.aiPassConeDegrees) return false;
            if (PursuitReachability.IsInsideTurningCircle(toMet, heading, turnRadius)) return false;

            Vector3 side = Vector3.ProjectOnPlane(h.PassSide, toMet);
            if (side.sqrMagnitude < 1e-4f) side = Vector3.Cross(toMet, Vector3.up);
            aim = met + side.normalized * CoronaSettingsSO.Rung(_settings.aiGrazeOffset, h.Level);
            return true;
        }

        /// <summary>A point on the nearest shell's near side, at the rung's standoff, a little ahead of the hull.</summary>
        Vector3 SkimPoint(Stinger h, Vector3 position, Vector3 heading)
        {
            Vector3 local = _frame.InverseTransformPoint(position);
            float r = local.magnitude;
            float radius = _arena.ShellRadius(NearestShell(r));
            float standoff = CoronaSettingsSO.Rung(_settings.aiSkimStandoff, h.Level) + SpawnableCorona.TileThickness * 0.5f;
            float side = r < radius ? -1f : 1f;
            Vector3 ahead = local + _frame.InverseTransformDirection(heading.normalized) * _settings.aiSkimLookahead;
            if (ahead.sqrMagnitude < 1e-4f) ahead = Vector3.forward;
            return _frame.TransformPoint(ahead.normalized * (radius + side * standoff));
        }

        int NearestShell(float r)
        {
            int best = 0;
            float bestD = float.MaxValue;
            for (int s = 0; s < _arena.ShellCount; s++)
            {
                float d = Mathf.Abs(r - _arena.ShellRadius(s));
                if (d >= bestD) continue;
                bestD = d;
                best = s;
            }
            return best;
        }

        // ── In through a gate, when one lies on the way ──

        /// <summary>
        /// The centre of a gate in the next shell on the straight line to <paramref name="goal"/>, off by the rung's
        /// gate error, when one lies within <c>aiGateDetourDegrees</c> of where that line goes through.
        /// </summary>
        bool TryGate(Stinger h, Vector3 position, Vector3 goal, out Vector3 aim)
        {
            aim = default;
            Vector3 from = _frame.InverseTransformPoint(position), to = _frame.InverseTransformPoint(goal);
            for (int s = _arena.ShellCount - 1; s >= 0; s--)
            {
                float radius = _arena.ShellRadius(s);
                if (!CoronaStingerPlan.TryEntryPoint(from, to, radius, out Vector3 entry)) continue;
                Vector3 through = entry / radius;
                float bestDot = Mathf.Cos(_settings.aiGateDetourDegrees * Mathf.Deg2Rad);
                bool found = false;
                Vector3 gate = default;
                for (int g = 0; g < _arena.GatesPerShell; g++)
                {
                    Vector3 d = _arena.GateDirection(s, g);
                    float dot = Vector3.Dot(d, through);
                    if (dot < bestDot) continue;
                    bestDot = dot;
                    gate = d;
                    found = true;
                }
                if (!found) return false;
                aim = _frame.TransformPoint(Jitter(h, gate) * radius);
                return true;
            }
            return false;
        }

        /// <summary>The gate direction moved off centre by this run's gate error, still inside the mouth.</summary>
        Vector3 Jitter(Stinger h, Vector3 gate)
        {
            float err = CoronaSettingsSO.Rung(_settings.aiGateError, h.Level) *
                        Mathf.Tan(_arena.GateHalfAngle * Mathf.Deg2Rad);
            var u = Vector3.Cross(gate, Mathf.Abs(gate.y) < 0.9f ? Vector3.up : Vector3.right).normalized;
            var v = Vector3.Cross(gate, u);
            return (gate + (u * h.GateJitter.x + v * h.GateJitter.y) * err).normalized;
        }

        // ── Rivals ──

        void Retarget(Stinger h, Transform self, float now)
        {
            float wait = CoronaSettingsSO.Rung(_settings.aiRetargetSeconds, h.Level);
            h.NextRetargetAt = now + (wait > 0.1f ? wait : 0.1f);
            h.Rival = ChooseRival(h, self);
            h.PassSide = RandomDirection(h.Rng);
            float a = (float)(h.Rng.NextDouble() * 2 * System.Math.PI);
            h.GateJitter = new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * (float)h.Rng.NextDouble();
        }

        IPlayer ChooseRival(Stinger h, Transform self)
        {
            float huntRange = CoronaSettingsSO.Rung(_settings.aiHuntRange, h.Level);
            float silencedFocus = Mathf.Max(1f, CoronaSettingsSO.Rung(_settings.aiSilencedPreyFocus, h.Level));
            IPlayer best = null;
            float bestCost = float.MaxValue;
            h.LiveRivals = 0;
            var players = _gameData.Players;
            for (int i = 0; i < players.Count; i++)
            {
                var candidate = players[i];
                if (!IsLiveRival(candidate, h.Player)) continue;
                h.LiveRivals++;
                var tf = candidate.Vessel.Transform;
                if (MantaBomb.IsBombed(tf.gameObject)) continue;   // one bomb per target: a bombed rival is denied
                Vector3 to = tf.position - self.position;
                float distance = to.magnitude;
                if (distance > huntRange) continue;
                // A rival dead ahead costs its distance; one straight behind about three times it.
                float facing = distance > 1e-3f ? Vector3.Dot(self.forward, to / distance) : 1f;
                float cost = distance / Mathf.Lerp(0.35f, 1f, 0.5f * (facing + 1f));
                if (!candidate.IsInitializedAsAI) cost /= _settings.aiHumanFocus;
                if (VesselSilence.IsSilenced(candidate.Vessel.VesselStatus)) cost /= silencedFocus;
                if (cost >= bestCost) continue;
                bestCost = cost;
                best = candidate;
            }
            return best;
        }

        static bool IsLiveRival(IPlayer candidate, IPlayer self)
        {
            if (candidate == null || self == null || ReferenceEquals(candidate, self)) return false;
            if (candidate.Domain == self.Domain) return false;   // a plant never takes a team-mate
            return candidate.Vessel?.Transform != null;
        }

        static Vector3 RandomDirection(System.Random rng)
        {
            var d = new Vector3((float)(rng.NextDouble() * 2 - 1), (float)(rng.NextDouble() * 2 - 1),
                                (float)(rng.NextDouble() * 2 - 1));
            return d.sqrMagnitude > 1e-6f ? d.normalized : Vector3.right;
        }
    }
}
