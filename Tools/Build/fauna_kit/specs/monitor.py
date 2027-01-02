"""The Monitor: a long heavy lizard, limbs bent out at the elbow, loose folds at the neck, a tail as long as the rest, and a forked tongue out in front.

THE REAL ANIMAL (the Komodo dragon, Varanus komodoensis): it swings from side to side as it walks and tastes the air at every step.
THE HYPERSEA'S: N = 2, seen from above.

PRISMS: 3 on the flank, 1 on the fore limb, 1 on the hind limb, 1 on the tail = 6 a side, + 1 sting = 13.
MOTION (science): one slow bend that runs the whole length, limbs on opposite corners together.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 42.0
FORE = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


BEND = {"dir": [0, 1, 0], "amp": 7.0, "waves": 0.8, "pow": 1.5}

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -28.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 28.0], [0, 0, -LONG - 42.0]], girth=(1.4, 0.4), design="spar", step=3.0, sway=BEND)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Face{k}", None, [P(0.3, -1.8), P(0.3, 11.0), P(2.2, 10.6), P(3.6, 7.6), P(4.6, 2.0), P(4.8, -3.0), P(3.8, -7.0)], (1.3, 1.0), 1.8)
    tongue = rib(f"Tongue{k}", f"Face{k}", [K.along(face, 0.385)[0], P(0.4, 14.6), P(2.4, 18.6)], (0.8, 0.6), 1.6, sway={"dir": [0, 1, 0], "amp": 1.4, "waves": 0.5})
    pore = rib(f"Pore{k}", f"Face{k}", [K.along(face, 0.47)[0]] + [P(*q) for q in loop(1.6, 9.0, 0.5, 0.6, 7)], (0.9, 0.9), 0.7)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.66)[0]] + [P(*q) for q in loop(3.2, 3.0, 0.7, 0.9, 7)], (1.1, 1.1), 0.8)
    neck = rib(f"Neck{k}", f"Face{k}", [K.along(face, 0.98)[0], P(4.4, -8.6), P(3.4, -9.8), P(4.6, -11.4), P(3.8, -12.8), P(5.0, -14.4)], (1.2, 1.0), 1.4)
    side = rib(f"Side{k}", "Core", [P(0.6, -11.6), P(5.6, -15.0), P(8.0, -20.0), P(8.6, -26.0), P(7.6, -33.0), P(6.0, -38.0), P(3.4, -LONG - 1.0)], (1.4, 1.0), 2.4)
    limbs += [face, tongue, pore, lamp, neck, side]
    fore = K.pawed(f"Fore{k}", side, (0.16, 0.28), [(14.0, -20.0), (18.4, -14.0), (22.4, -9.0)], a, widths=(2.1, 1.5, 1.7), claws=5, step=2.2, reach=3.4, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.70, 0.84), [(13.0, -34.0), (18.6, -39.0), (21.4, -46.0)], a, widths=(2.5, 1.7, 1.8), claws=5, step=2.2, reach=3.4, sway=HIND)
    limbs += fore + hind
    whip = rib(f"Whip{k}", "Core", [P(0.6, -LONG + 2.0), P(4.2, -LONG - 3.0), P(3.4, -LONG - 14.0), P(2.2, -LONG - 27.0), P(0.3, -LONG - 41.0)], (1.2, 0.8), 2.8, sway=BEND)
    limbs.append(whip)
    for j in range(5):          # folds of hide
        q = K.along(side, 0.26 + 0.12 * j)[0]; r = math.hypot(q[0], q[1])
        limbs.append(rib(f"Fold{k}_{j}", f"Side{k}", [q, P(r * 0.6, q[2] - 1.6), P(r * 0.2, q[2] - 0.6)], (0.9, 0.6), 2.0))
    prisms += K.plates(side, (0.36, 0.50, 0.64), (0.6, 1.9, 4.0)) + K.plates(fore[0], (0.24,), (0.5, 1.6, 3.2)) + K.plates(hind[0], (0.24,), (0.5, 1.6, 3.2)) + K.plates(whip, (0.36,), (0.6, 1.8, 4.0))
membranes += [K.web("Face0", "Face1", 4), K.web("Side0", "Side1", 5), K.web("Whip0", "Whip1", 4)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 42.6, 5.0))
SKIN = ["Side{k}", "Face{k}", "Pore{k}", "Lamp{k}", "Neck{k}", "Whip{k}", "Hind{k}"] + [f"Fold{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "the heavy one can run, for a little while.", grow=[("stream", "Whip{k}", 0.60, (0.6, 0.0, -1.0), 28.0)]),
    "Charge": K.form(limbs, N, "one bite. Then it follows you, for days if it has to.", grow=[("blade", "Side{k}", 0.52, (1.0, 0.0, -0.4), 11.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "flat on a hot rock, full of goat.", grow=[("prop", "Side{k}", 0.50, (1.0, 0.0, 0.0), 8.0)]),
    "Space": K.form(limbs, N, "a tongue in the grass, tasting where you were.", grow=[("thread", "Tongue{k}", 0.96, (1.0, 0.0, 0.0), 24.0)]),
}


SPEC = {
    "species": "Monitor",
    "premise": "A long heavy lizard, limbs bent out at the elbow, a tail as long as the rest, and a forked tongue out in front.",
    "role": "predator",
    "symmetry": N,
    "lead": 18.8,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Komodo dragon (Varanus komodoensis)", "kept": ["the forked tongue", "elbows out", "long claws", "the heavy tail"],
              "changed": ["no up: two faces the same", "a sting at the tip of the tail"], "vessel": "no hull walks"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.4, "speed_ease": 1.4, "feel": "Heavy and patient: a slow swing from side to side, and a short hard rush at the end."},
}
