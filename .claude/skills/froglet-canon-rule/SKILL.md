---
name: "froglet-canon-rule"
description: "Apply Froglet's first rule (the Hypersea canon is Froglet's; code open, fan works welcome) whenever work touches licenses, lore, story, names, publishing, fan content or player submissions."
---
<!-- Shared from froglet-studio/froglet-tools (.claude/skills/froglet-canon-rule). Edit it there: tools/froglet_sync.py overwrites this copy. In a game other than Cosmic Shore, read .froglet/RULES.md section 3 first: this game's trunk, checks and team come from .froglet/game.json. -->


# Froglet's first rule: the canon of the Hypersea is Froglet's

LOCKED by Garrett, 2026-12-12. It outranks every other rule, plan and habit in every Froglet repository, document and session. Full text, said once: Cosmic Shore `Docs/Canon/OWNERSHIP.md` (https://github.com/froglet-studio/Cosmic-Shore/blob/bleeding-edge/Docs/Canon/OWNERSHIP.md). Read it when in doubt.

## The rule

- **Code is open.** MIT, publicly readable repositories, only the team writes. "Anyone can discover, learn from, and build on what we do, but only we can update our codebases."
- **Fan works are welcome.** Fan art, fiction, music, videos, streams, mods, homebrew. Makers must never have to worry about getting in trouble.
- **The canon is Froglet's.** The Hypersea's story, history, places, peoples, clades, creatures, pilots and characters, names, and Froglet's marks are Froglet's alone, all rights reserved. Players may crowd-source through stage gates; every gate has rigor; only the final gate creates canon. Every game only needs to break even to support the canon.

## Use this skill when

Any work that touches: a license or LICENSE/NOTICE/README copyright section; lore, story, characters, names, world docs; a new repository; publishing anything (website, store page, artifact, public repo); fan content, community or modding; a feature that collects player text, notes, ideas or art; contributor or contractor terms; marketing or multimedia.

## Checks before you finish

1. **No open license on canon.** Never Creative Commons (any variant, CC0 included), public domain, or an MIT/Apache/GPL grant naming lore, story, characters, names or art. Code stays MIT. Third-party assets keep their own licenses and are never relicensed.
2. **Every repo says which layer is open.** README: "The MIT license covers the code. The Hypersea's story, history, world, places, creatures, characters, names and logos are © Froglet Inc., all rights reserved, and are not licensed by this repository. Fan art, fiction, videos and mods are welcome... they are not canon; only Froglet decides what is canon." CLAUDE.md opens with the rule and links OWNERSHIP.md. A new repo gets both on its first commit.
3. **Nothing becomes canon outside the final gate.** Design docs, lore proposals, Claude drafts, player notes and pitches are proposals. Never write "canon" status on story content unless the canon keeper (Garrett, or whom he names) recorded it. Gates: Cosmic Shore `Docs/Canon/STAGE_GATES.md`.
4. **Contributions need terms first.** A feature or process that takes text or art from players, testers or contributors must show the canon contributor terms before it can become canon. Until the terms exist, a submission may inspire Froglet's own words but is not copied into canon.
5. **Unreleased canon stays private.** Public repos and pages hold only released canon.
6. **Friendly to fans.** Public wording about fan works is welcoming and plain. Never draft a takedown or threat against a fan for making something; enforcement is only for confusion (passed off as official or canon), misuse of marks as a brand, or harm.
7. **Legal text is a draft for counsel.** Fan content policy, contributor agreement and license changes are drafts until a lawyer reviews them; never publish them publicly before that.

If a change would break any of these, stop and ask Garrett (or Shombith) before going on. In Cosmic Shore, `python3 atlas/froglet_atlas canon` runs the `canon-ownership` check.