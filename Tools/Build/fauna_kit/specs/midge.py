"""Ripple Midge: a jittery hovering gnat-cloud, a puff of short sprigs round a small heart that never holds still.

THE REAL ANIMAL (a swarm of midges): a child draws a fuzzy ball of dots over water, buzzing in place.
THE HYPERSEA'S: (1) shapes: a small heart, a wide ring of forked sprigs, a puff. (2) motion: a fast shiver, darting
in short kicks and hanging. (3) no vessel is a gnat cloud. (4) no up: the cloud is round already; five arms splay out
from a short core, each forking into two sprigs fanned forward and back, so the body is a wide open starburst disc.
PLAN: A FORKED STARBURST. Short spokes from the core, each ending in a Y of two splayed sprigs with a small web in the
fork: a flat wide cloud, not a bell, not edges, not a cup.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 5
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -4.5], [0, 0, -8.0]], girth=(1.3, 0.5), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -8.0], [0, 0, -13.0], [0, 0, -19.0]], girth=(0.3, 0.08), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 1.6})
limbs, membranes, prisms = [], [], []
shiver = {"dir": "radial", "amp": 1.6, "waves": 2.2}
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, da, z, a=a: K.polar(r, a + da, z)
    spoke = K.grown(f"Spoke{k}", "Core", [P(1.0, -3.0), P(5.0, -2.5), P(9.0, -4.0), P(13.0, -4.5)], girth=(0.55, 0.25),
                    design="spar", sway=shiver)
    sa = K.grown(f"Sprig{k}A", f"Spoke{k}", [P(13.0, -4.5), Q(17.0, 0.12, -2.5), Q(21.0, 0.25, -1.5), Q(24.0, 0.36, -2.5)],
                 girth=(0.35, 0.1), design="frond", sway=dict(shiver, phase=0.2))
    sb = K.grown(f"Sprig{k}B", f"Spoke{k}", [P(13.0, -4.5), Q(17.0, -0.12, -7.0), Q(21.0, -0.25, -9.5), Q(23.0, -0.36, -12.5)],
                 girth=(0.35, 0.1), design="frond", sway=dict(shiver, phase=0.5))
    limbs += [spoke, sa, sb]
    membranes.append({"name": f"Fork{k}", "a": f"Sprig{k}A", "b": f"Sprig{k}B", "across": 4})
    at, axis = K.along(sb, 0.65)
    prisms.append({"name": f"Speck{k}", "spindle": sb["name"], "kind": "health", "at": at, "size": [0.5, 1.2, 2.4], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -22.0],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Ripple Midge",
    "premise": "A gnat-cloud made one creature: a wide shivering starburst that hangs over the water and darts in "
               "short kicks. It is for the nervous joy of never sitting still.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Chironomidae (swarming midges)", "kept": ["a fuzzy cloud of points", "hovering in place, darting"],
              "changed": ["the swarm is one body: forked sprigs round a heart", "five-fold, round the travel axis"],
              "vessel": "no hull is a gnat cloud"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 26.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.0,
                   "motion": {"kind": "pulse", "period": 0.7, "kick": 1.7, "glide": 0.5, "glide_turn": 12.0},
                   "feel": "It jitters: short darting kicks, a hang in between where it turns on a pin."},
}
