using System;
using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>What a game card's vessel does on hover (<see cref="KitDioramaAct"/>). Explicit values: serialized.</summary>
    public enum CardActKind
    {
        /// <summary>No act: the hull drifts and the planes part.</summary>
        None = 0,
        /// <summary>The hull skims to a crystal and takes it.</summary>
        Reach = 1,
        /// <summary>The hull flies through a ring.</summary>
        Gate = 2,
        /// <summary>The hull bats a ball through a hoop.</summary>
        Score = 3,
        /// <summary>The hull fires on a rival.</summary>
        Shoot = 4,
        /// <summary>The hull ploughs through a hedge of panes.</summary>
        Smash = 5,
        /// <summary>The hull rams a rival off.</summary>
        Ram = 6,
    }

    /// <summary>
    /// The Diorama game card's acts (Frogma Rev 132 M3, picked by Shombith 2026-11-29, Docs/MENU_REDESIGN_B.md section
    /// 222.5): HOW each kind of act moves (<see cref="Looks"/>: the hull's path, the prop, the shot, the panes) and WHICH
    /// act and word each mode's card plays (<see cref="Modes"/>). One asset, written by
    /// <c>Tools/Build/author_card_acts.py</c> from <c>Tools/Build/card_acts.json</c>; a mode with no entry plays
    /// <see cref="CardActKind.None"/>.
    ///
    /// <para>Every position is in CARD UNITS: the board's 341 x 296 card (<see cref="ReferenceSize"/>), x right and y
    /// DOWN from the top-left corner, so a path reads the same as on the board. <see cref="KitDioramaAct"/> scales it to
    /// the card's real size.</para>
    /// </summary>
    [CreateAssetMenu(fileName = "CardActLibrary", menuName = "ScriptableObjects/UI/Card Act Library")]
    public class CardActLibrarySO : ScriptableObject
    {
        /// <summary>How one kind of act moves.</summary>
        [Serializable]
        public class Look
        {
            [Tooltip("The kind of act this look draws.")]
            public CardActKind Kind;

            [Header("Hull")]
            [Tooltip("The hull's path: a chain of cubic Bezier segments (start, control, control, end, control, " +
                     "control, end, ...), card units, y down. The hull rests at the start and flies it on hover.")]
            public Vector2[] HullPath = Array.Empty<Vector2>();

            [Header("Target")]
            [Tooltip("The prop the hull acts on (the hoop, the ring, the crystal), centred here. Card units, y down.")]
            public Vector2 Target;
            [Tooltip("The prop's sprite. Empty with Target Is Rival off: no prop.")]
            public Sprite TargetSprite;
            [Tooltip("The prop's size, card units.")]
            public Vector2 TargetSize = new(40f, 72f);
            [Tooltip("The prop is a rival: the mode's own hull, mirrored, instead of the sprite.")]
            public bool TargetIsRival;
            [Tooltip("On impact the prop bursts (grows and fades) and comes back with the next pass: a crystal taken.")]
            public bool TargetBursts;
            [Tooltip("On impact the prop is knocked this far (card units, y down) while it fades: a rammed rival.")]
            public Vector2 TargetFly;
            [Tooltip("Degrees the knocked prop turns while it flies.")]
            public float TargetSpin;

            [Header("Shot")]
            [Tooltip("The path the ball or the bolts take (a Bezier chain like the hull's). Empty: nothing is shot.")]
            public Vector2[] ShotPath = Array.Empty<Vector2>();
            [Tooltip("The ball's or the bolt's sprite.")]
            public Sprite ShotSprite;
            [Tooltip("Its size, card units.")]
            public Vector2 ShotSize = new(16f, 16f);
            [Tooltip("How many fly (a ball is 1, a volley 3). At most the card's shot slots.")]
            [Min(0)] public int ShotCount;
            [Tooltip("When the shot flies, as fractions of the loop (start, end).")]
            public Vector2 ShotWindow = new(0.4f, 0.72f);
            [Tooltip("Each further shot starts this much of the loop later.")]
            public float ShotStagger;

            [Header("Panes")]
            [Tooltip("The panes the hull breaks (a hedge): their centres, card units. Empty: none.")]
            public Vector2[] PieceHomes = Array.Empty<Vector2>();
            [Tooltip("Where each pane flies on impact (card units, y down), by index; it fades as it goes.")]
            public Vector2[] PieceFly = Array.Empty<Vector2>();
            [Tooltip("A pane's sprite.")]
            public Sprite PieceSprite;
            [Tooltip("A pane's size, card units.")]
            public Vector2 PieceSize = new(14f, 10f);

            [Header("Beat")]
            [Tooltip("When the act lands, as a fraction of the loop: the prop reacts, the bloom opens and the word rises.")]
            [Range(0f, 1f)] public float Impact = 0.7f;
            [Tooltip("Where the word rises from (its centre), card units, y down.")]
            public Vector2 WordAt;
        }

        /// <summary>Which act one mode's card plays.</summary>
        [Serializable]
        public class ModeAct
        {
            [Tooltip("The mode.")]
            public GameModes Mode;
            [Tooltip("What its hull does on hover.")]
            public CardActKind Kind;
            [Tooltip("The word that rises when the act lands (\"+1\", \"First\"). Empty shows nothing.")]
            public string Word;
        }

        [Tooltip("Seconds one act takes; it loops while the card is hovered or focused (the board's 2.6).")]
        [Min(0.1f)] public float Period = 2.6f;
        [Tooltip("The card size the looks are drawn at (the board's card).")]
        public Vector2 ReferenceSize = new(341f, 296f);
        [Tooltip("How each kind of act moves. The None look is the hull's drift for a mode with no act.")]
        public List<Look> Looks = new();
        [Tooltip("Each mode's act and word. A mode with no entry plays None.")]
        public List<ModeAct> Modes = new();

        /// <summary>The mode's act, or null when it has none.</summary>
        public ModeAct ActFor(GameModes mode)
        {
            foreach (var entry in Modes)
                if (entry != null && entry.Mode == mode) return entry;
            return null;
        }

        /// <summary>The look for a kind, or null when the library draws none for it.</summary>
        public Look LookFor(CardActKind kind)
        {
            foreach (var look in Looks)
                if (look != null && look.Kind == kind) return look;
            return null;
        }

        /// <summary>A point on a cubic Bezier chain (start, c, c, end, c, c, end, ...) at <paramref name="t"/> in 0..1.</summary>
        public static Vector2 Sample(Vector2[] chain, float t)
        {
            if (chain == null || chain.Length == 0) return Vector2.zero;
            int segments = (chain.Length - 1) / 3;
            if (segments < 1) return chain[0];
            float f = Mathf.Clamp01(t) * segments;
            int i = Mathf.Min((int)f, segments - 1);
            float u = f - i;
            Vector2 a = chain[i * 3], b = chain[i * 3 + 1], c = chain[i * 3 + 2], d = chain[i * 3 + 3];
            float v = 1f - u;
            return v * v * v * a + 3f * v * v * u * b + 3f * v * u * u * c + u * u * u * d;
        }
    }
}
