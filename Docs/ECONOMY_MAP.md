# The economy map: where everything comes from and where it goes

One picture of Cosmic Shore's whole in-game economy, for review (Garrett, 2026-12-16): every way of earning, what a
player and a crew hold, and everything it buys or can be lost to. It adds no rule of its own; each line comes from
the doc named beside it. The picture is [`ECONOMY_MAP.png`](ECONOMY_MAP.png) (source [`ECONOMY_MAP.svg`](ECONOMY_MAP.svg)).
The content itself is [`ECONOMY_MAP.yaml`](ECONOMY_MAP.yaml): the Froglet Atlas reads it into its **Economy** map
(Our games > Cosmic Shore > Economy), drawn by the four views. The picture stays as the reference until those views
make it obsolete.

![The Cosmic Shore economy](ECONOMY_MAP.png)

Related: `PROGRESSION_REWARDS.md` (what each way of playing pays), `ECONOMY_AND_PRICING.md` (currencies and prices,
owner Shombith), `ELEMENTAL_ECONOMY.md` (petals inside a match), `Voyages/VOYAGES.md` and `Voyages/DEPTH.md` (the
Ark, standing, notoriety, risk).

Live = in the game today. Designed = decided, not built yet.

## Earn

| Way of playing | Pays | State | From |
|---|---|---|---|
| Any arcade game | Achievement progress | Designed | `PROGRESSION_REWARDS.md` §2 |
| Arcade intensity objective | Next intensity (at I3 also the next game; at I4 an achievement) + omnicrystals | Designed (unlocks live through the quest chain) | §2, `MENU_PROGRESSION_AND_IAP.md` §2 |
| Maelstrom won by a team of 2+ players against AI | Omnicrystals to the whole winning team, more for harder AI | Live as placement crystals {2, 1, 0} | §2, `ECONOMY_AND_PRICING.md` §1 |
| Maelstrom against people, arena games | Achievements only | Designed | §2 |
| Arena daily and tournament modes | Reward discovery and teamwork against AI, mirroring the arcade's | Designed | §2 |
| Daily challenge | Omnicrystals | Designed (the Weekly Challenge, one try a day) | §2, `WEEKLY_CHALLENGE.md` |
| Any voyage | Loot (artifacts, all five crystals, information), Notoriety, Credibility | Partly live (standing, notoriety) | §3, `Voyages/DEPTH.md` §6 |
| Jade voyage | The most Credibility | Designed | §3 |
| Ruby voyage | The best information and artifacts, Notoriety | Notoriety live | §3 |
| Gold voyage | The most crystals | Designed | §3 |

Today every non-Maelstrom game pays 200 crystals to the winner and nothing to anyone else.

## Hold

| What | Is | State |
|---|---|---|
| Omnicrystals | The one spendable currency. Today's wallet calls it "crystals" (`ProfileEconomy.CrystalBalance`). | Live |
| Elemental crystals | Charge, Mass, Space, Time, held between runs. They upgrade vessels and artifacts, and the Ark's converter turns four into one omnicrystal | Designed (the converter plays, with no balances) |
| Artifacts and information | Carried aboard the Ark until it docks home | Live (voyage slice) |
| Achievements | Steam achievements | Designed |
| Credibility | Jade standing: rise within Jade, Hypersea authority. Lost by taking certain voyages, which grow more enticing the more credibility a crew has | Designed |
| Notoriety | Ruby standing: rise within Ruby; at 3 a bounty is posted on the crew. Lost on getting caught | Live (loss on capture designed) |
| Wealth | Gold standing: the crystals the crew holds. Spent and risked on more lucrative Gold missions | Designed |

## Spend, and what can be lost

| What | Costs | State |
|---|---|---|
| A share in a faction (Gold factions are bought into with wealth) | Large | Designed |
| A vessel | Medium (today 4000 crystals) | Live |
| Upgrades to vessels and artifacts | Elemental crystals | Designed |
| More lucrative Gold missions | Wealth, spent and put at risk | Designed |
| An episode | Medium (today real-money tokens, no store wired) | Designed |
| Ark bunks, pilot search (recruit one of three) | Omnicrystals | Designed |
| Better jobs | Opened by standing: richer, riskier voyages | Live (standing pay) |
| A fall | The stake aboard is lost; a felled Ark's hold goes to the squad that felled it | Live |
| Rescue fee to Jade | Paid when the Ark's omnicrystal is captured | Designed |
| Getting caught | Notoriety is lost | Designed |
| Tempting voyages | Certain voyages cost credibility, and tempt more the more a crew has | Designed |

Scale (Garrett, 2026-12-16): payouts stay small, so a faction share takes a large amount and a vessel or an episode a
medium one.

## Inside a match: petals

One petal is one element level is one elemental crystal. Petals live only for the run and never reach the wallet.
Lifeform spawning and reproduction are the only source; a pick-up adds one petal; a steal (contact) or an eject
(ranged) moves petals between pilots without making or losing any; a hostile danger prism burns them, the only sink.
Every scored hit also silences its victim for a while. (`ELEMENTAL_ECONOMY.md`)

## Gaps the map shows

1. No held balance of elemental crystals exists, yet voyages pay them and the converter needs them.
2. Game-end payouts are still plain crystals to the winner; the omnicrystal sources in `PROGRESSION_REWARDS.md` are
   not wired.
3. Nothing pays or reads achievements, Credibility or Wealth yet.
4. Every standing can now be lost (Credibility to tempting voyages, Notoriety on capture, Wealth on a failed Gold
   mission), so each needs its loss rule before it is wired.
