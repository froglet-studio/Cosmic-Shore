using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The WORLD picker: which cell the match is played in, for a mode <see cref="WorldLibrarySO"/> lists
    /// (Docs/WORLDS_IN_MODES.md). One line in the top left corner of the preview, because the preview is what it changes:
    /// an arrow either way round the mode's own arena, "surprise me" and every world.
    ///
    /// <para>The host's only. The pick is kept per mode until the game closes and is never saved, so a card always opens
    /// on its own arena the next day. A weekly challenge and the first-steps path hide it and play the mode's own
    /// arena.</para>
    ///
    /// <para>Built in code, so it is one place for both launch panels; its words are the library's.</para>
    /// </summary>
    public partial class ArcadeGameConfigureModal
    {
        static readonly Dictionary<GameModes, string> WorldPicks = new();

        static readonly Vector2 WorldStripAt = new(56f, -16f);
        static readonly Vector2 WorldStripSize = new(420f, 48f);
        const float WorldArrowShare = 0.13f;
        const float WorldFontSize = 22f;
        const float WorldFocusHeight = 3f;

        RectTransform _worldStrip;
        TMP_Text _worldLabel;

        bool WorldPickerApplies =>
            _selectedGame && !IsClientMode && !_weeklyChallengeLocked && !QuestArcadeConstraints.AppliesTo(_selectedGame.Mode)
            && WorldLibrarySO.Load() is { } library && library.ModeFor(_selectedGame.Mode) != null;

        string WorldPick =>
            WorldPickerApplies && WorldPicks.TryGetValue(_selectedGame.Mode, out var pick) ? pick : string.Empty;

        /// <summary>The world this card launches in, handed to the match (<see cref="GameDataSO.DrawWorld"/>).</summary>
        void SyncWorldPick()
        {
            if (!gameData || !_selectedGame) return;
            gameData.WorldPick = WorldPick;
            gameData.WorldPickFor = _selectedGame.Mode;
        }

        /// <summary>The world the preview stands: the picked one, or null for the mode's own arena. "Surprise me" previews
        /// the mode's own, because no world is drawn until the match starts.</summary>
        WorldLibrarySO.World PickedPreviewWorld(SO_ArcadeGame game) =>
            game && game == _selectedGame && WorldPick != WorldLibrarySO.Surprise ? WorldLibrarySO.FindWorld(WorldPick) : null;

        /// <summary>Show, hide, re-anchor and re-label the picker for the card as it now stands.</summary>
        void RefreshWorldPicker()
        {
            var window = WorldPickerApplies ? ActivePreviewWindow : null;
            if (window)
            {
                if (!_worldStrip) BuildWorldStrip(window.transform);
                else if (_worldStrip.parent != window.transform) _worldStrip.SetParent(window.transform, false);
                _worldStrip.SetAsLastSibling();   // above the button that covers the picture
                _worldLabel.text = TemplateText.Fill(WorldLibrarySO.Load().PickerTemplate, "world",
                    WorldLibrarySO.Load().LabelFor(WorldPick));
            }
            if (_worldStrip) _worldStrip.gameObject.SetActive(window);
            SyncWorldPick();
        }

        void StepWorld(int step)
        {
            if (!WorldPickerApplies || _localPlayerReady || _launching) return;
            WorldPicks[_selectedGame.Mode] = WorldLibrarySO.Load().Step(WorldPick, step);
            RefreshWorldPicker();
            ArmPreviewForGame(_selectedGame, ResolvePreviewDefinition(_selectedGame.Mode));
        }

        void BuildWorldStrip(Transform parent)
        {
            var library = WorldLibrarySO.Load();
            var sample = _activePanel ? _activePanel.GetComponentInChildren<TMP_Text>(true) : null;
            var font = sample ? sample.font : null;

            var go = new GameObject("WorldPicker", typeof(RectTransform), typeof(Image));
            _worldStrip = (RectTransform)go.transform;
            _worldStrip.SetParent(parent, false);
            _worldStrip.anchorMin = _worldStrip.anchorMax = _worldStrip.pivot = new Vector2(0f, 1f);
            _worldStrip.anchoredPosition = WorldStripAt;
            _worldStrip.sizeDelta = WorldStripSize;
            var plate = UITheme.Resolve(null, UIColorToken.SurfaceBlack);
            plate.a = 0.8f;
            go.GetComponent<Image>().color = plate;   // takes the clicks too, so a near miss never starts a flight

            _worldLabel = MakeWorldText("World", _worldStrip, WorldArrowShare, 1f - WorldArrowShare, font, UIColorToken.TextLight);
            // Jade: a choice that can be made again (Docs/UI_STYLE_GUIDE.md section 1).
            MakeWorldArrow("Previous", 0f, WorldArrowShare, library.PreviousLabel, font, -1);
            MakeWorldArrow("Next", 1f - WorldArrowShare, 1f, library.NextLabel, font, 1);
        }

        void MakeWorldArrow(string name, float from, float to, string label, TMP_FontAsset font, int step)
        {
            var text = MakeWorldText(name, _worldStrip, from, to, font, UIColorToken.ControlActive);
            text.text = label;
            text.raycastTarget = true;
            var button = text.gameObject.AddComponent<Button>();
            button.onClick.AddListener(() => StepWorld(step));

            // The focus mark: a bar under the arrow in the selection colour, for a gamepad and the pointer alike.
            var bar = new GameObject("Focus", typeof(RectTransform), typeof(Image));
            var rect = (RectTransform)bar.transform;
            rect.SetParent(text.transform, false);
            rect.anchorMin = Vector2.zero;
            rect.anchorMax = new Vector2(1f, 0f);
            rect.pivot = new Vector2(0.5f, 0f);
            rect.offsetMin = Vector2.zero;
            rect.offsetMax = new Vector2(0f, WorldFocusHeight);
            var image = bar.GetComponent<Image>();
            image.raycastTarget = false;
            var lit = UITheme.Resolve(null, UIColorToken.Selection);
            var hidden = lit;
            hidden.a = 0f;
            var colours = button.colors;
            colours.normalColor = colours.disabledColor = hidden;
            colours.highlightedColor = colours.pressedColor = colours.selectedColor = lit;
            button.targetGraphic = image;
            button.colors = colours;
        }

        static TMP_Text MakeWorldText(string name, Transform parent, float from, float to, TMP_FontAsset font, UIColorToken colour)
        {
            var go = new GameObject(name, typeof(RectTransform));
            var rect = (RectTransform)go.transform;
            rect.SetParent(parent, false);
            rect.anchorMin = new Vector2(from, 0f);
            rect.anchorMax = new Vector2(to, 1f);
            rect.offsetMin = rect.offsetMax = Vector2.zero;
            var text = go.AddComponent<TextMeshProUGUI>();
            if (font) text.font = font;
            text.fontSize = WorldFontSize;
            text.alignment = TextAlignmentOptions.Center;
            text.color = UITheme.Resolve(null, colour);
            text.enableWordWrapping = false;
            text.overflowMode = TextOverflowModes.Ellipsis;
            text.raycastTarget = false;
            return text;
        }
    }
}
