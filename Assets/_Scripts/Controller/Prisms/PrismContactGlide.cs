using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Drives every prism's CONTACT GLIDE (Docs/ECOSYSTEM.md 37.18, <see cref="Prism.BeginContactGlide"/>): a prism
    /// whose picture is being carried by a point-to-point flight stamp to a transform already at its destination
    /// keeps the surfaces a vessel touches (its box trigger and its shield shell) under the picture until it lands.
    /// Projectiles and fauna read the spatial index, which stays at the destination: Garrett, 2026-12-13, "the
    /// moving prisms can use the cheat of their collider being at their final location for projectiles and fauna.
    /// but vessels should still collide with the moving prisms."
    ///
    /// <para><b>Cost.</b> One pass over the prisms in flight, each a collider centre write and, for a shielded
    /// one, a shell refresh. The list grows to the most prisms ever in flight at once and is then reused: no
    /// per-frame allocation. With nothing gliding the frame is one count check.</para>
    /// </summary>
    public static class PrismContactGlide
    {
        static Prism[] s_gliding = new Prism[64];
        static int s_count;

        /// <summary>Session switch for an A/B in the editor (the <c>quasiglide</c> console command). Off, a
        /// glide's collider is at its destination from the first frame, for vessels too, as before 2026-12-13.</summary>
        public static bool Enabled { get; set; } = true;

        public static int GlidingCount => s_count;

        /// <summary>World offset from a gliding prism's transform to its picture, <paramref name="t"/> seconds into
        /// a flight stamp of <paramref name="duration"/> that covers <paramref name="travelled"/>. The flight stamp's
        /// own curve (PrismClockAnimation.hlsl, PrismFlightClock): a quarter sine that eases out, so the picture
        /// starts at -travelled and reaches the transform at the end.</summary>
        public static Vector3 OffsetAt(Vector3 travelled, float t, float duration)
        {
            if (duration <= 0f) return Vector3.zero;
            float covered = Mathf.Sin(Mathf.Clamp(t, 0f, duration) * (Mathf.PI * 0.5f) / duration);
            return travelled * (covered - 1f);
        }

        /// <summary>Starts a contact glide to match a flight stamp just written at <see cref="PrismClock.Now"/>.</summary>
        public static void Begin(Prism prism, Vector3 travelled, float duration)
        {
            if (!Enabled || !prism) return;
            prism.BeginContactGlide(travelled, PrismClock.Now, duration);
        }

        internal static void Add(Prism prism)
        {
            if (prism.ContactGlideListed) return;
            if (s_count == s_gliding.Length) System.Array.Resize(ref s_gliding, s_count * 2);
            s_gliding[s_count++] = prism;
            prism.ContactGlideListed = true;
        }

        /// <summary>One frame for every prism in flight. Public so a test can drive it without a scene.</summary>
        public static void Tick(float now)
        {
            for (int i = s_count - 1; i >= 0; i--)
            {
                var prism = s_gliding[i];
                if (prism && prism.StepContactGlide(now)) continue;
                if (prism) prism.ContactGlideListed = false;
                s_gliding[i] = s_gliding[--s_count];
                s_gliding[s_count] = null;
            }
        }

        /// <summary>Lands every glide at once: the console's <c>quasiglide off</c> and the domain reload.</summary>
        public static void EndAll()
        {
            for (int i = 0; i < s_count; i++)
            {
                var prism = s_gliding[i];
                s_gliding[i] = null;
                if (!prism) continue;
                prism.EndContactGlide();
                prism.ContactGlideListed = false;
            }
            s_count = 0;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void ResetOnLoad()
        {
            System.Array.Clear(s_gliding, 0, s_gliding.Length);
            s_count = 0;
            Enabled = true;

            // HideInHierarchy (NOT HideAndDontSave - that exempts the object from play-mode-exit cleanup), the
            // same pattern the cage breath's and the breathing crystals' drivers use.
            var go = new GameObject("[PrismContactGlide]") { hideFlags = HideFlags.HideInHierarchy };
            Object.DontDestroyOnLoad(go);
            go.AddComponent<Driver>();
        }

        sealed class Driver : MonoBehaviour
        {
            static readonly Unity.Profiling.ProfilerMarker s_tick = new("PrismContactGlide.Tick");

            void Update()
            {
                if (s_count == 0) return;
                using (s_tick.Auto()) Tick(PrismClock.Now);
            }
        }
    }
}
