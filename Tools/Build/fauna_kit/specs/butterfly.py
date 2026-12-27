"""Butterfly: a painted migrant of the HyperSea, the single flyer of a monarch-like migrating cloud.

THE REAL ANIMAL: two huge painted wings a side that read as ONE broad sail (fore and hind wing overlapping into a
single lobed fan), a thin body, two club-tipped antennae; it flaps slowly, deep strokes, and glides in long drifts.
THE HYPERSEA'S: no up, so it is two-fold: each face carries one great fan wing ribbed by THREE spars from one root
(lead, mid, hind) with two painted panels woven between them, so fore and hind wing are one continuous sail far wider
than the body is long. Two thin club-tipped feelers lead the crystal. Short body, short sting stub. No hull is one.
Step 1: child draws two big heart-shaped wings, a stick, two lollipop antennae. Moves: slow deep flap, then glide.
No up: a butterfly seen from above is already a mirrored pair; N=2 keeps it a butterfly.
Plan: a RIBBED FAN WING (three spars from one root, two contiguous panels, span > length) with clubbed feelers;
distinct from the Moth (separate fore and hind wings each between its own two edges), the Dragonfly (four long thin
vanes on a long tail) and the Mayfly (rod and filaments).
SILHOUETTE FIX (2026-12-06): the oval sail read as the Jack hull (0.33). The forewing now sweeps FORWARD to a
pointed tip (40 out, z +3) over a rounder hind lobe (a heart-shaped wing), two swallowtail streamers trail from the
core (17 out at z -33, a health scale on each), the abdomen and sting are longer (-38.5) and the clubbed feelers
longer (lead 9).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -5.0], [0, 0, -9.0], [0, 0, -12.0]], girth=(1.3, 0.5), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -12.0], [0, 0, -20.0], [0, 0, -28.0], [0, 0, -36.0]], girth=(0.5, 0.16), design="spar",
               sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.5})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    beat = {"dir": [0, 1, 0], "amp": 8.0, "waves": 0.4, "pow": 1.2}
    lead = K.grown(f"LeadRib{k}", "Core", [P(1.0, -3.0), P(12.0, 1.4), P(25.0, 4.6), P(35.0, 6.2), P(40.0, 3.0)],
                   girth=(0.7, 0.16), design="spar", sway=beat)
    mid = K.grown(f"MidRib{k}", "Core", [P(1.0, -5.0), P(11.0, -6.5), P(21.0, -6.5), P(31.0, -3.5), P(40.0, 3.0)],
                  girth=(0.5, 0.14), design="vein", sway=dict(beat, phase=0.15))
    hind = K.grown(f"HindRib{k}", "Core", [P(1.0, -8.0), P(6.0, -18.0), P(13.0, -25.0), P(22.0, -23.0), P(31.0, -3.5)],
                   girth=(0.5, 0.14), design="vein", sway=dict(beat, phase=0.3))
    feeler = K.grown(f"Feeler{k}", "Core", [P(1.2, -1.6), P(4.4, 2.2), P(8.6, 5.2), P(13.0, 6.6), P(15.4, 6.0), P(16.4, 7.4), P(15.0, 8.6), P(13.2, 7.6), P(13.4, 6.6)], girth=(0.35, 0.3), design="spar", step=1.2,
                     sway={"dir": "radial", "amp": 0.6, "waves": 0.5})                          # smooth, a small loop for the club: feathered feelers say moth
    streamer = K.grown(f"Streamer{k}", "Core", [P(1.0, -10.0), P(8.0, -20.0), P(14.0, -27.0), P(17.0, -33.0)],
                       girth=(0.35, 0.1), design="vein", sway=dict(beat, amp=3.0, phase=0.45))
    limbs += [lead, mid, hind, feeler, streamer]
    membranes.append({"name": f"ForeSail{k}", "a": f"LeadRib{k}", "b": f"MidRib{k}", "across": 7})
    membranes.append({"name": f"HindSail{k}", "a": f"MidRib{k}", "b": f"HindRib{k}", "across": 6})
    for tag, limb, t in (("a", streamer, 0.8), ("b", mid, 0.7), ("c", hind, 0.62)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Scale{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at, "size": [0.5, 1.8, 3.4], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -38.5],
               "size": [0.5, 0.5, 4.5], "axis": [0, 0, 1]})

FORMS = {
    "Time": K.form(limbs, N, "the long migration: ribbons off its swallow tails.", grow=[("stream", "Streamer{k}", 0.97, (0.4, 0.0, -1.0), 40.0)]),
    "Charge": K.form(limbs, N, "the warning: a blade along each wing.", grow=[("blade", "MidRib{k}", 0.6, (0.8, 0.5, 0.7), 26.0)], thorns=["LeadRib{k}"]),
    "Mass": K.form(limbs, N, "stained glass: the panels leaded together.", struts=[("LeadRib{k}", 0.5, "MidRib{k}", 0.5), ("MidRib{k}", 0.55, "HindRib{k}", 0.6)],
                   grow=[("prop", "Streamer{k}", 0.6, (1.0, -0.2, 0.0), 14.0)]),
    "Space": K.form(limbs, N, "the cloud of thousands: threads to its neighbours.", grow=[("thread", "LeadRib{k}", 0.97, (1.0, 0.0, 0.5), 42.0), ("thread", "HindRib{k}", 0.6, (0.7, 0.0, -1.0), 40.0)]),
}

SPEC = {
    "thin": True,
    "species": "Butterfly",
    "premise": "A painted migrant grown round its crystal: one great ribbed fan of a wing on each face, far wider than it "
               "is long, and two club-tipped feelers held ahead. It is for the slow river of a migrating cloud.",
    "role": "pollinator",
    "symmetry": N,
    "lead": 9.0,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Lepidoptera: Papilionoidea (monarchs, swallowtails)",
              "kept": ["one broad painted sail of fore and hind wing", "club-tipped antennae", "slow deep flap and glide"],
              "changed": ["two identical faces: no up", "a sting on the body's stub"],
              "vessel": "no hull is a butterfly"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.0,
                   "feel": "Slow deep wingbeats, then a long drift: it migrates more than it chases."},
}
