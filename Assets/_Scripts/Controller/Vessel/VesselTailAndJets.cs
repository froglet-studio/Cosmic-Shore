using System.Collections.Generic;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The vessel-level owner of a hull's <b>TAIL</b> and <b>JETS</b> — the sibling of
    /// <see cref="VesselCustomization"/>, which does the same job for the hull's materials.
    /// Full contract: <c>Docs/VESSEL_TAIL_AND_JETS.md</c>.
    ///
    /// Every tail and jet is repainted with the vessel's live domain, exactly as its prism trail
    /// and its hull are. A vessel's tail and jets are identity at range; a hull that flies one
    /// colour and streaks another is a lie about whose it is.
    ///
    /// <b>Scope is the MARKERS, not every TrailRenderer under the vessel.</b> That distinction is
    /// the whole reason <see cref="VesselTail"/> and <see cref="VesselJet"/> exist as components
    /// rather than as a naming convention. A vessel can carry streaks that are not identity at
    /// all — the Swordfish's five <c>RhinoSwordBladeTracer</c>s (VolumeTrails since 2026-12-09, so no
    /// longer TrailRenderers a sweep would find, but the rule stands) are a STATE readout owned by
    /// <c>SwordfishSwordFXController</c>, which drives their colour from the blade's energy and its
    /// impact flash. Sweeping every trail under the vessel repaints those with the domain and
    /// fights the controller for them every frame. Anything that wants the domain says so by
    /// carrying a marker.
    ///
    /// Tails and jets are both drawn on every machine. A jet is TUNED for its own pilot (size,
    /// placement, a short life, all judged against that vessel's own camera) but is not hidden
    /// from anybody — a rival's plumes are how you read their thrust up close.
    ///
    /// <b>Discovery is LIVE, never cached at Awake.</b> A vessel's FX arrive across several frames
    /// — prefab children at Awake, a runtime swap later — so a set captured once would silently
    /// omit whatever showed up afterwards and leave it wearing its prefab colour forever.
    /// Re-discovery costs nothing here because this runs on a domain change and on init, never per
    /// frame.
    /// </summary>
    [DisallowMultipleComponent]
    public class VesselTailAndJets : MonoBehaviour
    {
        [Tooltip("Explicit trail renderers to tint per domain. Leave EMPTY (the standard) and " +
                 "every TrailRenderer under this vessel is discovered live on each domain change " +
                 "— which is what lets a tail or jet added later be tinted with no rewiring.")]
        [SerializeField] List<TrailRenderer> _trails;

        [Tooltip("Hide this vessel's long TAIL from the person flying it; every other player still sees it. For a hull " +
                 "whose camera sits straight behind it with no height, where the tail streams into the lens and no " +
                 "mount keeps it out (the camera trails further back as the hull speeds up).")]
        [SerializeField] bool hideTailFromOwnPilot;

        bool _ownPilotHold;

        /// <summary>
        /// The authored alpha curve per trail, captured the first time each trail is seen. Keyed
        /// per-trail rather than by index because the discovered set can grow; an index-parallel
        /// array silently mis-pairs curves the moment it does.
        /// </summary>
        readonly Dictionary<TrailRenderer, GradientAlphaKey[]> _originalAlphaKeys = new();

        bool _hasColors;
        Color _highlightColor = Color.white;
        Color _coreColor = Color.white;

        static readonly List<TrailRenderer> TrailScratch = new();
        static readonly List<VesselTail> TailScratch = new();
        static readonly List<VesselJet> JetScratch = new();

        /// <summary>Repaint every tail and jet with the vessel's domain colours.</summary>
        public void SetColors(Color highlightColor, Color coreColor)
        {
            _highlightColor = highlightColor;
            _coreColor = coreColor;
            _hasColors = true;
            Apply();
        }

        /// <summary>
        /// Re-apply the last domain colours to the CURRENT set of trails, for FX that appeared
        /// after the vessel's last domain change. No-op before the first <see cref="SetColors"/>.
        /// </summary>
        public void Refresh()
        {
            if (_hasColors) Apply();
        }

        void Apply()
        {
            var trails = ResolveTrails();
            for (int i = 0; i < trails.Count; i++)
            {
                var trail = trails[i];
                if (trail == null) continue;

                if (!_originalAlphaKeys.TryGetValue(trail, out var alphaKeys))
                {
                    alphaKeys = trail.colorGradient.alphaKeys;
                    _originalAlphaKeys[trail] = alphaKeys;
                }

                // Composed by TailGradient, not inline: a vessel is no longer the only thing
                // that wears a tail (the Sparrow's skyburst missile does too), and two
                // transcriptions of one gradient drift the first time either is retuned.
                TailGradient.Apply(trail, _highlightColor, _coreColor, alphaKeys);
            }

            foreach (var plume in GetComponentsInChildren<JetPlume>(true)) plume.SetColors(_highlightColor, _coreColor);

            ApplyOwnPilotHold();
        }

        /// <summary>True when the person at this machine is flying this vessel (not an AI, not a remote player).</summary>
        public static bool IsOwnPilot(IVesselStatus status) =>
            status != null && status.Player != null && !status.IsInitializedAsAI && status.IsLocalUser;

        /// <summary>Runs with the colours, so it follows every spawn, swap and domain change.</summary>
        void ApplyOwnPilotHold()
        {
            if (!hideTailFromOwnPilot) return;

            bool ownPilot = TryGetComponent(out IVesselStatus status) && IsOwnPilot(status);
            if (ownPilot == _ownPilotHold) return;

            if (ownPilot) _ownPilotHold = HideTails();
            else
            {
                ShowTails();
                _ownPilotHold = false;
            }
        }

        // ───────────────────────── a scoped tail hold ─────────────────────────

        /// <summary>
        /// Renderers THIS hold switched off, so the release restores exactly those and never
        /// re-shows one something else had already hidden.
        /// </summary>
        readonly List<TrailRenderer> _heldTails = new();

        /// <summary>True while <see cref="HideTails"/> is holding this vessel's tails dark.</summary>
        public bool TailsHidden => _heldTails.Count > 0;

        /// <summary>
        /// Hide this vessel's <b>TAIL</b> for as long as the caller holds it — the long identity
        /// streak tuned for other players to find you across a cell. The screenshot director takes
        /// this for one hand-stepped render on the hulls closest to its lens, where a ribbon sized
        /// to be read from an arena away crosses the whole frame.
        ///
        /// <para><b>Tails only, deliberately not jets.</b> A jet is a readout of an ENGINE, judged
        /// against a vessel at close range, which is exactly the range this hold applies at — so
        /// hiding one would remove the thing that reads correctly and keep the thing that does not.
        /// The prism TRAIL is not reachable from here at all and must never be: it is conserved
        /// mass, and mass is never hidden (CLAUDE.md ▸ Mass is conserved).</para>
        ///
        /// <para><b>Scoped to the MARKERS</b>, like every other operation on this class — never a
        /// sweep of the <c>TrailRenderer</c>s under the vessel, which would take the Rhino's five
        /// blade tracers with it (they are a state readout owned by <c>SwordfishSwordFXController</c>).</para>
        ///
        /// <para>It hides by <see cref="Renderer.forceRenderingOff"/> rather than by disabling the
        /// component, because a disabled <c>TrailRenderer</c> stops RECORDING as well as drawing —
        /// so the ribbon would bridge the gap with a straight segment on release, a visible artefact
        /// left behind by a hold that is supposed to leave nothing. Forcing rendering off leaves the
        /// simulation running untouched, which is the whole point for a one-frame hold.</para>
        ///
        /// <para>Returns whether this call placed the hold, so a caller lifts only what it took.</para>
        /// </summary>
        public bool HideTails()
        {
            if (_heldTails.Count > 0) return false;

            TailScratch.Clear();
            GetComponentsInChildren(true, TailScratch);
            for (int i = 0; i < TailScratch.Count; i++)
            {
                CollectScratch.Clear();
                TailScratch[i].GetComponentsInChildren(true, CollectScratch);
                for (int j = 0; j < CollectScratch.Count; j++)
                {
                    var trail = CollectScratch[j];
                    if (trail == null || trail.forceRenderingOff) continue;
                    trail.forceRenderingOff = true;
                    _heldTails.Add(trail);
                }
            }

            return _heldTails.Count > 0;
        }

        /// <summary>Release a <see cref="HideTails"/>. Unconditional and idempotent.</summary>
        public void ShowTails()
        {
            for (int i = 0; i < _heldTails.Count; i++)
                if (_heldTails[i] != null) _heldTails[i].forceRenderingOff = false;
            _heldTails.Clear();
        }

        /// <summary>
        /// Authored list wins; otherwise collect the trails under this vessel's TAIL and JET
        /// markers — never every TrailRenderer under the vessel, see the class doc. Inactive
        /// objects are included so FX a mode or an ability has switched off are already the right
        /// colour when they come back. The shared scratch lists keep the allocation at zero.
        /// </summary>
        List<TrailRenderer> ResolveTrails()
        {
            if (_trails is { Count: > 0 }) return _trails;

            TrailScratch.Clear();
            TailScratch.Clear();
            JetScratch.Clear();
            GetComponentsInChildren(true, TailScratch);
            GetComponentsInChildren(true, JetScratch);
            for (int i = 0; i < TailScratch.Count; i++) Collect(TailScratch[i]);
            for (int i = 0; i < JetScratch.Count; i++) Collect(JetScratch[i]);
            return TrailScratch;
        }

        static readonly List<TrailRenderer> CollectScratch = new();

        static void Collect(Component marker)
        {
            CollectScratch.Clear();
            marker.GetComponentsInChildren(true, CollectScratch);
            TrailScratch.AddRange(CollectScratch);
        }
    }
}
