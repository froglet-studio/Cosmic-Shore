using System;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The AI pilot of Jackstraw: a HUNTER that runs its flail through rival pilots. Server-only.
    ///
    /// <para><b>Steering only - the Thresher's kit is untouched.</b> The ball and every chain link strike any enemy
    /// hull they reach, at any speed and in Mass Mode too (<c>ThresherExecutor.HitVesselsAlong</c>), so an AI Thresher
    /// scores by being in the right place; it needs no press of its own. The hunter only hands
    /// <see cref="AIPilot.SetExternalTargetProvider"/> a point to fly at. The hull's own autopilot sling
    /// (<c>ThresherSlingAIPolicySO</c>, on the prefab) still plants on any corner past ~70 degrees and swings round the
    /// stopped ball - which, with a rival beside it, is the plant-scythe: the chain sweeps a disc a chain wide.</para>
    ///
    /// <para><b>The loop.</b></para>
    /// <list type="number">
    /// <item><b>Pick a rival</b>: the cheapest by distance and bearing, cheaper still if human
    /// (<see cref="JackstrawSettingsSO.aiHumanFocus"/>) or silenced and unable to hit back
    /// (<see cref="JackstrawSettingsSO.aiSilencedPreyFocus"/>).</item>
    /// <item><b>Run through them</b>: aim at their led position, off by the rung's miss radius, and
    /// <see cref="JackstrawSettingsSO.aiOvershoot"/> past them, so the hull passes and the trailing ball crosses
    /// them instead of the hull braking short.</item>
    /// <item><b>Run out</b>: once the rival is behind the nose inside
    /// <see cref="JackstrawSettingsSO.aiPassRange"/>, or the charge has run
    /// <see cref="JackstrawSettingsSO.aiChargeSeconds"/>, fly straight on for the rung's
    /// <see cref="JackstrawSettingsSO.aiRunOutDistance"/> before turning in again. Without it two hunters turn into
    /// each other and lock into a chase that trades a strike a second (measured in
    /// <c>Tools/Build/thresher_arcade_lab</c>; Riposte's first duelist did the same, RIPOSTE.md); with it a fight is
    /// passes.</item>
    /// <item><b>Refuel when silenced</b>: a silenced Thresher harms nothing (Docs/ElementalAbilitySystem/SILENCE.md),
    /// so on each silence it rolls the rung's chance to break off to the nearest live crystal in a clearing.</item>
    /// </list>
    ///
    /// <para><b>Bullrush also sets the throttle</b> (<see cref="JackstrawSettingsSO.aiGovernsThrottle"/>, off for the
    /// Thresher and the Swordfish): the Rhino's speed is a set-and-hold throttle, and a hunter flat out at 1400 u/s never
    /// meets a rival in a 680 u heap (BULLRUSH.md, "Why the AI stops goring").</para>
    ///
    /// <para><b>Difficulty is the seat's AI level, never the intensity</b> (<c>AIDifficulty.cs</c>).</para>
    /// </summary>
    public sealed class JackstrawHunter
    {
        sealed class Hunter
        {
            public IPlayer Player;
            public int Level;
            public IVesselStatus Status;
            public AIPilot Autopilot;
            public System.Random Rng;

            public IPlayer Rival;
            public float NextRetargetAt;
            public Vector3 MissAxis;
            public Vector3 Steer;

            public bool WasSilenced;
            public bool Refuelling;

            public bool RunningOut;
            // The pass that started the last run-out. It stays spent while the rival is still close behind, so a rival
            // that trails the hull after the run-out cannot start another one; it clears once the rival is in front,
            // out of range, or a new rival is chosen.
            public bool PassSpent;
            public Vector3 RunOutTo;
            public float PhaseEndsAt = -1f;
        }

        readonly List<Hunter> _hunters = new();
        JackstrawSettingsSO _settings;
        GameDataSO _gameData;
        Func<Vector3, Vector3?> _nearestCrystal;
        Vector3 _centre;

        public bool IsArmed => _hunters.Count > 0;

        /// <summary>Arms every AI pilot on the roster. <paramref name="nearestCrystal"/> answers the nearest live
        /// crystal in a clearing (or null), from this machine's copy of them.</summary>
        public void Arm(GameDataSO gameData, JackstrawSettingsSO settings, Vector3 centre,
                        Func<Vector3, Vector3?> nearestCrystal)
        {
            Disarm();
            if (gameData == null || settings == null) return;
            _gameData = gameData;
            _settings = settings;
            _centre = centre;
            _nearestCrystal = nearestCrystal;

            var players = gameData.Players;
            for (int i = 0; i < players.Count; i++)
            {
                var p = players[i];
                if (p == null || !p.IsInitializedAsAI) continue;
                var status = p.Vessel?.VesselStatus;
                if (status == null) continue;
                // TryGetComponent, not VesselStatus.AIPilot: that getter ADDS an autopilot to a hull without one.
                var autopilot = status is Component c && c && c.TryGetComponent(out AIPilot ai) ? ai : null;
                if (autopilot == null) continue;

                var hunter = new Hunter
                {
                    Player = p,
                    Level = (int)gameData.AIDifficultyFor(p),
                    Status = status,
                    Autopilot = autopilot,
                    Rng = new System.Random(unchecked((int)p.PlayerNetId * 7919 + 84)),
                    Steer = centre,
                };
                _hunters.Add(hunter);
                var captured = hunter;
                autopilot.SetExternalTargetProvider(() => captured.Steer);
            }
        }

        /// <summary>Hands every autopilot back. Safe to call twice.</summary>
        public void Disarm()
        {
            for (int i = 0; i < _hunters.Count; i++)
            {
                if (_hunters[i].Autopilot) _hunters[i].Autopilot.ClearExternalTargetProvider();
                // Hand the throttle back too: unset, the hull flies as it does with no hunter.
                if (_settings != null && _settings.aiGovernsThrottle && _hunters[i].Status?.InputStatus is { } input)
                    input.Throttle = RhinoThrottleMath.AIThrottleUnset;
            }
            _hunters.Clear();
        }

        public void Tick()
        {
            if (_settings == null) return;
            float now = Time.time;
            for (int i = 0; i < _hunters.Count; i++)
            {
                var h = _hunters[i];
                var self = h.Player?.Vessel?.Transform;
                if (!self || !h.Autopilot || !h.Autopilot.AutoPilotEnabled) continue;

                // From the plan as it stood a frame ago: every branch below ends the hunter's tick with a new one.
                if (_settings.aiGovernsThrottle) GovernThrottle(h, self);

                bool silenced = VesselSilence.IsSilenced(h.Status);
                if (silenced && !h.WasSilenced)
                    h.Refuelling = h.Rng.NextDouble() <
                                   JackstrawSettingsSO.Rung(_settings.aiRefuelWhenSilencedChance, h.Level);
                if (!silenced) h.Refuelling = false;
                h.WasSilenced = silenced;

                if (h.Refuelling && _nearestCrystal?.Invoke(self.position) is Vector3 crystal)
                {
                    h.Steer = crystal;
                    continue;
                }

                if (h.RunningOut)
                {
                    bool there = (self.position - h.RunOutTo).sqrMagnitude <
                                 _settings.aiRunOutArrive * _settings.aiRunOutArrive;
                    if (!there && now < h.PhaseEndsAt)
                    {
                        h.Steer = h.RunOutTo;
                        continue;
                    }
                    h.RunningOut = false;
                    h.PhaseEndsAt = now + _settings.aiChargeSeconds;
                }

                if (now >= h.NextRetargetAt || !IsLiveRival(h.Rival, h.Player))
                    Retarget(h, self, now);

                if (ShouldRunOut(h, self, now))
                {
                    BeginRunOut(h, self, now);
                    h.Steer = h.RunOutTo;
                    continue;
                }
                h.Steer = RunPoint(h, self);
            }
        }

        /// <summary>Bullrush (<see cref="JackstrawSettingsSO.aiGovernsThrottle"/>): the throttle a pilot would set, on
        /// the channel a pilot's throttle is published on. Slow to turn, run out, refuel or wait; open on a charge once the
        /// nose is on the run point, so the hunter arrives faster than a prey that is turning.</summary>
        void GovernThrottle(Hunter h, Transform self)
        {
            var input = h.Status?.InputStatus;
            if (input == null) return;
            bool charging = !h.RunningOut && !h.Refuelling && h.Rival?.Vessel?.Transform;
            Vector3 to = h.Steer - self.position;
            float off = to.sqrMagnitude > 1e-4f ? Vector3.Angle(self.forward, to) : 180f;
            input.Throttle = RhinoThrottleMath.AISet(_settings.ThrottleFor(charging, off));
        }

        void Retarget(Hunter h, Transform self, float now)
        {
            h.NextRetargetAt = now + Mathf.Max(0.1f, JackstrawSettingsSO.Rung(_settings.aiRetargetSeconds, h.Level));
            var previous = h.Rival;
            h.Rival = ChooseRival(h, self);
            if (!ReferenceEquals(previous, h.Rival)) h.PassSpent = false;
            // A fresh miss for the run: a random direction, at up to the rung's radius.
            var d = new Vector3((float)(h.Rng.NextDouble() * 2 - 1), (float)(h.Rng.NextDouble() * 2 - 1),
                                (float)(h.Rng.NextDouble() * 2 - 1));
            h.MissAxis = (d.sqrMagnitude > 1e-6f ? d.normalized : Vector3.right) *
                         (JackstrawSettingsSO.Rung(_settings.aiMissRadius, h.Level) * (float)h.Rng.NextDouble());
        }

        /// <summary>A new pass is over (the rival is close and behind the nose, and that pass has not already started a
        /// run-out) or the charge has run its time.</summary>
        bool ShouldRunOut(Hunter h, Transform self, float now)
        {
            if (JackstrawSettingsSO.Rung(_settings.aiRunOutDistance, h.Level) <= 0f) return false;   // 0 = never
            var rivalTf = h.Rival?.Vessel?.Transform;
            if (!rivalTf) return false;
            if (h.PhaseEndsAt < 0f) h.PhaseEndsAt = now + _settings.aiChargeSeconds;
            Vector3 to = rivalTf.position - self.position;
            bool passed = to.sqrMagnitude < _settings.aiPassRange * _settings.aiPassRange &&
                          Vector3.Dot(self.forward, to) < 0f;
            if (!passed) h.PassSpent = false;
            bool newPass = passed && !h.PassSpent;
            if (newPass) h.PassSpent = true;
            return newPass || now >= h.PhaseEndsAt;
        }

        /// <summary>Straight on for the rung's distance, kept inside the heap's ball.</summary>
        void BeginRunOut(Hunter h, Transform self, float now)
        {
            Vector3 to = self.position + self.forward * JackstrawSettingsSO.Rung(_settings.aiRunOutDistance, h.Level);
            Vector3 fromCentre = to - _centre;
            if (fromCentre.sqrMagnitude > _settings.aiRunOutArenaRadius * _settings.aiRunOutArenaRadius)
                to = _centre + fromCentre.normalized * _settings.aiRunOutArenaRadius;
            h.RunOutTo = to;
            h.RunningOut = true;
            h.PhaseEndsAt = now + _settings.aiRunOutSeconds;
        }

        IPlayer ChooseRival(Hunter h, Transform self) => ChooseRival(_gameData, _settings, h.Player, self, h.Level);

        /// <summary>The cheapest rival for <paramref name="hunter"/> at AI level <paramref name="level"/> (null when
        /// none is in the rung's hunt range): by distance and bearing, cheaper if human or silenced. Shared with
        /// Riposte's pilots (<see cref="RiposteDuelist"/>), which hunt by the same rule.</summary>
        public static IPlayer ChooseRival(GameDataSO gameData, JackstrawSettingsSO settings, IPlayer hunter,
                                          Transform self, int level)
        {
            float huntRange = JackstrawSettingsSO.Rung(settings.aiHuntRange, level);
            float silencedFocus = Mathf.Max(1f, JackstrawSettingsSO.Rung(settings.aiSilencedPreyFocus, level));
            IPlayer best = null;
            float bestCost = float.MaxValue;
            var players = gameData.Players;
            for (int i = 0; i < players.Count; i++)
            {
                var candidate = players[i];
                if (!IsLiveRival(candidate, hunter)) continue;
                Vector3 to = candidate.Vessel.Transform.position - self.position;
                float distance = to.magnitude;
                if (distance > huntRange) continue;
                // A rival dead ahead costs its distance; one straight behind costs ~3x it.
                float facing = distance > 1e-3f ? Vector3.Dot(self.forward, to / distance) : 1f;
                float cost = distance / Mathf.Lerp(0.35f, 1f, 0.5f * (facing + 1f));
                if (!candidate.IsInitializedAsAI) cost /= settings.aiHumanFocus;
                if (VesselSilence.IsSilenced(candidate.Vessel.VesselStatus)) cost /= silencedFocus;
                if (cost >= bestCost) continue;
                bestCost = cost;
                best = candidate;
            }
            return best;
        }

        /// <summary>A pilot of another domain with a hull in the world.</summary>
        public static bool IsLiveRival(IPlayer candidate, IPlayer self)
        {
            if (candidate == null || self == null || ReferenceEquals(candidate, self)) return false;
            if (candidate.Domain == self.Domain) return false;   // the flail never strikes a team-mate
            return candidate.Vessel?.Transform != null;
        }

        /// <summary>Where to fly: through the led rival, off by the plan's miss, and on past them.</summary>
        Vector3 RunPoint(Hunter h, Transform self)
        {
            var rivalTf = h.Rival?.Vessel?.Transform;
            if (!rivalTf) return _centre;
            var status = h.Rival.Vessel.VesselStatus;
            float lead = JackstrawSettingsSO.Rung(_settings.aiLeadSeconds, h.Level);
            Vector3 aim = rivalTf.position + h.MissAxis +
                          (status != null ? status.Course * status.Speed * lead : Vector3.zero);
            Vector3 run = aim - self.position;
            return run.sqrMagnitude > 1e-4f ? aim + run.normalized * _settings.aiOvershoot : aim;
        }
    }
}
