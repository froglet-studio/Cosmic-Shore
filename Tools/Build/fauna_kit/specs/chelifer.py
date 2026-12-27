"""The Chelifer: a pseudoscorpion. A flat pear of a body cut across in rings, eight short limbs, and two great pincers on long bent arms, like a scorpion that lost its tail.

THE REAL ANIMAL (Chelifer cancroides, the book scorpion): it rides on flies from place to place, holding on by one pincer, and hunts lice between pages.
THE HYPERSEA'S: N = 2, seen from above. The Deathstalker has the tail; this has none.

PRISMS: 2 on the arm and 2 on the body a side, + 1 sting = 9.
MOTION (science): the arms sweep slowly open ahead of it; touched, it goes straight backwards.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 45.0
FORE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -31.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

REACH = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.15, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 3.6], [0, 0, -LONG - 7.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - 7.5)          # the body hangs behind the light
    B = lambda *line: [(r, z - 7.5) for r, z in line]
    cap = rib(f"Cap{k}", None, [P(0.4, 5.7), P(0.4, 4.9), P(1.8, 4.2), P(3.6, 0.6), P(5.0, -4.0), P(5.8, -9.0), P(3.0, -10.0), P(0.5, -10.0)], (1.4, 1.1), 1.6)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.46)[0]] + [P(*q) for q in loop(2.4, -1.0, 0.7, 0.7, 6)], (1.2, 1.2), 0.8)
    side = rib(f"Side{k}", "Core", [P(0.5, -10.6), P(6.0, -10.8), P(9.6, -17.0), P(10.8, -25.0), P(8.8, -33.0), P(4.0, -38.4), P(0.6, -39.4)], (1.4, 1.1), 2.0)
    limbs += [cap, lamp, side]
    for j in range(7):          # the rings, straight across, each broken at the middle
        s = 0.24 + 0.09 * j
        q = K.rz(K.along(side, s)[0])
        limbs.append(rib(f"Ring{k}_{j}", f"Side{k}", [K.along(side, s)[0], P(1.0, q[1] - 0.3 + 7.5)], (1.4, 1.1), 2.2))
    upper = rib(f"Upper{k}", f"Cap{k}", [K.along(cap, 0.60)[0], P(9.0, -1.0), P(15.4, -5.4), P(17.4, -4.0), P(16.6, -1.4), P(10.0, 2.2), K.along(cap, 0.52)[0]], (1.4, 1.1), 1.9, sway=REACH)
    fore = rib(f"Lower{k}", f"Upper{k}", [K.along(upper, 0.44)[0], P(21.0, -1.0), P(23.4, 3.4), P(21.8, 5.0), P(18.6, 2.4), K.along(upper, 0.56)[0]], (1.4, 1.1), 1.9, sway=REACH)
    palm = rib(f"Palm{k}", f"Lower{k}", [K.along(fore, 0.44)[0], P(26.6, 4.4), P(28.4, 9.4), P(26.8, 14.6), P(22.6, 19.4), P(20.6, 20.0), P(23.0, 15.6), P(22.6, 12.0), P(20.4, 8.4), K.along(fore, 0.60)[0]], (1.6, 1.2), 1.9, sway=REACH)
    thumb = rib(f"Thumb{k}", f"Palm{k}", [K.along(palm, 0.88)[0], P(18.0, 11.4), P(17.4, 15.6), P(19.2, 19.6), P(20.2, 15.4), K.along(palm, 0.78)[0]], (1.4, 1.0), 1.7, sway=dict(REACH, amp=2.0))
    limbs += [upper, fore, palm, thumb]
    for j, (r, z) in enumerate(((31.6, 10.6),)):          # one long feeling hair on the pincer
        limbs.append(rib(f"Hair{k}_{j}", f"Palm{k}" if j < 2 else f"Thumb{k}", [K.along(palm, 0.30 + 0.10 * j)[0] if j < 2 else K.along(thumb, 0.40)[0], P(r, z)], (0.8, 0.4), 2.0, sway=REACH))
    for j, (share, line) in enumerate(((0.70, [(11.0, -8.6), (16.0, -9.4), (20.4, -7.4)]), (0.74, [(12.6, -13.4), (18.4, -15.4), (23.0, -15.0)]))):
        limbs += K.leg(f"Step{k}_{j}", cap, share, B(*line), a, wide=1.4, hook=1.3, sway=dict(FORE, phase=1.4 * j))
    for j, (share, line) in enumerate(((0.20, [(14.4, -18.8), (19.6, -23.0), (23.4, -25.6)]), (0.28, [(15.0, -24.6), (19.4, -31.0), (22.0, -36.0)]))):
        limbs += K.leg(f"Hind{k}_{j}", side, share, B(*line), a, wide=1.6, hook=1.3, sway=dict(HIND, phase=1.4 * j))
    prisms += K.plates(fore, (0.24,), (0.5, 1.5, 3.0)) + K.plates(upper, (0.26,), (0.5, 1.5, 3.0)) + K.plates(side, (0.34, 0.62), (0.5, 1.6, 3.6))
membranes += [K.web("Cap0", "Cap1", 3), K.web("Side0", "Side1", 4)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Upper{k}", f"Step{k}_0", f"Step{k}_1", f"Hind{k}_0", f"Hind{k}_1",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 6.6, 4.6))
SKIN = ["Lamp{k}", "Thumb{k}", "Palm{k}"] + [f"Ring{{k}}_{j}" for j in range(7)] + [f"Step{{k}}_{j}" for j in range(2)] + [f"Hind{{k}}_{j}" for j in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "it let go of the fly, and it was somewhere new.", grow=[("stream", "Palm{k}", 0.45, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "the pincer has shut already.", grow=[("blade", "Thumb{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Palm{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "one behind every page.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "two arms held wide, and a hair for every breath of air.", grow=[("thread", "Hair{k}_0", 0.9, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Chelifer",
    "premise": "A flat pear of a body cut across in rings, with two great pincers on long bent arms and no tail behind.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.8,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Book scorpion (Chelifer cancroides)", "kept": ["great pincers on bent arms", "the flat ringed pear", "no tail", "it rides on others"],
              "changed": ["no up: two faces the same", "a short sting where a tail would be"], "vessel": "no hull holds its hands out in front"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Careful, arms first. When something touches back it goes straight into reverse."},
}
