using System.Collections.Generic;
using System.Globalization;
using System.Text;
using CosmicShore.Data;
using UnityEngine;
using UnityEngine.InputSystem;

namespace CosmicShore.UI
{
    // Part of ArcadeGameConfigureModal: what put this pilot on their domain while the card was open. On 2026-12-30 Yash
    // flew one Slingshot race on Gold without meaning to pick it; the panel had shown Gold at Start, and nothing said
    // whether a press, the remembered setup or a squad had put him there. The launch hands this trail to
    // GameDataSO.LaunchDomains and the flight record carries it.
    public partial class ArcadeGameConfigureModal
    {
        /// <summary>What asked for the local pilot's domain.</summary>
        enum OwnDomainPick
        {
            /// <summary>A team tile was pressed.</summary>
            Press = 0,
            /// <summary>The setup this card last launched with.</summary>
            Remembered = 1,
            /// <summary>The squad going in.</summary>
            Squad = 2,
            /// <summary>The weekly challenge's pinned domain.</summary>
            Challenge = 3,
        }

        /// <summary>The newest picks kept for one open card.</summary>
        const int OwnDomainPicksKept = 8;

        readonly List<(string by, Domains domain, float at)> _ownDomainPicks = new();

        void NoteOwnDomainPick(OwnDomainPick by, Domains domain)
        {
            if (_ownDomainPicks.Count >= OwnDomainPicksKept) _ownDomainPicks.RemoveAt(0);
            // A tile answers the pad on the frame A goes down; anything else is a mouse, a finger or a key.
            bool pad = by == OwnDomainPick.Press && Gamepad.current != null && Gamepad.current.buttonSouth.isPressed;
            string name = pad ? "gamepad" : by.ToString().ToLowerInvariant();
            _ownDomainPicks.Add((name, domain, Time.unscaledTime));
        }

        /// <summary>The picks, oldest first, each with how long before now it was made.</summary>
        string OwnDomainPickTrail()
        {
            var trail = new StringBuilder();
            foreach (var (by, domain, at) in _ownDomainPicks)
            {
                if (trail.Length > 0) trail.Append(", ");
                trail.Append(by).Append(' ').Append(domain).Append(" -")
                     .Append((Time.unscaledTime - at).ToString("0.0", CultureInfo.InvariantCulture)).Append('s');
            }
            return trail.ToString();
        }
    }
}
