#if UNITY_EDITOR || DEVELOPMENT_BUILD
// Dev tool: compiled only into the editor and development builds (as PilotControl, which it drives; fair play,
// Threat Board T6, Docs/AntiCheat/README.md).
using CosmicShore.Core;
using CosmicShore.Utility;
using Unity.Netcode;
using UnityEngine;
using UnityEngine.InputSystem;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A pilot who touches nothing for <see cref="IdleSeconds"/> of a running turn has their hull handed to the AI
    /// (<see cref="PilotControl.TrySetAIFlies"/>, the Third Eye's own "AI" toggle), and gets it back the moment a pad,
    /// the keyboard, the mouse or the screen is used. Every vessel and every game mode: the hand-over is
    /// <see cref="PilotControl"/>'s, which configures the hull's own AIPilot for the running mode.
    ///
    /// <para>First a guests-only editor aid for two-player runs (Yash, 2026-11-17, as IdleGuestAutopilot): the second
    /// editor's hull sat at its spawn in every match unless someone held its controller. Since 2026-12-30 (Yash) it
    /// covers your OWN hull too - host, solo and guest - and development builds, so a phone build does it as well.</para>
    ///
    /// <para>Never in a release build (the file compiles out with <see cref="PilotControl"/>), never in batch mode
    /// (a headless run decides who flies itself), and it only takes back a hull IT handed over: a hull given to the AI
    /// by the Third Eye toggle or a soak runner stays with the AI. Off with <b>FrogletTools &gt; Multiplayer &gt; Idle
    /// Pilot Flies On AI</b> in the editor (an EditorPref, per machine) or the Third Eye's Settings in a build. It adds
    /// nothing to the game: who flies a hull is decided by <see cref="PilotControl"/>.</para>
    /// </summary>
    public sealed class IdlePilotAutopilot : MonoBehaviour
    {
        // The key keeps its first name so a machine that switched the guest aid off stays off.
        const string PrefKey = "CosmicShore.Multiplayer.IdleGuestFliesOnAI";
        const float IdleSeconds = 4f;
        const float StickDeadZoneSqr = 0.06f;
        const float TriggerDeadZone = 0.2f;

        static GameDataSO s_gameData;

        float _idleSince = -1f;
        bool _handedOver;
        string _lastRefusal;
        MouseMotionActuation _mouseMotion;

#if UNITY_EDITOR
        const string MenuPath = "FrogletTools/Multiplayer/Idle Pilot Flies On AI";

        /// <summary>Is the aid on for this machine?</summary>
        public static bool Enabled
        {
            get => UnityEditor.EditorPrefs.GetBool(PrefKey, true);
            set => UnityEditor.EditorPrefs.SetBool(PrefKey, value);
        }

        [UnityEditor.MenuItem(MenuPath)]
        static void Toggle() => Enabled = !Enabled;

        [UnityEditor.MenuItem(MenuPath, true)]
        static bool ToggleValidate()
        {
            UnityEditor.Menu.SetChecked(MenuPath, Enabled);
            return true;
        }
#else
        /// <summary>Is the aid on for this device?</summary>
        public static bool Enabled
        {
            get => PlayerPrefs.GetInt(PrefKey, 1) != 0;
            set => PlayerPrefs.SetInt(PrefKey, value ? 1 : 0);
        }
#endif

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Install()
        {
            if (Application.isBatchMode) return;
            var go = new GameObject(nameof(IdlePilotAutopilot));
            DontDestroyOnLoad(go);
            go.AddComponent<IdlePilotAutopilot>();
        }

        void Update()
        {
            bool input = AnyInput(Time.unscaledDeltaTime);
            var you = IdleCandidate(out var gameData);
            if (!you)
            {
                _idleSince = -1f;
                return;
            }

            float now = Time.unscaledTime;
            // A paused game is nobody idling, and a key or tap in the pause menu is not flying: hold everything.
            if (_idleSince < 0f || PauseSystem.Paused)
            {
                _idleSince = now;
                return;
            }

            if (input)
            {
                _idleSince = now;
                if (_handedOver && PilotControl.IsHeldByAI(you)) PilotControl.TrySetAIFlies(you, false, gameData, out _);
                _handedOver = false;
                return;
            }

            if (PilotControl.IsHeldByAI(you)) return;

            // Input paused by something else (a countdown, a cutscene, the Third Eye's free fly): the pilot could not
            // have flown, and handing back later would un-pause what that owner paused.
            if (you.InputStatus is { Paused: true })
            {
                _idleSince = now;
                return;
            }

            if (now - _idleSince < IdleSeconds) return;

            if (PilotControl.TrySetAIFlies(you, true, gameData, out var refusal))
            {
                _handedOver = true;
                _lastRefusal = null;
                CSDebug.LogVerbose(CSLogChannel.ArcadeMatch,
                    $"[IdlePilotAutopilot] No input for {IdleSeconds:0} s: the AI flies {you.Name}'s hull until the pilot touches a control.");
            }
            else
            {
                // Ask again after another idle window, and say why once per reason.
                _idleSince = now;
                if (refusal != _lastRefusal)
                {
                    _lastRefusal = refusal;
                    CSDebug.LogWarning($"[IdlePilotAutopilot] The idle hull was not handed to the AI: {refusal}.");
                }
            }
        }

        /// <summary>The local human with a hull in a running turn, or null when this aid has nothing to do.</summary>
        static Player IdleCandidate(out GameDataSO gameData)
        {
            gameData = null;
            if (!Enabled) return null;
            var nm = NetworkManager.Singleton;
            if (nm == null || !nm.IsClient) return null;
            gameData = GameData();
            if (gameData == null || !gameData.IsTurnRunning) return null;
            if (gameData.LocalPlayer is not Player you || !you || you.NetIsAI.Value) return null;
            return you.Vessel is Object hull && hull ? you : null;
        }

        static GameDataSO GameData()
        {
            if (s_gameData) return s_gameData;
            var found = Resources.FindObjectsOfTypeAll<GameDataSO>();
            return s_gameData = found.Length > 0 ? found[0] : null;
        }

        /// <summary>
        /// Is the pilot on any control right now? Read from the devices, not the game's input status: that is paused
        /// while the AI holds the hull. HELD counts (a stick or a key held through a long turn is flying), and so does
        /// steering with the mouse (sustained motion, <see cref="MouseMotionActuation"/>: a bumped desk is not).
        /// </summary>
        bool AnyInput(float deltaTime)
        {
            var mouse = Mouse.current;
            // Ticked every frame, before any early answer, so the motion window never goes stale.
            bool steering = mouse != null && _mouseMotion.Tick(mouse.delta.ReadValue(), deltaTime);

            var pad = Gamepad.current;
            if (pad != null &&
                (pad.leftStick.ReadValue().sqrMagnitude > StickDeadZoneSqr ||
                 pad.rightStick.ReadValue().sqrMagnitude > StickDeadZoneSqr ||
                 pad.dpad.ReadValue().sqrMagnitude > StickDeadZoneSqr ||
                 pad.leftTrigger.ReadValue() > TriggerDeadZone ||
                 pad.rightTrigger.ReadValue() > TriggerDeadZone ||
                 pad.buttonSouth.isPressed || pad.buttonEast.isPressed ||
                 pad.buttonWest.isPressed || pad.buttonNorth.isPressed ||
                 pad.leftShoulder.isPressed || pad.rightShoulder.isPressed))
                return true;

            var screen = Touchscreen.current;
            if (screen != null)
            {
                var touches = screen.touches;
                for (int i = 0; i < touches.Count; i++)
                    if (touches[i].press.isPressed) return true;
            }

            if (steering || (mouse != null && (mouse.leftButton.isPressed || mouse.rightButton.isPressed ||
                                               mouse.middleButton.isPressed)))
                return true;

            var keyboard = Keyboard.current;
            return keyboard != null && keyboard.anyKey.isPressed;
        }
    }
}
#endif
