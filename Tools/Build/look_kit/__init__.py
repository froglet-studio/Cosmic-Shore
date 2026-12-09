"""The look kit: the tools behind the world's look (Docs/SKILL_TRAINING_PLAN.md section 3.2), the 3D twin of
Tools/Build/icon_kit/.

What exists:
  audit.py   the world-look audit (R0's audit sheet): which prefabs draw an EFFECT in the world, what each is made of,
             and which of the LOCKED flat shapes each carries; --check is the gate that stops a NEW flat effect while
             the baseline (audit_baseline.json) carries the known offenders as owed work.

  effect.py  an effect as a SPEC (specs/<effect>.json) and its builder (shard_burst so far): poses it at any moment of
             its life and writes its meshes as native Unity Mesh assets with stable guids (Assets/_Models/LookKit/).
  verify.py  the per-effect gates of the look language (depth, facet contrast in the facing two-tone, size relative to
             the owner, phone budget, life within the payoff, no pop, no element colour, one look), with negative controls.
  sheet.py   the offline look sheet: today's effect beside the redraw at the chase camera's distance (not Unity's
             renderer; the editor is the final judge).
  clip.py    the offline side-by-side video (today | the redraw, real speed then quarter speed).
  wire_crystal_capture.py  R1's writer: the specs into the game (shard-burst configs, the husk prefabs rebuilt in
             place keeping their ids, the omni burst and its pool, the fusion's mate spark). --check is its drift gate.

Built in round R1 (the crystal capture, 2026-12-09). Still to come: the ring-as-volume, lance, trail and veil builders.
"""
