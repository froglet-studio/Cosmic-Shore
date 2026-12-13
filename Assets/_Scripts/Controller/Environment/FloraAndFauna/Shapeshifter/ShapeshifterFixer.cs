using System;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The FIX of a shapeshifter: the first thing in the game that calls <see cref="ShapeshifterFauna.TryConvert"/>.
    /// A vessel that stays within <see cref="fixReach"/> of a shapeshifter while it holds the form of a real species
    /// (<see cref="ShapeshifterFauna.ConvertibleTo"/>: at rest, match at least the library's bar) for
    /// <see cref="fixSeconds"/> makes it that species. If the shapeshifter starts a change, or the vessel leaves, the
    /// fix starts again from nothing.
    ///
    /// <para>This is the smallest reading of step 4 of the restoration proposal (Docs/Studios/SHAPESHIFTERS.md
    /// section 6: "At 90% or more the artifact converts it. Before that it does nothing."), with the vessel's presence
    /// standing in for the artifact, which is not designed yet. It is its own component so the trigger can be swapped
    /// (an artifact, a mission step) without touching the shapeshifter: remove it from the prefab's generator and call
    /// <see cref="ShapeshifterFauna.TryConvert"/> from the new trigger instead.</para>
    ///
    /// <para>Runs only where the simulation is owned (as the shapeshifter does). Its progress and the conversion are
    /// raised as events for a meter, an effect or a sound to listen to; this component draws and plays nothing.</para>
    /// </summary>
    [RequireComponent(typeof(ShapeshifterFauna))]
    public class ShapeshifterFixer : MonoBehaviour
    {
        [Header("Fix")]
        [Tooltip("How near (world units, vessel to the shapeshifter's root) a vessel must stay to fix it.")]
        [SerializeField, Min(1f)] float fixReach = 60f;

        [Tooltip("Seconds a vessel must stay within reach, while the shapeshifter holds a species' form, to convert it.")]
        [SerializeField, Min(0.1f)] float fixSeconds = 2.5f;

        [Tooltip("Only a vessel a local player flies (not an AI, not on autopilot) can fix. Off: any vessel can, AIs included.")]
        [SerializeField] bool playersOnly = true;

        [Tooltip("Seconds between looks for a vessel within reach.")]
        [SerializeField, Min(0.02f)] float senseInterval = 0.2f;

        /// <summary>Raised as a fix advances or is lost: the shapeshifter, and how far the fix is (0 to 1).</summary>
        public event Action<ShapeshifterFixer, float> FixProgressed;

        /// <summary>Raised once a fix converts the shapeshifter: the shapeshifter's fixer, and the species it became.</summary>
        public event Action<ShapeshifterFixer, FaunaConfigurationSO> Converted;

        /// <summary>How far the current fix is, 0 to 1 (0 when no vessel holds it in a species' form).</summary>
        public float Progress => _held / fixSeconds;

        /// <summary>The species the current fix will make, or null.</summary>
        public FaunaConfigurationSO FixingTo { get; private set; }

        static readonly Collider[] s_Sense = new Collider[64];

        ShapeshifterFauna _fauna;
        float _held, _nextSense;
        int _form = -1;
        bool _vesselNear;

        void Awake() => _fauna = GetComponent<ShapeshifterFauna>();

        void Update()
        {
            if (!_fauna || !_fauna.IsSimAuthority) return;

            var species = _fauna.ConvertibleTo;
            if (!species || _fauna.Form != _form || species != FixingTo)
            {
                // nothing to fix, or the form moved under the fix: start again
                _form = _fauna.Form;
                FixingTo = species;
                Lose();
                if (!species) return;
            }

            if (Time.time >= _nextSense)
            {
                _nextSense = Time.time + senseInterval;
                _vesselNear = VesselWithinReach();
            }
            if (!_vesselNear)
            {
                Lose();
                return;
            }

            _held += Time.deltaTime;
            FixProgressed?.Invoke(this, Mathf.Clamp01(Progress));
            if (_held < fixSeconds) return;

            var became = FixingTo;
            _held = 0f;
            if (_fauna.TryConvert())
            {
                Converted?.Invoke(this, became);
                enabled = false;    // the shapeshifter is devoured into the species it became
            }
            // otherwise (the species is at its cap in this cell, or the shapeshifter is dying) it is held again from 0
        }

        void Lose()
        {
            if (_held <= 0f) return;
            _held = 0f;
            FixProgressed?.Invoke(this, 0f);
        }

        bool VesselWithinReach()
        {
            int n = Physics.OverlapSphereNonAlloc(transform.position, fixReach, s_Sense, Fauna.VesselSenseMask);
            for (int i = 0; i < n; i++)
            {
                var c = s_Sense[i];
                if (!c || !c.TryGetComponent(out IVesselStatus vessel)) continue;
                if (!playersOnly || IsPlayerFlown(vessel)) return true;
            }
            return false;
        }

        static bool IsPlayerFlown(IVesselStatus vessel)
        {
            if (vessel.Player is not { IsInitializedAsAI: false, IsLocalUser: true }) return false;
            var ai = vessel.AIPilot;
            return !ai || !ai.AutoPilotEnabled;
        }

        void OnDisable() => Lose();
    }
}
