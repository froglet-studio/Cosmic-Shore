using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Stoat's three chase distances (Yash, 2026-12-12): the DEFAULT chase (the Stoat's <c>CameraSettingsSO</c>, unchanged),
    /// pulled back while it TURNS - by how far the turn goes, so a small correction barely moves it and a 180 degree swing
    /// opens wide - and pushed in on the STRAIGHT slingshot, mostly by widening the field of view so the fastest moment still
    /// shows what is ahead. Read by <see cref="StoatChaseCamera"/>, ticked by <see cref="StoatSlingExecutor"/>; only the local
    /// player's own Stoat moves a camera. Every other vessel and mode is untouched (a mode never changes the vessel).
    /// <c>Docs/Stoat/CONTROLS_PLAN.md</c> decision 18.
    /// </summary>
    [CreateAssetMenu(fileName = "StoatChaseCameraConfig", menuName = "ScriptableObjects/Vessel Actions/Stoat Chase Camera Config")]
    public sealed class StoatChaseCameraConfigSO : ScriptableObject
    {
        [Header("Turning: pull back")]
        [Tooltip("The camera's distance at a full turn (turnFullDegrees), as a multiple of the default chase distance: 1.9 = " +
                 "90% further back through a 150 degree swing (raised from 1.45, Yash 2026-12-12: too subtle to see). 1 = never pulls back.")]
        [SerializeField, Range(1f, 3f)] float turnDistanceScale = 1.9f;

        [Tooltip("The turn that pulls the camera all the way back, degrees (a swing's planned turn, or the hull's turn rate x " +
                 "turnRateLookSeconds).")]
        [SerializeField, Range(30f, 360f)] float turnFullDegrees = 150f;

        [Tooltip("A turn under this many degrees moves the camera not at all: stick corrections and gentle curves keep the " +
                 "default chase.")]
        [SerializeField, Range(0f, 90f)] float turnDeadZoneDegrees = 8f;

        [Tooltip("The shape between the dead zone and a full turn: 1 = straight, above 1 = a half turn pulls back less than " +
                 "half (small turns stay close, big swings open wide).")]
        [SerializeField, Range(0.5f, 3f)] float turnCurve = 1f;

        [Tooltip("Turns the hull is making that are not a planned swing (the stick, a swing's coast after the throw) count as " +
                 "their turn rate times this many seconds: 0.5 = a 60 degree a second stick turn counts as a 30 degree turn.")]
        [SerializeField, Range(0f, 2f)] float turnRateLookSeconds = 0.5f;

        [Header("Straight slingshot: push in")]
        [Tooltip("How many degrees wider the field of view is at the hole of a fully straight slingshot. The Stoat's chase " +
                 "keeps its hull the same size as the view widens (its framingFieldOfView), so this shows more round and ahead " +
                 "of it and moves the camera a little nearer on its own.")]
        [SerializeField, Range(0f, 40f)] float straightFieldOfViewAdd = 20f;

        [Tooltip("The camera's distance at the hole of a fully straight slingshot, as a multiple of the default, on top of " +
                 "the widening's own: 0.82 = 18% nearer, so the hull reads bigger. 1 = the widening alone.")]
        [SerializeField, Range(0.5f, 1f)] float straightDistanceScale = 0.82f;

        [Header("Easing")]
        [Tooltip("Seconds to get most (95%) of the way when the camera moves AWAY from the default chase (pulling back into a " +
                 "turn, pushing in on a straight slingshot).")]
        [SerializeField, Range(0.05f, 2f)] float openSeconds = 0.3f;

        [Tooltip("Seconds to get most (95%) of the way BACK to the default chase. Slower than openSeconds, so a quick correction " +
                 "or a chain of swings does not pump the camera.")]
        [SerializeField, Range(0.05f, 3f)] float settleSeconds = 0.9f;

        public float TurnDistanceScale => Mathf.Max(1f, turnDistanceScale);
        public float TurnFullDegrees => Mathf.Max(1f, turnFullDegrees);
        public float TurnDeadZoneDegrees => Mathf.Clamp(turnDeadZoneDegrees, 0f, TurnFullDegrees - 1f);
        public float TurnCurve => Mathf.Max(0.1f, turnCurve);
        public float TurnRateLookSeconds => Mathf.Max(0f, turnRateLookSeconds);
        public float StraightFieldOfViewAdd => Mathf.Max(0f, straightFieldOfViewAdd);
        public float StraightDistanceScale => Mathf.Clamp(straightDistanceScale, 0.1f, 1f);
        public float OpenSeconds => Mathf.Max(0.01f, openSeconds);
        public float SettleSeconds => Mathf.Max(0.01f, settleSeconds);
    }
}
