"""The Eresus: two ladybird spiders, tail to tail.

THE REAL ANIMAL (Eresus sandaliatus): he is the size of a ladybird and has come as one, scarlet with four black spots, so that birds will let him alone while he walks about in May looking for a wife. She is black, and lives down a hole in the heath with a silk lid. There was a time when all the ladybird spiders in Britain were on one slope in Dorset, and there were seven. There are thousands now. Somebody went round with old plastic bottles, and moved them in.

THE HYPERSEA'S: N = 2. Two stout velvety spiders seen from above, tails to the heart, facing out: four solid round spots in a square on a round belly, a great square head nearly as wide, and eight short thick legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): walk about in May.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
FORE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -94.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

WALK = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.2, "pow": 1.4}
WAG = {"dir": [0, 1, 0], "amp": 8.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = K.domed(a, -8.0, 28.0, 18.0, droop=0.5, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, c + 9.0), P(12.0, c + 20.0), P(24.0, c + 27.0), P(36.0, c + 28.0), P(48.0, c + 22.0), P(53.0, c + 13.0), P(58.0, c + 15.0), P(70.0, c + 15.4), P(78.0, c + 11.6), P(83.0, c)], (2.8, 1.8), 5.0)          # one edge: a round velvet belly and a great square head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, c - 9.0), P(12.0, c - 20.0), P(24.0, c - 27.0), P(36.0, c - 28.0), P(48.0, c - 22.0), P(53.0, c - 13.0), P(58.0, c - 15.0), P(70.0, c - 15.4), P(78.0, c - 11.6), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(10.0, -13.5, c), V(22.0, -18.0, c), V(34.0, -10.8, c), P(40.0, c)], (1.6, 1.0), 9.0, normal=out))          # the belly line
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        near = lambda side, r: min((K.along(side, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - r))
        for q, (r0, z0, w) in enumerate(((17.0, 8.0, 4.8), (35.0, 11.0, 6.4))):          # four black spots, solid, in a square
            x = rib(f"Bar{k}_{i}_{q}", f"{name}{k}", [near(side, r0), P(r0, c + s * (z0 + w)), P(r0 - w, c + s * z0), P(r0 - 0.5, c + s * (z0 - w))], (1.3, 1.3), 4.0, normal=out)
            hub = min((K.along(x, m / 60)[0] for m in range(61)), key=lambda p: math.dist(p, P(r0, c + s * (z0 + w))))
            y = rib(f"BarIn{k}_{i}_{q}", f"Bar{k}_{i}_{q}", [hub, P(r0 + w, c + s * z0), P(r0 + 0.5, c + s * (z0 - w))], (1.3, 1.3), 4.0, normal=out)
            limbs += [x, y]
            membranes.append(K.web(x, y, 3))
        for q, (r0, pts, w) in enumerate(((75.0, ((90.0, 24.0), (100.0, 29.0), (117.0, 24.0)), 5.0), (70.0, ((77.0, 30.0), (83.0, 36.0), (97.0, 39.0)), 5.0), (63.0, ((60.0, 29.0), (57.0, 35.0), (46.0, 38.0)), 4.4), (58.0, ((48.0, 30.0), (41.0, 35.0), (24.0, 39.0)), 4.4))):          # short thick legs
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [near(side, r0)] + [P(r, c + s * z) for r, z in pts], (w, 1.8), 6.0, normal=out, sway=WALK))
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [near(side, 80.0), P(88.0, c + s * 7.0), P(92.0, c + s * 3.0)], (2.4, 1.4), 4.0, normal=out, sway=WAG))          # a stout feeler at the mouth
        limbs.append(rib(f"Lamp{k}_{i}", f"{name}{k}", [near(side, 81.0), P(76.0, c + s * 4.0), P(73.0, c + s * 7.0)], (2.0, 2.0), 3.0, normal=out))          # an eye
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Keel{k}"] + [f"{w}{{k}}_{i}_{q}" for w in ("Bar", "BarIn") for i in range(2) for q in range(2)] + [f"{w}{{k}}_{i}" for w in ("Mask", "Lamp") for i in range(2)]

K.stout_all(["Stride#_#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "come as a ladybird.", grow=[("stream", "Stride{k}_0_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "walks about in May.", grow=[("blade", "Stride{k}_1_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "there were seven.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a silk lid.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Eresus",
    "premise": "Two ladybird spiders, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ladybird spiders (Eresus sandaliatus)", "kept": ["two stout velvety spiders from above, tails to the heart, facing out", "four solid round spots in a square on a round belly", "a great square head, eight short thick legs"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Walk about in May."},
}
