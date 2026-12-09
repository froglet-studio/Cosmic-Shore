using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// A prism in the volume books (<see cref="VolumeLedger"/>): whose volume it is, the shield shell the books hold for
    /// it, and who broke that shell. Only the stats events and the end count read these; no gameplay does.
    /// </summary>
    public partial class Prism
    {
        /// <summary>
        /// The pilot whose volume this prism is in the books: <see cref="PlayerName"/> until someone steals it, then the
        /// thief. <see cref="PlayerName"/> stays the layer's (trail membership, self-trail contact and every gameplay
        /// read of who laid it are unchanged); only the stats events and the end count read this. Before it, a stolen
        /// prism stayed in its layer's books: the end count gave it back to them, and when it was later destroyed or
        /// stolen back the layer lost it a second time while the thief kept it for free (VolumeBooksAudit steps 8 and 13).
        /// </summary>
        public string BooksOwner { get; internal set; }

        // Who is breaking this prism's shield right now (set for the length of one BreakShieldsBy call), so the
        // shell's volume is booked as taken by them rather than handed back by its owner (VolumeLedger).
        string _shieldBreaker;

        /// <summary>The pilot breaking this prism's shield in the current call, if any (read by the shell's books).</summary>
        internal string ShieldBreaker => _shieldBreaker;

        /// <summary>
        /// The shield shell volume the volume books hold for this prism (<see cref="VolumeLedger.ShieldExtra"/>):
        /// booked as CREATED when a shield goes up and DESTROYED when it comes off, re-booked when the prism grows,
        /// and carried away by a steal or a destruction (<see cref="PrismStats.ShieldVolume"/>).
        /// </summary>
        public float BookedShieldVolume { get; private set; }

        /// <summary>
        /// Brings <see cref="BookedShieldVolume"/> up to this prism's shield state and box, and reports the change
        /// on the volume-modified channel so the owner's books move by it. Called on every shield transition
        /// (<see cref="PrismStateManager"/>) and when a growth settles (<see cref="PrismScaleAnimator"/>).
        /// </summary>
        internal void BookShieldVolume()
        {
            if (destroyed || prismProperties == null) return;
            float extra = VolumeLedger.ShieldExtra(Mathf.Max(prismProperties.volume, 0f),
                prismProperties.IsShielded, prismProperties.IsSuperShielded);
            float delta = extra - BookedShieldVolume;
            if (Mathf.Abs(delta) < 1e-5f) return;
            bool wasSuperShell = _bookedShellSuper;
            BookedShieldVolume = extra;
            _bookedShellSuper = prismProperties.IsSuperShielded;
            if (scaleAnimator) scaleAnimator.RaiseShieldVolumeDelta(delta, wasSuperShell);
        }

        // Whether the shell BookedShieldVolume holds is a super-shield's (a breaker of it breaks a super-shield).
        bool _bookedShellSuper;

        /// <summary>
        /// <see cref="DeactivateShields(Vector3, float)"/> by a pilot: the same break, and the shell's volume is booked
        /// as taken from this prism's owner by <paramref name="breakerName"/> (their VD, the owner's loss) instead of
        /// handed back by the owner (VolumeLedger). A null breaker, or one on the owner's team, books it as the owner's own.
        /// </summary>
        public void BreakShieldsBy(string breakerName, Vector3 breakVelocity = default, float debrisSpeedLimit = 0f)
        {
            _shieldBreaker = breakerName;
            try { DeactivateShields(breakVelocity, debrisSpeedLimit); }
            finally { _shieldBreaker = null; }
        }
    }
}
