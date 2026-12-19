using System;
using System.Collections.Generic;
using CosmicShore.Data;
using UnityEngine;

namespace CosmicShore.Core
{
    /// <summary>
    /// What a pilot chose on a card's launch panel the last time they LAUNCHED it - the record
    /// the panel re-seeds itself from the next time that card opens.
    ///
    /// <para>One record per <see cref="GameModes"/>: a card is the unit the player remembers a
    /// setup for (Scarab Scramble at intensity 3 with two bots on Ruby is a different memory
    /// from Rampage at 1), and the arcade and arena grids are the same modal pointed at two
    /// rosters, so one key serves both.</para>
    ///
    /// <para>Two halves, written by two different authorities. The HOST TERMS (intensity, domain
    /// count, the AI placements, the AI difficulty) are decided by the launch authority and written only on a
    /// launch it performed; the PILOT CHOICE (own domain, own hull) is every player's own and is
    /// written on every ready press, host and guest alike. A guest therefore never overwrites
    /// the host terms it merely watched (<see cref="WithPilotChoice"/> keeps them), and a host
    /// re-launching writes both (<see cref="WithHostTerms"/>).</para>
    ///
    /// <para>The record is a WISH, not a command: every field is re-validated against the card,
    /// the player's unlocks and the party on the ground when it is applied
    /// (<see cref="LaunchPreferenceRules"/>), so a saved intensity 4 on a mode the player has
    /// since not unlocked, or three saved bots on a card that now seats two, degrade to the
    /// legal nearest rather than to an error.</para>
    /// </summary>
    [Serializable]
    public struct LaunchPreference
    {
        public GameModes GameMode;

        /// <summary>The intensity the host launched at. 0 = never written.</summary>
        public int Intensity;

        /// <summary>The domain count the host launched with. 0 = never written.</summary>
        public int DomainCount;

        /// <summary>
        /// The bots the host PLACED, in placement order (Add AI mode). Empty is a real answer -
        /// a launch with no placed bots - which is why <see cref="HasHostTerms"/> exists rather
        /// than reading emptiness as "unknown".
        /// </summary>
        public List<Domains> AIDomains;
        /// <summary>
        /// Parallel to <see cref="AIDomains"/>: whether the host placed that bot BY HAND (Add AI, a moved seat). A
        /// bot that was not is a default seat - the card's minimum filling itself - and is restored as one, so it
        /// is re-derived from where the humans stand when the card opens again rather than replayed where it stood
        /// last time. Null on every record saved before 2026-12-12: all its bots restore as default seats.
        /// </summary>
        public List<bool> AIPlacedByHand;

        /// <summary>
        /// How well the AI flies, as the host launched it. 0 = never written (every record saved
        /// before difficulty existed reads as 0), which <see cref="AIDifficultyRules.Resolve(AIDifficulty)"/>
        /// turns into the default. Saved for every card, read only where the card offers it.
        /// </summary>
        public AIDifficulty AIDifficulty;

        /// <summary>The local pilot's own domain pick. <see cref="Domains.Blue"/> = never written.</summary>
        public Domains Domain;

        /// <summary>The local pilot's own hull. <see cref="VesselClassType.Random"/> = never written.</summary>
        public VesselClassType Vessel;

        /// <summary>True once a launch authority has written the host half.</summary>
        public bool HasHostTerms;

        /// <summary>True once any pilot has written their own half.</summary>
        public bool HasPilotChoice;

        public static LaunchPreference Empty(GameModes mode) => new()
        {
            GameMode  = mode,
            AIDomains = new List<Domains>(),
            Domain    = Domains.Blue,
            Vessel    = VesselClassType.Random,
        };

        /// <summary>This record with the host half replaced. The pilot half is written too,
        /// because the host is also a pilot and just pressed Start.</summary>
        public readonly LaunchPreference WithHostTerms(int intensity, int domainCount,
                                                       IList<Domains> aiDomains,
                                                       AIDifficulty aiDifficulty,
                                                       Domains domain, VesselClassType vessel,
                                                       IList<bool> aiPlacedByHand = null)
        {
            var next = WithPilotChoice(domain, vessel);
            next.Intensity    = intensity;
            next.DomainCount  = domainCount;
            next.AIDomains    = aiDomains != null ? new List<Domains>(aiDomains) : new List<Domains>();
            next.AIPlacedByHand = aiPlacedByHand != null ? new List<bool>(aiPlacedByHand) : new List<bool>();
            next.AIDifficulty = aiDifficulty;
            next.HasHostTerms = true;
            return next;
        }

        /// <summary>This record with only the pilot half replaced; the host half survives.</summary>
        public readonly LaunchPreference WithPilotChoice(Domains domain, VesselClassType vessel)
        {
            var next = this;
            next.AIDomains      = AIDomains != null ? new List<Domains>(AIDomains) : new List<Domains>();
            next.AIPlacedByHand = AIPlacedByHand != null ? new List<bool>(AIPlacedByHand) : null;
            next.Domain         = domain;
            next.Vessel         = vessel;
            next.HasPilotChoice = true;
            return next;
        }
    }

    /// <summary>
    /// The pure half of applying a <see cref="LaunchPreference"/>: every rule that turns a saved
    /// wish into a value the panel may legally seed. Kept free of Unity objects so the edit-mode
    /// suite can hold each rule (<c>HomeHubPreferenceTests</c>), and so the modal applies a
    /// preference through the same clamps a live press goes through rather than a second copy.
    /// </summary>
    public static class LaunchPreferenceRules
    {
        /// <summary>
        /// The intensity to open on. A never-written record opens on the card's minimum, exactly
        /// as before; a written one is clamped to the card's range AND to what this player has
        /// unlocked - a saved 4 on a mode whose 3 and 4 are still locked opens on 2, never on a
        /// dimmed button that the row would then draw as selected.
        /// </summary>
        public static int ResolveIntensity(int saved, int cardMin, int cardMax, int maxUnlocked)
        {
            // Never below the card's minimum, written record or not. The unwritten branch used to clamp the minimum
            // into [cardMin, ceiling], and with a ceiling under the minimum (0 for a mode this player has not
            // unlocked) Mathf.Clamp answers the CEILING: the card opened with no button lit and launched intensity 0.
            int ceiling = Mathf.Max(cardMin, Mathf.Min(cardMax, maxUnlocked));
            return Mathf.Clamp(saved <= 0 ? cardMin : saved, cardMin, ceiling);
        }

        /// <summary>
        /// The AI placements to restore: only real playable domains (never the Blue sentinel), in
        /// their saved order, cut to the seats the card still has free above the humans present.
        /// A party that grew since the last launch simply gets fewer of its bots back.
        /// </summary>
        public static List<Domains> ResolveAiPlacements(IList<Domains> saved, int freeSeats) =>
            ResolveAiPlacements(saved, null, freeSeats, AllTeams, out _);

        /// <summary>
        /// <see cref="ResolveAiPlacements(IList{Domains}, int)"/> with each kept bot's by-hand flag carried beside it
        /// (<paramref name="savedPlacedByHand"/> is read in step with <paramref name="saved"/>; a missing flag, as on
        /// a record saved before the flags existed, restores the bot as a default seat). No card: every playable team
        /// is kept. The panel restores through the overload that takes the card's teams.
        /// </summary>
        public static List<Domains> ResolveAiPlacements(IList<Domains> saved, IList<bool> savedPlacedByHand,
                                                        int freeSeats, out List<bool> placedByHand) =>
            ResolveAiPlacements(saved, savedPlacedByHand, freeSeats, AllTeams, out placedByHand);

        /// <summary>
        /// The placements and their by-hand flags, held to the teams the card seats (<paramref name="teamsOnCard"/>:
        /// its first teams in Jade, Ruby, Gold order, as <see cref="ResolvePilotDomain"/> reads it).
        ///
        /// <para>A bot saved on a team the card does not seat keeps its SEAT and loses its place: it comes back as a
        /// default seat on the card's first team, and the panel's reconcile then deals it among the card's teams as it
        /// deals every default seat. A record an older build wrote can hold one - its panel offered Gold on a two-team
        /// card, which the panel no longer does (<c>CardSeatsTeam</c>) - and restoring it where it stood showed an AI
        /// on a team the panel does not offer and seated it there, on a team the mode never scores (the spawn honours
        /// a placed domain past the domain count). The roster keeps its size, as it does when a by-hand flag is
        /// missing.</para>
        /// </summary>
        public static List<Domains> ResolveAiPlacements(IList<Domains> saved, IList<bool> savedPlacedByHand,
                                                        int freeSeats, int teamsOnCard, out List<bool> placedByHand)
        {
            var result = new List<Domains>();
            placedByHand = new List<bool>();
            if (saved == null || freeSeats <= 0) return result;

            for (int i = 0; i < saved.Count; i++)
            {
                var d = saved[i];
                if (result.Count >= freeSeats) break;
                if (d == Domains.Blue) continue;
                int team = Array.IndexOf(GameDataSOActiveDomains, d);
                if (team < 0) continue;
                bool seated = team < teamsOnCard;
                result.Add(seated ? d : GameDataSOActiveDomains[0]);
                placedByHand.Add(seated && savedPlacedByHand != null && i < savedPlacedByHand.Count && savedPlacedByHand[i]);
            }
            return result;
        }

        /// <summary>Every playable team: the bound for a caller that holds no card.</summary>
        static int AllTeams => GameDataSOActiveDomains.Length;

        /// <summary>
        /// The domain count to restore. It must cover every placed bot's domain (a saved Gold
        /// placement needs all three), sit inside the card's own window, and never fall below
        /// the mode's minimum. A never-written record answers the caller's default.
        /// </summary>
        public static int ResolveDomainCount(int saved, int fallback, int minForGame, int max,
                                             IList<Domains> placements)
        {
            int prefix = DomainPrefixCount(placements);
            int floor  = Mathf.Max(minForGame, prefix);
            int wanted = saved > 0 ? saved : fallback;
            return Mathf.Clamp(Mathf.Max(wanted, floor), minForGame, Mathf.Max(minForGame, max));
        }

        /// <summary>
        /// The pilot's own domain to restore, or <see cref="Domains.Jade"/> - the value the commit
        /// already put every human on - when the saved pick is unwritten or is a team the card
        /// does not seat (<paramref name="teamsOnCard"/>: its first teams in Jade, Ruby, Gold order;
        /// Astro League seats two).
        /// <para>Never the match's domain COUNT. It was, from when a tile outside the count was dimmed; every
        /// tile the card seats is pickable now and a pick widens the match at the spawn, so a solo pilot who
        /// launched on Gold (a count of 1) came back to a card showing them on Jade (Yash, 2026-12-13: what
        /// was set is what comes back; Skim Race, seed 2098106073).</para>
        /// </summary>
        public static Domains ResolvePilotDomain(Domains saved, int teamsOnCard)
        {
            if (saved == Domains.Blue) return Domains.Jade;
            int index = Array.IndexOf(GameDataSOActiveDomains, saved);
            if (index < 0 || index >= teamsOnCard) return Domains.Jade;
            return saved;
        }

        /// <summary>How many of the Jade -> Ruby -> Gold prefix the placements need.</summary>
        public static int DomainPrefixCount(IList<Domains> placements)
        {
            int need = 0;
            if (placements == null) return 0;
            foreach (var d in placements)
            {
                int index = Array.IndexOf(GameDataSOActiveDomains, d);
                if (index >= 0) need = Mathf.Max(need, index + 1);
            }
            return need;
        }

        // The playable set in prefix order - GameDataSO's own, never a second copy of it. Blue
        // is the "no team" sentinel and is absent from it.
        static Domains[] GameDataSOActiveDomains => CosmicShore.Utility.GameDataSO.ActiveDomains;
    }
}
