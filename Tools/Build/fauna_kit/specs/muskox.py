"""The MuskOx: a skirt of hair to the ground on both sides, and two horns that meet in a helmet, droop beside the face and hook up at the ends.

THE REAL ANIMAL (Ovibos moschatus): short limbs almost lost under the coat, a high shoulder, a broad boss of horn. When wolves come the herd stands in a ring, horns out, calves inside.
THE HYPERSEA'S: N = 2, seen from above.

PRISMS: 3 on the flank, 1 on the fore limb, 1 on the hind limb, 1 on the horn's boss = 6 a side, + 1 sting = 13.
MOTION (science): the limbs step shortly under a coat that swings a moment later.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 42.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -28.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

HEM = {"dir": [0, 0, 1], "amp": 1.8, "waves": 0.5, "pow": 1.6, "phase": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 3.0], [0, 0, -LONG - 7.0]], girth=(0.9, 0.2), design="spar", step=2.6, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Face{k}", None, [P(0.3, -1.8), P(0.3, 11.2), P(2.8, 10.8), P(4.0, 8.4), P(4.0, 4.0), P(4.8, 0.0), P(4.8, -4.4), P(3.0, -8.0)], (1.4, 1.0), 1.8)
    pore = rib(f"Pore{k}", f"Face{k}", [K.along(face, 0.52)[0]] + [P(*q) for q in loop(1.7, 9.4, 0.6, 0.8, 7)], (0.9, 0.9), 0.8)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.70)[0]] + [P(*q) for q in loop(3.0, 2.6, 0.6, 0.7, 7)], (1.0, 1.0), 0.7)
    boss = rib(f"Boss{k}", f"Face{k}", [K.along(face, 0.90)[0], P(4.0, 0.2), P(0.5, 1.6), P(0.5, -7.4), P(5.0, -8.4), P(8.6, -6.4), P(8.0, -1.4), P(5.6, -0.4)], (1.8, 1.6), 1.5)
    horn = rib(f"Horn{k}", f"Boss{k}", [K.along(boss, 0.95)[0], P(5.2, 2.0), P(5.4, 5.0), P(7.4, 7.6), P(11.6, 8.4), P(8.4, 5.8), P(7.8, 3.6), P(8.4, 0.0), P(8.6, -4.0)], (0.9, 0.9), 1.4)
    limbs += [face, pore, lamp, boss, horn]
    side = rib(f"Side{k}", "Core", [P(0.6, -7.0), P(7.6, -9.6), P(12.6, -14.0), P(12.0, -21.0), P(9.6, -30.0), P(9.4, -36.0), P(6.6, -41.0), P(0.6, -LONG - 1.4)], (1.4, 1.0), 2.4)
    limbs.append(side)
    fore = K.pawed(f"Fore{k}", side, (0.18, 0.26), [(17.0, -9.4), (19.4, -7.0), (20.4, -5.0)], a, widths=(2.0, 1.4, 1.8), claws=0, step=2.4, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.70, 0.79), [(16.0, -38.0), (18.0, -42.0), (18.6, -45.0)], a, widths=(2.2, 1.4, 1.8), claws=0, step=2.4, sway=HIND)
    limbs += fore + hind
    hair = [K.along(side, 0.27)[0]]          # the skirt: long locks, each ending in a point
    for j in range(9):
        z = -13.4 - 2.75 * j
        hair += [P(19.6 - 0.55 * j + (1.0, 0.0, 1.6, 0.4)[j % 4], z - 2.6), P(15.4 - 0.5 * j, z - 2.5)]
    hair.append(K.along(side, 0.70)[0])
    skirt = rib(f"Skirt{k}", f"Side{k}", hair, (0.9, 0.9), 2.0, sway=HEM)
    limbs.append(skirt)
    for j in range(5):          # the parting of the coat, lock by lock
        t = 0.31 + 0.085 * j
        q = K.along(side, t)[0]; r = math.hypot(q[0], q[1])
        limbs.append(rib(f"Lock{k}_{j}", f"Side{k}", [q, P(r * 0.62, q[2] + 2.6), P(r * 0.28, q[2] + 6.4), P(0.6, q[2] + 11.0)], (0.8, 0.5), 2.2))
    prisms += K.plates(side, (0.34, 0.50, 0.66), (0.6, 2.0, 4.0)) + K.plates(fore[0], (0.22,), (0.5, 1.6, 3.2)) + K.plates(hind[0], (0.22,), (0.5, 1.6, 3.2)) + K.plates(boss, (0.64,), (0.6, 1.8, 3.2))
membranes += [K.web("Boss0", "Boss1", 4), K.web("Face0", "Face1", 3), K.web("Side0", "Side1", 6), K.web("Skirt0", "Side0", 3), K.web("Skirt1", "Side1", 3)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 7.6, 5.0))
SKIN = ["Side{k}", "Face{k}", "Pore{k}", "Lamp{k}", "Boss{k}", "Horn{k}", "Hind{k}", "Skirt{k}"] + [f"Lock{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "snow off the coat, all along one side.", grow=[("stream", "Horn{k}", 0.50, (0.8, 0.0, -0.8), 24.0)]),
    "Charge": K.form(limbs, N, "the ring breaks, and one of them comes out of it.", grow=[("blade", "Side{k}", 0.72, (1.0, 0.0, -0.5), 12.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "shoulder to shoulder, with the small ones behind.", grow=[("prop", "Side{k}", 0.52, (1.0, 0.0, -0.1), 9.0)]),
    "Space": K.form(limbs, N, "a dark shape in a white wind.", grow=[("thread", "Horn{k}", 0.50, (1.0, 0.0, 0.0), 24.0)]),
}


SPEC = {
    "species": "MuskOx",
    "premise": "A skirt of hair to the ground, short limbs, and horns that meet in a helmet, droop and hook up at the ends.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 11.6,
    "sway_hz": 0.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Musk ox (Ovibos moschatus)", "kept": ["the hair skirt", "the helmet of horn", "the drooping hooked horns", "short limbs"],
              "changed": ["no up: two faces the same", "a sting behind the coat"], "vessel": "no hull wears a coat"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 2.4, "speed_ease": 1.4, "feel": "Heavy and sure: slow to start, hard to turn, and nothing moves you once you stand."},
}
