// ─────────────────────────────────────────────────────────────────────────────
// RosterMarks.cs
// Writes every change the player SEES on the Online list and in the party tree into the test log.
//
// WHY (Yash, 2026-12-04): in the four-player tries "the UI is updating very late" - who is in the
// party, who left, "PARTY FULL" on a pilot in nobody's party. The test log held each machine's own
// lifecycle (party state, clientApproved, bounce), but nothing about what the OTHER screens showed
// and when. With these marks the merged timeline (Tools/Build/net_logs.py show) puts the cause
// (Dragun's `party JoiningParty->InParty`) and the effect (Lion's `partyAdd Dragun`) side by side,
// so the lag is read in seconds instead of guessed.
//
// WHAT IT MARKS (verbs in Tools/Build/net_scenarios.py MARKS):
//   onlineAdd <row>     a pilot appeared on the Online list
//   onlineRow <row>     a listed pilot's row changed (party size, match, joinable)
//   onlineRemove <name> a pilot left the Online list
//   partyAdd <name>     a pilot appeared in the party tree     partyRemove <name>  ... left it
//   onlineCleared / partyCleared  the whole list was emptied (sign-out, a single scene load)
//   <row> is "<name> <count>/<max>[ ours][ in match][ no join]" - "ours" when the pilot advertises the
//   party session we are in, which is how a joiner shows before the party tree has them.
//
// HOW: the two lists are SOAP lists; HostConnectionService and PartyMemberService change a row by
// RemoveAt + Insert (the indexer raises nothing), so a removal is held until the next frame and only
// marked if no add of the same player followed it. Never reads UGS, never logs a player or session id.
//
// THREAD SAFETY: main thread only, like the lists.
// ─────────────────────────────────────────────────────────────────────────────

using System;
using System.Collections.Generic;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Marks what the Online list and the party tree show, as it changes, on the multiplayer test log
    /// (<see cref="NetSessionRecorder"/>). Attach once per Play; the lists drop their subscribers at the Play
    /// boundaries.
    /// </summary>
    public sealed class RosterMarks
    {
        readonly string _prefix;
        readonly Func<string> _ourPartySession;
        readonly Func<string> _localPlayerId;
        readonly Action<string, string> _mark;
        readonly Dictionary<string, (string name, string row)> _shown = new();
        readonly HashSet<string> _pendingRemoval = new();
        bool _flushQueued;

        /// <summary>Marks raised, by the tests' clock.</summary>
        public int Marks { get; private set; }

        public RosterMarks(string prefix, Func<string> ourPartySession, Func<string> localPlayerId,
            Action<string, string> mark)
        {
            _prefix = prefix;
            _ourPartySession = ourPartySession ?? (() => string.Empty);
            _localPlayerId = localPlayerId ?? (() => string.Empty);
            _mark = mark;
        }

        /// <summary>Subscribes a marker to each of the two lists of <paramref name="data"/>. Play mode only.</summary>
        public static void Attach(HostConnectionDataSO data, Func<string> ourPartySession)
        {
            if (data == null || !Application.isPlaying) return;
            Func<string> local = () => data.LocalPlayerId;
            Wire(data.OnlinePlayers, new RosterMarks("online", ourPartySession, local, NetSessionRecorder.Mark));
            Wire(data.PartyMembers, new RosterMarks("party", ourPartySession, local, NetSessionRecorder.Mark));
        }

        static void Wire(ScriptableListPartyPlayerData list, RosterMarks marks)
        {
            if (list == null) return;
            list.OnItemAdded   += marks.Added;
            list.OnItemRemoved += p => { marks.Removed(p); marks.QueueFlush(); };
            list.OnCleared     += marks.Cleared;
        }

        /// <summary>A row was added: a new pilot, or the second half of a row update.</summary>
        public void Added(PartyPlayerData p)
        {
            if (string.IsNullOrEmpty(p.PlayerId)) return;
            string name = Name(p);
            string row = _prefix == "online" ? DescribeOnline(p, _ourPartySession()) : name;
            _pendingRemoval.Remove(p.PlayerId);
            bool known = _shown.TryGetValue(p.PlayerId, out var was);
            _shown[p.PlayerId] = (name, row);
            if (!known) Mark("Add", row);
            else if (was.row != row) Mark("Row", row);
        }

        /// <summary>A row was removed; marked by <see cref="Flush"/> unless the same pilot is added back first.</summary>
        public void Removed(PartyPlayerData p)
        {
            if (!string.IsNullOrEmpty(p.PlayerId) && _shown.ContainsKey(p.PlayerId)) _pendingRemoval.Add(p.PlayerId);
        }

        /// <summary>Marks every removal no add followed. Runs a frame after the removal in Play.</summary>
        public void Flush()
        {
            _flushQueued = false;
            if (_pendingRemoval.Count == 0) return;
            foreach (var id in _pendingRemoval)
            {
                Mark("Remove", _shown[id].name);
                _shown.Remove(id);
            }
            _pendingRemoval.Clear();
        }

        public void Cleared()
        {
            _pendingRemoval.Clear();
            if (_shown.Count == 0) return;
            _shown.Clear();
            Mark("Cleared", null);
        }

        void QueueFlush()
        {
            if (_flushQueued) return;
            _flushQueued = true;
            FlushNextFrameAsync().Forget();
        }

        async UniTaskVoid FlushNextFrameAsync()
        {
            await UniTask.Yield(PlayerLoopTiming.LastPostLateUpdate);
            Flush();
        }

        void Mark(string verb, string detail)
        {
            Marks++;
            _mark?.Invoke(_prefix + verb, detail);
        }

        string Name(PartyPlayerData p)
        {
            string name = string.IsNullOrEmpty(p.DisplayName) ? "Pilot" : p.DisplayName;
            return p.PlayerId == _localPlayerId() ? name + " (you)" : name;
        }

        /// <summary>One Online row as the player reads it: size, whether it is our party, in a match, joinable.</summary>
        public static string DescribeOnline(PartyPlayerData p, string ourPartySession)
        {
            string name = string.IsNullOrEmpty(p.DisplayName) ? "Pilot" : p.DisplayName;
            string row = $"{name} {p.PartyMemberCount}/{p.PartyMaxSlots}";
            if (!string.IsNullOrEmpty(ourPartySession) && p.PartySessionId == ourPartySession) row += " ours";
            if (p.IsInMatch) row += " in match";
            if (!p.HasJoinableSession) row += " no join";
            return row;
        }
    }
}
