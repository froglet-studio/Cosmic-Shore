using System;
using CosmicShore.ScriptableObjects;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;
using Object = UnityEngine.Object;

namespace CosmicShore.UI
{
    /// <summary>
    /// The Episodes screen inside the Voyages window (Frogma Rev 191 A, "The Ark arrives", picked by Shombith 2026-12-22 for
    /// here: "it should be inside a Voyages screen"; spec <c>Docs/UI/specs/episodes-screen.md</c>). It covers the whole
    /// window: the sea and its living cell, the Ark flying in out of the distance and then riding there, and a few words.
    /// Nothing is sold and nothing is dated here.
    ///
    /// <para>It stands in the window's own rect, so it hides with the window. Every word and picture is
    /// <see cref="UpcomingEpisodesSO"/>'s; every colour is the kit's.</para>
    /// </summary>
    public sealed class VoyageEpisodesPage
    {
        // Where the pieces stand, in units of the screen each layout is drawn on: the Ark's centre and width, the words' box
        // from the bottom left, and the title's and the line's sizes.
        readonly struct Pose
        {
            public readonly Vector2 Screen, Ark;
            public readonly float ArkWidth, Title, Line;
            public readonly Rect Words;

            public Pose(Vector2 screen, Vector2 ark, float arkWidth, Rect words, float title, float line)
            {
                Screen = screen;
                Ark = ark;
                ArkWidth = arkWidth;
                Words = words;
                Title = title;
                Line = line;
            }
        }

        static readonly Pose Wide = new(new Vector2(1920f, 1080f), new Vector2(330f, 90f), 1440f,
            new Rect(112f, 104f, 640f, 340f), 62f, 25f);
        static readonly Pose Upright = new(new Vector2(1080f, 1920f), new Vector2(70f, 260f), 1120f,
            new Rect(72f, 200f, 760f, 460f), 76f, 36f);

        // The sea stands a little larger than the screen and breathes, so its edge never shows.
        const float SeaOver = 1.04f, SeaBreath = 0.03f, SeaPeriod = 40f;
        // Where the Ark comes from, from where it ends up: up and away to the right.
        static readonly Vector2 Far = new(620f, 330f);
        const float DriftPeriod = 11f, BobPeriod = 7f, WordsAfter = 0.45f, WordsSeconds = 0.7f, OpenSeconds = 0.35f;

        readonly VoyageKit _kit;
        readonly UpcomingEpisodesSO _data;
        readonly Action _closed;
        readonly RectTransform _root, _seaBox, _ark, _words;
        readonly CanvasGroup _group, _wordsGroup;
        readonly Image _sea, _arkPicture;
        readonly TMP_Text _title, _next, _line;
        readonly Button _back;
        Vector2 _laidFor = new(-1f, -1f);
        Pose _pose = Wide;
        float _scale = 1f, _t;

        /// <summary>True while the screen covers the window.</summary>
        public bool IsOpen => _root && _root.gameObject.activeSelf;

        /// <param name="kit">The Voyage window's kit.</param>
        /// <param name="data">The words and the pictures.</param>
        /// <param name="window">What the screen covers.</param>
        /// <param name="closed">Told when the screen goes (Back, B, the window closing).</param>
        public VoyageEpisodesPage(VoyageKit kit, UpcomingEpisodesSO data, RectTransform window, Action closed)
        {
            _kit = kit;
            _data = data;
            _closed = closed;
            _root = VoyageKit.Node("EpisodesScreen", window);
            VoyageKit.Stretch(_root);
            _group = _root.gameObject.AddComponent<CanvasGroup>();
            // The sea hides the quay behind; this takes the presses meant for it.
            VoyageKit.Block(_root, VoyageKit.Clear, hit: true);

            _seaBox = VoyageKit.Node("Sea", _root);
            VoyageKit.Stretch(_seaBox);
            _sea = VoyageKit.CoverBox(_seaBox);

            _ark = VoyageKit.Node("Ark", _root);
            _ark.anchorMin = _ark.anchorMax = _ark.pivot = new Vector2(0.5f, 0.5f);
            _arkPicture = VoyageKit.Picture(_ark);
            VoyageKit.Show(_arkPicture, _data.Ark);

            _words = VoyageKit.Node("Words", _root);
            _words.anchorMin = _words.anchorMax = _words.pivot = Vector2.zero;
            _wordsGroup = _words.gameObject.AddComponent<CanvasGroup>();
            _wordsGroup.blocksRaycasts = false;
            VoyageKit.Column(_words, 18f, TextAnchor.LowerLeft);
            _title = Words(_words, _kit.Light);
            _next = Words(_words, _kit.Light);
            _line = Words(_words, _kit.Light);

            var back = VoyageKit.Node("Back", _root);
            back.anchorMin = back.anchorMax = back.pivot = Vector2.one;
            back.sizeDelta = new Vector2(180f, 56f);
            back.anchoredPosition = new Vector2(-60f, -60f);
            _back = _kit.Quiet(back, _data.BackKey, _data.BackLabel, Close);
            _back.navigation = new Navigation { mode = Navigation.Mode.None };

            _root.gameObject.SetActive(false);
        }

        TMP_Text Words(RectTransform parent, Color color)
        {
            var t = _kit.Text(parent, 24f, color, TextAlignmentOptions.BottomLeft);
            t.textWrappingMode = TextWrappingModes.Normal;
            t.overflowMode = TextOverflowModes.Overflow;
            return t;
        }

        public void Open()
        {
            if (IsOpen) return;
            Line(_title, _data.Title);
            Line(_next, _data.NextEpisode);
            Line(_line, _data.Line);
            _t = 0f;
            _laidFor = new Vector2(-1f, -1f);
            _root.gameObject.SetActive(true);
            _root.SetAsLastSibling();
            Tick(0f);
            if (EventSystem.current) EventSystem.current.SetSelectedGameObject(_back.gameObject);
        }

        public void Close()
        {
            if (!IsOpen) return;
            _root.gameObject.SetActive(false);
            _closed?.Invoke();
        }

        public void Dispose()
        {
            if (_root) Object.Destroy(_root.gameObject);
        }

        // An empty line takes no room.
        static void Line(TMP_Text text, string words)
        {
            VoyageKit.Set(text, words);
            text.gameObject.SetActive(!string.IsNullOrEmpty(words));
        }

        /// <summary>One frame of the arrival, then of the drift. Unscaled: the menu is paused behind a window.</summary>
        public void Tick(float dt)
        {
            if (!IsOpen) return;
            Fit();
            _t += dt;
            _group.alpha = Mathf.Clamp01(_t / OpenSeconds);

            float breath = 0.5f - 0.5f * Mathf.Cos(_t * 2f * Mathf.PI / SeaPeriod);
            _sea.rectTransform.localScale = Vector3.one * (SeaOver + SeaBreath * breath);

            float come = Arrival(_t / _data.ArriveSeconds);
            var ride = new Vector2(Mathf.Sin(_t * 2f * Mathf.PI / DriftPeriod), Mathf.Sin(_t * 2f * Mathf.PI / BobPeriod) * 0.7f);
            _ark.anchoredPosition = (_pose.Ark + Far * (1f - come) + ride * (_data.Drift * come)) * _scale;
            _ark.localScale = Vector3.one * Mathf.Lerp(_data.ArriveFrom, 1f, come);

            float words = Mathf.Clamp01((_t - _data.ArriveSeconds * WordsAfter) / WordsSeconds);
            _wordsGroup.alpha = VoyageKit.Rise(words);
        }

        /// <summary>How far in the Ark has come (0 far, 1 there) at <paramref name="t"/> of its flight: fast out of the
        /// distance, slowing as it nears.</summary>
        public static float Arrival(float t)
        {
            float left = 1f - Mathf.Clamp01(t);
            return 1f - left * left * left;
        }

        void Fit()
        {
            var room = _root.rect.size;
            if (room == _laidFor) return;
            _laidFor = room;
            _pose = room.y > room.x ? Upright : Wide;
            _scale = Mathf.Max(0.05f, Mathf.Min(room.x / _pose.Screen.x, room.y / _pose.Screen.y));

            VoyageKit.FillCover(_sea, _data.Sea, ReachScreenEdges(room), new Vector2(0.5f, 0.5f));
            // It grows about its middle, not the corner the cover is laid from.
            var sea = _sea.rectTransform;
            var corner = sea.anchoredPosition;
            sea.pivot = new Vector2(0.5f, 0.5f);
            sea.anchoredPosition = corner + new Vector2(sea.sizeDelta.x, -sea.sizeDelta.y) * 0.5f;

            var ark = _data.Ark ? _data.Ark.rect.size : Vector2.one;
            _ark.sizeDelta = new Vector2(_pose.ArkWidth, _pose.ArkWidth * ark.y / Mathf.Max(1f, ark.x)) * _scale;

            _words.anchoredPosition = _pose.Words.position * _scale;
            _words.sizeDelta = _pose.Words.size * _scale;
            _title.fontSize = _pose.Title * _scale;
            _next.fontSize = _pose.Line * 1.3f * _scale;
            _line.fontSize = _pose.Line * _scale;
        }

        // The window stops at a phone's notch margins; the sea goes on to the edges of the screen. Returns the sea's size.
        Vector2 ReachScreenEdges(Vector2 room)
        {
            var canvas = _root.GetComponentInParent<Canvas>();
            if (!canvas) return room;
            var screen = (RectTransform)canvas.rootCanvas.transform;
            var own = _root.rect;
            Vector2 low = _root.InverseTransformPoint(screen.TransformPoint(screen.rect.min));
            Vector2 high = _root.InverseTransformPoint(screen.TransformPoint(screen.rect.max));
            _seaBox.offsetMin = Vector2.Min(low - own.min, Vector2.zero);
            _seaBox.offsetMax = Vector2.Max(high - own.max, Vector2.zero);
            return room + _seaBox.offsetMax - _seaBox.offsetMin;
        }
    }
}
