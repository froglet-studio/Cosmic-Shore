using System.Collections.Generic;
using System.Threading;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The pilots' voices in the intro (Frogma Rev 153, Shombith 2026-11-29: "The pilot dialogues should show up"): a
    /// shot's line said by the pilot of its vessel or the player's own pilot, as a radio card lower left (A, Stern Watch), a
    /// large portrait on the right (C, Roll Call) or the squad side by side under the title (C's line-up); and the intro
    /// with no cutscene at all, the lines stacked as radio calls while the pilot flies (B, Already Flying).
    /// </summary>
    public sealed partial class VoyageIntro
    {
        // Rev 153's radio card, panel and line-up on the 1920 x 1080 frame.
        const float RadioWidth = 720f, RadioHeight = 124f, RadioFaceW = 84f, RadioFaceH = 100f, RadioGap = 12f;
        const float RadioOnlyLift = 150f;   // above a phone's thumb controls, where B's stack sits with no letterbox
        const int RadioStackMax = 3;
        const float StackDim = 0.45f;
        const float PanelWidth = 640f, PanelFaceW = 330f, PanelFaceH = 412f;
        const float LineUpFaceW = 170f, LineUpFaceH = 212f, LineUpGap = 40f;

        RectTransform _radioStack, _lineUp;
        CanvasGroup _panel;
        Image _panelFace;
        TMP_Text _panelName, _panelLine;
        readonly List<CanvasGroup> _radios = new();

        /// <summary>One frame's step of the reel: the real time, capped as the game's own clock caps it, so a hitch (the
        /// first frames after the load veil) moves the camera as far as it moves the launching vessels, never further.</summary>
        static float Step() => Mathf.Min(Time.unscaledDeltaTime, Time.maximumDeltaTime);

        /// <summary>The vessels a shot plays over, in order (one entry, null, for an Ark or Course shot).</summary>
        IEnumerable<Member?> MembersOf(VoyageIntroSO.Shot shot)
        {
            switch (shot.Subject)
            {
                case VoyageIntroSO.Subject.Squad:
                    foreach (var m in SquadInShowOrder()) yield return m;
                    break;
                case VoyageIntroSO.Subject.You:
                    foreach (var m in _cast.Squad)
                        if (m.IsYou && m.Hull) { yield return m; break; }
                    break;
                case VoyageIntroSO.Subject.Wingmates:
                    foreach (var m in _cast.Squad)
                        if (!m.IsYou && m.Hull) yield return m;
                    break;
                default:
                    yield return null;
                    break;
            }
        }

        Member? You()
        {
            foreach (var m in _cast.Squad)
                if (m.IsYou) return m;
            return null;
        }

        /// <summary>Who speaks over <paramref name="shot"/> played for <paramref name="member"/>.</summary>
        Member? SpeakerOf(VoyageIntroSO.Shot shot, Member? member) => shot.Speaker switch
        {
            VoyageIntroSO.ShotSpeaker.You => You(),
            VoyageIntroSO.ShotSpeaker.Subject => member ?? You(),
            _ => null,
        };

        /// <summary>A pilot's face, name and vessel, as the seat's loadout resolves them (the name cards' way).</summary>
        (Sprite face, string pilot, string vessel) Voice(Member m)
        {
            var so = VesselOf(m.Vessel);
            var pilot = _catalog ? _catalog.ResolvePilot(m.Slot, so ? so.Keywords : null) : null;
            string name = VoyageSeats.PilotName(m.Slot, pilot, m.IsYou);
            if (!string.IsNullOrEmpty(m.Friend)) name = m.Friend;
            return (pilot ? pilot.Portrait : null, name, VesselName(m.Vessel));
        }

        string[] VoiceTokens(Member speaker, Member? subject, (Sprite face, string pilot, string vessel) v)
        {
            var pairs = new List<string>(_cast.Tokens) { "pilot", v.pilot ?? string.Empty };
            var about = subject ?? speaker;
            pairs.Add("vessel"); pairs.Add(VesselName(about.Vessel));
            pairs.Add("seat"); pairs.Add(SeatName(about.Seat));
            pairs.Add("who"); pairs.Add(WhoName(about));
            return pairs.ToArray();
        }

        /// <summary>Put up the shot's pilot line; returns the group that fades with the shot (null: none, or a line-up,
        /// which fades with the title).</summary>
        CanvasGroup Speak(VoyageIntroSO.Shot shot, Member? member, int index)
        {
            if (SpeakerOf(shot, member) is not { } speaker) return null;
            var v = Voice(speaker);
            string line = TemplateText.Fill(shot.SayFor(index), VoiceTokens(speaker, member, v));
            if (string.IsNullOrEmpty(line)) return null;
            string who = TemplateText.Fill(_script.VoiceName, "pilot", v.pilot ?? string.Empty, "vessel", v.vessel ?? string.Empty);
            switch (shot.Look)
            {
                case VoyageIntroSO.VoiceLook.Panel:
                    return ShowPanel(v.face, who, line);
                case VoyageIntroSO.VoiceLook.LineUp when shot.Subject == VoyageIntroSO.Subject.Course:
                    return null;
                default:
                    ClearRadios();
                    return AddRadio(v.face, who, line);
            }
        }

        void HideVoices()
        {
            ClearRadios();
            if (_panel) _panel.alpha = 0f;
        }

        void ClearRadios()
        {
            foreach (var r in _radios)
                if (r) Destroy(r.gameObject);
            _radios.Clear();
        }

        // ── Radio card ───────────────────────────────────────────────────────

        RectTransform RadioStack()
        {
            if (_radioStack) return _radioStack;
            var rt = VoyageKit.Node("Voices", transform);
            rt.anchorMin = rt.anchorMax = rt.pivot = Vector2.zero;
            float lift = _script.TakesCamera ? _script.LetterboxShare * 1080f + 28f : RadioOnlyLift;
            rt.anchoredPosition = new Vector2(56f, lift);
            rt.sizeDelta = new Vector2(RadioWidth, RadioHeight);
            var col = rt.gameObject.AddComponent<VerticalLayoutGroup>();
            col.spacing = RadioGap;
            col.childAlignment = TextAnchor.LowerLeft;
            col.childControlWidth = col.childControlHeight = true;
            col.childForceExpandWidth = col.childForceExpandHeight = false;
            var fit = rt.gameObject.AddComponent<ContentSizeFitter>();
            fit.verticalFit = ContentSizeFitter.FitMode.PreferredSize;
            _radioStack = rt;
            return rt;
        }

        /// <summary>A radio card at the bottom of the stack: the pilot's face, "pilot · vessel" and the line.</summary>
        CanvasGroup AddRadio(Sprite face, string who, string line)
        {
            var stack = RadioStack();
            var card = VoyageKit.Node("Radio", stack);
            var group = card.gameObject.AddComponent<CanvasGroup>();
            group.blocksRaycasts = group.interactable = false;
            group.alpha = 0f;
            var le = VoyageKit.Le(card);
            le.minWidth = le.preferredWidth = RadioWidth;
            le.minHeight = le.preferredHeight = RadioHeight;
            VoyageKit.Block(card, VoyageKit.Fade(_kit.Popup, 0.86f));
            var edge = VoyageKit.Node("Edge", card);
            edge.anchorMin = Vector2.zero;
            edge.anchorMax = new Vector2(0f, 1f);
            edge.pivot = new Vector2(0f, 0.5f);
            edge.sizeDelta = new Vector2(2f, 0f);
            VoyageKit.Block(edge, _kit.Light);

            var faceBox = VoyageKit.Node("Face", card);
            VoyageKit.At(faceBox, 14f, (RadioHeight - RadioFaceH) * 0.5f, RadioFaceW, RadioFaceH);
            VoyageKit.Block(faceBox, VoyageKit.Fade(_kit.Outline, 0.45f));
            VoyageKit.ShowCover(VoyageKit.CoverBox(faceBox), face, new Vector2(RadioFaceW, RadioFaceH), VoyageKit.FaceFocus);

            float x = 14f + RadioFaceW + 18f, w = RadioWidth - x - 20f;
            var name = _kit.Label(card, 15, VoyageHudColors.Second);
            VoyageKit.At(name.rectTransform, x, 14f, w, 22f);
            VoyageKit.Set(name, who);
            var say = _kit.Text(card, 22, _kit.Light, TextAlignmentOptions.TopLeft);
            say.textWrappingMode = TextWrappingModes.Normal;
            say.overflowMode = TextOverflowModes.Overflow;
            VoyageKit.At(say.rectTransform, x, 42f, w, RadioHeight - 50f);
            VoyageKit.Set(say, line);

            _radios.Add(group);
            return group;
        }

        // ── Panel and line-up (Rev 153 C) ────────────────────────────────────

        CanvasGroup ShowPanel(Sprite face, string who, string line)
        {
            if (!_panel)
            {
                float share = _script.LetterboxShare;
                _panel = Group("Panel", new Vector2(0.56f, share), new Vector2(1f, 1f - share));
                VoyageKit.Block((RectTransform)_panel.transform, VoyageKit.Fade(_kit.Popup, 0.72f));
                var box = VoyageKit.Node("Speaker", _panel.transform);
                box.anchorMin = box.anchorMax = box.pivot = new Vector2(0f, 0.5f);
                box.anchoredPosition = new Vector2(110f, 0f);
                box.sizeDelta = new Vector2(PanelWidth, PanelFaceH + 250f);
                var faceBox = VoyageKit.Node("Face", box);
                VoyageKit.At(faceBox, 0f, 0f, PanelFaceW, PanelFaceH);
                VoyageKit.Block(faceBox, VoyageKit.Fade(_kit.Outline, 0.45f));
                _panelFace = VoyageKit.CoverBox(faceBox);
                _panelName = _kit.Label(box, 15, VoyageHudColors.Second);
                VoyageKit.At(_panelName.rectTransform, 0f, PanelFaceH + 18f, PanelWidth, 22f);
                _panelLine = _kit.Text(box, 28, _kit.Light, TextAlignmentOptions.TopLeft);
                _panelLine.textWrappingMode = TextWrappingModes.Normal;
                _panelLine.overflowMode = TextOverflowModes.Overflow;
                VoyageKit.At(_panelLine.rectTransform, 0f, PanelFaceH + 52f, PanelWidth - 60f, 190f);
            }
            VoyageKit.ShowCover(_panelFace, face, new Vector2(PanelFaceW, PanelFaceH), VoyageKit.FaceFocus);
            VoyageKit.Set(_panelName, who);
            VoyageKit.Set(_panelLine, line);
            _panel.alpha = 0f;
            return _panel;
        }

        /// <summary>Every pilot of the squad side by side under the title, in seat order (Rev 153 C, the line-up).</summary>
        void BuildLineUp()
        {
            if (_lineUp) Destroy(_lineUp.gameObject);
            _lineUp = VoyageKit.Node("LineUp", _titleGroup.transform);
            _lineUp.anchorMin = _lineUp.anchorMax = new Vector2(0.5f, 0f);
            _lineUp.pivot = new Vector2(0.5f, 1f);
            _lineUp.anchoredPosition = new Vector2(0f, -24f);
            _lineUp.sizeDelta = new Vector2(0f, LineUpFaceH + 34f);
            var row = _lineUp.gameObject.AddComponent<HorizontalLayoutGroup>();
            row.spacing = LineUpGap;
            row.childAlignment = TextAnchor.UpperCenter;
            row.childControlWidth = row.childControlHeight = true;
            row.childForceExpandWidth = row.childForceExpandHeight = false;
            var fit = _lineUp.gameObject.AddComponent<ContentSizeFitter>();
            fit.horizontalFit = ContentSizeFitter.FitMode.PreferredSize;

            var squad = new List<Member>(_cast.Squad);
            squad.Sort((a, b) => a.Seat.CompareTo(b.Seat));
            foreach (var m in squad)
            {
                if (!m.Hull) continue;
                var v = Voice(m);
                var item = VoyageKit.Node("Pilot", _lineUp);
                var le = VoyageKit.Le(item);
                le.minWidth = le.preferredWidth = LineUpFaceW;
                le.minHeight = le.preferredHeight = LineUpFaceH + 34f;
                var faceBox = VoyageKit.Node("Face", item);
                VoyageKit.At(faceBox, 0f, 0f, LineUpFaceW, LineUpFaceH);
                VoyageKit.Block(faceBox, VoyageKit.Fade(_kit.Outline, 0.45f));
                VoyageKit.ShowCover(VoyageKit.CoverBox(faceBox), v.face, new Vector2(LineUpFaceW, LineUpFaceH), VoyageKit.FaceFocus);
                var name = _kit.Label(item, 14, VoyageHudColors.Second);
                VoyageKit.At(name.rectTransform, 0f, LineUpFaceH + 10f, LineUpFaceW, 20f);
                VoyageKit.Set(name, v.pilot);
            }
        }

        // ── No cutscene (Rev 153 B) ──────────────────────────────────────────

        /// <summary>The intro without a cutscene: the camera and stick stay the pilot's and the HUD stays up (this is never
        /// <see cref="IsPlaying"/>); each shot's line plays as a radio call for its seconds, stacked lower left with the
        /// older calls dimmed, and the stack fades when the last has had its time.</summary>
        async UniTask RadioOnlyAsync(CancellationToken ct)
        {
            AddObjectiveTokens();
            BuildOverlay();
            VoyageToasts.PlayUi(_script.OpeningSound);
            if (_hint) _hint.alpha = 0f;
            foreach (var shot in _script.Shots)
            {
                if (shot == null) continue;
                int index = 0;
                foreach (var member in MembersOf(shot))
                {
                    var call = RadioCall(shot, member, index++);
                    if (!call) continue;
                    VoyageToasts.PlayUi(shot.Sound);
                    float seconds = Mathf.Max(0.2f, shot.Seconds), fade = Mathf.Min(_script.FadeSeconds, seconds * 0.3f);
                    for (float t = 0f; t < seconds; t += Step())
                    {
                        ct.ThrowIfCancellationRequested();
                        call.alpha = Mathf.Clamp01(t / fade);
                        await UniTask.Yield(PlayerLoopTiming.Update, ct);
                    }
                    call.alpha = 1f;
                }
            }
            float out0 = _script.FadeSeconds;
            for (float t = 0f; t < out0; t += Step())
            {
                ct.ThrowIfCancellationRequested();
                foreach (var r in _radios)
                    if (r) r.alpha = Mathf.Min(r.alpha, 1f - t / out0);
                await UniTask.Yield(PlayerLoopTiming.Update, ct);
            }
            ClearRadios();
            MarkSeen(_script);
        }

        /// <summary>One radio call in B's stack: older calls dim, the oldest goes past <see cref="RadioStackMax"/>.</summary>
        CanvasGroup RadioCall(VoyageIntroSO.Shot shot, Member? member, int index)
        {
            if (SpeakerOf(shot, member) is not { } speaker) return null;
            var v = Voice(speaker);
            string line = TemplateText.Fill(shot.SayFor(index), VoiceTokens(speaker, member, v));
            if (string.IsNullOrEmpty(line)) return null;
            string who = TemplateText.Fill(_script.VoiceName, "pilot", v.pilot ?? string.Empty, "vessel", v.vessel ?? string.Empty);
            foreach (var r in _radios)
                if (r) r.alpha = StackDim;
            while (_radios.Count >= RadioStackMax)
            {
                if (_radios[0]) Destroy(_radios[0].gameObject);
                _radios.RemoveAt(0);
            }
            return AddRadio(v.face, who, line);
        }
    }
}
