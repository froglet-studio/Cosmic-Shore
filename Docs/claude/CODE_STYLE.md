# Code style, debugging and communication: the full text (moved verbatim from CLAUDE.md, 2026-12-03)

CLAUDE.md keeps a short form of each.

## Code Style

- Clean, maintainable C# — favor readability over cleverness
- Use `[Header("Section Name")]` and `[Tooltip("...")]` attributes generously on serialized fields
- Use `[SerializeField]` with private fields, not public fields
- Pattern match where it improves clarity: `effects is { Length: > 0 }`
- Use `TryGetComponent` over `GetComponent` + null check
- Prefer expression-bodied members for simple accessors: `public Transform Transform => transform;`
- Anti-spam / cooldown patterns belong in the SO config, not hardcoded
- Always assign static numeric values to enum members to prevent Unity serialization drift
- **All player-facing text has a human-facing control (LOCKED rule, every branch).** Every word the
  player can read is a serialized field on an SO, prefab or component, or in an authored table. A
  human can add, edit, blank or delete it in the inspector (or an authoring window) without touching
  code. This is the text twin of the FMOD rule ("every sound is an exposed `EventReference`"). The
  rule in practice:
  - **Never** put a C# string literal that reaches a `TMP_Text`, toast, dialogue or button label.
  - Text whose facts are computed is an **authored template with tokens** (`Hold {glyph:Time} to
    boost`). Code fills the tokens; a human owns the sentence. `TemplateText.Fill(template, "token", value, ...)`
    (`Assets/_Scripts/Data/TemplateText.cs`) is the one filler; it returns empty for an empty template.
  - An empty field shows nothing. That is how a line is deleted, so never fall back to a hardcoded
    default.
  - **Excluded:** logs, dev/diagnostic overlays and editor-tool UI.
  - Existing literal-built strings are the **legacy shape**. Move them to authored fields when you
    touch them. Worked example: `Docs/ModePreview/TRAINING_PLAN.md` §4.2.1.
- Commit messages follow conventional commits: `type(scope): summary` (see `GIT_RULES.md`)

## Debugging Methodology

When investigating issues, follow this systematic approach:

1. Reproduce the issue consistently
2. Add `ProfilerMarker`s to isolate the hot path
3. Check the call stack in Timeline view for self-time
4. Narrow to the specific derived class (base class profiling often hides the real culprit)
5. Fix, profile again, confirm improvement with data

Do not guess at performance problems. Profile first.

## Communication Preferences

- Be direct and technical. Skip preamble and motivational framing.
- When presenting solutions, lead with the code, then explain if needed.
- If you need to make a judgment call between two valid approaches, pick the one that's simpler to maintain and mention the tradeoff briefly.
- When refactoring, preserve the existing naming conventions and folder structure unless explicitly asked to reorganize.
- For shader work: always specify which render pipeline stage and what Shader Graph node types are involved.
- Don't repeat back what I just told you. Acknowledge briefly and move to the solution.
