using System;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The FIX of a shapeshifter: the thing in the game that calls <see cref="ShapeshifterFauna.TryConvert"/>
    /// (Garrett, 2026-12-13: "make a conversion in game artifact now so that conversion is not a stub").
    /// A vessel that carries the FIXING ARTIFACT (<see cref="artifactId"/>, a loose <see cref="ArtifactPickup"/> taken
    /// with RB) and stays within <see cref="fixReach"/> of a shapeshifter while it holds the form of a real species
    /// (<see cref="ShapeshifterFauna.IsConvertible"/>: at rest, match at least the library's bar) for
    /// <see cref="fixSeconds"/> makes it that species. If the shapeshifter starts a change, or the vessel leaves, the
    /// fix starts again from nothing.
    ///
    /// <para>Step 4 of the restoration proposal (Docs/Studios/SHAPESHIFTERS.md section 6: "At 90% or more the
    /// artifact converts it. Before that it does nothing."). The artifact is the payload system's own loose artifact,
    /// so taking, carrying, dropping (RB away from an Ark) and losing it with a dead vessel are that system's rules.
    /// While none of this id is loose or carried, the first shapeshifter to look spills one where it swims, so every
    /// cell with shapeshifters has exactly one. An empty <see cref="artifactId"/> fixes on presence alone.</para>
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

        [Tooltip("Only a vessel a local player flies (not an AI, not on autopilot) can fix. Off (shipped; Garrett, 2026-12-13: " +
                 "\"any vessel can use the artifact on any shapeshifter\"): any vessel carrying the artifact fixes.")]
        [SerializeField] bool playersOnly;

        [Tooltip("The loose artifact a vessel must carry to fix (an ArtifactPickup id; one is spilled where the " +
                 "shapeshifters swim when none exists). Empty: any vessel within reach fixes, no artifact needed.")]
        [SerializeField] string artifactId = "shapeshifter-fix";

        [Tooltip("Seconds between looks for a vessel within reach.")]
        [SerializeField, Min(0.02f)] float senseInterval = 0.2f;

        /// <summary>Raised as a fix advances or is lost: the shapeshifter, and how far the fix is (0 to 1).</summary>
        public event Action<ShapeshifterFixer, float> FixProgressed;

        /// <summary>Raised once a fix converts the shapeshifter: the shapeshifter's fixer, and the species it became.</summary>
        public event Action<ShapeshifterFixer, FaunaConfigurationSO> Converted;

        /// <summary>How far the current fix is, 0 to 1 (0 when no vessel holds it in a species' form).</summary>
        public float Progress => _held / fixSeconds;

        /// <summary>The species the current fix will make, or null. Reading it loads that species
        /// (<see cref="ShapeshifterFauna.ConvertibleTo"/>): read it for a fix under way, not every frame.</summary>
        public FaunaConfigurationSO FixingTo => _fixable && _fauna ? _fauna.ConvertibleTo : null;

        static readonly Collider[] s_Sense = new Collider[64];

        ShapeshifterFauna _fauna;
        float _held, _nextSense;
        int _form = -1;
        Element _element;
        bool _fixable, _vesselNear;

        void Awake() => _fauna = GetComponent<ShapeshifterFauna>();

        void Update()
        {
            if (!_fauna || !_fauna.IsSimAuthority) return;

            // every shapeshifter asks this every frame, so it must not load the species (IsConvertible does not)
            bool fixable = _fauna.IsConvertible;
            if (!fixable || !_fixable || _fauna.Form != _form || _fauna.Element != _element)
            {
                // nothing to fix, or the form or element moved under the fix: start again
                _form = _fauna.Form;
                _element = _fauna.Element;
                _fixable = fixable;
                Lose();
                if (!fixable) return;
            }

            if (Time.time >= _nextSense)
            {
                _nextSense = Time.time + senseInterval;
                EnsureArtifact();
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

            var became = FixingTo;    // the one species this fix makes is loaded here, once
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
                if (playersOnly && !IsPlayerFlown(vessel)) continue;
                if (NeedsArtifact && !CarriesArtifact(c)) continue;
                return true;
            }
            return false;
        }

        bool NeedsArtifact => !string.IsNullOrEmpty(artifactId);

        bool CarriesArtifact(Collider c)
        {
            var carrier = c.GetComponentInParent<PayloadCarrier>();
            return carrier && carrier.Artifact && carrier.Artifact.ArtifactId == artifactId;
        }

        /// <summary>Spill the fixing artifact where this shapeshifter swims when none of its id stands, loose or carried.</summary>
        void EnsureArtifact()
        {
            if (!NeedsArtifact) return;
            var standing = ArtifactPickup.Loose;
            for (int i = 0; i < standing.Count; i++)
                if (standing[i] && standing[i].ArtifactId == artifactId) return;
            ArtifactPickup.Spill(artifactId, transform.position);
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
