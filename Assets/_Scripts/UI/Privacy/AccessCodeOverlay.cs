using System;
using System.Threading;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using TMPro;
using Unity.Services.Authentication;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.UI;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The screen that asks for an access code (<see cref="AccessCodes"/>). Before the game starts it cannot be closed
    /// without a good code; opened from the menu (<see cref="ShowRedeem"/>) it adds a code bought later.
    ///
    /// <para>The team's own way in: Ctrl + Shift + F, both bumpers + Y on a gamepad, or holding the title on a touch
    /// screen turns the screen into the team password's, and back. The combination is no secret; the password is
    /// checked by the server and is nowhere in the game.</para>
    ///
    /// <para>It builds its own UI at runtime in the <see cref="PrivacyConsentOverlay"/> kit, so there is nothing to place
    /// in a scene and nothing to forget. Words and settings: <see cref="AccessCodeConfigSO"/>.</para>
    /// </summary>
    public class AccessCodeOverlay : MonoBehaviour
    {
        /// <summary>The consent layer (UI_STYLE_GUIDE.md section 4), under the scene-transition fade.</summary>
        const int SortingOrder = 32766;
        const float PanelWidth = 720f;
        const string TitleFontPath = "Fonts & Materials/ALDRICH-REGULAR SDF";
        const string LabelFontPath = "Fonts & Materials/ChakraPetch-Regular SDF";

        static AccessCodeOverlay s_instance;

        AccessCodeConfigSO _words;
        PrivacyConsentConfigSO _kit;
        AuthenticationServiceFacade _facade;
        UniTaskCompletionSource _opened;
        bool _gate;
        bool _team;
        bool _busy;
        float _titleHeldFor;

        TMP_FontAsset _titleFont;
        TMP_FontAsset _labelFont;
        TMP_Text _eyebrow;
        TMP_Text _title;
        TMP_Text _body;
        TMP_Text _status;
        TMP_Text _placeholder;
        TMP_InputField _field;
        Button _submit;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics() => s_instance = null;

        /// <summary>
        /// Returns true once this player may start the game: at once when a saved code is still good, otherwise when they
        /// enter one. False when the scene goes away first.
        /// </summary>
        public static async UniTask<bool> HoldUntilOpenAsync(AuthenticationServiceFacade facade, CancellationToken ct)
        {
            try
            {
                var (open, why) = await AccessCodes.CheckSavedAsync(facade?.PlayerId, ct);
                if (open) return true;

                var overlay = Create(true, facade);
                if (why == AccessAnswer.Unreachable)
                    overlay.Say(TemplateText.Fill(overlay._words.OfflineTooLongLine, "days", overlay._words.OfflineGraceDays.ToString()),
                        UIColorToken.Danger);
                else
                    overlay.ShowAnswer(why);
                try
                {
                    await overlay._opened.Task.AttachExternalCancellation(ct);
                }
                finally
                {
                    if (overlay) Destroy(overlay.gameObject);
                }
                return true;
            }
            catch (OperationCanceledException)
            {
                return false;
            }
        }

        /// <summary>Opens the screen from the menu to add a code. Offer it only while <see cref="AccessCodes.CanRedeem"/>.</summary>
        public static void ShowRedeem()
        {
            if (!s_instance && AccessCodes.CanRedeem) Create(false, null);
        }

        static AccessCodeOverlay Create(bool gate, AuthenticationServiceFacade facade)
        {
            var go = new GameObject("[AccessCode_Overlay]");
            DontDestroyOnLoad(go);
            var overlay = go.AddComponent<AccessCodeOverlay>();
            s_instance = overlay;
            overlay._gate = gate;
            overlay._facade = facade;
            overlay._opened = new UniTaskCompletionSource();
            overlay._words = AccessCodes.Config;
            overlay._kit = Resources.Load<PrivacyConsentConfigSO>("PrivacyConsentConfig");
            overlay.Build();
            return overlay;
        }

        void OnDestroy()
        {
            if (s_instance == this) s_instance = null;
        }

        // ───────── Input ─────────

        // After the event system, so the F of the combination cannot be typed into the field it just emptied.
        void LateUpdate()
        {
            if (_busy) return;
            if (TeamCombinationPressed())
            {
                _team = !_team;
                _field.text = string.Empty;
                ShowMode();
                return;
            }

            bool back = (Keyboard.current != null && Keyboard.current.escapeKey.wasPressedThisFrame)
                        || (Gamepad.current != null && Gamepad.current.buttonEast.wasPressedThisFrame);
            if (back && !_gate) Destroy(gameObject);
        }

        bool TeamCombinationPressed()
        {
            var keys = Keyboard.current;
            if (keys != null && _words.TeamKey != Key.None && keys.ctrlKey.isPressed && keys.shiftKey.isPressed
                && keys[_words.TeamKey].wasPressedThisFrame)
                return true;

            var pad = Gamepad.current;
            if (pad != null && pad.leftShoulder.isPressed && pad.rightShoulder.isPressed && pad.buttonNorth.wasPressedThisFrame)
                return true;

            var touch = Touchscreen.current;
            bool held = touch != null && touch.primaryTouch.press.isPressed && RectTransformUtility.RectangleContainsScreenPoint(
                _title.rectTransform, touch.primaryTouch.position.ReadValue(), null);
            float before = _titleHeldFor;
            _titleHeldFor = held ? before + Time.unscaledDeltaTime : 0f;
            return before < _words.TeamTouchHoldSeconds && _titleHeldFor >= _words.TeamTouchHoldSeconds;
        }

        // ───────── The check ─────────

        void Submit()
        {
            if (!_busy) SubmitAsync().Forget();
        }

        async UniTaskVoid SubmitAsync()
        {
            SetBusy(true);
            Say(_words.CheckingLine, UIColorToken.NeutralLightest);
            try
            {
                var ct = destroyCancellationToken;
                string typed = _field.text;
                string player = await PlayerIdAsync(ct);

                // Nothing typed, but a saved code: the player came back online after the offline days ran out.
                if (_gate && AccessCodeRecord.Normalize(typed).Length == 0)
                {
                    var (open, why) = await AccessCodes.CheckSavedAsync(player, ct);
                    if (open) _opened.TrySetResult();
                    else ShowAnswer(why ?? AccessAnswer.Unknown);
                    return;
                }

                var result = await AccessCodes.RedeemAsync(typed, player, ct);
                if (!result.Accepted)
                {
                    ShowAnswer(result.Answer);
                    return;
                }
                if (_gate)
                {
                    _opened.TrySetResult();
                    return;
                }
                _field.text = string.Empty;
                Say(TemplateText.Fill(_words.RedeemedLine, "item", result.Item), UIColorToken.TextLight);
            }
            catch (OperationCanceledException)
            {
                // The screen went away.
            }
            catch (Exception e)
            {
                CSDebug.LogWarning($"[AccessCodes] Checking a code failed: {e.Message}");
                ShowAnswer(AccessAnswer.Unreachable);
            }
            finally
            {
                if (this) SetBusy(false);
            }
        }

        // The server counts a code's players by their Unity player id. A boot that reached here without one (offline, a
        // failed sign-in) signs in as a guest now, because the player has just asked for something that needs it.
        async UniTask<string> PlayerIdAsync(CancellationToken ct)
        {
            if (_facade == null) return SignedInPlayerId();
            if (!_facade.IsSignedIn && Application.internetReachability != NetworkReachability.NotReachable)
                await _facade.EnsureSignedInAnonymouslyAsync().AsMainThread().AttachExternalCancellation(ct);
            return _facade.PlayerId;
        }

        // From the menu there is nothing to sign in: the player is signed in already, or is playing offline.
        static string SignedInPlayerId()
        {
            try { return AuthenticationService.Instance.IsSignedIn ? AuthenticationService.Instance.PlayerId : string.Empty; }
            catch (Exception) { return string.Empty; } // Unity Services never started: offline
        }

        void ShowAnswer(AccessAnswer? answer)
        {
            string line = answer switch
            {
                AccessAnswer.Unknown => _words.UnknownLine,
                AccessAnswer.Used => _words.UsedLine,
                AccessAnswer.Off => _words.OffLine,
                AccessAnswer.Unreachable => _words.UnreachableLine,
                _ => string.Empty,
            };
            Say(line, UIColorToken.Danger);
        }

        void Say(string line, UIColorToken color)
        {
            _status.text = line ?? string.Empty;
            _status.color = Tint(color);
            _status.gameObject.SetActive(!string.IsNullOrEmpty(line));
        }

        void SetBusy(bool busy)
        {
            _busy = busy;
            _submit.interactable = !busy;
            _field.interactable = !busy;
            if (!busy) FocusField();
        }

        void FocusField()
        {
            // On a phone, taking focus would throw the keyboard over the screen before the player has read it.
            if (KitInputDevice.IsTouchPrimary) return;
            _field.Select();
            _field.ActivateInputField();
        }

        // ───────── Construction ─────────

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
            scrim.gameObject.AddComponent<Image>().color = Tint(UIColorToken.SurfaceBlack, _gate ? 0.9f : 0.72f);

            var panel = NewPanel(SafeAreaLayer.Create(transform));
            _eyebrow = AddText(panel, string.Empty, 14f, _labelFont, UIColorToken.NeutralLightest);
            _eyebrow.characterSpacing = 14f;
            _title = AddText(panel, string.Empty, 30f, _titleFont, UIColorToken.TextLight);
            _body = AddText(panel, string.Empty, 18f, _labelFont, UIColorToken.NeutralLightest);
            _field = AddField(panel);
            _field.onSubmit.AddListener(_ => Submit());
            _status = AddText(panel, string.Empty, 18f, _labelFont, UIColorToken.Danger);

            var row = NewRow(panel);
            _submit = AddButton(row, _words.SubmitButton, true, Submit);
            if (!_gate) AddButton(row, _words.CancelButton, false, () => Destroy(gameObject));
            else if (DesktopPlatformServices.CanQuitFromUI) AddButton(row, _words.QuitButton, false, DesktopPlatformServices.Quit);
            if (DesktopPlatformServices.IsDesktop && !string.IsNullOrEmpty(_words.GetCodeUrl))
                AddButton(row, _words.GetCodeLink, false, () => Application.OpenURL(_words.GetCodeUrl));

            ShowMode();
        }

        void ShowMode()
        {
            SetText(_eyebrow, (_gate ? _words.Eyebrow : _words.RedeemEyebrow)?.ToUpperInvariant());
            SetText(_title, _team ? _words.TeamTitle : _gate ? _words.Title : _words.RedeemTitle);
            SetText(_body, _team ? _words.TeamBody : _gate ? _words.Body : _words.RedeemBody);
            _placeholder.text = _team ? _words.TeamPlaceholder : _words.Placeholder;
            _field.contentType = _team ? TMP_InputField.ContentType.Password : TMP_InputField.ContentType.Standard;
            _field.ForceLabelUpdate();
            Say(string.Empty, UIColorToken.Danger);
            FocusField();
        }

        static void SetText(TMP_Text label, string text)
        {
            label.text = text ?? string.Empty;
            label.gameObject.SetActive(!string.IsNullOrEmpty(text));
        }

        static void EnsureEventSystem()
        {
            if (EventSystem.current != null) return;
            DontDestroyOnLoad(new GameObject("[AccessCode_EventSystem]", typeof(EventSystem), typeof(InputSystemUIInputModule)));
        }

        #region Tiny UI toolkit (the PrivacyConsentOverlay kit, for one panel)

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
            var panel = NewRect("Panel", parent);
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
            layout.childForceExpandWidth = false;
            layout.childForceExpandHeight = false;
            panel.gameObject.AddComponent<ContentSizeFitter>().verticalFit = ContentSizeFitter.FitMode.PreferredSize;
            return panel;
        }

        static RectTransform NewRow(RectTransform parent)
        {
            var row = NewRect("Row", parent);
            var layout = row.gameObject.AddComponent<HorizontalLayoutGroup>();
            layout.spacing = 14f;
            layout.padding = new RectOffset(0, 0, 18, 0);
            layout.childAlignment = TextAnchor.MiddleLeft;
            layout.childControlWidth = true;
            layout.childControlHeight = true;
            layout.childForceExpandWidth = false;
            layout.childForceExpandHeight = false;
            return row;
        }

        static TMP_Text AddText(Transform parent, string text, float size, TMP_FontAsset font, UIColorToken color)
        {
            var tmp = NewRect("Text", parent).gameObject.AddComponent<TextMeshProUGUI>();
            if (font) tmp.font = font;
            tmp.text = text;
            tmp.fontSize = size;
            tmp.textWrappingMode = TextWrappingModes.Normal;
            tmp.alignment = TextAlignmentOptions.TopLeft;
            tmp.raycastTarget = false;
            tmp.color = Tint(color);
            return tmp;
        }

        TMP_InputField AddField(Transform parent)
        {
            var r = NewRect("Code", parent);
            var element = r.gameObject.AddComponent<LayoutElement>();
            element.preferredWidth = PanelWidth;
            element.minHeight = 58f;
            element.preferredHeight = 58f;
            var fill = NewImage(r, _kit ? _kit.ButtonFillSprite : null, Tint(UIColorToken.SurfaceBlack));
            AddLayer(r, "Border", _kit ? _kit.ButtonBorderSprite : null, Tint(UIColorToken.ControlActive));

            var area = NewRect("TextArea", r);
            Stretch(area);
            area.offsetMin = new Vector2(18f, 8f);
            area.offsetMax = new Vector2(-18f, -8f);
            area.gameObject.AddComponent<RectMask2D>();
            _placeholder = AddText(area, string.Empty, 24f, _titleFont, UIColorToken.SurfaceLight);
            var typed = AddText(area, string.Empty, 24f, _titleFont, UIColorToken.TextLight);
            foreach (var label in new[] { _placeholder, typed })
            {
                Stretch(label.rectTransform);
                label.alignment = TextAlignmentOptions.Left;
                label.textWrappingMode = TextWrappingModes.NoWrap;
            }

            var field = r.gameObject.AddComponent<TMP_InputField>();
            field.targetGraphic = fill;
            field.textViewport = area;
            field.textComponent = typed;
            field.placeholder = _placeholder;
            field.characterLimit = 64;
            return field;
        }

        Button AddButton(Transform parent, string label, bool primary, Action onClick)
        {
            var r = NewRect("Button", parent);
            var element = r.gameObject.AddComponent<LayoutElement>();
            element.minWidth = 190f;
            element.preferredHeight = 56f;
            NewImage(r, _kit ? _kit.ButtonFillSprite : null, primary ? Tint(UIColorToken.Cta) : Tint(UIColorToken.SurfaceVeryDark));
            AddLayer(r, "Border", _kit ? _kit.ButtonBorderSprite : null, primary ? Tint(UIColorToken.Cta) : Tint(UIColorToken.NeutralLightest));
            var ring = AddLayer(r, "FocusRing", _kit ? _kit.FocusRingSprite : null, Tint(UIColorToken.TextLight), 6f);

            var layout = r.gameObject.AddComponent<HorizontalLayoutGroup>();
            layout.padding = new RectOffset(24, 24, 0, 0);
            layout.childAlignment = TextAnchor.MiddleCenter;
            layout.childControlWidth = true;
            layout.childControlHeight = true;
            layout.childForceExpandWidth = false;
            layout.childForceExpandHeight = false;

            var text = AddText(r, (label ?? string.Empty).ToUpperInvariant(), 18f, _labelFont, primary ? UIColorToken.SurfaceBlack : UIColorToken.TextLight);
            text.characterSpacing = 8f;
            text.textWrappingMode = TextWrappingModes.NoWrap;
            text.alignment = TextAlignmentOptions.Center;

            var button = r.gameObject.AddComponent<Button>();
            button.targetGraphic = ring;
            var colors = button.colors;
            colors.normalColor = new Color(1f, 1f, 1f, 0f);
            colors.highlightedColor = Color.white;
            colors.selectedColor = Color.white;
            colors.pressedColor = Color.white;
            colors.disabledColor = new Color(1f, 1f, 1f, 0f);
            colors.fadeDuration = 0.08f;
            button.colors = colors;
            button.onClick.AddListener(() => onClick());
            r.gameObject.SetActive(!string.IsNullOrEmpty(label));
            return button;
        }

        #endregion
    }
}
