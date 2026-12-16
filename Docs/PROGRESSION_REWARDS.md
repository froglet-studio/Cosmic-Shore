# Progression rewards: what every way of playing pays

Garrett's design, 2026-12-16, written down for Shombith (who asked about progression rewards) and for anyone wiring a
payout. This is the **target**: where today's code pays something else, section 4 says so. The diagram is
[`PROGRESSION_REWARDS.svg`](PROGRESSION_REWARDS.svg).

![Progression rewards](PROGRESSION_REWARDS.svg)

Owner: Garrett (design) · Wiring and economy: Shombith · Related: `Docs/ECONOMY_AND_PRICING.md` (currencies and
prices), `Docs/MENU_PROGRESSION_AND_IAP.md` (unlock spec), `Docs/WEEKLY_CHALLENGE.md`, `Docs/Voyages/DEPTH.md` §6
(standing and notoriety), `Docs/Canon/faction-work.yaml` (the 2025 faction standings).

---

## 1. The rule in one line

**Arcade builds the pilot (achievements, intensities, games, omnicrystals). Voyages build the crew's place in the
Hypersea (loot, plus the standing of the domain they sail for).** Competitive play pays only achievements.

## 2. Arcade

| Way of playing | Pays | Notes |
|---|---|---|
| **Any arcade game, played** | Achievement progress | Every game counts toward achievements. |
| **Arcade intensity objective, completed** | The unlock it opens **+ omnicrystals** | At intensity 1-3: unlocks the next intensity. At intensity 3 it also unlocks the next game element. At intensity 4 (the top): an achievement instead of an unlock. Omnicrystals at every level. |
| **Maelstrom, won** | Omnicrystals to **every member of the winning team** | The amount scales with the difficulty of the AI opponents. |
| **Maelstrom, competitive (against people)** | Achievements only | No omnicrystals for competitive play. |
| **Daily challenge** | Omnicrystals | Today this is the Weekly Challenge, with one attempt per day (`Docs/WEEKLY_CHALLENGE.md`). |
| **Arena games** | Achievements only | |

## 3. Voyages

Every voyage pays **loot**: artifacts, all five crystals (omni, Charge, Mass, Space, Time) and information. On top of
that it pays the two standings, **Notoriety** and **Credibility**, and which domain the voyage is for decides what it
pays most of.

| Domain | Pays the most | Its standing | What the standing does |
|---|---|---|---|
| **Jade** | Credibility | **Credibility** | Rise within Jade, and gain more Hypersea authority. |
| **Ruby** | The best information and artifacts, and Notoriety | **Notoriety** | Rise within Ruby: a crew with notoriety is trusted with better jobs, which carry better information and artifacts. |
| **Gold** | The most crystals | **Wealth** | Rise within Gold: wealth is invested in more profitable, riskier missions. |

Each domain is a loop: its voyages pay its standing, and its standing opens better voyages of the same domain.

- **Jade:** credibility, then rank in Jade and Hypersea authority.
- **Ruby:** notoriety, then better-trusted jobs, then better information and artifacts, then more notoriety.
- **Gold:** crystals become wealth, wealth buys riskier and more profitable missions, which pay more crystals.

## 4. Where today's game differs (for whoever wires it)

| Today | Target (this doc) | Where |
|---|---|---|
| Game end pays plain crystals, winner only; Maelstrom pays {2, 1, 0} by placement | Omnicrystals for intensity objectives, Maelstrom team wins (scaled by AI difficulty) and the daily challenge; arena and competitive play pay none | `Scoreboard.winnerCrystalReward`, `ECONOMY_AND_PRICING.md` §1 |
| Clearing intensity 4 completes the game's quest; claiming it unlocks the next game | Intensity objectives unlock the next intensity, intensity 3 also the next game element, intensity 4 an achievement | `MENU_PROGRESSION_AND_IAP.md` §2a-2b, `GameModeProgressionService` |
| No achievement system (Steam achievements are planned) | Achievement progress from every arcade game; achievements are the only reward for arena and competitive play | `STEAM_BUSINESS_SETUP.md` |
| Voyage standing is one counter per faction type, plus notoriety from pirate, thief and bounty work | Credibility (Jade), Notoriety (Ruby), Wealth (Gold) | `Voyages/DEPTH.md` §6 |
| The 2025 board names Jade's standing **status** | Jade's standing is **Credibility** | `Canon/faction-work.yaml` |

Open questions for Garrett (none block the wiring above):

1. "Next game element" at intensity 3: read here as the next game in the unlock chain. Is it that, or an element
   (Charge, Mass, Space, Time) of the same game?
2. Gold's standing is Wealth, earned from crystals. Is Wealth its own number, or the crystals the crew holds?
3. The amounts: omnicrystals per intensity level, per AI difficulty in Maelstrom, and per daily challenge.
