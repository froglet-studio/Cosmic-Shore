# Generic rewards in the app shell (Frogma Rev 186, RewardTypes board)

Shombith, 2026-12-09: "there should be generic rewards as well like welcome rewards like welcome to the game, completing
ftue, playing 5 matches in a single session common rewards like this. Everytime a reward is given it is given in app
shell using the rewards UI." The popup is the reward cards (Rev 173 C, `rev173-reward-cards.md`, PR #2649).

## The rewards

| Kind (`GenericRewardKind`) | Header | When | Pays |
|---|---|---|---|
| Welcome = 0 | Welcome reward · Welcome to Cosmic Shore | the menu's first load; opens at the first calm moment (after the guided path on a new account) | once ever |
| TrainingComplete = 1 | FTUE reward · Training complete | `FTUEEventManager.OnQuestCompleted` for the asset's `trainingQuestId` (`MainQuest`) | once ever |
| FirstWin = 2 | Milestone · First win | an arcade or arena match won on this machine | once ever |
| OnARoll = 3 | Session reward · On a roll | the 5th arcade or arena match finished in one app session (`onARollMatches`) | once a session |
| NewLadderStep = 4 | Title reward · New ladder step | called by the title system: `GenericRewards.Earn(NewLadderStep, key, title)` | once per key |
| Unbroken = 5 | Ten in a row · Unbroken | called by the title system: `GenericRewards.Earn(Unbroken, titleId, title)` | once per title |

Every card is a placeholder (omni crystals, a pilot, an artifact, a title) until Shombith names the real rewards; the
5 omni crystals of Unbroken are the one named reward (the server pays them, Cloud Code `titles.js`, not deployed).

## How it runs

- Words and cards: `Assets/Resources/GenericRewards.asset` (`GenericRewardsSO`). `{title}` fills in a title reward's header.
- **`Live` ships OFF**: while it is off nothing is earned or recorded, so every reward still pays once it is switched on.
  See them any time in Play Mode: **FrogletTools > Interface > Preview Generic Rewards** (one popup each).
- `GenericRewards.Earn` / `NoteMatchFinished` decide by `GenericRewardRules` and queue a deal with its own header
  (`RewardCardsQueue.Enqueue(deal, ownHeader: true)`): a generic reward is never merged under another header, and
  nothing joins it. Ordinary deals still stack four to a popup.
- The ledger is on the device (`PlayerPrefs`, keys `cs.reward.generic.<kind>[.<key>]`), like the FTUE's quest
  progress while `ProgressionBackendGate.CloudEnabled` is false. Moving it to Cloud Save goes through Shombith.
- Matches: `MatchRewardWatcher`, attached by `MultiplayerMiniGameControllerBase` on every peer, counts each match once
  at `OnWinnerCalculated` with the same local-win check as the progression service. The popup opens back in the menu.
- Nothing is granted yet: the real grant joins `GenericRewards.Earn` when the rewards are named.

## Open

- Welcome cannot open "after the boot poster" on a new account: the guided path starts there and no popup covers it
  (locked guided-path rule), so it opens when the guided path ends, before Training complete.
- Players who installed before this build get Welcome once when `Live` is switched on.
- The title thread's `TitleDataService.Earned` (PR #2655, not merged) is the source for the two title rewards: one line
  per `TitleEarned` calling `GenericRewards.Earn`, added once both PRs are in.
