using System;
using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.ScriptableObjects;
using Cysharp.Threading.Tasks;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.UI;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The username-and-password window of the TEMPORARY cross-play sign-in (<see cref="PasswordSignInConfigSO"/>,
    /// <see cref="PasswordPlatformSignIn"/>). Three faces: <see cref="Mode.SignIn"/> from the sign-in window, whose Create
    /// account turns it into <see cref="Mode.Create"/> (a new pilot, the password typed twice, Back returns; Rev 160,
    /// Docs/MENU_REDESIGN_B.md section 255), and <see cref="Mode.SaveToThisPilot"/> from Settings > Account (give the
    /// signed-in pilot a username). It stays open on a refusal and shows why, so the player can fix a field and try again.
    ///
    /// <para>It builds its own UI at runtime in the Style-B kit, as <see cref="FairPlayNoticeOverlay"/> does (no scene or
    /// prefab to wire for a temporary feature): sprites from <c>PrivacyConsentConfig</c>, colours from the UI theme's
    /// tokens, every word from the config.</para>
    /// </summary>
    public class PasswordSignInWindow : MonoBehaviour
    {
        public enum Mode { SignIn = 0, SaveToThisPilot = 1, Create = 2 }

        /// <summary>Under the fair-play notice (32765) and the privacy overlay (32766), above every scene canvas.</summary>
        const int SortingOrder = 32764;
        const float PanelWidth = 720f;
        const string TitleFontPath = "Fonts & Materials/ALDRICH-REGULAR SDF";
        const string LabelFontPath = "Fonts & Materials/ChakraPetch-Regular SDF";

        static PasswordSignInWindow s_open;

        PasswordSignInConfigSO _words;
        PrivacyConsentConfigSO _kit;
        TMP_FontAsset _titleFont;
        TMP_FontAsset _labelFont;
        Mode _mode;
        Func<UgsPasswordAccount.Action, string, string, UniTask<string>> _attempt;
        Action<bool> _closed;
        TMP_InputField _username;
        TMP_InputField _password;
        TMP_InputField _confirm;
        RectTransform _panel;
        TMP_Text _status;
        Button _primary;
        bool _busy;
        bool _done;
        /// <summary>The frame the panel was built: the Enter that opened it must not also press its main button.</summary>
        int _builtFrame;
        readonly List<Selectable> _buttons = new();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics() => s_open = null;

        /// <summary>
        /// Opens the window (closing one already open, as cancelled). <paramref name="attempt"/> runs what the player
        /// pressed and answers null when it worked (the window closes, <paramref name="closed"/>(true)) or the line to
        /// show. Cancel calls <paramref name="closed"/>(false).
        /// </summary>
        public static PasswordSignInWindow Open(Mode mode, Func<UgsPasswordAccount.Action, string, string, UniTask<string>> attempt,
                                                Action<bool> closed)
        {
            if (s_open) s_open.Finish(false);
            var go = new GameObject("[PasswordSignIn_Window]");
            DontDestroyOnLoad(go);
            var w = go.AddComponent<PasswordSignInWindow>();
            w._mode = mode;
            w._attempt = attempt;
            w._closed = closed;
            w._words = PasswordSignInConfigSO.LoadOrDefault();
            w._kit = Resources.Load<PrivacyConsentConfigSO>("PrivacyConsentConfig");
            w.Build();
            s_open = w;
            return w;
        }

        /// <summary>Closes the window as cancelled (a sign-in that was cancelled elsewhere).</summary>
        public void Cancel() => Finish(false);

        void OnDestroy()
        {
            if (s_open == this) s_open = null;
            if (!_done) { _done = true; _closed?.Invoke(false); }
        }

        void Update()
        {
            if (_done) return;
            var kb = Keyboard.current;
            bool back = (kb != null && kb.escapeKey.wasPressedThisFrame) || (Gamepad.current != null && Gamepad.current.buttonEast.wasPressedThisFrame);
            if (back && !_busy) { if (_mode == Mode.Create) ShowFace(Mode.SignIn); else Finish(false); return; }
            if (kb != null && (kb.enterKey.wasPressedThisFrame || kb.numpadEnterKey.wasPressedThisFrame) && !_busy
                && Time.frameCount != _builtFrame && !ButtonHasFocus())
                Primary();
            if (kb != null && kb.tabKey.wasPressedThisFrame && _username && _password)
            {
                var next = _username.isFocused ? _password : _password.isFocused && _confirm ? _confirm : _username;
                EventSystem.current?.SetSelectedGameObject(next.gameObject);
                next.ActivateInputField();
            }
        }

        /// <summary>A button with focus answers Enter itself. Pressing the main one too signed in while Create account or
        /// Cancel was the button chosen.</summary>
        static bool ButtonHasFocus()
        {
            var events = EventSystem.current;
            var selected = events ? events.currentSelectedGameObject : null;
            return selected && selected.TryGetComponent(out Button _);
        }

        void Finish(bool succeeded)
        {
            if (_done) return;
            _done = true;
            _closed?.Invoke(succeeded);
            Destroy(gameObject);
        }

        void Primary()
        {
            if (_mode == Mode.SignIn) Run(UgsPasswordAccount.Action.SignIn);
            else if (_mode == Mode.Create) Create();
            else Run(UgsPasswordAccount.Action.SaveToThisPilot);
        }

        void Create()
        {
            if (_busy) return;
            if (_confirm && _confirm.text != _password.text) { SetStatus(_words.PasswordsDifferLine, UIColorToken.Danger); return; }
            Run(UgsPasswordAccount.Action.Create);
        }

        /// <summary>Swaps the panel for another face, keeping the username typed so far.</summary>
        void ShowFace(Mode mode)
        {
            if (_busy) return;
            string name = _username ? _username.text : string.Empty;
            if (_panel) Destroy(_panel.gameObject);
            _mode = mode;
            BuildPanel();
            _username.text = name;
        }

        async void Run(UgsPasswordAccount.Action action)
        {
            if (_busy || _attempt == null) return;
            _busy = true;
            SetStatus(_words.WorkingLine, UIColorToken.NeutralLightest);
            string error;
            try { error = await _attempt(action, _username.text, _password.text); }
            catch (Exception e) { error = e.Message; }
            if (!this) return;
            _busy = false;
            if (error == null) { Finish(true); return; }
            SetStatus(error, UIColorToken.Danger);
        }

        void SetStatus(string line, UIColorToken color)
        {
            if (!_status) return;
            _status.text = line ?? string.Empty;
            _status.color = Tint(color);
            _status.gameObject.SetActive(!string.IsNullOrEmpty(line));
        }

        void Build()
        {
            EnsureEventSystem();
            _titleFont = Resources.Load<TMP_FontAsset>(TitleFontPath);
            _labelFont = Resources.Load<TMP_FontAsset>(LabelFontPath);

            var canvas = gameObject.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = SortingOrder;
            var scaler = gameObject.AddComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1920f, 1080f);
            scaler.screenMatchMode = CanvasScaler.ScreenMatchMode.Expand;
            gameObject.AddComponent<GraphicRaycaster>();

            var scrim = NewRect("Scrim", transform);
            Stretch(scrim);
            scrim.gameObject.AddComponent<Image>().color = Tint(UIColorToken.SurfaceBlack, 0.72f);

            BuildPanel();
        }

        void BuildPanel()
        {
            _builtFrame = Time.frameCount;
            _buttons.Clear();
            var panel = _panel = NewPanel(transform);
            bool signIn = _mode == Mode.SignIn, create = _mode == Mode.Create;
            string eyebrow = signIn ? _words.SignInEyebrow : create ? _words.CreateEyebrow : _words.LinkEyebrow;
            AddText(panel, eyebrow.ToUpperInvariant(), 14f, _labelFont, UIColorToken.NeutralLightest).characterSpacing = 14f;
            AddText(panel, signIn ? _words.SignInTitle : create ? _words.CreateTitle : _words.LinkTitle, 30f, _titleFont, UIColorToken.TextLight);
            AddText(panel, signIn ? _words.SignInBody : create ? _words.CreateBody : _words.LinkBody, 18f, _labelFont, UIColorToken.NeutralLightest);

            _username = AddInputField(panel, _words.UsernamePlaceholder, false);
            _password = AddInputField(panel, _words.PasswordPlaceholder, true);
            _confirm = create ? AddInputField(panel, _words.ConfirmPlaceholder, true) : null;
            if (!signIn) AddText(panel, _words.RulesLine, 15f, _labelFont, UIColorToken.NeutralLightest);
            _status = AddText(panel, string.Empty, 16f, _labelFont, UIColorToken.Danger);

            var row = NewRow(panel);
            if (signIn)
            {
                _primary = AddButton(row, _words.SignInLabel, true, () => Run(UgsPasswordAccount.Action.SignIn));
                AddButton(row, _words.CreateLabel, false, () => ShowFace(Mode.Create));
                AddButton(row, _words.CancelLabel, false, () => { if (!_busy) Finish(false); });
            }
            else if (create)
            {
                _primary = AddButton(row, _words.CreateLabel, true, Create);
                AddButton(row, _words.BackLabel, false, () => ShowFace(Mode.SignIn));
            }
            else
            {
                _primary = AddButton(row, _words.SaveLabel, true, () => Run(UgsPasswordAccount.Action.SaveToThisPilot));
                AddButton(row, _words.CancelLabel, false, () => { if (!_busy) Finish(false); });
            }

            KeepFocusInside();
            EventSystem.current?.SetSelectedGameObject(_username.gameObject);
            _username.ActivateInputField();
        }

        /// <summary>
        /// Links the panel's own controls to each other. Unity's automatic navigation finds every control on screen, so a
        /// pad or the arrow keys walked onto Play as guest BEHIND this window and pressed it.
        /// </summary>
        void KeepFocusInside()
        {
            var fields = new List<Selectable> { _username, _password };
            if (_confirm) fields.Add(_confirm);
            for (int i = 0; i < fields.Count; i++)
                fields[i].navigation = new Navigation
                {
                    mode = Navigation.Mode.Explicit,
                    selectOnUp = i > 0 ? fields[i - 1] : null,
                    selectOnDown = i < fields.Count - 1 ? fields[i + 1] : _buttons.Count > 0 ? _buttons[0] : null,
                };
            for (int i = 0; i < _buttons.Count; i++)
                _buttons[i].navigation = new Navigation
                {
                    mode = Navigation.Mode.Explicit,
                    selectOnUp = fields[^1],
                    selectOnLeft = i > 0 ? _buttons[i - 1] : null,
                    selectOnRight = i < _buttons.Count - 1 ? _buttons[i + 1] : null,
                };
        }

        static void EnsureEventSystem()
        {
            if (EventSystem.current != null) return;
            var es = new GameObject("[PasswordSignIn_EventSystem]", typeof(EventSystem), typeof(InputSystemUIInputModule));
            DontDestroyOnLoad(es);
        }

        #region Tiny UI toolkit (FairPlayNoticeOverlay's, for one panel)

        static Color Tint(UIColorToken token, float alpha = 1f)
        {
            var c = UITheme.Resolve(null, token);
            c.a *= alpha;
            return c;
        }

        static RectTransform NewRect(string name, Transform parent)
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.transform.SetParent(parent, false);
            return (RectTransform)go.transform;
        }

        static void Stretch(RectTransform r)
        {
            r.anchorMin = Vector2.zero;
            r.anchorMax = Vector2.one;
            r.offsetMin = Vector2.zero;
            r.offsetMax = Vector2.zero;
        }

        static Image NewImage(RectTransform r, Sprite sprite, Color color)
        {
            var image = r.gameObject.AddComponent<Image>();
            image.sprite = sprite;
            image.type = sprite ? Image.Type.Sliced : Image.Type.Simple;
            image.color = color;
            return image;
        }

        static Image AddLayer(RectTransform parent, string name, Sprite sprite, Color color, float outset = 0f)
        {
            var r = NewRect(name, parent);
            Stretch(r);
            r.offsetMin = new Vector2(-outset, -outset);
            r.offsetMax = new Vector2(outset, outset);
            r.gameObject.AddComponent<LayoutElement>().ignoreLayout = true;
            var image = NewImage(r, sprite, color);
            image.raycastTarget = false;
            return image;
        }

        RectTransform NewPanel(Transform parent)
        {
            var panel = NewRect("Window", parent);
            panel.anchorMin = panel.anchorMax = new Vector2(0.5f, 0.5f);
            panel.pivot = new Vector2(0.5f, 0.5f);
            panel.sizeDelta = new Vector2(PanelWidth, 0f);
            NewImage(panel, _kit ? _kit.PanelFillSprite : null, Tint(UIColorToken.SurfaceVeryDark, 0.94f)).raycastTarget = true;
            AddLayer(panel, "Border", _kit ? _kit.PanelBorderSprite : null, Tint(UIColorToken.SurfaceDark));
            var layout = panel.gameObject.AddComponent<VerticalLayoutGroup>();
            layout.padding = new RectOffset(34, 34, 30, 32);
            layout.spacing = 12f;
            layout.childAlignment = TextAnchor.UpperLeft;
            layout.childControlWidth = true;
            layout.childControlHeight = true;
            layout.childForceExpandWidth = true;
            layout.childForceExpandHeight = false;
            panel.gameObject.AddComponent<ContentSizeFitter>().verticalFit = ContentSizeFitter.FitMode.PreferredSize;
            return panel;
        }

        static RectTransform NewRow(RectTransform parent)
        {
            var row = NewRect("Buttons", parent);
            var layout = row.gameObject.AddComponent<HorizontalLayoutGroup>();
            layout.spacing = 14f;
            layout.padding = new RectOffset(0, 0, 10, 0);
            layout.childAlignment = TextAnchor.MiddleLeft;
            layout.childControlWidth = true;
            layout.childControlHeight = true;
            layout.childForceExpandWidth = false;
            layout.childForceExpandHeight = false;
            return row;
        }

        static TMP_Text AddText(Transform parent, string text, float size, TMP_FontAsset font, UIColorToken color)
        {
            var r = NewRect("Text", parent);
            var tmp = r.gameObject.AddComponent<TextMeshProUGUI>();
            if (font) tmp.font = font;
            tmp.text = text ?? string.Empty;
            tmp.fontSize = size;
            tmp.textWrappingMode = TextWrappingModes.Normal;
            tmp.alignment = TextAlignmentOptions.TopLeft;
            tmp.raycastTarget = false;
            tmp.color = Tint(color);
            r.gameObject.SetActive(!string.IsNullOrEmpty(text));   // an empty field shows nothing
            return tmp;
        }

        TMP_InputField AddInputField(Transform parent, string placeholder, bool secret)
        {
            var r = NewRect(secret ? "Password" : "Username", parent);   // the confirm field is a second "Password"
            var element = r.gameObject.AddComponent<LayoutElement>();
            element.minHeight = 58f;
            element.preferredHeight = 58f;
            var bg = NewImage(r, _kit ? _kit.ButtonFillSprite : null, Tint(UIColorToken.SurfaceBlack));
            AddLayer(r, "Border", _kit ? _kit.ButtonBorderSprite : null, Tint(UIColorToken.ControlActive));

            var area = NewRect("TextArea", r);
            Stretch(area);
            area.offsetMin = new Vector2(18f, 8f);
            area.offsetMax = new Vector2(-18f, -8f);
            area.gameObject.AddComponent<RectMask2D>();

            var textR = NewRect("Text", area);
            Stretch(textR);
            var text = textR.gameObject.AddComponent<TextMeshProUGUI>();
            if (_titleFont) text.font = _titleFont;
            text.fontSize = 22f;
            text.color = Tint(UIColorToken.TextLight);
            text.alignment = TextAlignmentOptions.Left;

            var phR = NewRect("Placeholder", area);
            Stretch(phR);
            var ph = phR.gameObject.AddComponent<TextMeshProUGUI>();
            if (_titleFont) ph.font = _titleFont;
            ph.text = placeholder ?? string.Empty;
            ph.fontSize = 22f;
            ph.color = Tint(UIColorToken.SurfaceLight);
            ph.alignment = TextAlignmentOptions.Left;

            var field = r.gameObject.AddComponent<TMP_InputField>();
            field.targetGraphic = bg;
            field.textViewport = area;
            field.textComponent = text;
            field.placeholder = ph;
            field.characterLimit = secret ? 30 : 20;
            field.lineType = TMP_InputField.LineType.SingleLine;
            field.contentType = secret ? TMP_InputField.ContentType.Password : TMP_InputField.ContentType.Standard;
            if (secret) field.asteriskChar = '*';
            return field;
        }

        Button AddButton(Transform parent, string label, bool primary, Action onClick)
        {
            var r = NewRect("Button", parent);
            var element = r.gameObject.AddComponent<LayoutElement>();
            element.minWidth = 180f;
            element.preferredHeight = 56f;

            var fill = NewImage(r, _kit ? _kit.ButtonFillSprite : null, primary ? Tint(UIColorToken.Cta) : Tint(UIColorToken.SurfaceVeryDark));
            AddLayer(r, "Border", _kit ? _kit.ButtonBorderSprite : null, primary ? Tint(UIColorToken.Cta) : Tint(UIColorToken.NeutralLightest));
            var ring = AddLayer(r, "FocusRing", _kit ? _kit.FocusRingSprite : null, Tint(UIColorToken.TextLight), 6f);

            var layout = r.gameObject.AddComponent<HorizontalLayoutGroup>();
            layout.padding = new RectOffset(24, 24, 0, 0);
            layout.childAlignment = TextAnchor.MiddleCenter;
            layout.childControlWidth = true;
            layout.childControlHeight = true;
            layout.childForceExpandWidth = false;
            layout.childForceExpandHeight = false;

            var tmp = AddText(r, (label ?? string.Empty).ToUpperInvariant(), 18f, _labelFont, primary ? UIColorToken.SurfaceBlack : UIColorToken.TextLight);
            tmp.characterSpacing = 8f;
            tmp.textWrappingMode = TextWrappingModes.NoWrap;
            tmp.alignment = TextAlignmentOptions.Center;

            var button = r.gameObject.AddComponent<Button>();
            button.targetGraphic = ring;
            var colors = button.colors;
            colors.normalColor = new Color(1f, 1f, 1f, 0f);
            colors.highlightedColor = Color.white;
            colors.selectedColor = Color.white;
            colors.pressedColor = new Color(0.7f, 0.7f, 0.7f, 1f);
            colors.disabledColor = new Color(1f, 1f, 1f, 0.25f);
            colors.fadeDuration = 0.08f;
            button.colors = colors;
            fill.raycastTarget = true;
            button.onClick.AddListener(() => onClick?.Invoke());
            r.gameObject.SetActive(!string.IsNullOrEmpty(label));
            if (r.gameObject.activeSelf) _buttons.Add(button);
            return button;
        }

        #endregion
    }
}
