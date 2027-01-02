using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The Stoat's HUD readouts. The row order IS the element map:
    /// <b>Neck Bite (charge) · Heavy Hole (mass) · Catch Orbit (space) · Timed Slingshot (time)</b>.
    ///
    /// <para>One gauge per card, each answering the one question its element poses (the gauge fields keep older names):</para>
    /// <list type="number">
    /// <item><b>Neck Bite</b> (charge; <c>rippleGauge</c>) — the latch's cooldown: full when LT will jump, refilling after
    /// a bite. The card's lock ring lights while a prey is in the ring.</item>
    /// <item><b>Heavy Hole</b> (mass; <c>modeGauge</c>) — how near the fullest placed hole is to leaving its stone
    /// (<c>StoatSlingExecutor.MassGauge01</c>).</item>
    /// <item><b>Accretion</b> (space) — how many rival prisms a hole has stolen toward its cap (Space 5); empty
    /// without the upgrade.</item>
    /// <item><b>Time</b> — while the swing turns the hull, how far through the turn it is, in the pilot's domain colour.</item>
    /// </list>
    /// The four cards are drawn in parts (<c>Tools/Build/icon_kit/specs/stoat.py</c>) that <c>RefreshParts</c> paints:
    /// redrawn for the Neck Bite on 2026-12-27 and for the placed hole (Heavy Hole, Catch Orbit, Timed Slingshot) on
    /// 2026-12-28. The part fields keep the orbit-only kit's names so no prefab reference moves. The Mass card's
    /// mode-icon swap below lands on a transparent holder.
    /// Colour here is a GAUGE channel; the upgrade lives on the lockup's card, so this view only re-anchors its
    /// captured rest scales in <see cref="SetAbilityUpgraded"/> (<c>SquirrelVesselHUDView</c> is the reference).
    /// </summary>
    public class StoatHUDView : VesselHUDView
    {
        [Header("Gauges (one filled Image per card; the lockup re-homes and masks each to its plate)")]
        [Tooltip("Charge card: the Neck Bite's cooldown, full when LT will jump. The field keeps the ripple's name.")]
        [SerializeField] Image rippleGauge;
        [Tooltip("Mass card: how near the fullest placed hole is to leaving its stone. The field keeps the mode switch's name.")]
        [SerializeField] Image modeGauge;
        [Tooltip("Space card: Space-5 Accretion, how many rival prisms a hole has stolen toward its cap.")]
        [SerializeField] Image accretionGauge;
        [Tooltip("Time card: how far through the turn the swing is, while it swings you.")]
        [SerializeField] Image timeGauge;

        [Header("Colours")]
        [Tooltip("Every gauge's resting colour.")]
        [SerializeField] Color gaugeColor = new(0.59f, 0.65f, 0.76f, 1f);
        [Tooltip("The Time card inside the slingshot's window until the domain resolves; then the pilot's domain. It was " +
                 "the pathfinder's CTA lime until 2026-11-07: the lime is never a card's \"on\" colour.")]
        [SerializeField] Color readyColor = Color.white;
        [Tooltip("How fast a gauge eases to its colour (1/s, exponential, unscaled time).")]
        [SerializeField, Min(0f)] float colorBlendRate = 15f;

        [Header("Mode icons (the Mass card's icon follows the mode; empty = the card keeps its authored icon)")]
        [Tooltip("Mass mode: the field trajectory (removed from the kit 2026-11-02; kept for when a mode returns).")]
        [SerializeField] Sprite massModeIcon;
        [Tooltip("Time mode: the catch sling - the orbit. The Stoat's only mode since 2026-11-02.")]
        [SerializeField] Sprite timeModeIcon;

        [Header("Ability parts (icon kit: Tools/Build/icon_kit/specs/stoat.py)")]
        [Tooltip("Charge card (Neck Bite): the Stoat lunging onto its prey (domain).")]
        [SerializeField] Image rippleStoatIcon;
        [Tooltip("Charge card: the retired hole pair. Never drawn since the Neck Bite (2026-12-10).")]
        [SerializeField] Image ripplePairIcon;
        [Tooltip("Charge card (Neck Bite): the lock ring (white; faint with nothing in the ring, bright on a lock).")]
        [SerializeField] Image rippleRingsIcon;
        [Tooltip("Charge card (Neck Bite): the prey (danger).")]
        [SerializeField] Image rippleFaunaIcon;
        [Tooltip("Charge card, Big Game (Charge 5): the school the ring holds (danger).")]
        [SerializeField] Image rippleSiphonIcon;
        [Tooltip("Mass card (Heavy Hole): the stone a dead hole leaves (domain).")]
        [SerializeField] Image launchStoatIcon;
        [Tooltip("Mass card (Heavy Hole): the black hole (white; faint with no hole up).")]
        [SerializeField] Image launchKickIcon;
        [Tooltip("Mass card (Heavy Hole): rival prisms falling in (danger; faint with no hole up).")]
        [SerializeField] Image launchWakeIcon;
        [Tooltip("Mass card, Neutron Star (Mass 5): the stone's thick shell (white).")]
        [SerializeField] Image launchShieldIcon;
        [Tooltip("Space card (Catch Orbit): the Stoat on the swing (domain).")]
        [SerializeField] Image orbitStoatIcon;
        [Tooltip("Space card (Catch Orbit): the placed hole (white; only while a hole is up).")]
        [SerializeField] Image orbitAttractorIcon;
        [Tooltip("Space card (Catch Orbit): the reticle (white; only with no hole up).")]
        [SerializeField] Image orbitRepulsorIcon;
        [Tooltip("Space card (Catch Orbit): the half circle the hole swings you through (white; bright while it does).")]
        [SerializeField] Image orbitRingIcon;
        [Tooltip("Space card, Accretion (Space 5): a rival prism's far half (danger).")]
        [SerializeField] Image orbitPreyIcon;
        [Tooltip("Space card, Accretion (Space 5): the prism's near half, already yours (domain).")]
        [SerializeField] Image orbitPullIcon;
        [Tooltip("Time card (Timed Slingshot): the hole (white; faint with no hole up).")]
        [SerializeField] Image slingAttractorIcon;
        [Tooltip("Time card (Timed Slingshot): the swing's arc (white; only while it swings you).")]
        [SerializeField] Image slingOrbitIcon;
        [Tooltip("Time card: the retired 90-degree window. Never drawn: the swing has no window.")]
        [SerializeField] Image slingWindowIcon;
        [Tooltip("Time card (Timed Slingshot): the Stoat on the swing (domain).")]
        [SerializeField] Image slingStoatOrbitIcon;
        [Tooltip("Time card (Timed Slingshot): the Stoat thrown off the hole (domain).")]
        [SerializeField] Image slingStoatGoneIcon;
        [Tooltip("Time card (Timed Slingshot): the throw, one bar (white; just let go).")]
        [SerializeField] Image slingSpeedIcon;
        [Tooltip("Time card, Chain (Time 5): a second ring linked to the hole (white). The field keeps Foresight's name.")]
        [SerializeField] Image slingForesightIcon;
        [Tooltip("Rival colour on the parts (the fleet danger orange).")]
        [SerializeField] Color dangerColor = new(1f, 0.3294f, 0.1020f, 1f);
        [Tooltip("Alpha of a part that is there but not in play.")]
        [SerializeField, Range(0f, 1f)] float idlePartAlpha = 0.35f;

        Color _domain = Color.white;
        bool _pairHeld;
        bool _orbiting;
        bool _inWindow;
        bool _launched;

        StoatModeExecutor.Mode? _shownMode;
        Sprite _authoredModeIcon;   // the card's own icon, shown for a mode whose slot is empty

        /// <summary>Seat every readout at rest. Idempotent: it re-runs on a vessel swap.</summary>
        public override void Initialize()
        {
            Seat(rippleGauge, 0f);
            Seat(modeGauge, 0f);
            Seat(accretionGauge, 0f);
            Seat(timeGauge, 0f);
            _shownMode = null;
            SetModeIcon(StoatModeExecutor.Mode.Time);
            _pairHeld = _orbiting = _inWindow = _launched = false;
            RefreshParts();
        }

        /// <summary>The pilot's domain colour (alpha 0 = keep the last); every Stoat on the cards wears it.</summary>
        public void SetDomainColor(Color domain)
        {
            if (domain.a <= 0f || domain == _domain) return;
            _domain = domain;
            readyColor = domain;
            RefreshParts();
        }

        /// <summary>The swing's live state: a hole is up (<paramref name="pairHeld"/>), it is swinging the hull, the same
        /// again (the swing has no window, so <paramref name="inWindow"/> follows <paramref name="orbiting"/>), just let go.</summary>
        public void SetOrbitState(bool pairHeld, bool orbiting, bool inWindow, bool launched)
        {
            if (pairHeld == _pairHeld && orbiting == _orbiting && inWindow == _inWindow && launched == _launched) return;
            _pairHeld = pairHeld;
            _orbiting = orbiting;
            _inWindow = inWindow;
            _launched = launched;
            RefreshParts();
        }

        /// <summary>The neck latch's live state (Charge card): a prey is in the ring, so LT has something to jump to.</summary>
        public void SetLatchState(bool locked)
        {
            if (locked == _latchLocked) return;
            _latchLocked = locked;
            RefreshParts();
        }

        // A colour set worn while the cards show repaints their parts (ColorTrace).
        void OnEnable()
        {
            ColorTrace.Changed += RefreshParts;
            RefreshParts();
        }

        void OnDisable() => ColorTrace.Changed -= RefreshParts;

        bool _latchLocked;

        void RefreshParts()
        {
            float held = _pairHeld ? 1f : idlePartAlpha;
            var danger = ColorTrace.Retrace(ColorTrace.Ui, dangerColor);
            Paint(rippleStoatIcon, _domain, 1f);
            // The Charge card is the neck latch since 2026-12-10: the Stoat, its prey, and the rings as the lock ring
            // (bright while a prey is locked). The hole pair is the retired ripple's and is not drawn.
            Paint(ripplePairIcon, Color.white, 0f);
            Paint(rippleRingsIcon, Color.white, _latchLocked ? 1f : idlePartAlpha);
            Paint(rippleFaunaIcon, danger, 1f);
            Paint(rippleSiphonIcon, danger, IsAbilityUpgraded(Element.Charge) ? 1f : 0f);

            // The Mass, Space and Time cards were redrawn for the placed hole on 2026-12-28 (icon kit, specs/stoat.py).
            // The fields keep the orbit-only kit's names so no prefab reference moves; each line says what it paints now.
            bool holeUp = _pairHeld;
            float hole = holeUp ? 1f : idlePartAlpha;

            // Mass, Heavy Hole: rival prisms fall into the hole, which leaves a stone of your domain.
            Paint(launchStoatIcon, _domain, 1f);                                              // the stone
            Paint(launchKickIcon, Color.white, hole);                                         // the black hole
            Paint(launchWakeIcon, danger, hole);                                              // rival prisms falling in
            Paint(launchShieldIcon, Color.white, IsAbilityUpgraded(Element.Mass) ? 1f : 0f);  // Neutron Star's shell

            // Space, Catch Orbit: the reticle until a hole is placed, then the hole swinging the Stoat round it.
            bool accretion = IsAbilityUpgraded(Element.Space);
            Paint(orbitStoatIcon, _domain, 1f);
            Paint(orbitAttractorIcon, Color.white, holeUp ? 1f : 0f);                         // the placed hole
            Paint(orbitRepulsorIcon, Color.white, holeUp ? 0f : 1f);                          // the reticle
            Paint(orbitRingIcon, Color.white, _orbiting ? 1f : idlePartAlpha);                // the half circle
            Paint(orbitPreyIcon, danger, accretion ? 1f : 0f);                                // a rival prism's far half
            Paint(orbitPullIcon, _domain, accretion ? 1f : 0f);                               // its near half, already yours

            // Time, Timed Slingshot: the Stoat thrown off its hole; on the swing it rides a short arc at the hole.
            Paint(slingAttractorIcon, Color.white, hole);
            Paint(slingOrbitIcon, Color.white, _orbiting ? 1f : 0f);
            Paint(slingWindowIcon, Color.white, 0f);                                          // the swing has no window
            Paint(slingStoatOrbitIcon, _domain, _orbiting ? 1f : 0f);
            Paint(slingStoatGoneIcon, _domain, _orbiting ? 0f : 1f);
            Paint(slingSpeedIcon, Color.white, !_orbiting && _launched ? 1f : 0f);
            Paint(slingForesightIcon, Color.white, IsAbilityUpgraded(Element.Time) ? 1f : 0f); // Chain's linked ring
        }

        static void Paint(Image part, Color color, float alpha)
        {
            if (!part) return;
            var c = new Color(color.r, color.g, color.b, color.a * alpha);
            if (part.color != c) part.color = c;
        }

        void Seat(Image gauge, float fill)
        {
            if (!gauge) return;
            gauge.fillAmount = fill;
            gauge.color = ColorTrace.Retrace(ColorTrace.Ui, gaugeColor);
        }

        public void SetRipple(float charge01) => Push(rippleGauge, charge01, false);
        public void SetMode(float massMode01) => Push(modeGauge, massMode01, false);

        /// <summary>The Mass card's icon for <paramref name="mode"/>; a no-op while the mode is unchanged.</summary>
        public void SetModeIcon(StoatModeExecutor.Mode mode)
        {
            if (_shownMode == mode) return;
            var sprite = mode switch
            {
                StoatModeExecutor.Mode.Time => timeModeIcon,
                _ => massModeIcon,
            };
            if (!TryGetAbilityIcon(Element.Mass, out var icon) || !icon) return;
            if (!_authoredModeIcon) _authoredModeIcon = icon.sprite;
            icon.sprite = sprite ? sprite : _authoredModeIcon;
            _shownMode = mode;
        }
        public void SetAccretion(float accretion01) => Push(accretionGauge, accretion01, false);
        /// <summary>The Time card: <paramref name="fill01"/>, in the ready colour while <paramref name="ready"/>.</summary>
        public void SetTime(float fill01, bool ready) => Push(timeGauge, fill01, ready);

        void Push(Image gauge, float fill01, bool ready)
        {
            if (!gauge) return;
            gauge.fillAmount = Mathf.Clamp01(fill01);
            float k = 1f - Mathf.Exp(-colorBlendRate * Time.unscaledDeltaTime);
            gauge.color = Color.Lerp(gauge.color, ready ? readyColor : ColorTrace.Retrace(ColorTrace.Ui, gaugeColor), k);
        }

        /// <summary>
        /// Re-anchor every gauge's rest scale after the base's upgrade handling, or the next gauge write settles it back
        /// to the pre-upgrade scale and wipes the lockup's persistent bump (vessel contract rule 9).
        /// </summary>
        public override void SetAbilityUpgraded(Element element, bool upgraded)
        {
            base.SetAbilityUpgraded(element, upgraded);
            RefreshParts();
            var gauge = element switch
            {
                Element.Charge => rippleGauge,
                Element.Mass => modeGauge,
                Element.Space => accretionGauge,
                Element.Time => timeGauge,
                _ => null,
            };
            if (gauge) gauge.transform.localScale = AbilityIconRestScale(element);
        }
    }
}
