using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Lure the Leviathan (Docs/Voyages/HEIST_AND_LEVIATHAN.md section 2; Shombith, 2026-11-29: "I want the kaiju the
    /// leviathan one too"): a named voyage of the Hunter's kaiju job. As the Ark sets sail the Leviathan wakes behind her:
    /// one kaiju (a grazer of a leg cell held against the squad, grown as every kaiju is), on its own leash. It follows the
    /// Ark through every cell and eats her hull, and it grows each time she enters a new cell. The squad lures it: the
    /// leash orders the nearest squad trail prism within its reach before her plates, so a seat that lays trail across its
    /// nose draws it off her. At the destination it turns and stands on a clock; fell it there (or anywhere before) and
    /// the voyage is done. The rules are <see cref="VoyageLeviathan"/>'s. The creature is the platform's own: it eats with
    /// its own diet and mouthful and dies the ordinary way. Each machine's sea runs its own, as the kaiju do.
    /// </summary>
    public sealed partial class VoyageRun
    {
        VoyageLeviathan _leviathan;
        Fauna _leviathanBody;
        ArkRaidLeash _leviathanLeash;
        Cell _leviathanCell;
        float _leviathanNextWake;
        float _leviathanLeaveAt = -1f;
        bool _leviathanToldFelled;
        /// <summary>Whose trail it chases now: a seat's name, empty for the Ark, null for nothing.</summary>
        string _leviathanLuredBy;
        readonly HashSet<string> _squadNames = new();
        static readonly Collider[] s_lureHits = new Collider[64];
        static int s_trailMask = -1;

        /// <summary>A named voyage of the Hunter's kaiju job: Lure the Leviathan.</summary>
        static bool IsLeviathan(VoyageJob job) =>
            job is { IsNamed: true, IsReturn: false } && job.TemplateId == VoyageToyDefinitionSO.LeviathanJobId;

        string KaijuName => (Content?.Kaiju?.Name ?? string.Empty).ToUpperInvariant();

        bool LeviathanAlive => _leviathanBody && !_leviathanBody.IsDying;

        /// <summary>Every frame of a Leviathan voyage: wake it, grow it, watch it die, run its stand.</summary>
        void TickLeviathan()
        {
            var job = _state?.Current;
            if (!_def || !IsLeviathan(job) || _fallen || !_underway) return;
            _leviathan ??= new VoyageLeviathan(_def.Leviathan(VoyageSea.DifficultyOf(job)));
            if (_leviathan.Decided)
            {
                if (_leviathanLeaveAt > 0f && Time.time >= _leviathanLeaveAt) ReleaseLeviathan();
                return;
            }

            if (!_leviathanBody)
            {
                if (_leviathanToldFelled) return;
                if (Time.time >= _leviathanNextWake) WakeLeviathan(ahead: !_state.AtSea);
                return;
            }

            if (_leviathanBody.IsDying)
            {
                _leviathan.Fell();
                TellFelled();
                // Felled on the way: the voyage resolves at the destination (OnRouteEnded); at the destination, now.
                if (!_state.AtSea) EndLeviathan();
                return;
            }

            // Every new cell the Ark enters, it grows.
            var cell = CurrentCell;
            if (cell && cell != _leviathanCell)
            {
                bool first = !_leviathanCell;
                _leviathanCell = cell;
                float grow = first ? 1f : _leviathan.EnterCell();
                if (grow > 1f)
                {
                    _leviathanBody.GrowBody(grow);
                    if (Lines != null)
                        VoyageToasts.Show(_sea, ArkwayVoyageHud.Mood.Threat, TemplateText.Fill(Lines.ToastLeviathanGrows, "kaiju", KaijuName),
                            Lines.ToastLeviathanGrowsSub);
                }
            }

            if (_leviathan.Tick(Time.deltaTime, _leviathanLuredBy)) EndLeviathan();
        }

        /// <summary>The Leviathan wakes: behind the Ark as she sets sail (or before her at the destination when it never
        /// woke on the way), from a leg cell held against the squad.</summary>
        void WakeLeviathan(bool ahead)
        {
            _leviathanNextWake = Time.time + 1f;
            var ark = Ark;
            if (!ark) return;
            var host = GrazerCell(ark.Domain, CurrentCell, out var species);
            if (!host || species.Count == 0) return;
            Vector3 at = ark.Position + (ahead ? ark.Forward : -ark.Forward) * _def.LeviathanWakeDistance + Vector3.up * 40f;
            var cfg = species[Random.Range(0, species.Count)];
            var body = CellLifeSpawnerBase.SpawnFaunaWithDomain(host, cfg.FaunaPrefab, ark.Position, host.ControllingDomain, at, cfg);
            if (!body) return;
            body.GrowBody(_def.KaijuScale, _def.KaijuPrismScale);
            _leviathanLeash ??= new ArkRaidLeash { Bait = LeviathanBait };
            _leviathanLeash.Ark = ark;
            if (!_leviathanLeash.Hold(body))
            {
                CSDebug.LogWarning($"[Voyage] The Leviathan ({cfg.name}) could not be leashed; it swims as an ordinary creature.");
            }
            _leviathanBody = body;
            _leviathanCell = CurrentCell;
            if (Lines != null)
                VoyageToasts.Show(_sea, ArkwayVoyageHud.Mood.Threat, TemplateText.Fill(Lines.ToastLeviathanWakes, "kaiju", KaijuName),
                    Lines.ToastLeviathanWakesSub);
        }

        /// <summary>The lure: the nearest squad trail prism within its reach that it can eat, else none (it goes for the
        /// Ark). Read by its leash about twice a second.</summary>
        Prism LeviathanBait(Fauna creature)
        {
            _leviathanLuredBy = null;
            if (!creature || !_def) return null;
            if (s_trailMask < 0)
            {
                int layer = LayerMask.NameToLayer("TrailBlocks");
                s_trailMask = layer >= 0 ? 1 << layer : ~0;
            }
            _squadNames.Clear();
            SquadSeats(_heistSeats);
            foreach (var s in _heistSeats)
                if (!string.IsNullOrEmpty(s.PlayerName)) _squadNames.Add(s.PlayerName);
            _heistSeats.Clear();

            Vector3 from = creature.transform.position;
            int n = Physics.OverlapSphereNonAlloc(from, _def.LeviathanLureRadius, s_lureHits, s_trailMask, QueryTriggerInteraction.Collide);
            Prism best = null;
            float bestSq = float.MaxValue;
            for (int i = 0; i < n; i++)
            {
                var hit = s_lureHits[i];
                if (!hit || !hit.TryGetComponent(out Prism prism) || prism.destroyed) continue;
                if (!_squadNames.Contains(prism.PlayerName) || !creature.LeashCanEat(prism)) continue;
                float d = (prism.transform.position - from).sqrMagnitude;
                if (d < bestSq) { bestSq = d; best = prism; }
            }
            _leviathanLuredBy = best ? best.PlayerName : string.Empty;
            return best;
        }

        /// <summary>The Ark reached the destination (from <see cref="OnRouteEnded"/>): it turns and stands, or the voyage
        /// is done when it was felled on the way.</summary>
        void CornerLeviathan(VoyageJob job)
        {
            _leviathan ??= _def ? new VoyageLeviathan(_def.Leviathan(VoyageSea.DifficultyOf(job))) : null;
            if (_leviathan == null) return;
            if (_leviathan.State == VoyageLeviathan.Phase.Felled)
            {
                EndLeviathan();
                return;
            }
            _leviathan.Corner();
            if (!_leviathanBody) WakeLeviathan(ahead: true);
            if (Lines != null)
                VoyageToasts.Show(_sea, ArkwayVoyageHud.Mood.Threat, TemplateText.Fill(Lines.ToastLeviathanCornered, "kaiju", KaijuName),
                    TemplateText.Fill(Lines.ToastLeviathanCorneredSub, "to", PlaceName(job.To)));
        }

        void TellFelled()
        {
            if (_leviathanToldFelled) return;
            _leviathanToldFelled = true;
            if (Lines != null)
                VoyageToasts.Show(_sea, ArkwayVoyageHud.Mood.Good, TemplateText.Fill(Lines.ToastLeviathanFelled, "kaiju", KaijuName),
                    Lines.ToastLeviathanFelledSub);
        }

        /// <summary>It is decided at the destination: felled, or it sank into the deep. The job resolves on it, and the end
        /// board asks what next.</summary>
        void EndLeviathan()
        {
            var job = _state.Current;
            bool felled = _leviathan.State == VoyageLeviathan.Phase.Felled;
            if (felled) TellFelled();
            else if (Lines != null)
                VoyageToasts.Show(_sea, ArkwayVoyageHud.Mood.Threat, TemplateText.Fill(Lines.ToastLeviathanEscaped, "kaiju", KaijuName),
                    Lines.ToastLeviathanEscapedSub);
            _leviathanLeaveAt = Time.time + _def.BountyLeaveSeconds;
            if (job == null) return;

            _held = felled;
            var r = VoyageRules.Resolve(_state, Content, felled ? JobOutcome.Succeeded : JobOutcome.Failed);
            Chronicle(r);
            Relic(r);
            SaveState();
            VoyageHarbour.RaiseChanged();

            var board = new VoyageScoreboard
            {
                Board = VoyageScoreboard.Kind.Leviathan,
                Succeeded = felled,
                To = PlaceName(job.To),
                Name = job.Title ?? string.Empty,
                Kaiju = Content?.Kaiju?.Name ?? string.Empty,
                Lured = _leviathan.LuredShare,
                Cells = _profile?.Count ?? job.Cells,
                Difficulty = VoyageSea.DifficultyOf(job),
                Seconds = Time.time - _legStartedAt,
                Hull = Ark ? Ark.HealthFraction : 1f,
                Breach = job.BreachHull,
                Pay = felled ? job.Pay : 0,
                Following = _following,
                Quote = PilotSays(felled ? Lines.ScoreQuoteMet : Lines.ScoreQuoteMissed),
            };
            AddRows(board);
            TellScreens(board, job);
            if (!_following)
            {
                var next = felled ? VoyageRaid.Venture(_state, Content, job) : null;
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

        /// <summary>The leash lets it go: an escaped Leviathan swims on as an ordinary creature.</summary>
        void ReleaseLeviathan()
        {
            _leviathanLeaveAt = -1f;
            _leviathanLeash?.ReleaseAll();
            _leviathanBody = null;
        }

        /// <summary>A new leg or the voyage's end: forget it (a living one swims on as an ordinary creature).</summary>
        void ClearLeviathan()
        {
            ReleaseLeviathan();
            if (_leviathanLeash != null) _leviathanLeash.Ark = null;
            _leviathan = null;
            _leviathanCell = null;
            _leviathanNextWake = 0f;
            _leviathanToldFelled = false;
            _leviathanLuredBy = null;
        }

        /// <summary>The objective box on a Leviathan voyage: waking, luring or on her hull on the way; cornered, its clock.</summary>
        void FillLeviathanObjective(VoyageJob job, ref VoyageObjective objective)
        {
            objective.Goal = VoyageObjective.Kind.Leviathan;
            objective.To = PlaceName(job.To);
            objective.Name = job.Title;
            objective.Breach = job.BreachHull;
            objective.Hostile = objective.Cell > 0 && LegHostile(objective.Cell - 1);
            objective.Kaiju = KaijuName;
            objective.KaijuOut = LeviathanAlive;
            objective.KaijuLured = !string.IsNullOrEmpty(_leviathanLuredBy);
            objective.KaijuLuredShare = _leviathan?.LuredShare ?? 1f;
            objective.KaijuCornered = _leviathan is { State: VoyageLeviathan.Phase.Cornered };
            objective.KaijuLeft = _leviathan?.Left ?? 0f;
        }
    }
}
