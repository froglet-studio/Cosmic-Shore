using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The live hangar on the Ark's Squads seats (Round 3 A, Shombith 2026-11-29: "it has no animation kinda plain and
    /// dull, vessels should animate or use abilities"). The squad's three hulls hover over their pads, bank and take
    /// turns firing their own abilities (a ring in the squad's domain colour and the ability's HUD icon and name). A
    /// squad opened drops its hulls onto the pads; switching squads launches the old three off to the right first; a
    /// pressed hull lifts before its picker opens. Driven by <see cref="ArkSquadsScreen"/> on unscaled time (the menu
    /// is paused on every screen but Home).
    /// </summary>
    public sealed class ArkHangarMotion
    {
        [System.Serializable]
        public sealed class Tuning
        {
            [Tooltip("How far a hull rises and sinks while it hovers, in screen units of the 1920 x 1080 board.")]
            [Min(0f)] public float bobPixels = 12f;
            [Tooltip("Seconds for one hover up and down.")]
            [Min(0.2f)] public float bobSeconds = 3.2f;
            [Tooltip("How far a hull banks either way while it hovers, in degrees.")]
            [Min(0f)] public float bankDegrees = 4f;
            [Tooltip("Seconds between two hulls' abilities (they take turns, leader first).")]
            [Min(0.3f)] public float burstEverySeconds = 1.5f;
            [Tooltip("Seconds one ability's ring and icon last.")]
            [Min(0.2f)] public float burstSeconds = 1.2f;
            [Tooltip("How wide an ability's ring grows, in screen units.")]
            [Min(10f)] public float burstPixels = 260f;
            [Tooltip("Seconds for a squad's hulls to drop onto their pads (each hull a little after the one before).")]
            [Min(0.1f)] public float enterSeconds = 0.6f;
            [Tooltip("Seconds between two hulls landing.")]
            [Min(0f)] public float enterStagger = 0.12f;
            [Tooltip("Seconds for the old squad to launch off to the right before the next squad drops in.")]
            [Min(0.1f)] public float launchSeconds = 0.35f;
            [Tooltip("Seconds a pressed hull lifts before its picker opens.")]
            [Min(0f)] public float liftSeconds = 0.2f;
        }

        static readonly Element[] Elements = { Element.Mass, Element.Charge, Element.Space, Element.Time };

        sealed class Pad
        {
            public RectTransform Hull;
            public RawImage[] Pictures;
            public Vector2 Home;
            public RectTransform Burst;
            public VoyageRing Ring;
            public Image Icon;
            public TMP_Text Name;
            public readonly Sprite[] Icons = new Sprite[Elements.Length];
            public readonly string[] Names = new string[Elements.Length];
            public VesselClassType For = VesselClassType.Any;
            public RawImage Picture, Domain;
            public ArkSquadFlipbooksSO.Entry Flip;
            public int Clip = -1;          // the first frame of the element clip playing, or -1 for the idle loop
            public float ClipAt;
            public int Next;
            public float BurstAt = -1f;
            public float Phase;
        }

        readonly Tuning _t;
        readonly VesselPrefabContainer _prefabs;
        readonly ArkSquadFlipbooksSO _books;
        readonly Pad[] _pads;
        Color _color = Color.white;
        float _enterAt = -1f, _launchAt = -1f, _liftAt = -1f, _nextBurst;
        int _lift = -1, _burstSeat;
        System.Action _afterLaunch, _afterLift;

        public ArkHangarMotion(Tuning tuning, VesselPrefabContainer prefabs, ArkSquadFlipbooksSO books, int seats)
        {
            _t = tuning ?? new Tuning();
            _prefabs = prefabs;
            _books = books;
            _pads = new Pad[seats];
        }

        /// <summary>Seat <paramref name="seat"/>'s hull node and the burst it fires, centred on the hull.</summary>
        public void AddSeat(int seat, RectTransform hull, VoyageKit kit)
        {
            // Turn and lift about the hull's middle, not its corner.
            var size = hull.rect.size == Vector2.zero ? hull.sizeDelta : hull.rect.size;
            var corner = hull.anchoredPosition;
            hull.pivot = new Vector2(0.5f, 0.5f);
            hull.anchoredPosition = corner + new Vector2(size.x * 0.5f, -size.y * 0.5f);
            var burst = VoyageKit.Node("Ability", hull.parent);
            burst.SetSiblingIndex(hull.GetSiblingIndex());   // behind the hull
            burst.anchorMin = burst.anchorMax = new Vector2(0f, 1f);
            burst.pivot = new Vector2(0.5f, 0.5f);
            burst.sizeDelta = Vector2.zero;
            var ringRt = VoyageKit.Node("Ring", burst);
            ringRt.sizeDelta = new Vector2(100f, 100f);
            var ring = ringRt.gameObject.AddComponent<VoyageRing>();
            ring.raycastTarget = false;
            ring.Width = 4f;
            var iconRt = VoyageKit.Node("Icon", hull.parent);   // over the hull
            iconRt.anchorMin = iconRt.anchorMax = new Vector2(0f, 1f);
            iconRt.pivot = new Vector2(0.5f, 0.5f);
            iconRt.sizeDelta = new Vector2(56f, 56f);
            var icon = iconRt.gameObject.AddComponent<Image>();
            icon.raycastTarget = false;
            icon.preserveAspect = true;
            var name = kit.Label(iconRt, 13, kit.Light, TextAlignmentOptions.Center);
            var nameRt = name.rectTransform;
            nameRt.anchorMin = nameRt.anchorMax = new Vector2(0.5f, 0f);
            nameRt.pivot = new Vector2(0.5f, 1f);
            nameRt.sizeDelta = new Vector2(260f, 20f);
            nameRt.anchoredPosition = new Vector2(0f, -4f);
            // The hull's picture, and over it the domain layer of its flipbook (tinted with the squad's domain colour).
            var picture = hull.GetComponentInChildren<RawImage>(true);
            RawImage domainLayer = null;
            if (picture)
            {
                var domainRt = VoyageKit.Node("Domain", picture.transform);
                VoyageKit.Stretch(domainRt);
                domainLayer = domainRt.gameObject.AddComponent<RawImage>();
                domainLayer.raycastTarget = false;
                domainLayer.enabled = false;
            }
            _pads[seat] = new Pad
            {
                Hull = hull, Pictures = hull.GetComponentsInChildren<RawImage>(true), Home = hull.anchoredPosition, Burst = burst, Ring = ring, Icon = icon, Name = name,
                Phase = seat * 1.7f, Picture = picture, Domain = domainLayer,
            };
            Quiet(_pads[seat]);
        }

        /// <summary>The squad on the pads: its hulls (for their abilities) and its domain colour.</summary>
        public void SetSquad(VesselClassType[] hulls, Color domain)
        {
            _color = domain;
            for (int i = 0; i < _pads.Length; i++)
            {
                var pad = _pads[i];
                if (pad == null) continue;
                var cls = hulls != null && i < hulls.Length ? hulls[i] : VesselClassType.Any;
                if (pad.For != cls)
                {
                    Abilities(pad, cls);
                    pad.Flip = _books && _books.TryGet(cls, out var entry) ? entry : null;
                    pad.Clip = -1;
                }
                if (pad.Domain)
                {
                    pad.Domain.enabled = pad.Flip != null && pad.Flip.domain;
                    pad.Domain.texture = pad.Flip?.domain;
                    var c = domain;
                    c.a = pad.Domain.color.a;
                    pad.Domain.color = c;
                }
            }
        }

        /// <summary>The squad drops onto the pads (a level opened, or the next squad after a launch).</summary>
        public void Enter(float now)
        {
            _enterAt = now;
            _launchAt = -1f;
            _liftAt = -1f;
            _lift = -1;
            _burstSeat = 0;
            _nextBurst = now + _t.enterSeconds + _t.enterStagger * _pads.Length;
            foreach (var pad in _pads) if (pad != null) Quiet(pad);
        }

        /// <summary>The squad launches off to the right, then <paramref name="then"/> (the next squad is drawn and enters).</summary>
        public void Launch(float now, System.Action then)
        {
            if (_launchAt >= 0f) return;
            _launchAt = now;
            _afterLaunch = then;
        }

        /// <summary>Seat <paramref name="seat"/>'s hull lifts, then <paramref name="then"/> (its picker opens).</summary>
        public void Lift(int seat, float now, System.Action then)
        {
            if (_liftAt >= 0f) return;
            _lift = seat;
            _liftAt = now;
            _afterLift = then;
            if (_t.liftSeconds <= 0f) Finish(ref _afterLift, ref _liftAt);
        }

        public bool Busy => _launchAt >= 0f || _liftAt >= 0f;

        public void Tick(float now)
        {
            if (_launchAt >= 0f && now - _launchAt >= _t.launchSeconds)
            {
                Finish(ref _afterLaunch, ref _launchAt);
                Enter(now);
            }
            if (_liftAt >= 0f && now - _liftAt >= _t.liftSeconds)
            {
                Finish(ref _afterLift, ref _liftAt);
                _lift = -1;
            }
            for (int i = 0; i < _pads.Length; i++)
            {
                var pad = _pads[i];
                if (pad == null || !pad.Hull) continue;
                Place(pad, i, now);
                Animate(pad, now);
                Burst(pad, now);
            }
            if (_launchAt < 0f && now >= _nextBurst && _pads.Length > 0)
            {
                _nextBurst = now + _t.burstEverySeconds;
                Fire(_pads[_burstSeat % _pads.Length], now);
                _burstSeat++;
            }
        }

        static void Finish(ref System.Action then, ref float at)
        {
            at = -1f;
            var run = then;
            then = null;
            run?.Invoke();
        }

        void Place(Pad pad, int seat, float now)
        {
            float w = 2f * Mathf.PI / _t.bobSeconds;
            float y = Mathf.Sin((now + pad.Phase) * w) * _t.bobPixels;
            float bank = Mathf.Sin((now + pad.Phase) * w * 0.5f + 0.6f) * _t.bankDegrees;
            float x = 0f, scale = 1f, alpha = 1f;
            if (_enterAt >= 0f)
            {
                float k = Mathf.Clamp01((now - _enterAt - seat * _t.enterStagger) / _t.enterSeconds);
                float e = BackOut(k);
                y += (1f - e) * 520f;   // drops from above the pads
                alpha = Mathf.Clamp01(k * 3f);
            }
            if (_launchAt >= 0f)
            {
                float k = Mathf.Clamp01((now - _launchAt) / _t.launchSeconds);
                float e = k * k;
                x += e * 1500f;
                y += e * 120f;
                bank -= e * 18f;
            }
            if (_lift == seat && _liftAt >= 0f)
            {
                float k = _t.liftSeconds > 0f ? Mathf.Clamp01((now - _liftAt) / _t.liftSeconds) : 1f;
                y += k * 28f;
                scale += k * 0.08f;
            }
            pad.Hull.anchoredPosition = pad.Home + new Vector2(x, y);
            pad.Hull.localRotation = Quaternion.Euler(0f, 0f, bank);
            pad.Hull.localScale = new Vector3(scale, scale, 1f);
            foreach (var g in pad.Pictures)
            {
                var c = g.color;
                c.a = alpha;
                g.color = c;
            }
        }

        void Fire(Pad pad, float now)
        {
            if (pad == null) return;
            for (int n = 0; n < Elements.Length; n++)
            {
                int at = (pad.Next + n) % Elements.Length;
                if (!pad.Icons[at]) continue;
                pad.Next = (at + 1) % Elements.Length;
                pad.BurstAt = now;
                pad.Icon.sprite = pad.Icons[at];
                pad.Name.text = pad.Names[at] ?? string.Empty;
                PlayClip(pad, Elements[at], now);
                return;
            }
            // No icons on its HUD: the hull still shows the ability in its flipbook.
            var element = Elements[pad.Next % Elements.Length];
            pad.Next = (pad.Next + 1) % Elements.Length;
            PlayClip(pad, element, now);
        }

        void PlayClip(Pad pad, Element element, float now)
        {
            if (pad.Flip == null || !_books) return;
            pad.Clip = _books.ClipStart(element);
            pad.ClipAt = now;
        }

        /// <summary>The flipbook's frame: the element clip playing, else the idle loop (the wings beat).</summary>
        void Animate(Pad pad, float now)
        {
            if (pad.Flip == null || !_books || !pad.Picture) return;
            float fps = _books.framesPerSecond;
            int frame;
            if (pad.Clip >= 0)
            {
                int f = Mathf.FloorToInt((now - pad.ClipAt) * fps);
                if (f >= _books.clipFrames) pad.Clip = -1;
                frame = pad.Clip >= 0 ? pad.Clip + f : 0;
            }
            else frame = 0;
            if (pad.Clip < 0)
                frame = Mathf.FloorToInt((now + pad.Phase) * fps) % _books.idleFrames;
            pad.Picture.texture = pad.Flip.hull;
            pad.Picture.uvRect = _books.Uv(pad.Flip.hull, frame);
            pad.Picture.enabled = true;
            if (pad.Picture.TryGetComponent<AspectRatioFitter>(out var fit))
                fit.aspectRatio = (float)_books.cellWidth / _books.cellHeight;
            if (pad.Domain && pad.Flip.domain) pad.Domain.uvRect = _books.Uv(pad.Flip.domain, frame);
        }

        void Burst(Pad pad, float now)
        {
            var centre = pad.Hull.anchoredPosition;
            pad.Burst.anchoredPosition = centre;
            if (pad.BurstAt < 0f) return;
            float k = (now - pad.BurstAt) / _t.burstSeconds;
            if (k >= 1f || _launchAt >= 0f)
            {
                Quiet(pad);
                return;
            }
            float size = Mathf.Lerp(40f, _t.burstPixels, 1f - (1f - k) * (1f - k));
            pad.Ring.rectTransform.sizeDelta = new Vector2(size, size * 0.42f);   // flat, on the pad's plane
            float fade = 1f - k;
            pad.Ring.Set(VoyageKit.Fade(_color, fade), VoyageKit.Fade(_color, 0.18f * fade));
            pad.Ring.enabled = true;
            float pop = k < 0.2f ? BackOut(k / 0.2f) : 1f;
            pad.Icon.enabled = true;
            pad.Icon.rectTransform.anchoredPosition = centre + new Vector2(0f, 70f + k * 50f);
            pad.Icon.rectTransform.localScale = new Vector3(pop, pop, 1f);
            pad.Icon.color = new Color(1f, 1f, 1f, Mathf.Clamp01(fade * 1.6f));
            pad.Name.alpha = Mathf.Clamp01(fade * 1.6f);
        }

        static void Quiet(Pad pad)
        {
            pad.BurstAt = -1f;
            pad.Ring.enabled = false;
            pad.Icon.enabled = false;
            pad.Name.alpha = 0f;
        }

        /// <summary>The hull's four abilities as its own HUD draws them (icon) and its ability map names them.</summary>
        void Abilities(Pad pad, VesselClassType cls)
        {
            pad.For = cls;
            pad.Next = 0;
            VesselHUDView hud = null;
            if (_prefabs && cls != VesselClassType.Any
                && _prefabs.TryGetShipPrefab(cls, out Transform prefab, reportMissing: false) && prefab)
                hud = prefab.GetComponentInChildren<VesselHUDView>(true);
            var map = cls != VesselClassType.Any ? ElementalAbilityMapSO.LoadFor(cls) : null;
            for (int e = 0; e < Elements.Length; e++)
            {
                pad.Icons[e] = hud && hud.TryGetAbilityIcon(Elements[e], out var icon) && icon ? icon.sprite : null;
                var entry = map ? map.GetEntry(Elements[e]) : null;
                pad.Names[e] = entry != null ? entry.AbilityLabel : null;
            }
        }

        static float BackOut(float k)
        {
            const float s = 1.4f;
            k -= 1f;
            return 1f + k * k * ((s + 1f) * k + s);
        }
    }
}
