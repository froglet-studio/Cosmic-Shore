#!/usr/bin/env python3
"""Arcade fidelity mutation audit: break the GAME's launch chain one line at a time and see whether the launch
matrix notices. No Unity.

    python3 Tools/Build/arcade_fidelity_mutations.py                   # every mutation (about 2 minutes each)
    python3 Tools/Build/arcade_fidelity_mutations.py --list            # the mutations, and whether each still applies
    python3 Tools/Build/arcade_fidelity_mutations.py --only spawn.placed-domain-reversed,launch.intensity-not-written
    python3 Tools/Build/arcade_fidelity_mutations.py --markdown        # the table, as Markdown, on stdout
    python3 Tools/Build/arcade_fidelity_mutations.py --json out.json   # the per-mutation result
    python3 Tools/Build/arcade_fidelity_mutations.py --jobs 4          # four at a time, each in its own worktree

WHY (Yash, 2026-12-13: "Whatever is there in the config panel should come in the game"). `arcade_fidelity.py` runs
the launch matrix: every Arcade and Arena card is opened, pressed and started, and SHOWN (the panel) = LAUNCHED
(GameDataSO) = SEATED (the spawn) = REPORTED (the scoreboard row) must hold. The matrix's own Control_* cases prove
the COMPARISON fires. They do not prove that the SETUPS reach every line of the game's launch chain: deleting the
launch-time intensity write (a card shown on Intensity 4 that flew 1, Yash's own example) left all 91 cards green.
This audit measures that. Each mutation below is one small break of the game code (never of a test), with what a
player would see if it shipped. A mutation the matrix does not catch is a HOLE: a bug of that shape can ship green.

HOW. For each mutation: the old text must match its file exactly once (else STALE: the game moved, fix the entry),
the break is written to the working tree, `arcade_fidelity.py --only matrix --json` runs, and the file is put back
(try/finally; a last `git diff --quiet` proves it). It refuses to start when a file it would touch is already
modified, and it never commits. With --jobs N each job runs in its own temporary `git worktree` of HEAD and this
checkout is not touched at all (so --jobs tests the COMMITTED tree; commit first).

A mutation is CAUGHT when a CARD of the matrix fails in a way the unmutated tree does not (a baseline run comes
first). When every card stays green and only another test of the run fails (a pin on one card, a source-text pin, a
Control_* case whose own precondition broke) the result is NO CARD: the break is noticed today, but not because a
setup reached that line on every card, so it is listed as a hole with the test that happens to notice. A mutation
caught on one or two cards only is marked THIN: one seed away from a hole.
`reopen` mutations (a wrong value SAVED for the next time the card opens) are run again with the matrix's opt-in
--reopen check when the default run misses them, and say so.

TWO OTHER WAYS TO BE CAUGHT. A mutation may name the one test of the run that is meant to catch what no card can
(`test=`: the check that runs every scoring rule), and a card to PLAY on Amoebius with the break in place
(`realplay=`: `arcade_fidelity.py --only realplay --card`, about 5 minutes with its baseline; --no-realplay skips it).

KNOWN HOLES are listed on the mutation (`hole=`) with what would close them. Exit code: 0 every mutation is caught,
or is a known hole; 1 a mutation is unexpectedly not caught, or a known hole is now caught (delete its `hole=`);
2 a stale mutation, a mutation that does not build, or a run that could not start. Report:
Docs/Reports/ARCADE_FIDELITY_MUTATIONS.md.

WHAT IT CANNOT TELL YOU. The matrix's SEATED stage runs the spawner's decision statics, not the spawner's own loop
in a loaded scene, and REPORTED builds its rows from the seated terms, not from a mode's scoring rule over real
round stats. A break inside those (the `loop.` and `rule.` mutations show one of each) is the real-play run's.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
FIDELITY = "Tools/Build/arcade_fidelity.py"

MODAL = "Assets/_Scripts/UI/Modals/ArcadeGameConfigureModal.cs"
MODAL_REMEMBERED = "Assets/_Scripts/UI/Modals/ArcadeGameConfigureModal.RememberedSetup.cs"
LAUNCH_PREFERENCE = "Assets/_Scripts/System/Preferences/LaunchPreference.cs"
MODAL_SYNC = "Assets/_Scripts/UI/Modals/ArcadeGameConfigureModal.GameDataSync.cs"
MODAL_LINEUP = "Assets/_Scripts/UI/Modals/ArcadeGameConfigureModal.SeatLineup.cs"
MODAL_HANDLERS = "Assets/_Scripts/UI/Modals/ArcadeGameConfigureModal.ConfigChangeHandlers.cs"
SEAT_TERMS = "Assets/_Scripts/UI/Modals/ArcadeSeatTerms.cs"
LINEUP_VIEW = "Assets/_Scripts/UI/Elements/Configure/ConfigureSeatLineup.cs"
GAME_DATA = "Assets/_Scripts/Utility/DataContainers/GameDataSO.cs"
SPAWNER = "Assets/_Scripts/Controller/Multiplayer/ServerPlayerVesselInitializerWithAI.cs"
DIFFICULTY = "Assets/_Scripts/Data/Enums/AIDifficulty.cs"
RESULTS = "Assets/_Scripts/Controller/Arcade/ScoreResultBuilder.cs"
LADDER = "Assets/_Scripts/UI/ScoreboardLadder.cs"
SKIM_RULE = "Assets/_Scripts/Controller/Arcade/Scoring/SkimRaceScoringRuleSO.cs"

CAUGHT, CAUGHT_REOPEN, NOT_CAUGHT = "CAUGHT", "CAUGHT (--reopen only)", "NOT CAUGHT"
PIN_ONLY = "NO CARD (a pin fails)"
CAUGHT_TEST, CAUGHT_REALPLAY = "CAUGHT (by its own test)", "CAUGHT (by real play only)"
CAUGHT_ANY = (CAUGHT, CAUGHT_REOPEN, CAUGHT_TEST, CAUGHT_REALPLAY)
THIN = 2            # caught on this many cards or fewer: thin
STALE, NO_BUILD = "STALE", "DID NOT RUN"

OTHER_TEAM = "{0} == Domains.Jade ? Domains.Ruby : Domains.Jade"


def m(id, where, file, old, new, player, expect, reopen=False, hole=None, test=None, realplay=None):
    return {"id": id, "where": where, "file": file, "old": old, "new": new, "player": player, "expect": expect,
            "reopen": reopen, "hole": hole, "test": test, "realplay": realplay}


# One entry a break. `old` must occur exactly once in `file`. `expect` is the stage and field the matrix should name.
# `hole` marks a mutation the matrix is KNOWN not to catch, with what would close it. `test` names the one test of
# the run that is MEANT to catch a break no card can (it runs every scoring rule, say): that is CAUGHT, by the test.
# `realplay` names a card: the mutation is also played on Amoebius (`arcade_fidelity.py --only realplay --card`).
MUTATIONS = [
    # ---- at the launch: Start writes the panel's terms into GameDataSO ------------------------------------------
    m("launch.card-not-synced", "launch", MODAL,
      "            gameData.SyncFromArcadeGame(selectedGame);\n",
      "",
      "Start loads whatever game was launched before (or none): another scene, another mode, another hull list.",
      "SHOWN -> LAUNCHED mode"),
    m("launch.intensity-not-written", "launch", MODAL_SYNC,
      "            SyncGameDataIntensity();\n            // The hull too, for the same reason",
      "            // The hull too, for the same reason",
      "A card re-opened on its remembered Intensity 4 and started untouched flies Intensity 1 (the menu re-seeded "
      "the shared field while the card was open).",
      "SHOWN -> LAUNCHED intensity"),
    m("launch.intensity-off-by-one", "launch", MODAL_SYNC,
      "            SyncGameDataIntensity();\n            // The hull too, for the same reason",
      "            SyncGameDataIntensity();\n            gameData.SelectedIntensity.Value = config.Intensity + 1;\n"
      "            // The hull too, for the same reason",
      "Every match flies one intensity above the one the row lights.",
      "SHOWN -> LAUNCHED intensity"),
    m("launch.seat-count-off-by-one", "launch", MODAL,
      "            gameData.ConfigurePlayerCounts(config.PlayerCount, humanCount);\n",
      "            gameData.ConfigurePlayerCounts(config.PlayerCount + 1, humanCount);\n",
      "One more AI flies than the lineup shows.",
      "SHOWN -> LAUNCHED seatCount"),
    m("launch.ai-count-one-short", "launch", GAME_DATA,
      "            RequestedAIBackfillCount = aiBackfill;\n",
      "            RequestedAIBackfillCount = Mathf.Max(0, aiBackfill - 1);\n",
      "The last AI on the lineup never spawns: a 1 v 1 v 1 flies as 1 v 1.",
      "SHOWN -> LAUNCHED ai.Count"),
    m("launch.ai-domains-reversed", "launch", SEAT_TERMS,
      "            gameData.SetRequestedAIDomains(config.AIDomains);\n",
      "            var reversed = new List<Domains>(config.AIDomains);\n            reversed.Reverse();\n"
      "            gameData.SetRequestedAIDomains(reversed);\n",
      "The AI seats fly each other's teams: the AI shown on Gold flies Ruby and the one shown on Ruby flies Gold.",
      "SHOWN -> LAUNCHED ai[n].domain"),
    m("launch.ai-domain-dropped", "launch", SEAT_TERMS,
      "            gameData.SetRequestedAIDomains(config.AIDomains);\n",
      "            var kept = new List<Domains>(config.AIDomains);\n"
      "            if (kept.Count > 0) kept.RemoveAt(kept.Count - 1);\n"
      "            gameData.SetRequestedAIDomains(kept);\n",
      "The last AI's team is not sent: it is re-drawn balanced, so a teammate placed on Gold can turn up on Ruby.",
      "SHOWN -> LAUNCHED ai[n].domain"),
    m("launch.ai-own-level-not-written", "launch", SEAT_TERMS,
      "            gameData.SetRequestedAIDifficulties(offersDifficulty ? config.AIDifficulties : null);\n",
      "            gameData.SetRequestedAIDifficulties(null);\n",
      "An AI whose pedestal says Hard flies the match's level like every other AI.",
      "SHOWN -> LAUNCHED ai[n].level"),
    m("launch.match-level-not-written", "launch", SEAT_TERMS,
      "            gameData.RequestedAIDifficulty = offersDifficulty ? config.AIDifficulty : AIDifficultyRules.Default;\n",
      "            gameData.RequestedAIDifficulty = AIDifficultyRules.Default;\n",
      "The difficulty row says Hard and every AI flies Medium.",
      "SHOWN -> LAUNCHED ai[n].level"),
    m("launch.ai-hulls-not-written", "launch", SEAT_TERMS,
      "            gameData.SetRequestedAIVessels(alliesPickHulls ? config.AIVessels : null);\n",
      "            gameData.SetRequestedAIVessels(null);\n",
      "The hull picked for an ally AI on an arena card is ignored: it flies a drawn hull.",
      "SHOWN -> SEATED ai[n].hull"),
    m("launch.domains-not-held", "launch", MODAL,
      "            HoldLaunchDomains();\n",
      "",
      "Nothing pins the pilots to the team their chip showed at Start: a late write between Start and the spawn "
      "(the 2026-12 Slingshot bug) moves a pilot and the match keeps it.",
      "LAUNCHED -> SEATED humans[n].domain"),
    m("launch.human-held-on-jade", "launch", MODAL_SYNC,
      "                    gameData.LaunchDomains.Hold(p.OwnerClientId, p.NetDomain.Value);\n",
      "                    gameData.LaunchDomains.Hold(p.OwnerClientId, Domains.Jade);\n",
      "A pilot who picked Ruby or Gold flies Jade.",
      "SHOWN -> LAUNCHED humans[n].domain"),
    m("launch.domain-count-one-short", "launch", MODAL,
      "            gameData.RequestedDomainCount = config.DomainCount;\n",
      "            gameData.RequestedDomainCount = Mathf.Max(1, config.DomainCount - 1);\n",
      "A three-team match is set up for two teams: the third team's scoring and territory are missing.",
      "SHOWN -> LAUNCHED domainCount"),
    m("launch.domain-count-not-written", "launch", MODAL,
      "            gameData.RequestedDomainCount = config.DomainCount;\n",
      "",
      "The match keeps the domain count of the launch before it (or the default).",
      "SHOWN -> LAUNCHED domainCount"),
    m("launch.hull-not-committed", "launch", MODAL,
      "            if (config) SyncLocalPlayerVesselType(config.SelectedShip, commit: true);\n",
      "",
      "On a card with no SELECT VESSEL step, a hull written before the pilot's Player existed is never written "
      "again: the pilot flies the hull of their last match.",
      "SHOWN -> LAUNCHED humans[n].hull"),
    m("launch.hull-always-dolphin", "launch", MODAL_SYNC,
      "            localPlayer.NetDefaultVesselType.Value = ship ? ship.Class : VesselClassType.Dolphin;\n",
      "            localPlayer.NetDefaultVesselType.Value = VesselClassType.Dolphin;\n",
      "Whatever hull the strip shows, the pilot's own hull is sent as Dolphin.",
      "SHOWN -> LAUNCHED humans[n].hull"),

    m("launch.shared-hull-not-written", "launch", MODAL_SYNC,
      "            if (config != null && config.SelectedShip) SyncGameDataShip(config.SelectedShip);\n",
      "",
      "On an arena card a pilot who claimed a Dolphin flies the menu's Squirrel when the menu's seed lands between "
      "the claim and Start.",
      "LAUNCHED -> SEATED humans[n].hull"),

    # ---- the intensity lock: a level the player has not unlocked ---------------------------------------------------
    m("lock.remembered-level-above-the-ceiling", "lock", LAUNCH_PREFERENCE,
      "            int ceiling = Mathf.Max(cardMin, Mathf.Min(cardMax, maxUnlocked));\n"
      "            return Mathf.Clamp(saved <= 0",
      "            int ceiling = cardMax;\n"
      "            return Mathf.Clamp(saved <= 0",
      "A card remembered on Intensity 4 opens lit on 4, and launches 4, for a player who has unlocked 2.",
      "SHOWN intensity"),
    m("lock.locked-level-pressable", "lock", MODAL,
      "                    button.SetLocked(!unlocked);\n",
      "                    button.SetLocked(false);\n",
      "Every level of a card is drawn unlocked and can be picked and flown, earned or not.",
      "SHOWN intensity"),

    # ---- at the spawn: the match seats everyone from the launch data --------------------------------------------
    m("spawn.placed-domain-ignored", "spawn", SPAWNER,
      "            var domain = placed != Domains.Blue ? placed : GetBalancedDomain(totalCounts, humanCounts);\n",
      "            var domain = GetBalancedDomain(totalCounts, humanCounts);\n",
      "Every AI is re-balanced by the match: two AI placed on Ruby fly one on Ruby and one on Gold.",
      "LAUNCHED -> SEATED ai[n].domain"),
    m("spawn.placed-domain-reversed", "spawn", SPAWNER,
      "                ? placedDomains[ordinal]\n",
      "                ? placedDomains[placedDomains.Count - 1 - ordinal]\n",
      "AI seat i flies the team placed for the seat at the other end of the list.",
      "LAUNCHED -> SEATED ai[n].domain"),
    m("spawn.human-moved-while-counting", "spawn", SPAWNER,
      "                if (h == null || h.NetIsAI.Value) continue;\n"
      "                int idx = System.Array.IndexOf(GameDataSO.ActiveDomains, h.NetDomain.Value);\n",
      "                if (h == null || h.NetIsAI.Value) continue;\n"
      "                h.NetDomain.Value = " + OTHER_TEAM.format("h.NetDomain.Value") + ";\n"
      "                int idx = System.Array.IndexOf(GameDataSO.ActiveDomains, h.NetDomain.Value);\n",
      "The match counts each pilot on another team while it sizes the match and balances the AI: the domain "
      "count widens for a team nobody picked and unplaced AI balance against the wrong side.",
      "LAUNCHED -> SEATED domainCount"),
    m("spawn.human-seated-on-another-team", "spawn", SPAWNER,
      "                if (!launch.Disagrees(h.OwnerClientId, h.NetDomain.Value, out var held)) continue;\n",
      "                if (!launch.TryGet(h.OwnerClientId, out var held)) continue;\n"
      "                held = " + OTHER_TEAM.format("held") + ";\n",
      "Every pilot is seated on another team than the one their chip showed at Start.",
      "LAUNCHED -> SEATED humans[n].domain"),
    m("spawn.humans-not-reseated", "spawn", SPAWNER,
      "            if (launch == null || !launch.IsArmed) return;\n            foreach (var h in humans)\n",
      "            if (launch == null || launch.IsArmed) return;\n            foreach (var h in humans)\n",
      "A pilot moved between Start and the spawn stays where the late write put them (the launch lock is never "
      "applied).",
      "LAUNCHED -> SEATED humans[n].domain"),
    m("spawn.pick-does-not-widen", "spawn", SPAWNER,
      "                if (idx + 1 > gameData.RequestedDomainCount && idx + 1 <= cap)\n",
      "                if (idx + 1 > gameData.RequestedDomainCount && idx + 1 <= 0)\n",
      "A pilot on Gold in a match set to two teams does not get a third team: Gold is outside the active set "
      "and is not scored.",
      "LAUNCHED -> SEATED domainCount"),
    m("spawn.ai-hull-pick-ignored", "spawn", SPAWNER,
      "            var picked = seat < gameData.RequestedAIVessels.Count\n"
      "                ? gameData.RequestedAIVessels[seat]\n"
      "                : VesselClassType.Random;\n",
      "            var picked = VesselClassType.Random;\n",
      "The hull picked for an AI seat is ignored by the match: it flies the template's or a drawn one.",
      "LAUNCHED -> SEATED ai[n].hull"),
    m("spawn.seat-level-ignored", "spawn", GAME_DATA,
      "            seat >= 0 && seat < RequestedAIDifficulties.Count ? RequestedAIDifficulties[seat] : 0, RequestedAIDifficulty);\n",
      "            0, RequestedAIDifficulty);\n",
      "Every AI flies the match's level: an AI set to Legendary on its own pedestal flies Medium.",
      "SHOWN -> LAUNCHED ai[n].level"),
    m("spawn.for-seat-rule-ignores-seat", "spawn", DIFFICULTY,
      "            IsSet(seatDifficulty) ? seatDifficulty : Resolve(cardDifficulty);\n",
      "            Resolve(cardDifficulty);\n",
      "The one rule for 'a seat's own level, else the card's' returns the card's for every seat, on the panel "
      "and in the match alike: picking a level with an AI selected changes nothing anywhere.",
      "SHOWN -> LAUNCHED ai[n].level"),
    m("loop.ai-level-from-the-match", "spawn (instance loop)", SPAWNER,
      "                var difficulty = gameData.RequestedAIDifficultyAt(i);\n",
      "                var difficulty = gameData.RequestedAIDifficulty;\n",
      "Inside the spawner's own loop every AI pilot is configured with the match's level, not its seat's.",
      "(none: the matrix does not run the spawner's loop)", realplay="SkimRace"),

    # ---- on the panel: the launch is right and the PICTURE is wrong -----------------------------------------------
    m("panel.intensity-row-lights-another", "panel", MODAL,
      "                button.SetSelected(active && level == config.Intensity);\n",
      "                button.SetSelected(active && level == (config.Intensity == game.MaxIntensity ? game.MinIntensity : config.Intensity + 1));\n",
      "The card opens with another intensity button lit than the one it will fly.",
      "SHOWN -> LAUNCHED intensity"),
    m("panel.intensity-press-not-drawn", "panel", MODAL_HANDLERS,
      "                button.SetSelected(button.Intensity == intensity);\n            }\n\n"
      "            if (_activePanel) _activePanel.HandleIntensityChanged(intensity);\n\n"
      "            // The preview IS",
      "            }\n\n"
      "            if (_activePanel) _activePanel.HandleIntensityChanged(intensity);\n\n"
      "            // The preview IS",
      "Pressing an intensity changes the match but the row keeps the old button lit.",
      "SHOWN -> LAUNCHED intensity"),
    m("panel.human-seat-on-another-team", "panel", MODAL_LINEUP,
      "                    Domain = p.NetDomain.Value,\n",
      "                    Domain = " + OTHER_TEAM.format("p.NetDomain.Value") + ",\n",
      "A pilot's seat on the lineup is handed another team than the one they stand on.",
      "SHOWN -> LAUNCHED humans[n].domain"),
    m("panel.ai-seat-on-another-team", "panel", MODAL_LINEUP,
      "                    Domain = domain,\n                    AiOrdinal = i,\n",
      "                    Domain = " + OTHER_TEAM.format("domain") + ",\n                    AiOrdinal = i,\n",
      "An AI's seat on the lineup is handed another team than its config entry.",
      "SHOWN -> LAUNCHED ai[n].domain"),
    m("panel.ai-seat-level-of-seat-0", "panel", MODAL_LINEUP,
      "                    Difficulty = ArcadeSeatTerms.ShownAiDifficulty(config, i, SeatDifficultyAvailable),\n",
      "                    Difficulty = ArcadeSeatTerms.ShownAiDifficulty(config, 0, SeatDifficultyAvailable),\n",
      "Every AI's seat is handed the first AI's level.",
      "SHOWN -> LAUNCHED ai[n].level"),
    m("panel.ai-seat-hull-of-seat-0", "panel", MODAL_LINEUP,
      "                var pick = AllyHullPickerAvailable ? config.AIVesselAt(i) : VesselClassType.Random;\n",
      "                var pick = AllyHullPickerAvailable ? config.AIVesselAt(0) : VesselClassType.Random;\n",
      "Every AI's seat is handed the hull picked for the first AI.",
      "SHOWN -> LAUNCHED ai[n].hull"),
    m("view.pedestal-drawn-on-another-team", "panel (drawn)", LINEUP_VIEW,
      "                    p.ShowPilot(SeatName(s), ai ? AiPortrait(s.AiOrdinal) : s.Avatar, s.Domain, SeatStatus(s), ai,\n",
      "                    p.ShowPilot(SeatName(s), ai ? AiPortrait(s.AiOrdinal) : s.Avatar, "
      + OTHER_TEAM.format("s.Domain") + ", SeatStatus(s), ai,\n",
      "Every pedestal is drawn in another team's colour than its seat: 'I chose one Gold, one Jade, one Ruby' "
      "looks like another roster on the panel itself.",
      "SHOWN (drawn) pedestal domain"),
    m("view.ai-level-label-is-the-cards", "panel (drawn)", LINEUP_VIEW,
      "            var d = AIDifficultyRules.ForSeat(seatDifficulty, card);\n",
      "            var d = AIDifficultyRules.Resolve(card);\n",
      "Every AI pedestal's label names the match's level, also the AI that was set to its own.",
      "SHOWN (drawn) pedestal level"),
    m("view.hull-icon-of-seat-0", "panel (drawn)", LINEUP_VIEW,
      "                    p.SetVessel(s.Hull, s.CanPickVessel, s.EditingVessel);\n",
      "                    p.SetVessel(seats[0].Hull, s.CanPickVessel, s.EditingVessel);\n",
      "Every pedestal draws the first seat's hull icon.",
      "SHOWN (drawn) pedestal hull"),

    # ---- at the end screen ----------------------------------------------------------------------------------------
    m("end.result-under-the-first-rows-team", "end screen", RESULTS,
      "            foreach (var r in ordered)\n"
      "                results.Add(new ScoreResult(rank++, r.Name, r.Domain, r.Score, r.ScoreText, r.Secondary));\n",
      "            foreach (var r in ordered)\n"
      "                results.Add(new ScoreResult(rank++, r.Name, rows[0].Domain, r.Score, r.ScoreText, r.Secondary));\n",
      "Every pilot's result carries the first pilot's team: the end screen shows one team.",
      "SEATED -> REPORTED humans[n].domain"),
    m("end.ladder-row-under-the-first-header", "end screen", LADDER,
      "                    entries.Add(Entry.Row(list[k], domain, won, shared == null, shares[k]));\n",
      "                    entries.Add(Entry.Row(list[k], order[0], won, shared == null, shares[k]));\n",
      "On a team scoreboard every pilot's row is coloured as the first team's.",
      "SEATED -> REPORTED ai[n].domain"),
    m("rule.skim-race-row-team", "end screen (a mode's scoring rule)", SKIM_RULE,
      "                s.Name,\n                s.Domain,\n                s.Score,\n",
      "                s.Name,\n                gameData.RoundStatsList[0].Domain,\n                s.Score,\n",
      "Skim Race's own scoring rule builds every pilot's row under the first pilot's team.",
      "EveryScoringRule_BuildsEachPilotsRowUnderTheirOwnTeam",
      test="EveryScoringRule_BuildsEachPilotsRowUnderTheirOwnTeam", realplay="SkimRace"),

    # ---- the remembered setup: what the card opens on next time ---------------------------------------------------
    m("remembered.intensity-one-lower", "remembered", MODAL_REMEMBERED,
      "                LaunchPreferenceStore.SaveHostTerms(_selectedGame.Mode, config.Intensity,\n",
      "                LaunchPreferenceStore.SaveHostTerms(_selectedGame.Mode, Mathf.Max(1, config.Intensity - 1),\n",
      "A card launched on Intensity 4 re-opens on 3.",
      "LAUNCHED -> RE-OPENED intensity", reopen=True),
    m("remembered.pilot-on-another-team", "remembered", MODAL_REMEMBERED,
      "            var domain = config.SelectedDomain;\n\n            if (launchAuthority)\n",
      "            var domain = " + OTHER_TEAM.format("config.SelectedDomain") + ";\n\n            if (launchAuthority)\n",
      "A pilot who launched on Gold finds themselves on Jade the next time the card opens.",
      "LAUNCHED -> RE-OPENED humans[0].domain", reopen=True),
    m("remembered.ai-on-a-team-the-card-cannot-seat", "remembered", MODAL_REMEMBERED,
      "ceiling - BaseSeats, TeamsOnCard, out var placedByHand);\n",
      "ceiling - BaseSeats, MaxSupportedDomains, out var placedByHand);\n",
      "A lineup an older build saved with an AI on Gold re-opens Astro League, a two-team card, with that AI still on "
      "Gold: it is launched and flown on a team the match never scores.",
      "AstroLeague_ARememberedAiOnATeamTheCardCannotSeat_ComesBackOnATeamItSeats",
      test="AstroLeague_ARememberedAiOnATeamTheCardCannotSeat_ComesBackOnATeamItSeats"),
]


# ---- the working tree --------------------------------------------------------------------------------------------

def git(*args: str, cwd: Path = REPO) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)


def occurrences(mutation: dict, root: Path = REPO) -> int:
    path = root / mutation["file"]
    return path.read_text(encoding="utf-8").count(mutation["old"]) if path.exists() else 0


def modified(files: list[str], root: Path = REPO) -> list[str]:
    out = git("status", "--porcelain", "--", *files, cwd=root).stdout
    return [line[3:] for line in out.splitlines() if line.strip()]


class Applied:
    """One mutation written to `root`, and the file's own bytes put back on the way out, whatever happens."""

    def __init__(self, mutation: dict, root: Path):
        self.path = root / mutation["file"]
        self.mutation = mutation
        self.original = None

    def __enter__(self):
        self.original = self.path.read_bytes()
        text = self.original.decode("utf-8")
        self.path.write_bytes(text.replace(self.mutation["old"], self.mutation["new"], 1).encode("utf-8"))
        return self

    def __exit__(self, *exc):
        if self.original is not None:
            self.path.write_bytes(self.original)
        return False


# ---- one matrix run ----------------------------------------------------------------------------------------------

def run_matrix(root: Path, work: Path, args, reopen: bool) -> dict:
    """The launch matrix on `root` as it stands. Returns arcade_fidelity.py's `matrix` record (status NOT RUN when
    the command itself could not report)."""
    work.mkdir(parents=True, exist_ok=True)
    out = work / "fidelity.json"
    out.unlink(missing_ok=True)
    command = [sys.executable, FIDELITY, "--only", "matrix", "--json", str(out)]
    for flag, value in (("--setups", args.setups), ("--seed", args.seed), ("--card", args.card)):
        if value is not None:
            command += [flag, str(value)]
    if reopen:
        command.append("--reopen")
    env = dict(os.environ, PRISMA_TESTS_WORK=str(work / "prisma"))
    proc = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True)
    if not out.exists():
        return {"status": "NOT RUN", "why": (proc.stderr or proc.stdout).strip()[-800:], "cards": {}}
    return json.loads(out.read_text())["matrix"]


def failures(matrix: dict) -> dict[str, list[str]]:
    """Every failure of a matrix run, by where it is: a card's mismatch lines, or another test's message."""
    found = {card: r["mismatches"] for card, r in matrix.get("cards", {}).items() if r["outcome"] == "Failed"}
    for other in matrix.get("other_failures", []):
        found["test:" + other["test"]] = [line for line in other["message"].splitlines() if line.strip()][:6]
    return found


def judge(matrix: dict, baseline: dict[str, list[str]]) -> dict:
    """What a mutated run shows that the unmutated one does not."""
    if matrix["status"] == "NOT RUN":
        return {"result": NO_BUILD, "why": matrix.get("why", "")}
    new = {where: lines for where, lines in failures(matrix).items() if baseline.get(where) != lines}
    cards = sorted(w for w in new if not w.startswith("test:"))
    tests = sorted(w[5:] for w in new if w.startswith("test:"))
    count = sum(matrix["cards"][c]["mismatch_count"] for c in cards)
    first = ""
    for where in cards + ["test:" + t for t in tests]:
        heads = [line for line in new[where] if line and not line[0].isspace()]
        if heads:
            first = heads[0]
            break
    if not first and tests:
        first = " ".join(new["test:" + tests[0]])[:200]
    if tests and not cards:
        first = f"{tests[0]}: {first}"
    return {"result": CAUGHT if cards else PIN_ONLY if tests else NOT_CAUGHT, "cards": len(cards), "cards_run": len(matrix.get("cards", {})),
            "mismatches": count, "other_tests": tests, "first": first, "card_names": cards[:8]}


def audit_one(mutation: dict, root: Path, work: Path, args, baselines: dict) -> dict:
    """Apply one mutation to `root`, run the matrix (and its --reopen form when asked and needed), put it back."""
    started = time.time()
    record = {key: mutation[key] for key in ("id", "where", "file", "player", "expect", "reopen", "hole")}
    with Applied(mutation, root):
        verdict = judge(run_matrix(root, work, args, reopen=False), baselines[False])
        if verdict["result"] != CAUGHT and mutation["reopen"]:
            verdict = judge(run_matrix(root, work, args, reopen=True), baselines[True])
            if verdict["result"] == CAUGHT:
                verdict["result"] = CAUGHT_REOPEN
        if verdict["result"] == PIN_ONLY and mutation["test"] in verdict["other_tests"]:
            verdict["result"] = CAUGHT_TEST
        if mutation["realplay"] and not args.no_realplay:
            verdict.update(real_play(mutation, root, work, verdict["result"] in CAUGHT_ANY))
    record.update(verdict)
    record["seconds"] = round(time.time() - started, 1)
    caught = record["result"] in CAUGHT_ANY
    record["named_as_expected"] = caught and stage_of(mutation["expect"]) in record.get("first", "")
    record["verdict"] = ("could not run" if record["result"] == NO_BUILD
                         else "stale known hole: now caught" if caught and mutation["hole"]
                         else "ok" if caught
                         else "known hole" if mutation["hole"]
                         else "UNEXPECTED: not caught")
    return record


REALPLAY_LOCK = threading.Lock()      # a player needs 3 to 4 GB: one at a time, whatever --jobs says
REALPLAY_BASELINE: dict[str, list] = {}


def play(root: Path, work: Path, card: str) -> dict | None:
    """The real-play layer on one card of `root` as it stands: arcade_fidelity.py's `realplay` record, or None."""
    out = work / "realplay.json"
    out.unlink(missing_ok=True)
    subprocess.run([sys.executable, FIDELITY, "--only", "realplay", "--card", card, "--json", str(out)],
                   cwd=root, capture_output=True, text=True)
    return json.loads(out.read_text()).get("realplay") if out.exists() else None


def problems(played: dict) -> list[str]:
    return [str(p) for r in played.get("cards", {}).values() for p in r.get("problems", [])]


def real_play(mutation: dict, root: Path, work: Path, caught_already: bool) -> dict:
    """Play the mutated tree (the caller has applied the mutation). The baseline is the same card played once on
    the unmutated file: HEAD's, which is what the working file was before the mutation (a modified file is refused)."""
    card = mutation["realplay"]
    with REALPLAY_LOCK:
        if card not in REALPLAY_BASELINE:
            path = root / mutation["file"]
            mutated = path.read_bytes()
            path.write_bytes(subprocess.run(["git", "show", "HEAD:" + mutation["file"]], cwd=root,
                                            capture_output=True, check=True).stdout)
            try:
                base = play(root, work, card)
            finally:
                path.write_bytes(mutated)
            REALPLAY_BASELINE[card] = None if base is None or base["status"] == "NOT RUN" else problems(base)
        baseline = REALPLAY_BASELINE[card]
        played = play(root, work, card) if baseline is not None else None
    if played is None or played["status"] == "NOT RUN":
        return {"realplay": "DID NOT RUN", "realplay_first": (played or {}).get("why", "the unmutated play did not run")[-300:]}
    new = [p for p in problems(played) if p not in baseline]
    found = {"realplay": f"{'CAUGHT' if new else 'NOT CAUGHT'} on {card} ({played.get('setups', '?')} setups)",
             "realplay_first": new[0][:300] if new else ""}
    if new and not caught_already:
        found["result"] = CAUGHT_REALPLAY
    return found


def stage_of(expect: str) -> str:
    """The part of `expect` a mismatch line carries verbatim: the stages and the field's name up to an index."""
    return expect.split("[")[0]


# ---- the report --------------------------------------------------------------------------------------------------

def markdown(records: list[dict]) -> str:
    lines = ["| Mutation | Where | What a player would see | Result | Caught by | Cards red | First mismatch |",
             "|---|---|---|---|---|---|---|"]
    for r in records:
        thin = r["result"] in (CAUGHT, CAUGHT_REOPEN) and r.get("cards", 0) <= THIN
        layer = ("matrix cards" if r["result"] in (CAUGHT, CAUGHT_REOPEN) else "a test of the matrix run" if r["result"] == CAUGHT_TEST
                 else "a side test only" if r["result"] == PIN_ONLY else "")
        if r.get("realplay", "").startswith("CAUGHT"):
            layer = (layer + " and " if layer else "") + "real play"
        result = r["result"] + (", THIN" if thin else "") + (" (known hole)" if r["verdict"] == "known hole" else
                                " **UNEXPECTED**" if r["verdict"].startswith(("UNEXPECTED", "stale")) else "")
        cards = f"{r['cards']} of {r['cards_run']}" if "cards" in r else ""
        if r.get("other_tests") and not r.get("cards"):
            cards = "0 (" + ", ".join(r["other_tests"])[:60] + ")"
        first = (r.get("first") or r.get("why") or "").replace("|", "\\|").replace("\n", " ")
        if r.get("realplay"):
            first += f" [real play: {r['realplay']}" + (f": {r['realplay_first'][:120]}" if r.get("realplay_first") else "") + "]"
        first = first.replace("`", "'")
        lines.append(f"| `{r['id']}` | {r['where']} | {r['player']} | {result} | {layer or 'nothing'} | {cards} | {('`' + first[:300] + '`') if first else ''} |")
    return "\n".join(lines)


def print_table(records: list[dict]) -> None:
    width = max(len(r["id"]) for r in records)
    for r in records:
        tail = ""
        if "cards" in r:
            tail = f"{r['cards']:>3}/{r['cards_run']} cards, {r['mismatches']} mismatch(es)"
            if r["other_tests"]:
                tail += f", {len(r['other_tests'])} other test(s)"
        mark = {"ok": " ", "known hole": "~"}.get(r["verdict"], "!")
        if r["result"] in (CAUGHT, CAUGHT_REOPEN) and r.get("cards", 0) <= THIN:
            tail += "   THIN"
        print(f" {mark} {r['id'].ljust(width)}  {r['result']:22}  {tail}")
        if r.get("first"):
            print(f"     {''.ljust(width)}{r['first'][:200]}")
        if r["result"] == NO_BUILD:
            print(f"     {''.ljust(width)}{r.get('why', '')[-400:]}")
        if r.get("realplay"):
            print(f"     {''.ljust(width)}real play: {r['realplay']}  {r.get('realplay_first', '')[:200]}")
        if r["verdict"] == "known hole":
            print(f"     {''.ljust(width)}known hole: {r['hole']}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--only", help="comma-separated mutation ids (or id prefixes ending in '.', e.g. 'spawn.')")
    ap.add_argument("--list", action="store_true", help="list the mutations and whether each still applies; run nothing")
    ap.add_argument("--json", metavar="PATH", help="write the per-mutation result as JSON")
    ap.add_argument("--markdown", action="store_true", help="print the table as Markdown")
    ap.add_argument("--jobs", type=int, default=1,
                    help="mutations at a time, each in its own temporary git worktree of HEAD (default 1: in place)")
    ap.add_argument("--no-realplay", action="store_true",
                    help="skip the real-play run of the mutations that name a card for it (about 5 minutes each)")
    ap.add_argument("--card", help="passed to arcade_fidelity.py: one card only (a quick try; cannot prove a hole)")
    ap.add_argument("--setups", type=int, help="passed to arcade_fidelity.py: random setups a card")
    ap.add_argument("--seed", type=int, help="passed to arcade_fidelity.py: the base seed")
    args = ap.parse_args()

    ids = [m["id"] for m in MUTATIONS]
    assert len(ids) == len(set(ids)), "two mutations share an id"
    picked = MUTATIONS
    if args.only:
        wanted = [w.strip() for w in args.only.split(",") if w.strip()]
        picked = [m for m in MUTATIONS if any(m["id"] == w or (w.endswith(".") and m["id"].startswith(w)) for w in wanted)]
        unknown = [w for w in wanted if not any(m["id"] == w or (w.endswith(".") and m["id"].startswith(w)) for m in MUTATIONS)]
        if unknown:
            print("arcade fidelity mutations: no such mutation: " + ", ".join(unknown), file=sys.stderr)
            return 2

    stale = [m for m in picked if occurrences(m) != 1]
    if args.list:
        for m in picked:
            n = occurrences(m)
            state = "applies" if n == 1 else f"STALE (old text found {n} times)"
            print(f"{m['id']:40} {state:10} {m['file']}" + ("   [known hole]" if m["hole"] else ""))
            print(f"    {m['player']}")
        return 2 if stale else 0
    if stale:
        for m in stale:
            print(f"STALE {m['id']}: the old text is found {occurrences(m)} times in {m['file']} (must be once). "
                  "The game code moved: update the entry.", file=sys.stderr)
        return 2

    files = sorted({m["file"] for m in picked})
    if args.jobs <= 1:
        dirty = modified(files)
        if dirty:
            print("arcade fidelity mutations: these files are already modified; commit or stash them first:\n  "
                  + "\n  ".join(dirty), file=sys.stderr)
            return 2

    def stop(signum, frame):            # a kill still goes through every `finally`
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM, stop)

    scratch = Path(tempfile.mkdtemp(prefix="arcade_fidelity_mutations_"))
    worktrees: list[Path] = []
    records: list[dict] = []
    started = time.time()
    try:
        print(f"arcade fidelity mutations: {len(picked)} mutation(s); the unmutated matrix first...", file=sys.stderr, flush=True)
        roots = [REPO]
        if args.jobs > 1:
            roots = []
            for job in range(args.jobs):
                tree = scratch / f"tree{job}"
                made = git("worktree", "add", "--detach", str(tree), "HEAD")
                if made.returncode != 0:
                    print("arcade fidelity mutations: git worktree add failed:\n" + made.stderr, file=sys.stderr)
                    return 2
                worktrees.append(tree)
                roots.append(tree)

        baselines = {}
        for reopen in (False, True):
            if reopen and not any(m["reopen"] for m in picked):
                continue
            base = run_matrix(roots[0], scratch / "work0", args, reopen)
            if base["status"] == "NOT RUN":
                print("arcade fidelity mutations: the unmutated matrix did not run:\n" + base.get("why", ""), file=sys.stderr)
                return 2
            baselines[reopen] = failures(base)
            if not reopen and baselines[False]:
                print("arcade fidelity mutations: the unmutated matrix is already red; fix that first:\n  "
                      + "\n  ".join(f"{w}: {(l or ['?'])[0]}" for w, l in baselines[False].items()), file=sys.stderr)
                return 2
        baselines.setdefault(True, {})

        def work(index_and_mutation):
            index, mutation = index_and_mutation
            slot = index % len(roots)
            record = audit_one(mutation, roots[slot], scratch / f"work{slot}", args, baselines)
            print(f"  [{record['seconds']:6.0f} s] {record['id']}: {record['result']}", file=sys.stderr, flush=True)
            return record

        if len(roots) == 1:
            records = [work(pair) for pair in enumerate(picked)]
        else:
            # One queue a worktree, so two mutations never share a tree at the same time.
            queues = [[(i, m) for i, m in enumerate(picked) if i % len(roots) == slot] for slot in range(len(roots))]
            with concurrent.futures.ThreadPoolExecutor(len(roots)) as pool:
                done = pool.map(lambda queue: [work(pair) for pair in queue], queues)
                by_id = {r["id"]: r for batch in done for r in batch}
            records = [by_id[m["id"]] for m in picked]
    except KeyboardInterrupt:
        print("arcade fidelity mutations: interrupted; the tree is restored.", file=sys.stderr)
        return 2
    finally:
        for tree in worktrees:
            git("worktree", "remove", "--force", str(tree))
        git("worktree", "prune")
        shutil.rmtree(scratch, ignore_errors=True)
        if args.jobs <= 1 and git("diff", "--quiet", "--", *files).returncode != 0:
            print("arcade fidelity mutations: A MUTATION IS STILL IN THE TREE. Run: git checkout -- "
                  + " ".join(files), file=sys.stderr)
            sys.exit(2)

    caught = sum(1 for r in records if r["result"] in CAUGHT_ANY)
    holes = [r for r in records if r["verdict"] == "known hole"]
    unexpected = [r for r in records if r["verdict"].startswith(("UNEXPECTED", "stale"))]
    broken = [r for r in records if r["result"] == NO_BUILD]

    if args.markdown:
        print(markdown(records))
    else:
        print_table(records)
    summary = (f"arcade fidelity mutations: {caught} of {len(records)} caught, {len(holes)} known hole(s), "
               f"{len(unexpected)} unexpected, {len(broken)} did not run   [{(time.time() - started) / 60:.0f} min]")
    print("\n" + summary, file=sys.stderr if args.markdown else sys.stdout)
    for r in unexpected:
        print(f"  {r['verdict']}: {r['id']}", file=sys.stderr)

    code = 2 if broken else 1 if unexpected else 0
    if args.json:
        Path(args.json).write_text(json.dumps({
            "exit": code, "minutes": round((time.time() - started) / 60, 1), "caught": caught,
            "known_holes": len(holes), "unexpected": len(unexpected), "did_not_run": len(broken),
            "card_filter": args.card, "setups": args.setups, "seed": args.seed,
            "mutations": records}, indent=1) + "\n")
    return code


if __name__ == "__main__":
    sys.exit(main())
