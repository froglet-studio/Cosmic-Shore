"""The Nemichthys: a snipe eel, a very long thread with a beak that will not shut.

THE REAL ANIMAL (Nemichthys scolopaceus): thirty times as long as it is thick, with more bones in its back than any other animal, and two thin jaws that curl away from each other at the tips. It lets shrimps tangle their feelers in the beak.
THE HYPERSEA'S: N = 2, seen from above. A small face with an enormous eye, two needle jaws curling apart, a ribbon body with a combed fin along each edge, drawn out to a thread.

PRISMS: 7 down each edge (14) + 1 sting = 15.
MOTION (science): one long wave after another runs down it and it does not seem to go anywhere.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 214.0
FORE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 1.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


WAVE = {"dir": [0, 1, 0], "amp": 11.0, "waves": 1.5, "pow": 1.1}
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.25, 0.5, 0.75, 1.0)], girth=(1.6, 0.6), design="core", step=4.2, sway=WAVE)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 24.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 22.4), P(5.0, 23.0), P(6.4, 28.0), P(5.6, 34.0), P(3.6, 40.0), P(2.6, 46.0)], (2.0, 1.6), 1.6)
    jaw = rib(f"Reach{k}", f"Face{k}", [K.along(face, 0.98)[0], P(2.0, 54.0), P(1.5, 62.0), P(2.2, 69.0), P(5.0, 75.6), P(10.0, 80.0), P(14.0, 81.0)], (2.2, 1.1), 1.7)          # half of a beak that curls away from the other half
    gum = rib(f"Beak{k}", f"Face{k}", [K.along(face, 0.98)[0], P(0.9, 53.0), P(0.5, 62.0), P(0.9, 70.0), P(4.0, 77.0), P(9.4, 81.4), P(14.0, 81.0)], (1.1, 0.8), 1.9)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.55)[0]] + [P(*q) for q in loop(3.9, 29.4, 2.2, 2.6, 9)], (1.4, 1.4), 1.0)          # an enormous eye
    side = rib(f"Side{k}", None, [P(1.8, 22.4), P(4.2, 20.0), P(4.4, 4.0), P(4.0, -30.0), P(3.6, -70.0), P(3.0, -110.0), P(2.2, -150.0), P(0.8, -188.0)], (1.5, 0.9), 3.4, sway=WAVE)
    hem = rib(f"Hem{k}", f"Side{k}", [K.along(side, 0.09)[0], P(7.2, 0.0), P(7.4, -32.0), P(6.6, -72.0), P(5.4, -112.0), P(3.8, -152.0), P(0.9, -188.0)], (1.0, 0.6), 3.2, sway=WAVE)
    limbs += [face, jaw, gum, lamp, side, hem]
    membranes.append(K.web(f"Reach{k}", f"Beak{k}", 2))
    membranes.append(K.web(f"Side{k}", f"Hem{k}", 2))
    fin = rib(f"Fin{k}_0", f"Side{k}", [K.along(side, 0.045)[0], P(8.6, 17.0), P(12.0, 11.0), P(11.4, 6.0)], (1.3, 0.7), 1.8)          # a small paddle behind the face
    under = rib(f"Fin{k}_1", f"Side{k}", [K.along(side, 0.075)[0], P(8.0, 9.6), P(11.4, 6.0)], (1.0, 0.7), 1.8)
    limbs += [fin, under]
    membranes.append(K.web(f"Fin{k}_0", f"Fin{k}_1", 2))
    prisms += K.plates(side, (0.12, 0.22, 0.32, 0.42, 0.52, 0.62, 0.72), (0.5, 1.5, 5.4))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = ["Lamp{k}", "Beak{k}", "Hem{k}", "Fin{k}_0", "Fin{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "the end of it has not heard yet.", grow=[("stream", "Side{k}", 0.9, (0.5, 0.0, -1.0), 30.0)]),
    "Charge": K.form(limbs, N, "it cannot bite. It does not need to.", grow=[("blade", "Side{k}", 0.45, (1.0, 0.0, -0.3), 8.0)], thorns=["Hem{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "still mostly thread.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it goes on. It goes on. It goes on.", grow=[("thread", "Side{k}", 0.95, (1.0, 0.0, 0.3), 36.0)]),
}


SPEC = {
    "species": "Nemichthys",
    "premise": "Its beak has never once closed.",
    "role": "predator",
    "symmetry": N,
    "lead": 58.6,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Slender snipe eel (Nemichthys scolopaceus)", "kept": ["two needle jaws that curl apart at the tips", "an enormous eye", "a body drawn out to a thread"],
              "changed": ["no up: two faces the same", "a sting at the end of the thread"], "vessel": "no hull is a thread"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 2.4, "speed_ease": 1.4, "feel": "Hang. Ripple. Hang."},
}
