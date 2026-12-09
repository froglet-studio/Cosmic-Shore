using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The crew's morale moves when a voyage is decided, and only then (Docs/Voyages/CREW_MORALE.md): every end of a
    /// voyage shows a <see cref="VoyageScoreboard"/>, so this listens for one and settles the crew once a board
    /// (<see cref="CrewMoraleStore.Dock"/>). The seats are the ones the voyage sailed with
    /// (<see cref="VoyageSeatRecord"/>), each pilot's mood the voyage type's (<see cref="VoyageMood.Of"/>). A board that
    /// only banks (Docked) and a party friend's board (the host's crew is not theirs) settle nothing.
    /// </summary>
    public static class CrewMoraleDock
    {
        static VoyageScoreboard s_settled;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Hook()
        {
            s_settled = null;
            VoyageScoreboard.Changed -= OnBoard;
            VoyageScoreboard.Changed += OnBoard;
        }

        static void OnBoard(VoyageScoreboard board)
        {
            if (board == null || ReferenceEquals(board, s_settled)) return;
            s_settled = board;
            if (board.Following || board.Board == VoyageScoreboard.Kind.Docked) return;
            string key = VoyageSeatRecord.Key;
            var squad = VoyageSeatRecord.Get(key);
            if (squad == null) return;

            var seats = new List<CrewMoraleSeat>(SavedSquad.SlotCount);
            var info = TypeOf(key);
            for (int seat = 0; seat < SavedSquad.SlotCount; seat++)
            {
                if (!PilotLoadoutStore.TryGetPilot(squad.GetSlot(seat).PilotId, out var pilot) || pilot == null) continue;
                seats.Add(new CrewMoraleSeat { PilotId = pilot.Id, Faction = pilot.FactionType, Mood = VoyageMood.Of(info, pilot.FactionType) });
            }
            if (seats.Count == 0) return;

            var lines = CrewMoraleStore.Dock(seats, Voyage(board));
            CSDebug.LogVerbose(CSLogChannel.ToyBox, $"[Voyage] crew morale settled: {lines.Count} pilots moved after {board.Name}");
        }

        /// <summary>A board as the crew reads it: what work it was, whether it was won, whether the Ark fell.</summary>
        public static CrewVoyage Voyage(VoyageScoreboard board) => new()
        {
            Name = string.IsNullOrEmpty(board.Name) ? board.To : board.Name,
            To = board.To,
            Difficulty = board.Difficulty,
            ArkLost = board.Board == VoyageScoreboard.Kind.Lost,
            Won = board.Succeeded && board.Board != VoyageScoreboard.Kind.Lost,
            Rival = board.Rival,
            Work = board.Board switch
            {
                VoyageScoreboard.Kind.CrystalRun => CrewWork.Salvage,
                VoyageScoreboard.Kind.Escort => CrewWork.Escort,
                VoyageScoreboard.Kind.CoreHold => CrewWork.Hold,
                VoyageScoreboard.Kind.Bounty => CrewWork.Bounty,
                VoyageScoreboard.Kind.Heist => CrewWork.Heist,
                VoyageScoreboard.Kind.Leviathan => CrewWork.Leviathan,
                VoyageScoreboard.Kind.Lamplighter => board.LampPath == LampPath.Strip ? CrewWork.LampStrip : CrewWork.LampMend,
                _ => CrewWork.None,
            },
        };

        // The voyage type a seat record's key names: the escort's, or a job key's template (VoyageSeatRecord.JobKey).
        static VoyageTypeInfo TypeOf(string key)
        {
            if (string.IsNullOrEmpty(key)) return null;
            int bar = key.IndexOf('|');
            string type = key == VoyageSeatRecord.EscortKey ? NamedVoyage.EscortType : bar > 0 ? key.Substring(0, bar) : key;
            var content = VoyageContentSO.Load();
            return content ? content.Content?.VoyageType(type) : null;
        }
    }
}
