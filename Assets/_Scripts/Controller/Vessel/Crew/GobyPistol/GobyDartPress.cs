using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A person's dart button on the Goby, as a pure step (2026-11-30, the elemental loop's fun pass on Perch Run).
    /// Shombith's fun card (2026-11-26, Perch Run I1: fun no, weakest Verb) named the dart as the weakest part, and his six
    /// flights said why: of 82 presses, 15 were let go while the dart was still recovering and did nothing, because the
    /// charge only began once the dart was ready. This press is never lost:
    /// <list type="bullet">
    /// <item>the charge runs from the moment the button goes down, ready or not (the gauge and the reach ring show it);</item>
    /// <item>let go while the dart is ready and it fires at once, at the length the hold charged;</item>
    /// <item>let go while it recovers and the dart fires the moment it is ready, at that length.</item>
    /// </list>
    /// What a dart IS does not change: its length is still 140-600 u by how long the button is held, the cooldown still
    /// runs from launch, and a dart still stops on the first block on its line. The AI never presses (it calls
    /// <see cref="GobyPistolDuo.FireDart"/> at ready), so none of this reaches it.
    /// </summary>
    public struct GobyDartPress
    {
        /// <summary>The button is down and charging.</summary>
        public bool Charging;
        /// <summary>Seconds the button has been held this press.</summary>
        public float ChargeT;
        /// <summary>Let go while the dart recovered: <see cref="QueuedLength"/> fires when it is ready.</summary>
        public bool Queued;
        public float QueuedLength;

        /// <summary>The dart's length for a hold of <paramref name="held"/> seconds.</summary>
        public static float LengthFor(float held, float minRange, float range, float chargeSeconds) =>
            Mathf.Lerp(minRange, range, Mathf.Clamp01(held / Mathf.Max(1e-3f, chargeSeconds)));

        /// <summary>The charge as a share of a full one, 0 while nothing charges.</summary>
        public float Charge01(float chargeSeconds) => Charging ? Mathf.Clamp01(ChargeT / Mathf.Max(1e-3f, chargeSeconds)) : 0f;

        /// <summary>One frame. Returns the length to dart this frame, or 0 when nothing fires.</summary>
        public float Step(float dt, bool held, bool ready, float minRange, float range, float chargeSeconds)
        {
            if (held)
            {
                // a new press replaces a dart still waiting to fire: the person is choosing a new length
                if (!Charging) { Charging = true; ChargeT = 0f; Queued = false; }
                ChargeT += dt;
            }
            else if (Charging)
            {
                Charging = false;
                Queued = true;
                QueuedLength = LengthFor(ChargeT, minRange, range, chargeSeconds);
            }
            if (!Queued || !ready) return 0f;
            Queued = false;
            return QueuedLength;
        }

        public void Clear() => this = default;
    }
}
