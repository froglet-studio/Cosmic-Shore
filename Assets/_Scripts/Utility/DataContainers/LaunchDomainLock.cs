using System.Collections.Generic;
using CosmicShore.Data;

namespace CosmicShore.Utility
{
    /// <summary>
    /// The domain each human stood on when the launch panel's Start was pressed - the one source of truth for where a
    /// pilot flies, read by the match's spawn. Keyed by the human's client id (each human has their own; the bots share
    /// the host's and are never written here).
    ///
    /// <para>Why (Yash, 2026-12-13, Slingshot): the panel showed the pilot on Ruby and the bots on Jade and Gold, the
    /// bots launched as shown, and the pilot reached the race on Gold - two pilots on one domain nobody chose. Nothing
    /// between Start and the spawn is allowed to move a pilot: the spawn seats every human where this says, and a write
    /// that disagrees with it is reported where it happens, with its caller (<c>Player.OnNetDomainChanged</c>).</para>
    ///
    /// <para>Armed by the launch (<c>ArcadeGameConfigureModal.SyncAllGameDataForLaunch</c>); cleared when the next card
    /// commits (<c>ArcadeConfigSyncManager</c>), when the menu takes the pilots back
    /// (<c>MenuServerPlayerVesselInitializer</c>) and by <c>GameDataSO.ResetAllData</c>. A scene load does not clear it,
    /// so a Play Again that reloads the scene seats everyone where the launch did.</para>
    /// </summary>
    public sealed class LaunchDomainLock
    {
        readonly Dictionary<ulong, Domains> _domains = new();
        readonly HashSet<ulong> _reported = new();

        /// <summary>A launch has written where its humans stand.</summary>
        public bool IsArmed => _domains.Count > 0;

        /// <summary>Hold <paramref name="domain"/> for the human on <paramref name="clientId"/>. Blue (no team) is never
        /// held: there is nothing to keep a pilot on.</summary>
        public void Hold(ulong clientId, Domains domain)
        {
            if (domain == Domains.Blue) return;
            _domains[clientId] = domain;
            _reported.Remove(clientId);
        }

        /// <summary>
        /// What put this machine's pilot on their domain while the card was open, oldest first ("remembered Ruby -21.4s,
        /// gamepad Gold -6.0s": seconds before Start). Written into the flight record, so a race flown on a colour nobody
        /// meant to pick says where the colour came from. Empty when nothing picked one, or for a launch outside the panel.
        /// </summary>
        public string LocalPicks { get; set; } = string.Empty;

        public void Clear()
        {
            _domains.Clear();
            _reported.Clear();
            LocalPicks = string.Empty;
        }

        public bool TryGet(ulong clientId, out Domains domain) => _domains.TryGetValue(clientId, out domain);

        /// <summary>True when the launch holds a domain for <paramref name="clientId"/> and it is not
        /// <paramref name="current"/>; <paramref name="held"/> is the held one.</summary>
        public bool Disagrees(ulong clientId, Domains current, out Domains held) =>
            _domains.TryGetValue(clientId, out held) && held != current;

        /// <summary>A disagreeing write for <paramref name="clientId"/> is reported once per launch: true the first
        /// time, false after, so a pilot moved again and again does not flood the console.</summary>
        public bool ShouldReport(ulong clientId) => _reported.Add(clientId);
    }
}
