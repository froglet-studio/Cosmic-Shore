using System;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Core
{
    /// <summary>
    /// The crew's morale as this device knows it (<see cref="CrewMoraleState"/>, Docs/Voyages/CREW_MORALE.md): kept in
    /// PlayerPrefs as JSON beside the galaxy (<see cref="VoyageStore"/>) until the backend holds voyage records. The crew
    /// itself is the account's (<see cref="PilotLoadoutStore"/>): a pilot who leaves is discharged from it, one who is
    /// welcomed aboard is enlisted in it, and this record follows.
    /// </summary>
    public static class CrewMoraleStore
    {
        const string Key = "voyage.crew.morale.v1";

        static CrewMoraleState _state;
        static readonly List<PilotRecord> s_crew = new();
        static readonly List<string> s_pool = new();

        /// <summary>A morale, a request or the former crew changed.</summary>
        public static event Action Changed;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            _state = null;
            Changed = null;
        }

        /// <summary>The record, brought up to the crew: a pilot new to the crew starts at <see cref="CrewMorale.Start"/>,
        /// one no longer in it is forgotten, and the Ark's bunks are counted the first time a crew is seen.</summary>
        public static CrewMoraleState State
        {
            get
            {
                _state ??= Read();
                Sync(_state);
                return _state;
            }
        }

        static CrewMoraleState Read()
        {
            string json = PlayerPrefs.GetString(Key, string.Empty);
            CrewMoraleState state = null;
            if (!string.IsNullOrEmpty(json))
            {
                try
                {
                    state = JsonUtility.FromJson<CrewMoraleState>(json);
                }
                catch (ArgumentException e)
                {
                    CSDebug.LogWarning($"[Voyage] The saved crew morale would not read ({e.Message}); starting it again.");
                }
            }
            state ??= new CrewMoraleState();
            state.Normalize();
            return state;
        }

        static void Sync(CrewMoraleState state)
        {
            PilotLoadoutStore.GetCrew(s_crew);
            if (s_crew.Count == 0) return;      // the account has not loaded: keep what is known
            bool first = state.Bunks <= 0;
            if (first) state.Bunks = CrewMorale.BunksFor(s_crew.Count);
            foreach (var pilot in s_crew)
                if (!string.IsNullOrEmpty(pilot.Id) && state.Of(pilot.Id) == null)
                    state.Pilots.Add(new PilotMorale { Id = pilot.Id, New = !first });
            state.Pilots.RemoveAll(m => !Holds(m.Id));
            if (state.Bunks < s_crew.Count) state.Bunks = s_crew.Count;
        }

        static bool Holds(string id)
        {
            foreach (var pilot in s_crew)
                if (pilot.Id == id) return true;
            return false;
        }

        public static void Save()
        {
            if (_state == null) return;
            PlayerPrefs.SetString(Key, JsonUtility.ToJson(_state));
            PlayerPrefs.Save();
            Changed?.Invoke();
        }

        /// <summary>Forget the record (dev tooling and tests).</summary>
        public static void Clear()
        {
            _state = null;
            PlayerPrefs.DeleteKey(Key);
            PlayerPrefs.Save();
            Changed?.Invoke();
        }

        /// <summary>The crew's size now.</summary>
        public static int CrewCount
        {
            get
            {
                PilotLoadoutStore.GetCrew(s_crew);
                return s_crew.Count;
            }
        }

        public static int FreeBunks => Mathf.Max(0, State.Bunks - CrewCount);

        /// <summary>How many of the crew are one reluctant voyage from leaving.</summary>
        public static int ThinkingOfLeaving
        {
            get
            {
                int n = 0;
                foreach (var m in State.Pilots)
                    if (CrewMorale.ThinkingOfLeaving(m.Morale)) n++;
                return n;
            }
        }

        /// <summary>Ask a pilot to rest the next voyage (or take the ask back).</summary>
        public static void SetRest(string pilotId, bool rest)
        {
            var m = State.Of(pilotId);
            if (m == null || m.Rest == rest) return;
            m.Rest = rest;
            Save();
        }

        /// <summary>Whether the captain may let <paramref name="pilotId"/> go: never the captain, never under the crew floor.</summary>
        public static bool CanLetGo(string pilotId) =>
            !string.IsNullOrEmpty(pilotId) && PilotLoadoutStore.Captain?.Id != pilotId && CrewCount > CrewMorale.CrewFloor;

        /// <summary>The captain lets a pilot go: they join the former crew and leave the account's crew.</summary>
        public static bool LetGo(string pilotId) => CanLetGo(pilotId) && Part(pilotId, State.LastTo, true);

        static bool Part(string pilotId, string after, bool letGo)
        {
            if (!PilotLoadoutStore.TryGetPilot(pilotId, out var pilot) || pilot == null) return false;
            var state = State;
            state.Former.Insert(0, new FormerPilot
            {
                Id = pilot.Id,
                PaintedKey = pilot.PaintedKey,
                Name = pilot.DisplayName(),
                CallsignId = pilot.CallsignOrTemplate(),
                House = !string.IsNullOrEmpty(pilot.FactionId) ? FactionCatalog.NameOf(pilot.FactionId) : pilot.FactionName,
                After = after ?? string.Empty,
                LetGo = letGo,
                Record = JsonUtility.ToJson(pilot),
            });
            state.Pilots.RemoveAll(m => m.Id == pilot.Id);
            if (!PilotLoadoutStore.Discharge(pilot.Id)) return false;
            Save();
            return true;
        }

        /// <summary>Welcome a pilot who asked for a bunk. False with no free bunk, or when they cannot join.</summary>
        public static bool Welcome(JoinRequest request)
        {
            var state = State;
            if (request == null || FreeBunks <= 0) return false;
            var pilot = PilotLoadoutStore.Enlist(request.Key);
            if (pilot == null) return false;
            state.Requests.Remove(request);
            var m = State.Of(pilot.Id);
            if (m != null)
            {
                m.Morale = Mathf.Clamp(request.Morale, 1, CrewMorale.Max);
                m.New = true;
                m.History.Insert(0, new MoraleChange { Voyage = state.Voyages, Name = request.From ?? string.Empty, Why = MoraleReason.Joined });
            }
            Save();
            return true;
        }

        public static void Decline(JoinRequest request)
        {
            if (request == null || !State.Requests.Remove(request)) return;
            Save();
        }

        /// <summary>One pilot's line of <see cref="PreviewConscience"/>: who, how far their morale moves, and whether it
        /// takes them to 0 (they leave at the dock).</summary>
        public struct ConscienceLine
        {
            public string PilotId;
            public string Name;
            public int Delta;
            public bool Leaves;
        }

        /// <summary>
        /// What winning the Lamplighter on <paramref name="path"/> would do to each crew pilot, by their house
        /// (<see cref="VoyageLamplighter.MoraleShift"/>): the briefing's mood list and the end board's (Frogma Rev 180). Only
        /// the Lamplighter's own part; the seat's usual move is settled at the dock as for any voyage. Pilots it leaves
        /// unmoved are left out. Never the captain's leaving.
        /// </summary>
        public static void PreviewConscience(LampPath path, List<ConscienceLine> into)
        {
            into.Clear();
            var state = State;
            PilotLoadoutStore.GetCrew(s_crew);
            string captain = PilotLoadoutStore.Captain?.Id;
            foreach (var pilot in s_crew)
            {
                if (pilot == null || string.IsNullOrEmpty(pilot.Id)) continue;
                int delta = VoyageLamplighter.MoraleShift(path, pilot.FactionType);
                if (delta == 0) continue;
                int morale = state.Of(pilot.Id)?.Morale ?? CrewMorale.Start;
                into.Add(new ConscienceLine
                {
                    PilotId = pilot.Id,
                    Name = pilot.GivenName ?? string.Empty,
                    Delta = delta,
                    Leaves = morale + delta <= 0 && pilot.Id != captain,
                });
            }
        }

        /// <summary>
        /// A voyage was decided with <paramref name="seats"/> aboard: every crew pilot's morale moves
        /// (<see cref="CrewMorale.Settle"/>), who leaves is discharged into the former crew, and the record is saved.
        /// </summary>
        public static List<CrewMorale.Line> Dock(IReadOnlyList<CrewMoraleSeat> seats, in CrewVoyage voyage)
        {
            var state = State;
            PilotLoadoutStore.GetCrew(s_crew);
            var crew = new List<PilotRecord>(s_crew);
            PilotLoadoutStore.GetOutsiders(s_pool);
            var lines = CrewMorale.Settle(state, crew, seats, voyage, PilotLoadoutStore.Captain?.Id, s_pool);
            foreach (var line in lines)
                if (line.Left) Part(line.PilotId, voyage.Name, false);
            Save();
            return lines;
        }
    }
}
