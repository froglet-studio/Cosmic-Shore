#if UNITY_EDITOR || DEVELOPMENT_BUILD
// Editor and development builds only: this is a test harness (it hands the pilot's hull to the AI through
// PilotControl, which is compiled out of release builds for fair play). Docs/CONDITIONAL_COMPILATION.md Pattern 2.
using System;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.RealPlay
{
    /// <summary>
    /// Reads the four stages of a launch, each from the place a player (or the match) gets it:
    /// <list type="bullet">
    /// <item><see cref="ReadShown"/>: the launch panel's WIDGETS - the lit intensity pip, each taken pedestal's team
    /// colour, name, status line and hull icon. Never the panel's config.</item>
    /// <item><see cref="ReadLaunched"/>: <see cref="GameDataSO"/>, as the panel's launch sync left it.</item>
    /// <item><see cref="ReadSeated"/>: the loaded game scene - every Player's replicated domain, the hull it flies,
    /// the level its AI pilot was stamped with, and the intensity the cell was built for.</item>
    /// <item><see cref="ReadReported"/>: the end screen's scoreboard TEXT - its mode line and each pilot row.</item>
    /// </list>
    /// It only reads. Used by the Unity mode smoke test's fidelity run and by the <c>fidelity</c> console command
    /// (Amoebius), so both judge the same facts.
    /// </summary>
    public static class RealPlayProbe
    {
        static readonly Domains[] AllDomains = { Domains.Jade, Domains.Ruby, Domains.Gold, Domains.Blue };

        // ── shown ────────────────────────────────────────────
        public static RealPlayStage ReadShown(ArcadeGameConfigureModal modal, GameDataSO gameData)
        {
            var stage = new RealPlayStage();
            var panel = modal ? modal.ActiveLaunchPanel : null;
            if (!panel) { stage.unread.Add("everything: no launch panel is drawing a card"); return stage; }
            stage.read = true;

            int lit = 0;
            foreach (var pip in panel.IntensityButtons)
            {
                if (!pip || !pip.IsSelected) continue;
                lit++;
                stage.intensity = pip.Intensity;
            }
            if (lit == 1) stage.sources.Add("intensity: the lit pip of the intensity row");
            else
            {
                stage.unread.Add(lit == 0 ? "intensity: no pip of the intensity row is lit" : $"intensity: {lit} pips are lit");
                if (lit > 1) stage.intensity = 0;
            }

            var lineup = panel.SeatLineup;
            if (!lineup)
            {
                stage.unread.Add("seats: this panel has no seat lineup");
                return stage;
            }
            stage.sources.Add("seats: the lineup's taken pedestals (team from the pool's tint, name and level from the " +
                              "text, hull from the icon)");

            var hulls = HullIcons(modal.OpenCard);
            for (int i = 0; i < lineup.PedestalCount; i++)
            {
                var seat = lineup.Pedestal(i);
                if (!seat || !seat.IsTaken) continue;
                stage.seatCount++;
                string domain = "";
                if (seat.TryReadShownDomain(out var d)) domain = d.ToString();
                else stage.unread.Add($"seat {i + 1} team: the pedestal's tint matches no single team colour");
                string hull = "";
                if (seat.ShownHull && hulls.TryGetValue(seat.ShownHull, out var cls)) hull = cls.ToString();
                else stage.unread.Add($"seat {i + 1} hull: {(seat.ShownHull ? "the icon is no vessel's" : "no hull icon is drawn")}");

                if (seat.IsAi)
                {
                    string level = lineup.TryReadShownLevel(seat.ShownStatus, out var l) ? l.ToString() : "";
                    stage.ai.Add(new RealPlayAi { ordinal = seat.AiOrdinal, name = seat.ShownName, domain = domain, level = level, hull = hull });
                }
                else
                {
                    stage.humans.Add(new RealPlayHuman { clientId = ClientIdOf(gameData, seat.ShownName), name = seat.ShownName, domain = domain, hull = hull });
                }
            }
            if (stage.ai.Count > 0 && string.IsNullOrEmpty(stage.ai[0].level))
                stage.unread.Add("AI level: the seats name none (the card offers no AI difficulty)");
            stage.domainCount = CountDomains(stage);
            return stage;
        }

        /// <summary>The card's vessels' seat icons, then every other loaded vessel's, to name the hull an icon stands for.</summary>
        static Dictionary<Sprite, VesselClassType> HullIcons(SO_ArcadeGame card)
        {
            var map = new Dictionary<Sprite, VesselClassType>();
            if (card && card.Vessels != null)
                foreach (var vessel in card.Vessels)
                    if (vessel && vessel.IconActive && !map.ContainsKey(vessel.IconActive)) map[vessel.IconActive] = vessel.Class;
            if (card && card.OpponentAIVessel && card.OpponentAIVessel.IconActive && !map.ContainsKey(card.OpponentAIVessel.IconActive))
                map[card.OpponentAIVessel.IconActive] = card.OpponentAIVessel.Class;
            foreach (var vessel in Resources.FindObjectsOfTypeAll<SO_Vessel>())
                if (vessel && vessel.IconActive && !map.ContainsKey(vessel.IconActive)) map[vessel.IconActive] = vessel.Class;
            return map;
        }

        static long ClientIdOf(GameDataSO gameData, string pilotName)
        {
            if (gameData == null) return -1;
            foreach (var ip in gameData.Players)
                if (ip is Player p && p && !IsAi(p) && p.Name == pilotName) return (long)p.OwnerClientId;
            return -1;
        }

        // ── launched ─────────────────────────────────────────
        public static RealPlayStage ReadLaunched(GameDataSO gameData)
        {
            var stage = new RealPlayStage();
            if (gameData == null) { stage.unread.Add("everything: no GameDataSO"); return stage; }
            stage.read = true;
            stage.sources.Add("GameDataSO right after the panel's SyncAllGameDataForLaunch");
            stage.intensity = gameData.SelectedIntensity ? gameData.SelectedIntensity.Value : 0;
            stage.seatCount = gameData.SelectedPlayerCount ? gameData.SelectedPlayerCount.Value : 0;
            stage.domainCountControl = gameData.RequestedDomainCount;

            foreach (var ip in gameData.Players)
            {
                if (ip is not Player p || !p || IsAi(p)) continue;
                long id = (long)p.OwnerClientId;
                string domain = gameData.LaunchDomains.TryGet(p.OwnerClientId, out var held) ? held.ToString() : "";
                var hull = p.IsLocalUser && gameData.selectedVesselClass ? gameData.selectedVesselClass.Value : p.NetDefaultVesselType.Value;
                stage.humans.Add(new RealPlayHuman { clientId = id, name = p.Name, domain = domain, hull = HullName(hull) });
            }

            for (int i = 0; i < gameData.RequestedAIBackfillCount; i++)
            {
                stage.ai.Add(new RealPlayAi
                {
                    ordinal = i,
                    domain = i < gameData.RequestedAIDomains.Count ? gameData.RequestedAIDomains[i].ToString() : "",
                    level = gameData.RequestedAIDifficultyAt(i).ToString(),
                    hull = i < gameData.RequestedAIVessels.Count ? HullName(gameData.RequestedAIVessels[i]) : "",
                });
            }
            if (gameData.RequestedAIDomains.Count != gameData.RequestedAIBackfillCount)
                stage.unread.Add($"AI domains: {gameData.RequestedAIDomains.Count} requested for {gameData.RequestedAIBackfillCount} AI seats");
            stage.domainCount = CountDomains(stage);
            return stage;
        }

        // ── seated ───────────────────────────────────────────
        public static RealPlayStage ReadSeated(GameDataSO gameData)
        {
            var stage = new RealPlayStage();
            if (gameData == null) { stage.unread.Add("everything: no GameDataSO"); return stage; }
            stage.read = true;
            stage.sources.Add("seats: each Player in the game scene (NetDomain, the hull it flies, the level stamped on its AI pilot)");

            int ordinal = 0;
            foreach (var ip in gameData.Players)
            {
                if (ip is not Player p || !p) continue;
                bool hasHull = p.Vessel is UnityEngine.Object hullObject && hullObject;
                if (!hasHull) { stage.unread.Add($"{p.Name}: no vessel"); continue; }
                stage.seatCount++;
                var status = p.Vessel.VesselStatus;
                string domain = p.NetDomain.Value.ToString();
                if (p.Domain != p.NetDomain.Value)
                    stage.unread.Add($"{p.Name}: Player.Domain {p.Domain} differs from the replicated NetDomain {p.NetDomain.Value}");
                string hull = status != null ? HullName(status.VesselType) : "";
                if (IsAi(p))
                {
                    var level = gameData.AIDifficultyFor(p);
                    if (p.NetAIDifficulty.Value != 0 && p.NetAIDifficulty.Value != (int)level)
                        stage.unread.Add($"{p.Name}: the replicated level {(AIDifficulty)p.NetAIDifficulty.Value} differs from the pilot's stamp {level}");
                    stage.ai.Add(new RealPlayAi { ordinal = ordinal++, name = p.Name, domain = domain, level = level.ToString(), hull = hull });
                }
                else
                {
                    stage.humans.Add(new RealPlayHuman { clientId = (long)p.OwnerClientId, name = p.Name, domain = domain, hull = hull });
                }
            }

            int given = gameData.SelectedIntensity ? gameData.SelectedIntensity.Value : 0;
            int built = 0;
            foreach (var cell in UnityEngine.Object.FindObjectsByType<Cell>(FindObjectsSortMode.None))
            {
                if (!cell || cell.BuiltIntensity <= 0) continue;
                built = cell.BuiltIntensity;
                break;
            }
            if (built > 0)
            {
                stage.intensity = built;
                stage.sources.Add("intensity: the place of the cell's config in its intensity list (what the arena was built for)");
                if (given != built)
                    stage.unread.Add($"GameDataSO.SelectedIntensity reads {given} in the game scene while the cell was built for {built}");
            }
            else
            {
                stage.intensity = given;
                stage.sources.Add("intensity: GameDataSO.SelectedIntensity in the game scene (this mode's cell is not picked by " +
                                  "intensity, so the controller reads this value)");
            }
            stage.domainCount = CountDomains(stage);
            return stage;
        }

        // ── reported ─────────────────────────────────────────
        /// <summary>The end screen, or a stage with <c>read</c> false while no scoreboard draws a pilot row yet.</summary>
        public static RealPlayStage ReadReported(GameDataSO gameData, RealPlayStage seated)
        {
            var stage = new RealPlayStage();
            Scoreboard board = null;
            foreach (var candidate in UnityEngine.Object.FindObjectsByType<Scoreboard>(FindObjectsSortMode.None))
            {
                if (!candidate || !candidate.isActiveAndEnabled || candidate.ShownCards.Count == 0) continue;
                board = candidate;
                break;
            }
            if (!board) { stage.unread.Add("everything: no scoreboard draws a pilot row"); return stage; }
            stage.read = true;
            stage.sources.Add("the scoreboard's text: its mode line, and each pilot row's name and team-and-hull line");

            string modeName = gameData != null ? PauseMenu.SpacedName(gameData.GameMode.ToString()) : "";
            for (int i = 1; i <= 4 && stage.intensity == 0; i++)
                if (board.ShownModeLine == TemplateText.Fill(board.ModeLineTemplate, "mode", modeName, "intensity", i.ToString()))
                    stage.intensity = i;
            if (stage.intensity == 0) stage.unread.Add($"intensity: the mode line '{board.ShownModeLine}' names none");

            foreach (var row in board.ShownCards)
            {
                if (!row) continue;
                stage.seatCount++;
                ParseTeamLine(board, row.ShownTeamLine, out string domain, out string hull);
                if (domain.Length == 0) stage.unread.Add($"row '{row.ShownPilotName}': its line '{row.ShownTeamLine}' names no team");
                if (IsSeatedHuman(seated, row.ShownPilotName, out long clientId))
                    stage.humans.Add(new RealPlayHuman { clientId = clientId, name = row.ShownPilotName, domain = domain, hull = hull });
                else
                    stage.ai.Add(new RealPlayAi { ordinal = -1, name = row.ShownPilotName, domain = domain, hull = hull });
            }
            stage.unread.Add("AI level: the scoreboard prints none");
            stage.domainCount = CountDomains(stage);
            return stage;
        }

        static bool IsSeatedHuman(RealPlayStage seated, string pilotName, out long clientId)
        {
            clientId = -1;
            if (seated == null) return false;
            foreach (var h in seated.humans)
                if (h.name == pilotName) { clientId = h.clientId; return true; }
            return false;
        }

        /// <summary>A pilot row's line ("Ruby  ·  Squirrel") back into the team and hull it names, through the board's
        /// own templates.</summary>
        static void ParseTeamLine(Scoreboard board, string line, out string domain, out string hull)
        {
            domain = "";
            hull = "";
            if (string.IsNullOrEmpty(line)) return;
            foreach (var d in AllDomains)
            {
                if (line == TemplateText.Fill(board.PilotNoVesselLineTemplate, "domain", d.ToString())) { domain = d.ToString(); return; }
                foreach (VesselClassType cls in Enum.GetValues(typeof(VesselClassType)))
                {
                    if (line != TemplateText.Fill(board.PilotLineTemplate, "domain", d.ToString(), "vessel", PauseMenu.SpacedName(cls.ToString())))
                        continue;
                    domain = d.ToString();
                    hull = cls.ToString();
                    return;
                }
            }
        }

        // ── shared ───────────────────────────────────────────
        public static bool IsAi(Player p) => p.IsInitializedAsAI || p.NetIsAI.Value;

        static string HullName(VesselClassType hull) =>
            hull is VesselClassType.Any or VesselClassType.Random ? "" : hull.ToString();

        static int CountDomains(RealPlayStage stage)
        {
            // 0 (not stated) while any seat's team is unknown: a count of the known ones would be a guess.
            var seen = new HashSet<string>();
            foreach (var h in stage.humans) { if (string.IsNullOrEmpty(h.domain)) return 0; seen.Add(h.domain); }
            foreach (var a in stage.ai) { if (string.IsNullOrEmpty(a.domain)) return 0; seen.Add(a.domain); }
            return seen.Count;
        }
    }
}
#endif
