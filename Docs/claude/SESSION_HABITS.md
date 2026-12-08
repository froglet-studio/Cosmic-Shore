# Session habits: show the change, spend few tokens, agent-first code (moved verbatim from CLAUDE.md, 2026-12-03)

CLAUDE.md keeps a short form of each.

## Show the change, cheaply (read `Docs/claude/VIDEOS_AND_PREVIEWS.md`)

A session that changed how something LOOKS or MOVES shows it when it can, instead of asking a person to go and check:
a still by default, a short clip (60 s max, 15 fps, 1280x720) for motion or order of events, made in Amoebius in a cloud
session or with Playwright for an artifact. The session reads at most 3-4 frames of its own clip (about 1.5k tokens
each), sends the file with `SendUserFile`, never commits it, and says in the same message what only the Unity editor
can judge (the final look, feel, audio). A clip never replaces the verify rule (§ Unity CLI verification) or the checklist's hand test.
For the FINAL LOOK, the look sheet (`Docs/LOOK_SHEET.md`, `/unity-look`, built 2026-11-07, not yet run in Unity) captures the real
renderer headless (menu screens, a race with the AI on every seat), gated and laid out, locally or through the `Look sheet` CI job.

## Spend few tokens (recommended to every collaborator, Yash, 2026-11-15)

A session re-reads its whole history on every turn, so a long session costs more for the same answer.
- **Start a new session for a new task**, and for an old task whose session is days old or long: brief it in a few
  lines (the files, what done looks like) or point it at a hand-over note. Do not wake a long session to ask it one thing.
- **Leave a short hand-over note** when a task is parked (where things are, commands, traps), so the next session reads
  one page and not the old transcript.
- **No workflows or subagent fan-outs unless the person asks.** One session, one task.
- **Search before reading, and read the part you need**: grep for the line, then read that range. Do not paste large
  tool output, logs or whole files into the chat.
- **Prefer something the person runs for free** (a build, a script, a button in the editor) over a session doing the
  same thing by hand each time: watching a game is a launch the person clicks, not a session flying it.


## Code is designed for the session that writes it (Yash, 2026-11-10; proposed to the other three)

"we want you to design architectures that benefits you 100percent" A session starts cold every time, so the codebase
must explain itself to a newcomer and a wrong change must fail a check before it reaches a person. Read
[`Docs/claude/AGENT_FIRST_ARCHITECTURE.md`](Docs/claude/AGENT_FIRST_ARCHITECTURE.md) before designing or restructuring
code. Its seven rules, in order of cost when broken: a rule that matters has a machine check (shown to fail once);
a change is possible by reading one folder (a new file stays under 1,500 lines); one way to do each thing; no hidden
links (no member looked up by a string, no scene lookup where a reference or injection works); names say what they
are (file name equals type name); behaviour you can repeat (seeded, stable serialized names, drift checks); an
abstraction arrives with its second case. **Before committing C#, run `python3 Tools/Build/check_agent_first.py`**:
it fails on a new file over the limit, a new asset-bound script whose file names no type, and a new string-named
lookup; what broke the rules before is in its baseline, which only shrinks. It changes no LOCKED rule and no owner's
design, and it keeps the tooltips, headers and authored text a person uses in the Inspector.
