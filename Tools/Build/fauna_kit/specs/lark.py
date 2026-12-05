"""Halo Lark: a singing ring of light that flies in short bright bursts and tires quickly.

THE REAL ANIMAL (a skylark): a child draws a small body, two beating wings and a song rising in rings. It climbs in
short fluttering bursts, sings, and must rest.
THE HYPERSEA'S: (1) shapes: a small core, a wide flat HALO ring round it, a short tail. (2) motion: a burst of beats,
then a tired glide. (3) no vessel is a ring. (4) no up: the wing is repeated five times and the five wingtips bend
round the axis until they meet, so the wings BECOME the halo: a ring held on five spokes, banded by a membrane.
PLAN: A HALO. Spokes from the core, each ending in an arc that runs round the axis to the next spoke, with an inner arc
and a membrane band between them; not two edges from the core (Ray), not ribs from the crystal (Nettle).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 5
STEP = 360.0 / N
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -6.0], [0, 0, -11.0]], girth=(1.3, 0.5), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -11.0], [0, 0, -18.0], [0, 0, -26.0]], girth=(0.35, 0.1), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 0.8})
limbs, membranes, prisms = [], [], []
beat = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.4, "pow": 1.2}
song = {"bright": [0.5, 1.0], "waves": 2.0}
R = 40.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, d, z, a=a: K.polar(r, a + math.radians(d), z)   # d degrees further round the axis
    spoke = K.grown(f"Spoke{k}", "Core", [P(1.2, -4.0), P(8.0, -3.0), P(15.0, -5.5), Q(R, 4.0, -7.0)], girth=(0.6, 0.3),
                    design="spar", sway=beat, step=2.0)
    outer = K.grown(f"Arc{k}", f"Spoke{k}", [Q(R, 4.0, -7.0), Q(R + 1.5, 20.0, -8.5), Q(R + 1.5, 38.0, -9.5), Q(R, 56.0, -9.0), Q(R - 1.0, 66.0, -8.0)],
                    girth=(0.4, 0.15), design="spar", sway=dict(beat, phase=0.2), glow=song, step=2.0)
    inner = K.grown(f"Inner{k}", f"Spoke{k}", [Q(R - 6.0, 2.0, -6.5), Q(R - 5.5, 18.0, -9.5), Q(R - 5.5, 36.0, -11.0), Q(R - 6.0, 52.0, -10.5), Q(R - 6.5, 62.0, -9.5)],
                    girth=(0.3, 0.12), design="spar", sway=dict(beat, phase=0.3), glow=song, step=2.0)
    limbs += [spoke, outer, inner]
    membranes.append({"name": f"Band{k}", "a": f"Arc{k}", "b": f"Inner{k}", "across": 5})
    at, axis = K.along(outer, 0.55)
    prisms.append({"name": f"Arc{k}Plate", "spindle": f"Arc{k}", "kind": "health", "at": at, "size": [0.5, 1.6, 3.2], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -29.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Halo Lark",
    "premise": "A small singer whose wings have closed into a ring of light. It bursts upward in bright beats and must "
               "glide to rest: it is for the joy of a song that cannot last.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Alauda arvensis (skylark)", "kept": ["the bursting fluttering climb", "the song", "a small body under wide wings"],
              "changed": ["five wings bent round until they meet: a halo", "the song is light running round the ring"],
              "vessel": "no hull is a ring"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 26.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 2.0,
                   "motion": {"kind": "pulse", "period": 1.4, "kick": 2.0, "glide": 0.45, "glide_turn": 8.0},
                   "feel": "It sings in bursts: a bright kick, then a tired glide where it can turn. Time the kicks."},
}
