using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.UI;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Ark Race for squads of people, each racing their own Ark (Shombith, 2026-12-08: "3 squads can play this ark racing
    /// voyage, so 3 squads controlling separate arks"; Frogma Rev 181, picked 2026-12-08: Lobby A, HUD C, End A; the
    /// networking plan's step 1):
    /// <list type="bullet">
    /// <item><b>Squads.</b> In the lobby each person joins an Ark (<see cref="VoyageLobbyLink.PickSquad"/>); their vessel and
    /// their machine's own Ark fly that Ark's domain, and the race's Arks stand in one order on every machine
    /// (<see cref="ArkRaceRoutes.Order"/>), so every machine deals the same lanes.</item>
    /// <item><b>Three Arks, the host's.</b> The host sails all three and sends where each is a few times a second
    /// (<see cref="VoyageRaceLink"/>); every friend's machine keeps its three Arks on the host's, its own among them.</item>
    /// <item><b>One start.</b> Every person presses Ready; the host counts them and its countdown starts every machine's.</item>
    /// <item><b>Holds.</b> A friend racing for another Ark than the host's reports each crystal it banks with its Ark; the
    /// host credits that Ark's hold, and every machine reads the three holds from the host's tally.</item>
    /// <item><b>Crews.</b> The AI flies only the seats of an Ark nobody holds.</item>
    /// <item><b>Rival calls</b> (HUD C): what the other Arks do, in a short feed under the standings' far side, and how many
    /// people race for each Ark on the standings.</item>
    /// </list>
    /// Not yet (the plan's later steps): strikes on another squad's Ark shared between machines, crystals by id, crew
    /// vessels' seats in the lobby, and the next race with the same squads.
    /// </summary>
    public sealed partial class VoyageRun
    {
        const float RaceArksSendSeconds = 0.2f;
        /// <summary>A friend's Ark closes this share of the gap per second's worth of 1/time constant.</summary>
        const float RaceArksCatchUpSeconds = 0.6f;
        const float RaceArksDeadband = 2f;
        /// <summary>Over this gap the two worlds disagree: the friend's Ark sails its own course.</summary>
        const float RaceArksGiveUp = 9000f;
        const double RaceArksStaleSeconds = 1.5;
        /// <summary>The host starts the race this long after its own Ready even if a friend never pressed (a friend still
        /// loading, or gone without the session noticing).</summary>
        const float RaceReadyGraceSeconds = 45f;
        const int RaceCallsShown = 4;

        /// <summary>The race index of the host's squad's Ark (this machine's on the host and solo).</summary>
        int _raceHostArk;
        /// <summary>How many people race for each Ark (by race index).</summary>
        readonly int[] _racePeople = new int[ArkRaceRoutes.Arks];
        /// <summary>The host: the names of the people of the other squads whose banked crystals it counts.</summary>
        readonly HashSet<string> _raceSquadPeople = new();
        readonly HashSet<ulong> _raceReadyClients = new();
        bool _raceLinkHooked;
        float _raceArksSendAt, _raceHostReadyAt = -1f, _racePeopleAt;
        readonly Vector3[] _raceArkLast = new Vector3[ArkRaceRoutes.Arks];
        float _raceArkLastAt = -1f;
        VoyageRaceArks _raceHeard;
        bool _raceHeardAny;
        readonly bool[] _raceSnapped = new bool[ArkRaceRoutes.Arks];
        // The rival calls, newest first, and each Ark's hold when last called.
        readonly List<VoyageRaceCall> _raceCalls = new();
        readonly int[] _raceCalledHold = new int[ArkRaceRoutes.Arks];
        int _raceCallsVersion;

        /// <summary>A friend racing for another Ark than the host's: its Ark's hold and crew come from the host.</summary>
        bool RaceSplitSquad => _following && _arkRace != null && _raceYou != _raceHostArk;

        /// <summary>The squad's own Ark's hold: its own count, or the host's for her when the friend races for another
        /// Ark than the host's (the host adds every person of her squad and her AI crew).</summary>
        int RaceOwnHold()
        {
            if (RaceSplitSquad) return Mathf.Max(0, _raceHostHold[_raceYou]);
            return _raid.Total;
        }

        // ── Begin and clear ──────────────────────────────────────────────────

        /// <summary>The race begins: whose Ark is the host's, how many people race for each, and the Ready count.</summary>
        void BeginRaceSquads(Domains own)
        {
            _raceHostArk = _following ? ArkRaceRoutes.IndexOf(VoyageLobbyLink.ArkDomain) : _raceYou;
            _raceSquadPeople.Clear();
            _raceReadyClients.Clear();
            _raceCalls.Clear();
            _raceCallsVersion++;
            _raceHeardAny = false;
            _raceHostReadyAt = -1f;
            _raceArkLastAt = -1f;
            System.Array.Clear(_raceSnapped, 0, _raceSnapped.Length);
            System.Array.Clear(_raceCalledHold, 0, _raceCalledHold.Length);
            CountRacePeople(own);
            HookRaceLink(true);
            // The host waits for every person in the session; a friend waits for the host's start (StartNow).
            var nm = NetworkManager.Singleton;
            bool party = nm != null && nm.IsListening;
            if (_following) _arkRace.NeedReady(int.MaxValue);
            else _arkRace.NeedReady(party ? nm.ConnectedClientsIds.Count : 1);
        }

        void CountRacePeople(Domains own)
        {
            var nm = NetworkManager.Singleton;
            bool party = nm != null && nm.IsListening;
            for (int i = 0; i < ArkRaceRoutes.Arks; i++)
                _racePeople[i] = party ? VoyageLobbyLink.PeopleIn(ArkRaceRoutes.Order[i]) : 0;
            // This machine's own pilot races for its own Ark, whatever the lobby last said.
            int you = ArkRaceRoutes.IndexOf(own);
            if (_racePeople[you] < 1) _racePeople[you] = 1;
        }

        void HookRaceLink(bool on)
        {
            if (on == _raceLinkHooked) return;
            _raceLinkHooked = on;
            if (on)
            {
                VoyageRaceLink.EnsureListening();
                VoyageRaceLink.ArksReceived += OnRaceArks;
                VoyageRaceLink.ReadyReceived += OnRaceReady;
            }
            else
            {
                VoyageRaceLink.ArksReceived -= OnRaceArks;
                VoyageRaceLink.ReadyReceived -= OnRaceReady;
            }
        }

        /// <summary>The squads' state goes with the race.</summary>
        void ClearRaceSquads()
        {
            HookRaceLink(false);
            _raceSquadPeople.Clear();
            _raceReadyClients.Clear();
            _raceCalls.Clear();
            _raceCallsVersion++;
            _raceHeardAny = false;
            System.Array.Clear(_racePeople, 0, _racePeople.Length);
        }

        // ── Every frame ──────────────────────────────────────────────────────

        /// <summary>Once a frame while a race stands (from <see cref="TickParty"/>): the host sends its three Arks and starts
        /// the race once every person is ready; a friend keeps its three Arks on the host's and starts with it.</summary>
        void TickRaceSquadSync()
        {
            if (_arkRace == null) return;
            VoyageRaceLink.EnsureListening();
            if (Time.unscaledTime >= _racePeopleAt)
            {
                _racePeopleAt = Time.unscaledTime + 1f;
                var own = Ark;
                if (own) CountRacePeople(own.Domain);
            }
            if (_following) FollowRaceArks();
            else SendRaceArks();
            TickRaceCalls();
        }

        void SendRaceArks()
        {
            var nm = NetworkManager.Singleton;
            if (!VoyageCourseLink.HostWithParty) return;
            // Every person ready, or the host's own Ready long enough ago: the host's race starts, and every friend's with it.
            if (_arkRace.State == VoyageArkRace.Phase.Held)
            {
                _arkRace.NeedReady(nm.ConnectedClientsIds.Count);
                if (_raceHostReadyAt >= 0f && Time.unscaledTime - _raceHostReadyAt > RaceReadyGraceSeconds) _arkRace.StartNow();
            }
            float now = Time.unscaledTime;
            if (now < _raceArksSendAt) return;
            _raceArksSendAt = now + RaceArksSendSeconds;
            var arks = VoyageRaceArks.Make();
            arks.ServerTime = VoyageCourseLink.ServerTimeNow;
            arks.Phase = (byte)_arkRace.State;
            for (int i = 0; i < ArkRaceRoutes.Arks; i++)
            {
                var ark = _raceArks[i];
                if (!ark) continue;
                var p = ark.CoursePosition;
                arks.Has[i] = true;
                arks.Position[i] = p;
                arks.Rotation[i] = ark.CourseRotation;
                arks.Velocity[i] = _raceArkLastAt >= 0f && now > _raceArkLastAt ? (p - _raceArkLast[i]) / (now - _raceArkLastAt) : ark.Forward * ark.Speed;
                _raceArkLast[i] = p;
            }
            _raceArkLastAt = now;
            VoyageRaceLink.SendArks(arks);
        }

        void OnRaceArks(VoyageRaceArks arks)
        {
            if (!_active || !_following || _arkRace == null) return;
            if (_raceHeardAny && arks.ServerTime < _raceHeard.ServerTime) return;   // an older one arrived late
            _raceHeard = arks;
            _raceHeardAny = true;
        }

        /// <summary>A friend: the host's race started, so this one does; and each of the three Arks is pulled to the host's.</summary>
        void FollowRaceArks()
        {
            if (!_raceHeardAny) return;
            if (_raceHeard.Phase >= (byte)VoyageArkRace.Phase.Countdown && _arkRace.StartNow() && _raceGun && Lines != null)
                _raceGun.Waiting(string.Empty);
            double age = VoyageCourseLink.ServerTimeNow - _raceHeard.ServerTime;
            if (age < 0) age = 0;
            if (age > RaceArksStaleSeconds) return;
            float blend = 1f - Mathf.Exp(-Time.deltaTime / RaceArksCatchUpSeconds);
            for (int i = 0; i < ArkRaceRoutes.Arks; i++)
            {
                var ark = _raceArks[i];
                if (!ark || !_raceHeard.Has[i] || ark.IsHullLost) continue;
                var target = _raceHeard.Position[i] + _raceHeard.Velocity[i] * (float)age;
                float gap = Vector3.Distance(ark.CoursePosition, target);
                // The first pose puts her where the host's is (her start beside her rivals is the host's, not this
                // machine's); after that she is pulled, as the party's one Ark is (VoyageArkSync).
                if (!_raceSnapped[i])
                {
                    _raceSnapped[i] = true;
                    ark.FollowPose(target, _raceHeard.Rotation[i], 1f);
                    continue;
                }
                if (gap < RaceArksDeadband || gap > RaceArksGiveUp) continue;
                ark.FollowPose(target, _raceHeard.Rotation[i], blend);
            }
        }

        /// <summary>The host heard a friend press Ready.</summary>
        void OnRaceReady(ulong client)
        {
            if (!_active || _following || _arkRace == null) return;
            if (!_raceReadyClients.Add(client)) return;
            _arkRace.Ready("client-" + client);
            ShowRaceWaiting();
        }

        /// <summary>Under the Ready panel once this machine's pilot is ready: how many still to press (the host counts), or
        /// that the host starts the race (a friend).</summary>
        void ShowRaceWaiting()
        {
            if (!_raceGun || Lines == null || _arkRace == null || _arkRace.State != VoyageArkRace.Phase.Held) return;
            var you = LocalVessel();
            if (!_arkRace.IsReady(you?.PlayerName ?? "you")) return;
            if (_following)
            {
                _raceGun.Waiting(Lines.RaceReadyWaitingHost);
                return;
            }
            _raceGun.Waiting(TemplateText.Fill(Lines.RaceReadyWaiting,
                "count", Mathf.Max(0, _arkRace.ReadyNeeded - _arkRace.ReadyCount).ToString()));
        }

        // ── Holds ────────────────────────────────────────────────────────────

        /// <summary>
        /// The host heard a friend who races for another Ark than the host's: a crystal it banked goes to that Ark's hold
        /// (with her AI crew's, in her tally). True when the report was that friend's (handled here, or dropped).
        /// </summary>
        bool RaceSquadReport(VoyagePartyReport report)
        {
            if (_arkRace == null || report.Squad == 0) return false;
            int i = ArkRaceRoutes.IndexOf((Domains)report.Squad);
            if (i == _raceYou) return false;
            if (report.Kind != VoyagePartyReport.ReportKind.Crystal || _arkRace.Arks[i].Out || !ArkRaceOn) return true;
            _raceSquadPeople.Add(report.PlayerName);
            if (!_raceCrewTally[i].Add(report.PlayerName, (Element)report.Element)) return true;
            if (_raceCrewTally[i].SeatOf(report.PlayerName) is { } seat) seat.Vessel = report.Vessel;
            _arkRace.SetHold(i, _raceCrewTally[i].Total);
            _tallyDirty = true;
            return true;
        }

        // ── Rival calls (HUD C) ──────────────────────────────────────────────

        /// <summary>A few times a second: an Ark that banked more since the last call is called ("Gold Ark banked 6").</summary>
        void TickRaceCalls()
        {
            if (Lines == null || !_arkRace.Moving) return;
            for (int i = 0; i < ArkRaceRoutes.Arks; i++)
            {
                if (i == _raceYou) continue;
                int hold = _arkRace.Arks[i].Hold;
                int was = _raceCalledHold[i];
                if (hold <= was) { _raceCalledHold[i] = hold; continue; }
                _raceCalledHold[i] = hold;
                RaceCall(i, TemplateText.Fill(Lines.RaceCallBanked, "ark", ArkName(i), "count", (hold - was).ToString(),
                    "hold", hold.ToString()), threat: false);
            }
        }

        /// <summary>A line on the rival feed in Ark <paramref name="ark"/>'s colour, newest on top.</summary>
        void RaceCall(int ark, string line, bool threat)
        {
            if (string.IsNullOrEmpty(line) || _arkRace == null) return;
            _raceCalls.Insert(0, new VoyageRaceCall
            {
                Line = line,
                Color = ToyFactory.DomainAccentColor(ToyFactory.Theme(_context), _arkRace.Arks[ark].Domain),
                Threat = threat,
            });
            if (_raceCalls.Count > RaceCallsShown) _raceCalls.RemoveAt(_raceCalls.Count - 1);
            _raceCallsVersion++;
        }

        /// <summary>The rival feed and the people per Ark, for the race HUD.</summary>
        void FillRaceSquads(ref VoyageObjective objective)
        {
            objective.RaceCalls = _raceCalls;
            objective.RaceCallsVersion = _raceCallsVersion;
        }
    }
}
