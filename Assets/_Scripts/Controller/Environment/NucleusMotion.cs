using System;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Turns the working parts of a nucleus: gears, nested rings, a rotor. Every part turns about the nucleus's own centre and
    /// the root's mesh never moves, so the bounds the control zone is measured from stay as they are. A picture only: nothing
    /// here collides, scores or is sent to another player.
    /// </summary>
    public sealed class NucleusMotion : MonoBehaviour
    {
        [Serializable]
        struct Part
        {
            [Tooltip("The piece that turns. It may hang from another piece, and then it is carried by that one too.")]
            public Transform Piece;

            [Tooltip("What it turns about, in the space of what it hangs from.")]
            public Vector3 Axis;

            [Tooltip("How fast, in degrees a second. Negative turns the other way.")]
            public float DegreesPerSecond;
        }

        [Tooltip("The pieces that turn. Written by Tools/Build/cell_kit/cell_parts.py from the nucleus's drawing.")]
        [SerializeField] Part[] parts = Array.Empty<Part>();

        /// <summary>A mode gave the nucleus another mesh: the working parts belong to the old one, so they go.</summary>
        public void HideParts()
        {
            foreach (var part in parts) part.Piece.gameObject.SetActive(false);
            enabled = false;
        }

        void Update()
        {
            // From the clock, not step by step: wheels that mesh stay in mesh however long the cell lives.
            float time = Time.time;
            foreach (var part in parts)
                part.Piece.localRotation = Quaternion.AngleAxis(Mathf.Repeat(part.DegreesPerSecond * time, 360f), part.Axis);
        }
    }
}
