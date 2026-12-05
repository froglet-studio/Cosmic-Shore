"""Glass Starling: a small, nimble murmuration flocker of the HyperSea; one of thousands that turn as one.

THE REAL ANIMAL (Sturnus vulgaris): 1. a child draws a small dot of a body, two sharp swept-back wings (a crescent)
and a notched tail. 2. It moves by DARTING: quick flicks of the wings and sudden turns, always with the flock.
3. No vessel is a starling (the Sparrow hull is a hard delta; this is feathered and open, with gaps).
4. With no up, the one pair of crescent wings becomes THREE swept feathered crescents round a tiny glass body, a
pinwheel of blades seen from ahead; the notched tail becomes a three-pronged fork behind. The signature shapes, the
swept pointed wing and the forked tail, both survive repetition, so from the side it still reads as a darting bird.
THE HYPERSEA'S: body plan "swept feathered crescents and a fork": each wing is a `rachis` (a feather shaft with barbs),
no membrane, sharply swept back to a point; three tail prongs splay outward; a short axial sting sits in the fork.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -13.0]], girth=(1.0, 0.35), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -13.0], [0, 0, -19.0], [0, 0, -25.0]], girth=(0.25, 0.08), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 1.0})
limbs, prisms = [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    flick = {"dir": [0, 1, 0], "amp": 4.0, "waves": 0.6, "pow": 1.4}
    wing = K.grown(f"Vane{k}", "Core", [P(1.0, -2.6), P(6.5, -2.2), P(13.0, -4.5), P(19.0, -9.5), P(22.5, -15.5)],
                   girth=(0.6, 0.1), design="rachis", sway=flick,
                   barbs={"count": 14, "length": [4.5, 1.0], "angle": 62.0, "sides": 2, "dir": [0, 0, -1], "flutter": 0.6})
    prong = K.grown(f"Prong{k}", "Core", [P(0.6, -11.5), P(2.6, -16.0), P(5.4, -20.5), P(8.6, -24.0)],
                    girth=(0.4, 0.1), design="vein", sway=dict(flick, amp=1.8, phase=0.8))
    limbs += [wing, prong]
    for tag, limb, t in (("a", wing, 0.62), ("b", wing, 0.9), ("c", prong, 0.8)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at,
                       "size": [0.5, 1.4, 2.6], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -28.0],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Starling",
    "premise": "A Glass Starling: a small feathered dart grown round its Etherion, three swept crescent vanes and a "
               "forked tail. Alone it is a flicker; in a murmuration it is weather. It is for the joy of the flock.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sturnus vulgaris (the common starling) and its murmurations",
              "kept": ["swept pointed crescent wings", "the forked tail", "quick darting flicks"],
              "changed": ["three wings round the axis: no up", "feathers are rachis barbs, open and see-through",
                          "the fork hides a short sting"],
              "vessel": "the Sparrow hull is a solid delta; this is open feathered blades with gaps"},
    "spindles": [core] + limbs + [tail],
    "membranes": [],
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 28.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.5, "speed_ease": 3.5,
                   "feel": "Small and twitchy: it snaps into turns and away again. Fly with the flock, not alone."},
}
