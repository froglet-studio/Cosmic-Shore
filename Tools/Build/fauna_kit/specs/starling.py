"""The Starling: a small spangled dart: three-cornered wings, a needle of a bill, a stub of a tail, and points of light all over it.

THE REAL ANIMAL (Sturnus vulgaris): a compact body, wings that make a plain triangle each, a long sharp straight bill, a very short square tail, and pale spangles on dark feathers.
THE HYPERSEA'S: N = 2, seen from above. Every spangle is a small closed diamond. (Until 2026-12-24 it was three bare feather shafts.)

PRISMS: 1 on the axis, 4 on each side + 1 sting = 10, the count and sizes it always had.
MOTION: quick flicks and sudden turns, always with the flock.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 24.0
BEAT = {"dir": [1, 0, 0], "amp": 5.5, "waves": 0.35, "pow": 1.4}

def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -14.0], [0, 0, -LONG]], girth=(1.5, 0.7), design="core", step=2.2)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 5.0], [0, 0, -LONG - 9.0]], girth=(0.35, 0.12), design="spar", step=2.2)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.12, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(0.3, -1.8), P(0.02, 8.0), P(0.5, 4.8), P(0.9, 3.2), P(2.3, 1.6), P(2.9, -0.8), P(2.6, -3.8)], girth=(0.8, 0.8), design="rib", section=2, step=1.4)
    lamp = K.grown(f"Lamp{k}", f"Face{k}", [K.along(face, 0.02)[0]] + [P(*q) for q in loop(1.8, 0.2, 0.7, 0.7, 8)], girth=(0.8, 0.8), design="rib", section=2, step=0.7)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -3.0), P(4.4, -5.0), P(5.8, -10.4), P(4.8, -18.0), P(2.4, -LONG)], girth=(1.0, 0.6), design="rib", section=2, step=2.0)
    lead = K.grown(f"Pinion{k}", "Core", [P(0.6, -4.6), U(7.0, -2.4), U(12.0, -1.6), U(18.0, -5.2), U(25.0, -11.6), U(33.0, -20.6)], girth=(1.4, 0.3), design="rib", section=2, step=2.2, sway=BEAT)
    rear = K.grown(f"Strake{k}", "Core", [P(0.6, -17.0), U(8.0, -17.4), U(16.0, -18.0), U(25.0, -19.4), U(33.0, -20.6)], girth=(0.8, 0.3), design="rib", section=2, step=2.4, sway=BEAT)
    limbs += [face, lamp, side, lead, rear]
    membranes.append(K.web(lead, rear, 4))
    threads = [(f"Spangle{k}", "Core", P(0.6, -5.6), P, ((2.4, -7.0), (3.9, -10.4), (2.0, -13.0), (3.6, -16.2), (1.8, -19.4)))]
    for j, (share, r) in enumerate(((0.26, 9.0), (0.44, 14.6), (0.62, 20.4))):                         # on the wing they run front to back, one row a feather
        at = K.along(lead, share)[0]
        z = at[2]
        threads.append((f"Glint{k}_{j}", f"Pinion{k}", at, U, tuple((r, z - 3.4 - 4.2 * i) for i in range(3 - (j > 0)))))
    for name, parent, first, X, spots in threads:
        string = [first]
        for r, z in spots:                                                                            # one thread through every spangle
            string += [X(r, z + 1.3), X(r + 0.9, z), X(r, z - 1.3), X(r - 0.9, z), X(r, z + 1.3), X(r, z - 1.3)]
        limbs.append(K.grown(name, parent, string, girth=(1.1, 1.0), design="rib", section=2, step=1.2, **({"sway": BEAT} if X is U else {})))
    fan = K.grown(f"Fan{k}", "Core", [P(0.6, -LONG + 1.4), P(2.6, -LONG - 1.0), P(4.0, -LONG - 5.0), P(4.8, -LONG - 9.0), P(0.4, -LONG - 8.2)], girth=(0.8, 0.5), design="rib", section=2, step=2.0)
    limbs.append(fan)
    prisms += K.plates(lead, (0.42, 0.68), (0.5, 1.4, 2.6)) + K.plates(rear, (0.30, 0.62), (0.5, 1.4, 2.6))
membranes += [K.web("Face0", "Face1", 3), K.web("Side0", "Side1", 3), K.web("Fan0", "Fan1", 3)]
prisms += K.plates(core, (0.55,), (0.5, 1.4, 2.6))
prisms.append(K.sting(tail, -LONG - 8.6, 5.0))
SKIN = ["Strake{k}", "Side{k}", "Fan{k}", "Lamp{k}", "Spangle{k}", "Glint{k}_0", "Glint{k}_1", "Glint{k}_2"]
FORMS = {
    "Time": K.form(limbs, N, "the flicker: joy.", grow=[("stream", "Pinion{k}", 0.97, (0.4, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "the spark: lovely and sharp.", grow=[("blade", "Pinion{k}", 0.42, (0.4, 0.0, 1.0), 7.0)], thorns=["Pinion{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the winter coat: every spangle new.", grow=[("prop", "Strake{k}", 0.40, (0.1, 0.0, -1.0), 7.0)]),
    "Space": K.form(limbs, N, "the drift: lonely, and still turning with the others.", grow=[("thread", "Strake{k}", 0.88, (0.3, 0.0, -1.0), 22.0)]),
}


SPEC = {
    "species": "Starling",
    "premise": "A small spangled dart grown round its Etherion, with three-cornered wings and a needle of a bill. Alone it is a flicker; in a murmuration it is weather. It is for the joy of the flock.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 1.4,
    "lead": 8.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sturnus vulgaris (the common starling) and its murmurations",
              "kept": ["plain three-cornered wings", "a long needle bill and a stub of a tail", "pale spangles", "quick darting flicks"],
              "changed": ["every spangle is a closed diamond of light", "two identical faces, no up"],
              "vessel": "the Sparrow hull is a solid delta; this is open feathered blades with gaps"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 28.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.5, "speed_ease": 3.5,
                   "feel": "Small and twitchy: it snaps into turns and away again. Fly with the flock, not alone."},
}
