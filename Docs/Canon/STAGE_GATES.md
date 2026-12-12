# How canon is made: the stage gates

**Status: proposed (Claude, 2026-12-12), from Garrett's brief of the same day. Every role, number and tool name below
waits on a co-owner of canon.** The rule this serves is [`OWNERSHIP.md`](OWNERSHIP.md): players may crowd-source
content, every gate has rigor, and **only the final gate creates canon**.

## The shape

A contribution travels from a player's idea to a line of canon through five gates. Each gate either passes it on,
sends it back with a reason, or parks it. Most contributions stop early, and that is the design: early gates are
cheap and open, later gates are slow and closed.

| Gate | Name | Who decides | What it asks | Passing means |
|---|---|---|---|---|
| 0 | **Spark** | The contributor | Is it about the HyperSea, and is it theirs to give? | It is recorded as a *proposal* with who sent it, where they saw what they reacted to, and when |
| 1 | **Fit** | Automatic checks, then any moderator | Does it contradict released canon, a law in `laws.yaml`, or the setting's rules (the bimodal rule, the element meanings, one word per thing)? Is it safe and lawful? | It is consistent with what is already true |
| 2 | **Weight** | The community and the team, by signals (upvotes, how many separate players said the same, how it plays) | Does it matter? Does it open a door to more story, or only fill a gap nobody felt? | It is worth a keeper's time |
| 3 | **Draft** | A canon writer on the team | Rewritten in Froglet's voice, joined to the canon around it, every consequence traced (who else this changes, what it rules out) | A finished canon candidate with its consequences listed |
| 4 | **Canon** | The canon keeper (Garrett, or whom he names), recorded | Do we want this to be true forever? | **It is canon**: recorded with an id, a date, the keeper's name, the contributors credited, and whether it is public now or held for a reveal |

Only gate 4 writes to the canon record. Gates 0 to 3 write only to the proposal.

## Rigor at each gate

- **Gate 0, Spark.** The contributor accepts the canon contributor terms once (see below), the first time they send
  anything that could become canon. The record keeps what they were shown (the Tumult record's `shown` field already
  does this) so a reviewer sees what was corrected or added.
- **Gate 1, Fit.** A machine pass first: duplicates of an existing proposal are merged (Tumult already hashes a
  record's words into its id); names are checked against the glossary and lore; an obvious clash with a released fact
  is flagged with the fact. Then a person confirms. A clash is not an automatic no: a contradiction that is better than
  the canon it breaks goes on with a `retcon` flag and needs the keeper at gate 4.
- **Gate 2, Weight.** Signals, not votes alone: separate players reaching the same idea counts more than one player's
  many votes. A design lead may lift a proposal past gate 2 when it serves a planned story.
- **Gate 3, Draft.** The canon writer cites the proposal, every canon line it touches, and the contributors. A
  proposal can be merged with others; every contributor stays credited.
- **Gate 4, Canon.** One person decides, in writing, with a date. Two outcomes besides yes: **not now** (kept, may come
  back) and **not canon** (it stays the contributor's own fan work, which they remain free to share). A canon line is
  never deleted; a later decision supersedes it, with the date and the reason, exactly as an owner's rule supersedes
  an older one in `laws.yaml`.

## Credit

Every canon line keeps the names of the people whose proposals it came from, as they chose to be credited (a name, a
handle, or not at all). A public canon page can show "first proposed by". Credit is the reward the gates promise;
whether anything else is offered (in-game recognition, a credits roll, payment for larger contributions) is open
question 3 below.

## The contributor terms (outline for counsel, not the agreement)

Crowd-sourced canon only works if Froglet owns what passes the final gate. Without terms, a canon line would have as
many owners as it had contributors. The terms need to say, in plain words, at gate 0:

1. You are giving Froglet the right to use, change, combine and publish what you send, in any medium, forever, and to
   make it canon (by assignment, or by an exclusive license; counsel to choose).
2. You will be credited as you choose if it becomes canon.
3. Sending is not a promise that it becomes canon; most proposals do not.
4. What you send is yours to give (you made it, or you have the right).
5. If it does not become canon, you may keep making your own fan works from your idea.

The full agreement, and the fan content policy, are drafts for a lawyer to review. They are not kept in this public
repository (`Docs/Legal/README.md`).

## What exists already

Tumult's web game already runs gates 0 and 4 in small: players write notes and corrections at natural pauses, each
becomes a *proposed* canon record, and only the lore lead marks a record canon and public
(`froglet-studio/TumultTTG`, `docs/reference/CANON.md`, 2026-11-13). Missing today: the contributor terms at gate 0,
and gates 1 to 3. Until the terms exist, an approved record may inspire Froglet's own canon text but its words are not
copied in as-is (`finding:canon-contributions-without-terms`).

## Open questions for the co-owners of canon

1. Who is the canon keeper at gate 4: Garrett alone, or a small council with a final say?
2. Where does the canon record live: one store shared by every game (recommended; the four games tell one universe),
   private, with only released canon published?
3. What do contributors get beyond credit?
4. May fans sell small runs of their fan works (prints, commissions), as several franchises allow? The fan content
   policy draft assumes yes for small scale, no for use of Froglet's marks as a brand.
5. Should the gates be public (anyone can watch a proposal move) or private until gate 4?
