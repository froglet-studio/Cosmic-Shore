using UnityEngine;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.Utility;
using Reflex.Attributes;

namespace CosmicShore.UI
{
    /// <summary>
    /// The Rhino's HUD since the 2026-12-14 rework (rw-rhino-ubcxqh, <c>R_VesselActions/RHINO_REWORK.md</c>): pushes the
    /// kit's state onto the fleet's four ability cards and draws the throttle bar (<see cref="RhinoThrottleBar"/>).
    ///
    /// <para><b>TIME card - Rush.</b> The gauge counts the cooldown back (full = ready), the card lights while a rush runs
    /// and flashes on every rush and on every Slingshot fling. With the level-5 <b>Invulnerable</b> live its picture
    /// changes while the ward holds (<see cref="RhinoVesselHUDView.SetMomentum"/>: the ward comes up, the danger prism
    /// glances away).</para>
    ///
    /// <para><b>CHARGE card - Energize Prisms.</b> Lit while a wave is bursting or waiting to burst, or a Stampede runs;
    /// flashes when a Stampede starts. <b>MASS card - Braker Maker.</b> Lit while the hull is slowing, its gauge the
    /// slowing. <b>SPACE</b> (Plow) is a single picture with its level-5 swap; the base view handles it.</para>
    ///
    /// <para>Polled rather than event-driven, deliberately: every value is a read of state the hull's
    /// components already own, so there is no subscription to leak or double across a re-initialise.
    /// Each push is change-detected, so a steady card costs a compare per frame.</para>
    /// </summary>
    public sealed class RhinoHUDController : VesselHUDController
    {
        [Header("View")]
        [SerializeField] private RhinoVesselHUDView view;

        [Header("Throttle bar")]
        [Tooltip("The bar's size in canvas units (width, height).")]
        [SerializeField] private Vector2 throttleBarSize = new(18f, 240f);
        [Tooltip("The bar's offset from the middle of the HUD's right edge, canvas units (negative x moves it in; negative " +
                 "y moves it down, below the toasts).")]
        [SerializeField] private Vector2 throttleBarOffset = new(-28f, -60f);
        [Tooltip("The bar's ground opacity (its colour is the identity black).")]
        [SerializeField, Range(0f, 1f)] private float throttleBarGroundAlpha = 0.35f;
        [Tooltip("The throttle marker's height, canvas units.")]
        [SerializeField, Min(1f)] private float throttleMarkerHeight = 4f;

        // The palette, for the Time card's hull and the bar's fill (the pilot's domain colour). Injected, as the Sparrow's.
        [Inject] GameDataSO _gameData;

        IVesselStatus _vesselStatus;
        RhinoVesselTransformer _rhino;
        RhinoRushExecutor _rush;
        RhinoEnergizeExecutor _energize;
        VesselTimedElementalWard _ward;
        RhinoSlingshot _slingshot;
        RhinoThrottleBar _bar;

        bool _chargeLit;
        bool _stampede;
        bool _massLit;
        float _massGauge = -1f;
        bool _timeLit;
        bool _warded;
        Color _timeHullColor;
        float _timeGauge = -1f;

        bool IsHudAllowed => _vesselStatus is { IsInitializedAsAI: false, IsLocalUser: true };

        public override void Initialize(IVesselStatus vesselStatus)
        {
            base.Initialize(vesselStatus);
            _vesselStatus = vesselStatus;

            if (!view)
                view = View as RhinoVesselHUDView;

            var root = vesselStatus?.ShipTransform;
            _rhino = vesselStatus?.VesselTransformer as RhinoVesselTransformer;
            var execs = vesselStatus?.ActionHandler ? vesselStatus.ActionHandler.Executors : null;
            _energize = execs ? execs.Get<RhinoEnergizeExecutor>() : null;
            _ward = root ? root.GetComponentInChildren<VesselTimedElementalWard>(true) : null;

            if (_rush) _rush.Rushed -= OnRushed;
            _rush = execs ? execs.Get<RhinoRushExecutor>() : null;
            if (_rush) _rush.Rushed += OnRushed;

            if (_slingshot) _slingshot.Flung -= OnSlingshot;
            _slingshot = root ? root.GetComponentInChildren<RhinoSlingshot>(true) : null;
            if (_slingshot) _slingshot.Flung += OnSlingshot;

            // A re-initialise (menu vessel swap, pilot swap) starts the cards from a known state so
            // the change detection below pushes everything once.
            _chargeLit = false;
            _stampede = false;
            _massLit = false;
            _massGauge = -1f;
            _timeLit = false;
            _warded = false;
            _timeHullColor = default;
            _timeGauge = -1f;
            if (!view) return;

            if (!_bar && view.transform is RectTransform hudRoot)
                _bar = RhinoThrottleBar.Create(hudRoot, throttleBarSize, throttleBarOffset, throttleBarGroundAlpha,
                    throttleMarkerHeight);
            if (_bar) _bar.Bind(IsHudAllowed ? _rhino : null);

            view.SetAbilityPressed(Element.Charge, false);
            view.SetAbilityPressed(Element.Mass, false);
            view.SetAbilityPressed(Element.Time, false);
            view.SetMomentum(false, ResolveDomainSignalColor());
        }

        void OnRushed()
        {
            if (view && IsHudAllowed) view.PlayAbilityFlash(Element.Time);
        }

        void OnSlingshot(float kick)
        {
            if (view && IsHudAllowed) view.PlayAbilityFlash(Element.Time);
        }

        void Update()
        {
            if (!view || !IsHudAllowed) return;

            var domainColor = ResolveDomainSignalColor();
            if (_bar) _bar.Push(domainColor);

            // Time: Rush.
            bool timeLit = _rhino && _rhino.IsRushing;
            if (timeLit != _timeLit)
            {
                _timeLit = timeLit;
                view.SetAbilityPressed(Element.Time, timeLit);
            }
            float ready01 = _rush ? 1f - _rush.Cooldown01 : 1f;
            if (!Mathf.Approximately(ready01, _timeGauge) && view.TryGetAbilityGauge(Element.Time, out var timeGauge))
            {
                _timeGauge = ready01;
                timeGauge.fillAmount = ready01;
            }

            bool warded = _ward && _ward.IsActive;
            if (warded != _warded || domainColor != _timeHullColor)
            {
                _timeHullColor = domainColor;
                view.SetMomentum(warded, domainColor);
            }
            _warded = warded;

            // Charge: Energize Prisms.
            bool stampede = RhinoStampede.IsActive(_vesselStatus);
            if (stampede && !_stampede) view.PlayAbilityFlash(Element.Charge);
            _stampede = stampede;
            bool chargeLit = stampede || (_energize && _energize.ActiveWaves > 0);
            if (chargeLit != _chargeLit)
            {
                _chargeLit = chargeLit;
                view.SetAbilityPressed(Element.Charge, chargeLit);
            }

            // Mass: Braker Maker.
            float slowing = _rhino ? _rhino.Slowing01 : 0f;
            bool massLit = slowing > 0.05f;
            if (massLit != _massLit)
            {
                _massLit = massLit;
                view.SetAbilityPressed(Element.Mass, massLit);
            }
            if (Mathf.Abs(slowing - _massGauge) > 0.02f && view.TryGetAbilityGauge(Element.Mass, out var massGauge))
            {
                _massGauge = slowing;
                massGauge.fillAmount = slowing;
            }
        }

        // The pilot's domain colour (the domain can change mid-match); white until the palette resolves.
        Color ResolveDomainSignalColor()
        {
            var colorSet = _gameData?.ThemeManagerData?.ColorSet;
            if (colorSet == null || _vesselStatus == null) return Color.white;
            return colorSet.GetDomainSignalColor(_vesselStatus.Domain);
        }
    }
}
