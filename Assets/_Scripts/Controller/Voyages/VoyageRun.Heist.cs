using System.Collections.Generic;
using System.Threading;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.UI;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Heist (Docs/Voyages/HEIST_AND_LEVIATHAN.md section 1; Shombith, 2026-11-29: picked "Heist a rival Ark's heart"
    /// to replace the Crystal Run): a named voyage that sails its cells to where a rival crew's Ark lies at anchor. Her
    /// heart is the omni crystal in her reactor well, and her escorts (the crew's hulls, AI vessels in the crew's domain)
    /// guard her. The rules are <see cref="VoyageHeist"/>'s:
    /// <list type="bullet">
    /// <item>A seat that flies to her heart takes it; the crystal leaves her well and follows the carrier.</item>
    /// <item>A carrier who is silenced drops it where they are; it floats for any seat to take, and flies home to her
    /// when it is left too long.</item>
    /// <item>The carrier who reaches the squad's Ark banks it: her hold bursts as loose crystals and the heist is done.</item>
    /// <item>Her clock runs while her heart is in her; out of it she hunts the heart instead (she cannot run without it).
    /// When the clock runs out her crew sails her off.</item>
    /// </list>
    /// The crew's hulls build and fight by the rules every AI plays (PvP is petals only) and nothing here touches a vessel:
    /// the heart is a crystal drawn beside the carrier, not part of it. Every machine lays its own rival Ark and runs its own
    /// heist from the same numbers and the same seats, as a Bounty does.
    /// </summary>
    public sealed partial class VoyageRun
    {
        VoyageHeist _heist;
        RivalCrew _heistCrew;
        Domains _heistDomain;
        Vector3 _heistCentre;
        float _heistLeaveAt = -1f;
        /// <summary>Her hull is laid (or there is none to lay): her clock starts only now, so the flight out and the lay
        /// are not spent from it.</summary>
        bool _heistReady;
        readonly List<VesselClassType> _heistHulls = new();
        readonly List<IVessel> _heistEscorts = new();
        readonly VoyageRivalFix _heistFix = new();

        /// <summary>The heart: the omni crystal of her model, lifted out of her well while it is carried or loose, and
        /// where it sat in her (to put it back when it flies home).</summary>
        Transform _heart;
        Transform _heartWell;
        Vector3 _heartLocalPosition;
        Quaternion _heartLocalRotation;
        Vector3 _heartLocalScale;
        Vector3 _heartAt;

        /// <summary>How far above the carrier the heart rides, u.</summary>
        const float HeartRide = 14f;

        /// <summary>A named voyage that steals a rival Ark's heart: a Heist.</summary>
        static bool IsHeist(VoyageJob job) =>
            job is { IsNamed: true, IsReturn: false } && job.TemplateId == ScriptableObjects.VoyageToyDefinitionSO.HeistJobId
            && !string.IsNullOrEmpty(job.RivalId);

        /// <summary>The heist is on (met, not decided, the Ark standing).</summary>
        bool HeistOn => _heist is { Decided: false } && !_fallen;

        /// <summary>The Ark reached where the rival Ark lies (from <see cref="OnRouteEnded"/>): the heist begins.</summary>
        void BeginHeist(VoyageJob job)
        {
            ClearHeist();
            var ark = Ark;
            if (!_def || !ark) return;
            _heistCrew = Content?.Rival(job.RivalId);
            if (_heistCrew is not { SailsArk: true })
                CSDebug.LogWarning($"[Voyage] Heist '{job.VoyageId}' names rival '{job.RivalId}', which sails no Ark - there is " +
                                   "no heart to steal, and the heist is lost when her clock runs out.");
            _heist = new VoyageHeist(_def.Heist(VoyageSea.DifficultyOf(job)));
            _heistDomain = RivalDomain(_heistCrew, ark.Domain);
            _heistCentre = ark.Position + ark.transform.right * _def.BountyDistance + Vector3.up * 30f;

            var prefabs = _context?.VesselInitializer ? _context.VesselInitializer.VesselPrefabContainer : null;
            foreach (var name in _heistCrew?.Hulls ?? new List<string>())
            {
                if (_heistHulls.Count >= 3) break;
                if (!System.Enum.TryParse(name, true, out VesselClassType hull) || !VesselRequirement.IsConcrete(hull)) continue;
                if (prefabs && !prefabs.TryGetShipPrefab(hull, out _, reportMissing: false)) continue;
                _heistHulls.Add(hull);
                _heistEscorts.Add(null);
            }

            if (_heistCrew is { SailsArk: true }) LayHeistArk(ark).Forget();
            else _heistReady = true;
            SendHeistCrew(ark);
            FillHeistFix();
            if (Lines != null)
                VoyageToasts.Show(_sea, ArkwayVoyageHud.Mood.Event, TemplateText.Fill(Lines.ToastHeistArk, "ark", ArkLabel),
                    Lines.ToastHeistArkSub);
        }

        string ArkLabel => (_heistCrew?.ArkName ?? string.Empty).ToUpperInvariant();

        /// <summary>The host releases the crew's hulls round her, as AI vessels in the crew's domain (a Bounty's crew comes
        /// the same way). They go back with the stop's other rivals.</summary>
        void SendHeistCrew(Ark ark)
        {
            var swapper = _context?.VesselInitializer;
            if (_following || !swapper || NetworkManager.Singleton == null || !NetworkManager.Singleton.IsServer) return;
            for (int i = 0; i < _heistHulls.Count; i++)
            {
                int slot = i;
                var at = _heistCentre + Quaternion.AngleAxis(120f * i, ark.Forward) * Vector3.up * _def.BountySpread;
                var pose = new Pose(at, Quaternion.LookRotation(ark.Position - at, Vector3.up));
                swapper.RequestSpawnAiCompanion(_heistHulls[i], _heistDomain, pose, vessel =>
                {
                    if (!_active || _heist == null || _arrival == null) { swapper.DespawnAiCompanion(vessel); return; }
                    _rivalVessels.Add(vessel);
                    if (slot < _heistEscorts.Count) _heistEscorts[slot] = vessel;
                });
            }
        }

        /// <summary>Her Ark at anchor, full size so her mouth fits every vessel (every machine lays its own): drawn as the
        /// squad's model in the crew's domain, no reactor. Her heart is the model's own omni crystal.</summary>
        async UniTaskVoid LayHeistArk(Ark squad)
        {
            if (_arkCfg == null || !_arkCfg.PrismPrefab)
            {
                _heistReady = true;
                return;
            }
            _rivalArkCts = new CancellationTokenSource();
            var ct = _rivalArkCts.Token;
            var heading = squad.Forward;
            var rival = Ark.Create(_root, _heistCentre, Quaternion.LookRotation(heading, Vector3.up));
            _rivalArk = rival;
            rival.UseModel(_arkCfg.ArkModel, ToyFactory.Theme(_context));
            try
            {
                await rival.LayHullAsync(_arkCfg.PrismPrefab, _heistDomain,
                    Mathf.Max(30f, _arkCfg.ArkHullLength * _def.HeistArkScale), 0f, ct);
            }
            catch (System.OperationCanceledException)
            {
                return;
            }
            if (!rival || _rivalArk != rival || !HeistOn) return;
            _heistReady = true;
            rival.SetUnderway(false);
            var crystal = rival.Model ? rival.Model.ReactorCrystal : null;
            if (!crystal)
            {
                CSDebug.LogWarning("[Voyage] The heist's rival Ark has no reactor crystal - there is no heart to steal, and " +
                                   "the heist is lost when her clock runs out.");
                return;
            }
            _heart = crystal;
            _heartWell = crystal.parent;
            _heartLocalPosition = crystal.localPosition;
            _heartLocalRotation = crystal.localRotation;
            _heartLocalScale = crystal.localScale;
        }

        /// <summary>Where her heart is now: in her well, on its carrier, or where it fell.</summary>
        Vector3 HeartPosition()
        {
            if (_heist == null) return _heistCentre;
            switch (_heist.State)
            {
                case VoyageHeist.Phase.Carried:
                    var carrier = SeatNamed(_heist.Carrier);
                    return carrier != null && carrier.Transform ? carrier.Transform.position + carrier.Transform.up * HeartRide : _heartAt;
                case VoyageHeist.Phase.Loose:
                    return _heartAt;
                default:
                    if (_rivalArk && _rivalArk.Model) return _rivalArk.Model.ReactorPivot.position;
                    return _rivalArk ? _rivalArk.Position : _heistCentre;
            }
        }

        /// <summary>Every squad seat now (you, the AI wingmates, the party's humans).</summary>
        readonly List<IVesselStatus> _heistSeats = new();

        void SquadSeats(List<IVesselStatus> into, bool humansOnly = false)
        {
            into.Clear();
            var local = LocalVessel();
            if (local != null) into.Add(local);
            if (!humansOnly)
                foreach (var w in _wingmates)
                    if (Alive(w) is { } s) into.Add(s);
            foreach (var (status, _) in OtherHumans())
                if (status != null) into.Add(status);
        }

        IVesselStatus SeatNamed(string player)
        {
            if (string.IsNullOrEmpty(player)) return null;
            SquadSeats(_heistSeats);
            foreach (var s in _heistSeats)
                if (s.PlayerName == player) return s;
            return null;
        }

        /// <summary>Every frame at her: who takes the heart, who drops it, who banks it, her clock, her chase.</summary>
        void TickHeist()
        {
            if (_heist == null) return;
            if (_heist.Decided)
            {
                if (_heistLeaveAt > 0f && Time.time >= _heistLeaveAt) SendHeistCrewHome();
                return;
            }
            if (_fallen || _state.AtSea) return;

            var ark = Ark;
            Vector3 heart = HeartPosition();
            switch (_heist.State)
            {
                case VoyageHeist.Phase.Guarded:
                case VoyageHeist.Phase.Loose:
                {
                    // Nothing to take until her hull is laid and her heart burns in her well (the async lay): taken
                    // earlier, the heist was over before her crew even showed.
                    if (!_heart) break;
                    // The nearest seat in reach that is not silenced takes it: out of her well only a pilot (a human
                    // seat), a loose heart anyone (VoyageWingmateDuties.MayTakeHeart).
                    bool loose = _heist.State == VoyageHeist.Phase.Loose;
                    SquadSeats(_heistSeats, humansOnly: !VoyageWingmateDuties.MayTakeHeart(loose, human: false));
                    IVesselStatus taker = null;
                    float best = _def.HeistGrabRadius * _def.HeistGrabRadius;
                    foreach (var s in _heistSeats)
                    {
                        if (!s.Transform || VesselSilence.RemainingSeconds(s.PlayerName) > 0f) continue;
                        float d = (s.Transform.position - heart).sqrMagnitude;
                        if (d <= best) { best = d; taker = s; }
                    }
                    if (taker != null && _heist.Grab(taker.PlayerName)) Taken(taker);
                    break;
                }
                case VoyageHeist.Phase.Carried:
                {
                    var carrier = SeatNamed(_heist.Carrier);
                    if (carrier == null || !carrier.Transform || VesselSilence.RemainingSeconds(carrier.PlayerName) > 0f)
                    {
                        _heartAt = heart;
                        if (_heist.Drop()) Dropped();
                        break;
                    }
                    _heartAt = heart;
                    if (ark && (carrier.Transform.position - ark.Position).sqrMagnitude <= _def.HeistBankRadius * _def.HeistBankRadius
                        && _heist.Bank(carrier.PlayerName))
                    {
                        EndHeist();
                        return;
                    }
                    break;
                }
            }

            if (_heistReady && _heist.Tick(Time.deltaTime))
            {
                if (_heist.Returned) Returned();
                else
                {
                    EndHeist();
                    return;
                }
            }
            MoveHeart();
            ChaseHeart();
            FillHeistFix();
        }

        /// <summary>The heart rides above its carrier, or floats where it fell, turning slowly.</summary>
        void MoveHeart()
        {
            if (!_heart || _heist is not { State: VoyageHeist.Phase.Carried or VoyageHeist.Phase.Loose }) return;
            var to = HeartPosition();
            _heart.position = _heist.State == VoyageHeist.Phase.Carried
                ? Vector3.Lerp(_heart.position, to, 1f - Mathf.Exp(-12f * Time.deltaTime))
                : to;
            _heart.Rotate(Vector3.up, 60f * Time.deltaTime, Space.World);
        }

        /// <summary>Her heart is out of her: she comes after it (at anchor while it is in her).</summary>
        void ChaseHeart()
        {
            if (!_rivalArk || _rivalArk.TotalCount <= 0) return;
            bool hunting = _heist.State is VoyageHeist.Phase.Carried or VoyageHeist.Phase.Loose && _def.HeistChaseSpeed > 0f;
            if (!hunting)
            {
                if (_rivalArk.IsUnderway) _rivalArk.SetUnderway(false);
                return;
            }
            _rivalArk.SetSpeedProfile(_def.HeistChaseSpeed, _def.HeistChaseSpeed, 0f);
            _rivalArk.SetDestination(ChaseTarget(HeartPosition()));
            if (!_rivalArk.IsUnderway) _rivalArk.SetUnderway(true);
        }

        /// <summary>Where she sails after her heart: at it, but never nearer the squad's Ark than she lay at anchor less
        /// a third, so her hull never rams the squad's (a moving prism that hits another destroys both).</summary>
        Vector3 ChaseTarget(Vector3 heart)
        {
            var ark = Ark;
            if (!ark || !_def) return heart;
            float keep = _def.BountyDistance * (2f / 3f);
            Vector3 away = heart - ark.Position;
            if (away.sqrMagnitude >= keep * keep) return heart;
            if (away.sqrMagnitude < 1f) away = _rivalArk ? _rivalArk.Position - ark.Position : ark.transform.right;
            return ark.Position + away.normalized * keep;
        }

        void Taken(IVesselStatus taker)
        {
            if (_heart && _heart.parent != _root) _heart.SetParent(_root, true);
            if (Lines == null) return;
            bool you = taker == LocalVessel();
            VoyageToasts.Show(_sea, you ? ArkwayVoyageHud.Mood.Good : ArkwayVoyageHud.Mood.Event,
                TemplateText.Fill(Lines.ToastHeistTaken, "name", (taker.PlayerName ?? string.Empty).ToUpperInvariant()),
                Lines.ToastHeistTakenSub);
        }

        void Dropped()
        {
            if (Lines == null) return;
            VoyageToasts.Show(_sea, ArkwayVoyageHud.Mood.Threat, Lines.ToastHeistDropped, Lines.ToastHeistDroppedSub);
        }

        /// <summary>A loose heart flew home: back in her well, and her clock runs again.</summary>
        void Returned()
        {
            PutHeartBack();
            if (Lines == null) return;
            VoyageToasts.Show(_sea, ArkwayVoyageHud.Mood.Threat, Lines.ToastHeistReturned,
                TemplateText.Fill(Lines.ToastHeistReturnedSub, "ark", _heistCrew?.ArkName ?? string.Empty));
        }

        void PutHeartBack()
        {
            if (!_heart) return;
            if (!_heartWell)
            {
                Destroy(_heart.gameObject);
                _heart = null;
                return;
            }
            _heart.SetParent(_heartWell, false);
            _heart.localPosition = _heartLocalPosition;
            _heart.localRotation = _heartLocalRotation;
            _heart.localScale = _heartLocalScale;
        }

        void FillHeistFix()
        {
            if (_heist == null) return;
            _heistFix.Id = _heistCrew?.Id ?? string.Empty;
            _heistFix.Name = _heistCrew?.Name ?? string.Empty;
            _heistFix.ArkName = _heistCrew?.ArkName ?? string.Empty;
            _heistFix.Kind = VoyageRivalKind.Ark;
            _heistFix.Faction = _heistCrew?.Faction ?? FactionType.None;
            _heistFix.Temper = _heistCrew?.Temper ?? default;
            _heistFix.Act = _heist.State switch
            {
                VoyageHeist.Phase.Banked => VoyageRivalAct.Broken,
                VoyageHeist.Phase.Carried or VoyageHeist.Phase.Loose => VoyageRivalAct.Attacking,
                _ => VoyageRivalAct.Racing,
            };
            _heistFix.Hold = _heist.State == VoyageHeist.Phase.Banked ? 0 : _heist.Plan.Hold;
            _heistFix.Hull = _rivalArk ? _rivalArk.HealthFraction : 1f;
            _heistFix.BoundFor = PlaceName(_state?.Current?.To ?? _state?.At);
            _heistFix.Cell = Mathf.Max(1, LegCell(out _));
            _heistFix.Bearing = 90f;
            _heistFix.Escorts.Clear();
            for (int i = 0; i < _heistHulls.Count; i++)
            {
                var s = i < _heistEscorts.Count ? Alive(_heistEscorts[i]) : null;
                float left = s != null ? VesselSilence.RemainingSeconds(s.PlayerName) : 0f;
                _heistFix.Escorts.Add(new VoyageEscortFix
                {
                    Vessel = _heistHulls[i],
                    State = _heist.Decided ? VoyageEscortState.Running
                        : left > 0f ? VoyageEscortState.Silenced : VoyageEscortState.Guarding,
                    SilencedSeconds = Mathf.Max(0f, left),
                });
            }
            _rivals.Clear();
            _rivals.Add(_heistFix);
        }

        /// <summary>The heist is decided: banked, her hold bursts and she goes dark; escaped, her crew sails her off. The
        /// job resolves on it, and the end board asks what next.</summary>
        void EndHeist()
        {
            var job = _state.Current;
            bool banked = _heist.State == VoyageHeist.Phase.Banked;
            int spilled = banked ? _heist.Plan.Hold : 0;
            if (_heart)
            {
                Destroy(_heart.gameObject);
                _heart = null;
            }
            if (spilled > 0 && _rivalArk)
                SpillLoose(CurrentCell ? CurrentCell.transform : _root, _rivalArk.Position, spilled, _def.BountySpread,
                    new System.Random(VoyageRules.Hash(_state.Day, job?.VoyageId ?? string.Empty, "heist")));
            if (_rivalArk)
            {
                if (banked) _rivalArk.SetUnderway(false);
                else
                {
                    float speed = Mathf.Max(20f, _def.HeistChaseSpeed);
                    _rivalArk.SetSpeedProfile(speed, speed, 0f);
                    _rivalArk.SetDestination(_rivalArk.Position + _rivalArk.Forward * _def.BountyDistance * 3f);
                    _rivalArk.SetUnderway(true);
                }
            }
            FillHeistFix();
            if (Lines != null)
            {
                if (banked)
                    VoyageToasts.Show(_sea, ArkwayVoyageHud.Mood.Good, Lines.ToastHeistBanked,
                        TemplateText.Fill(Lines.ToastHeistBankedSub, "ark", _heistCrew?.ArkName ?? string.Empty));
                else
                    VoyageToasts.Show(_sea, ArkwayVoyageHud.Mood.Threat, TemplateText.Fill(Lines.ToastHeistEscaped, "ark", ArkLabel),
                        Lines.ToastHeistEscapedSub);
            }
            _heistLeaveAt = Time.time + _def.BountyLeaveSeconds;
            if (job == null) return;

            _held = banked;
            var r = VoyageRules.Resolve(_state, Content, banked ? JobOutcome.Succeeded : JobOutcome.Failed);
            Chronicle(r);
            Relic(r);
            SaveState();
            VoyageHarbour.RaiseChanged();

            var board = new VoyageScoreboard
            {
                Board = VoyageScoreboard.Kind.Heist,
                Succeeded = banked,
                To = PlaceName(job.To),
                Name = job.Title ?? string.Empty,
                Rival = _heistFix.Name,
                RivalArk = _heistFix.ArkName,
                Grabs = _heist.Grabs,
                Drops = _heist.Drops,
                Cells = _profile?.Count ?? job.Cells,
                Difficulty = VoyageSea.DifficultyOf(job),
                Seconds = Time.time - _legStartedAt,
                Hull = Ark ? Ark.HealthFraction : 1f,
                Breach = job.BreachHull,
                Pay = banked ? job.Pay : 0,
                Following = _following,
                Quote = PilotSays(banked ? Lines.ScoreQuoteMet : Lines.ScoreQuoteMissed),
            };
            AddRows(board);
            TellScreens(board, job);
            if (!_following)
            {
                var next = banked ? VoyageRaid.Venture(_state, Content, job) : null;
                if (next != null)
                {
                    board.NextCells = next.Cells;
                    board.NextDifficulty = VoyageSea.DifficultyOf(next);
                    board.Venture = () => SailOn(next);
                }
                board.Finish = SailHome;
            }
            VoyageScoreboard.Show(board);
        }

        /// <summary>The crew leaves after the heist: its hulls go back to the host, her Ark sails out of sight.</summary>
        void SendHeistCrewHome()
        {
            _heistLeaveAt = -1f;
            var swapper = _context?.VesselInitializer;
            foreach (var v in _heistEscorts)
            {
                if (v == null || Alive(v) == null) continue;
                _rivalVessels.Remove(v);
                if (swapper) swapper.DespawnAiCompanion(v);
            }
            _rivals.Clear();
            RetireRivalArk();
        }

        /// <summary>The stop is cleared (the hulls go back with its other rivals in <see cref="ClearStop"/>).</summary>
        void ClearHeist()
        {
            if (_heart)
            {
                // A heart out of her well is the run's; in her well it goes with her model.
                if (_heart.parent == _root) Destroy(_heart.gameObject);
                _heart = null;
            }
            _heartWell = null;
            if (_heist != null) RetireRivalArk();
            _heist = null;
            _heistCrew = null;
            _heistLeaveAt = -1f;
            _heistReady = false;
            _heistHulls.Clear();
            _heistEscorts.Clear();
            _heistSeats.Clear();
        }

        /// <summary>The live hulls of her crew (the wingmates' duty spreads over them).</summary>
        int LiveHeistHulls()
        {
            int n = 0;
            foreach (var v in _heistEscorts)
                if (Alive(v) != null) n++;
            return n;
        }

        /// <summary>The objective box at a Heist: on the way the Ark to reach; met, where her heart is and her clock.</summary>
        void FillHeistObjective(VoyageJob job, ref VoyageObjective objective)
        {
            objective.Goal = VoyageObjective.Kind.Heist;
            objective.To = PlaceName(job.To);
            objective.Name = job.Title;
            objective.Breach = job.BreachHull;
            objective.Hostile = objective.Cell > 0 && LegHostile(objective.Cell - 1);
            var crew = _heistCrew ?? Content?.Rival(job.RivalId);
            objective.Rival = crew?.Name ?? string.Empty;
            objective.RivalArk = crew?.ArkName ?? string.Empty;
            if (_heist == null || _state.AtSea) return;
            objective.RivalMet = true;
            objective.Heart = _heist.State;
            objective.RivalLeft = _heist.Left;
            objective.HeartReturnLeft = _heist.ReturnLeft;
            objective.Carrier = _heist.Carrier ?? string.Empty;
            objective.CarrierIsYou = _heist.State == VoyageHeist.Phase.Carried && LocalVessel() is { } you
                                     && you.PlayerName == _heist.Carrier;
        }
    }
}
