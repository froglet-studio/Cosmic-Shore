using System.Collections.Generic;
using System.Threading;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.UI;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Lamplighter at Lastlight (Docs/Voyages/LAMPLIGHTER.md; Shombith, 2026-12-08; Frogma Rev 180, briefing A and
    /// HUD A): a Brass Lantern Company merchant Ark lies broken at Lastlight, the last lit cell before the Dark. One lore,
    /// two named voyages, and the briefing picks which sails. The rules are <see cref="VoyageLamplighter"/>'s:
    /// <list type="bullet">
    /// <item><b>Mend her</b>: she lies with a share of her hull gone and her burst hold spilled across the cell as loose
    /// crystals. A pilot carries what they collect and banks it by flying to her; an AI wingmate's crystal goes straight
    /// into her. Each crystal banked regrows her hull toward whole (the world keeps the score, HUD A). Every element full:
    /// she relights and sails off under her own light.</item>
    /// <item><b>Strip her</b>: break her plates. At her break line her hold bursts and her Lamp (the omni crystal in her
    /// reactor well) floats free; a seat takes it, a silenced carrier drops it, and the carrier who reaches the squad's Ark
    /// banks it: the Lamp is stowed in the hold as an artifact.</item>
    /// <item>Her clock runs from the moment she is met; when it runs out the Dark takes her and the voyage is lost.</item>
    /// </list>
    /// What it does to the crew's mood is settled at the dock (<see cref="CrewMoraleDock"/>, <see cref="CrewMorale"/>) and
    /// previewed on the end board. Every machine lays its own Lamplighter from the same numbers, as a Heist does; the mend's
    /// tally is each machine's own (a party's tally is not synced yet: LAMPLIGHTER.md section 6).
    /// </summary>
    public sealed partial class VoyageRun
    {
        VoyageLamplighter _lamp;
        Domains _lampDomain;
        Vector3 _lampCentre;
        bool _lampReady;
        bool _lampHooked;
        float _lampLeaveAt = -1f;
        /// <summary>Mend: the plates taken off her when she was laid broken, and how many have grown back.</summary>
        int _lampBroken;
        int _lampRepaired;
        /// <summary>Strip: her Lamp (the omni crystal of her model) and where it is while loose.</summary>
        Transform _lampLight;
        Vector3 _lampAt;
        readonly List<Prism> _lampPrisms = new();
        readonly List<Element> _lampFilled = new();
        readonly List<IVesselStatus> _lampSeats = new();

        /// <summary>How far above the carrier the Lamp rides, u.</summary>
        const float LampRide = 14f;

        /// <summary>A named voyage of the Lamplighter, either path.</summary>
        static bool IsLamplighter(VoyageJob job) =>
            job is { IsNamed: true, IsReturn: false } && VoyageLamplighter.PathOf(job.TemplateId) != null;

        /// <summary>She is met and not decided, the Ark standing.</summary>
        bool LampOn => _lamp is { Decided: false } && !_fallen;

        /// <summary>The Ark reached Lastlight (from <see cref="OnRouteEnded"/>): she is met.</summary>
        void BeginLamplighter(VoyageJob job)
        {
            ClearLamplighter();
            var ark = Ark;
            var path = VoyageLamplighter.PathOf(job.TemplateId);
            if (!_def || !ark || path == null) return;
            _lamp = new VoyageLamplighter(path.Value, _def.Lamplighter(VoyageSea.DifficultyOf(job)));
            // A merchant's colour that is never the squad's: a strip must be able to break her.
            _lampDomain = RivalDomain(null, ark.Domain);
            _lampCentre = ark.Position + ark.transform.right * _def.BountyDistance + Vector3.up * 30f;
            LayLampArk(ark, job).Forget();
            HookLamp(true);
            if (Lines != null)
                VoyageToasts.Show(_sea, ArkwayVoyageHud.Mood.Event, Lines.ToastLampMet,
                    _lamp.Path == LampPath.Mend ? Lines.ToastLampMetMend : Lines.ToastLampMetStrip);
        }

        /// <summary>Her hull at anchor, full size, no reactor, dark. A mend lays her broken and spills her hold across the
        /// cell; a strip lays her whole. Her Lamp is the model's own omni crystal.</summary>
        async UniTaskVoid LayLampArk(Ark squad, VoyageJob job)
        {
            if (_arkCfg == null || !_arkCfg.PrismPrefab)
            {
                CSDebug.LogWarning("[Voyage] The Lamplighter has no Ark config or prism - she cannot be laid, and the Dark " +
                                   "takes her when her clock runs out.");
                _lampReady = true;
                return;
            }
            _rivalArkCts = new CancellationTokenSource();
            var ct = _rivalArkCts.Token;
            var lamp = Ark.Create(_root, _lampCentre, Quaternion.LookRotation(squad.Forward, Vector3.up));
            _rivalArk = lamp;
            lamp.UseModel(_arkCfg.ArkModel, ToyFactory.Theme(_context));
            try
            {
                await lamp.LayHullAsync(_arkCfg.PrismPrefab, _lampDomain,
                    Mathf.Max(30f, _arkCfg.ArkHullLength * _def.LampArkScale), 0f, ct);
            }
            catch (System.OperationCanceledException)
            {
                return;
            }
            if (!lamp || _rivalArk != lamp || !LampOn) return;
            lamp.SetUnderway(false);
            if (lamp.Model) lamp.Model.SetReactor(false);
            _lampLight = lamp.Model ? lamp.Model.ReactorCrystal : null;

            var rng = new System.Random(VoyageRules.Hash(_state.Day, job?.VoyageId ?? string.Empty, "lamplighter"));
            if (_lamp.Path == LampPath.Mend)
            {
                // Broken: the plates on her far side are gone (they grow back as the squad banks).
                int take = Mathf.RoundToInt(lamp.TotalCount * _lamp.Plan.BrokenShare);
                _lampPrisms.Clear();
                Vector3 far = _lampCentre + (_lampCentre - squad.Position).normalized * 200f;
                _lampBroken = lamp.TakeHullPrisms(take, far, Mathf.Max(1, lamp.TotalCount / 10), _lampPrisms);
                foreach (var prism in _lampPrisms)
                    if (prism && !prism.destroyed && !EnvironmentPrismPool.TryRelease(prism)) Destroy(prism.gameObject);
                _lampPrisms.Clear();
                var cell = CurrentCell;
                SpillLoose(cell ? cell.transform : _root, _lampCentre, _lamp.Plan.Spill, _def.BountySpread * 1.5f, rng,
                    cell ? cell.RuntimeData : null);
            }
            _lampReady = true;
        }

        void HookLamp(bool on)
        {
            if (on == _lampHooked) return;
            _lampHooked = on;
            if (on) ElementalCrystalImpactor.OnCrystalCollectedAs += OnLampCrystal;
            else ElementalCrystalImpactor.OnCrystalCollectedAs -= OnLampCrystal;
        }

        /// <summary>Mend: a squad seat collected a crystal. A pilot carries it to her; a wingmate's goes straight in.</summary>
        void OnLampCrystal(string playerName, Element element)
        {
            if (!_active || !LampOn || _lamp.Path != LampPath.Mend || !_lampReady || !IsSquadSeat(playerName)) return;
            if (!_lamp.Carry(playerName, element)) return;
            if (!IsHumanSeat(playerName)) BankLamp(playerName, you: false);
        }

        bool IsHumanSeat(string playerName)
        {
            if (LocalVessel() is { } you && you.PlayerName == playerName) return true;
            foreach (var (status, _) in OtherHumans())
                if (status != null && status.PlayerName == playerName) return true;
            return false;
        }

        /// <summary>Every frame at her: banks and spills (mend), her break, her Lamp (strip), her clock.</summary>
        void TickLamplighter()
        {
            if (_lamp == null) return;
            if (_lamp.Decided)
            {
                if (_lampLeaveAt > 0f && Time.time >= _lampLeaveAt)
                {
                    _lampLeaveAt = -1f;
                    RetireRivalArk();
                }
                return;
            }
            if (_fallen || _state.AtSea || !_lampReady) return;

            if (_lamp.Path == LampPath.Mend) TickMend();
            else TickStrip();
            if (_lamp.Decided) return;

            if (_lamp.Tick(Time.deltaTime)) EndLamplighter();
        }

        void TickMend()
        {
            SquadSeats(_lampSeats, humansOnly: true);
            float r = _def.LampBankRadius;
            Vector3 at = _rivalArk ? _rivalArk.Position : _lampCentre;
            var you = LocalVessel();
            foreach (var s in _lampSeats)
            {
                if (!s.Transform || _lamp.CarriedBy(s.PlayerName) <= 0) continue;
                // A silenced pilot drops what they carry back into the sea, for anyone to take again.
                if (VesselSilence.RemainingSeconds(s.PlayerName) > 0f)
                {
                    int lost = _lamp.Spill(s.PlayerName);
                    var cell = CurrentCell;
                    SpillLoose(cell ? cell.transform : _root, s.Transform.position, lost, _def.BountySpread * 0.3f,
                        new System.Random(VoyageRules.Hash(_state.Day, s.PlayerName, Time.frameCount.ToString())),
                        cell ? cell.RuntimeData : null);
                    continue;
                }
                if ((s.Transform.position - at).sqrMagnitude <= r * r) BankLamp(s.PlayerName, you: s == you);
                if (_lamp.Decided) return;
            }
        }

        /// <summary>Mend: <paramref name="seat"/> banks what it carries in her; her hull grows back with the mend, a filled
        /// element is called, and the last one relights her.</summary>
        void BankLamp(string seat, bool you)
        {
            int n = _lamp.Bank(seat, _lampFilled);
            if (n <= 0) return;
            if (_rivalArk)
            {
                int want = Mathf.RoundToInt(_lampBroken * _lamp.MendShare);
                while (_lampRepaired < want && _rivalArk.RepairOne()) _lampRepaired++;
            }
            if (Lines != null)
                foreach (var e in _lampFilled)
                    VoyageToasts.Show(_sea, ArkwayVoyageHud.Mood.Good,
                        TemplateText.Fill(Lines.ToastLampElement, "element",
                            VoyageHudColors.ElementName(Lines, e).ToUpperInvariant()),
                        _lamp.Short > 0 ? TemplateText.Fill(Lines.ToastLampElementSub, "left", _lamp.Short.ToString()) : string.Empty);
            if (you && Lines != null && _lampFilled.Count == 0)
                VoyageToasts.Show(_sea, ArkwayVoyageHud.Mood.Good,
                    TemplateText.Fill(Lines.ToastBanked, "count", n.ToString(), "done", _lamp.BankedTotal.ToString(),
                        "goal", _lamp.Goal.ToString()), string.Empty);
            if (_lamp.State == VoyageLamplighter.Phase.Relit) EndLamplighter();
        }

        void TickStrip()
        {
            switch (_lamp.State)
            {
                case VoyageLamplighter.Phase.Waiting:
                    if (_rivalArk && _rivalArk.TotalCount > 0 && _lamp.Hull(_rivalArk.HealthFraction)) Broke();
                    break;
                case VoyageLamplighter.Phase.Broken:
                {
                    if (!_lampLight) break;
                    SquadSeats(_lampSeats);
                    IVesselStatus taker = null;
                    float best = _def.LampGrabRadius * _def.LampGrabRadius;
                    foreach (var s in _lampSeats)
                    {
                        if (!s.Transform || VesselSilence.RemainingSeconds(s.PlayerName) > 0f) continue;
                        float d = (s.Transform.position - _lampLight.position).sqrMagnitude;
                        if (d <= best) { best = d; taker = s; }
                    }
                    if (taker != null && _lamp.Grab(taker.PlayerName) && Lines != null)
                        VoyageToasts.Show(_sea, taker == LocalVessel() ? ArkwayVoyageHud.Mood.Good : ArkwayVoyageHud.Mood.Event,
                            TemplateText.Fill(Lines.ToastLampTaken, "name", (taker.PlayerName ?? string.Empty).ToUpperInvariant()),
                            Lines.ToastLampTakenSub);
                    break;
                }
                case VoyageLamplighter.Phase.Carried:
                {
                    var carrier = SeatNamed(_lamp.Carrier);
                    if (carrier == null || !carrier.Transform || VesselSilence.RemainingSeconds(carrier.PlayerName) > 0f)
                    {
                        if (_lampLight) _lampAt = _lampLight.position;
                        if (_lamp.Drop() && Lines != null)
                            VoyageToasts.Show(_sea, ArkwayVoyageHud.Mood.Threat, Lines.ToastLampDropped, Lines.ToastLampDroppedSub);
                        break;
                    }
                    var ark = Ark;
                    if (ark && (carrier.Transform.position - ark.Position).sqrMagnitude <= _def.HeistBankRadius * _def.HeistBankRadius
                        && _lamp.BankLamp(carrier.PlayerName))
                    {
                        EndLamplighter();
                        return;
                    }
                    break;
                }
            }
            MoveLamp();
        }

        /// <summary>Strip: she broke. Her hold bursts and her Lamp leaves her well.</summary>
        void Broke()
        {
            var job = _state.Current;
            if (_rivalArk)
                SpillLoose(CurrentCell ? CurrentCell.transform : _root, _rivalArk.Position, _lamp.Plan.Hold, _def.BountySpread,
                    new System.Random(VoyageRules.Hash(_state.Day, job?.VoyageId ?? string.Empty, "lamp-hold")),
                    CurrentCell ? CurrentCell.RuntimeData : null);
            if (_lampLight)
            {
                _lampAt = _lampLight.position;
                _lampLight.SetParent(_root, true);
            }
            if (Lines != null)
                VoyageToasts.Show(_sea, ArkwayVoyageHud.Mood.Event, Lines.ToastLampBroke, Lines.ToastLampBrokeSub);
        }

        /// <summary>The Lamp rides above its carrier, or floats where it fell, turning slowly.</summary>
        void MoveLamp()
        {
            if (!_lampLight || _lamp.State is not (VoyageLamplighter.Phase.Carried or VoyageLamplighter.Phase.Broken)) return;
            if (_lamp.State == VoyageLamplighter.Phase.Carried && SeatNamed(_lamp.Carrier) is { Transform: { } t })
                _lampLight.position = Vector3.Lerp(_lampLight.position, t.position + t.up * LampRide,
                    1f - Mathf.Exp(-12f * Time.deltaTime));
            else
                _lampLight.position = _lampAt;
            _lampLight.Rotate(Vector3.up, 60f * Time.deltaTime, Space.World);
        }

        /// <summary>She is decided: relit (she sails off under her own light), stripped (the Lamp goes into the hold), or
        /// lost to the Dark (she sinks away). The job resolves, and the Dock end board shows the crew's mood.</summary>
        void EndLamplighter()
        {
            HookLamp(false);
            var job = _state.Current;
            bool won = _lamp.Won;
            var hold = _sea && _sea.Ark ? _sea.Ark.Hold : null;
            if (_lamp.State == VoyageLamplighter.Phase.Banked)
            {
                if (_lampLight)
                {
                    Destroy(_lampLight.gameObject);
                    _lampLight = null;
                }
                if (hold && !string.IsNullOrEmpty(_def.LampArtifact)) hold.Stow(_def.LampArtifact);
            }
            if (_rivalArk)
            {
                if (_lamp.State == VoyageLamplighter.Phase.Relit && _rivalArk.Model) _rivalArk.Model.SetReactor(true);
                // Relit she sails off; lost she sinks into the Dark; stripped she stays where she broke.
                if (_lamp.State != VoyageLamplighter.Phase.Banked)
                {
                    var away = _lamp.State == VoyageLamplighter.Phase.Relit
                        ? _rivalArk.Forward : -Vector3.up + _rivalArk.Forward * 0.3f;
                    _rivalArk.SetSpeedProfile(30f, 30f, 0f);
                    _rivalArk.SetDestination(_rivalArk.Position + away.normalized * _def.BountyDistance * 3f);
                    _rivalArk.SetUnderway(true);
                }
            }
            if (Lines != null)
            {
                var (head, sub, mood) = _lamp.State switch
                {
                    VoyageLamplighter.Phase.Relit => (Lines.ToastLampRelit, Lines.ToastLampRelitSub, ArkwayVoyageHud.Mood.Good),
                    VoyageLamplighter.Phase.Banked => (Lines.ToastLampBanked, Lines.ToastLampBankedSub, ArkwayVoyageHud.Mood.Good),
                    _ => (Lines.ToastLampLost, Lines.ToastLampLostSub, ArkwayVoyageHud.Mood.Threat),
                };
                VoyageToasts.Show(_sea, mood, head, sub);
            }
            _lampLeaveAt = Time.time + _def.BountyLeaveSeconds * 3f;
            if (job == null) return;

            _held = won;
            var r = VoyageRules.Resolve(_state, Content, won ? JobOutcome.Succeeded : JobOutcome.Failed);
            Chronicle(r);
            Relic(r);
            SaveState();
            VoyageHarbour.RaiseChanged();

            var named = Content?.Voyage(job.VoyageId);
            var board = new VoyageScoreboard
            {
                Board = VoyageScoreboard.Kind.Lamplighter,
                Succeeded = won,
                To = PlaceName(job.To),
                Name = job.Title ?? string.Empty,
                LampPath = _lamp.Path,
                LampPathName = named?.Path ?? string.Empty,
                LampBanked = _lamp.BankedTotal,
                Lamp = _lamp.State == VoyageLamplighter.Phase.Banked,
                Grabs = _lamp.Grabs,
                Drops = _lamp.Drops,
                Cells = _profile?.Count ?? job.Cells,
                Difficulty = VoyageSea.DifficultyOf(job),
                Seconds = Time.time - _legStartedAt,
                Hull = Ark ? Ark.HealthFraction : 1f,
                Breach = job.BreachHull,
                Pay = won ? job.Pay : 0,
                Following = _following,
                Quote = Lines != null ? PilotSays(won ? Lines.ScoreQuoteMet : Lines.ScoreQuoteMissed) : string.Empty,
            };
            // The crew's mood (Frogma Rev 180 Dock): what the Lamplighter does to each pilot by their house, won only. A
            // party friend's board names the host's crew, not theirs, so it shows none.
            if (won && !_following) CrewMoraleStore.PreviewConscience(_lamp.Path, board.LampMoods);
            AddRows(board);
            TellScreens(board, job);
            if (!_following) board.Finish = SailHome;
            VoyageScoreboard.Show(board);
        }

        /// <summary>The stop is cleared.</summary>
        void ClearLamplighter()
        {
            HookLamp(false);
            if (_lampLight)
            {
                // A Lamp out of her well is the run's; in her well it goes with her model.
                if (_lampLight.parent == _root) Destroy(_lampLight.gameObject);
                _lampLight = null;
            }
            if (_lamp != null) RetireRivalArk();
            _lamp = null;
            _lampReady = false;
            _lampLeaveAt = -1f;
            _lampBroken = _lampRepaired = 0;
            _lampSeats.Clear();
            _lampFilled.Clear();
        }

        /// <summary>The objective box at the Lamplighter (HUD A: one line; the wreck itself keeps the score).</summary>
        void FillLampObjective(VoyageJob job, ref VoyageObjective objective)
        {
            objective.Goal = VoyageObjective.Kind.Lamplighter;
            objective.To = PlaceName(job.To);
            objective.Name = job.Title;
            objective.Breach = job.BreachHull;
            objective.Hostile = objective.Cell > 0 && LegHostile(objective.Cell - 1);
            objective.LampPath = VoyageLamplighter.PathOf(job.TemplateId) ?? LampPath.Mend;
            if (_lamp == null || _state.AtSea) return;
            objective.RivalMet = true;
            objective.Lamp = _lamp.State;
            objective.LampBanked = _lamp.BankedTotal;
            objective.LampGoal = _lamp.Goal;
            objective.LampCarried = LocalVessel() is { } you ? _lamp.CarriedBy(you.PlayerName) : 0;
            objective.LampHull = _rivalArk ? _rivalArk.HealthFraction : 1f;
            objective.LampBreakAt = _lamp.Plan.BreakAt;
            objective.LampLeft = _lamp.Left;
            objective.Carrier = _lamp.Carrier ?? string.Empty;
            objective.CarrierIsYou = _lamp.State == VoyageLamplighter.Phase.Carried && LocalVessel() is { } me
                                     && me.PlayerName == _lamp.Carrier;
        }
    }
}
