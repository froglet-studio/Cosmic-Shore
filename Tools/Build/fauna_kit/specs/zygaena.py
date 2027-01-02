"""The Zygaena: two burnet moths, tail to tail.

THE REAL ANIMAL (Zygaena trifolii): it has cyanide in it. It takes some from the plant it eats, and makes the rest itself, and gives a little to its bride. Knowing this, and with five spots on to say so, it does not hurry. It flies by day, slowly, straight, from one thistle to the next, and if you touch it, it only bends its feelers, and looks at you.

THE HYPERSEA'S: N = 2. Two narrow moths seen from above with their front wings folded back along them, joined at the tail as burnets are, facing out, five solid round spots down each wing, a straight seam between, a dark solid collar and head, and two thick feelers that swell and curl like horns.

PRISMS: 4 along the edge of one wing of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): slowly, straight, to the next thistle.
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
    P = K.domed(a, -8.0, 24.0, 7.0, droop=0.4, vane=0)          # drawn from above, then lifted: a domed back, legs bent down
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(3.0, c + 9.0), P(6.0, c + 19.0), P(13.0, c + 24.0), P(26.0, c + 24.0), P(42.0, c + 20.0), P(58.0, c + 14.6), P(67.0, c + 10.6), P(72.0, c + 9.0), P(80.0, c + 7.0), P(83.0, c + 4.6), P(89.0, c + 4.4), P(92.0, c)], (2.8, 1.8), 5.0)          # the edge of one folded wing, a shoulder, half a head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(3.0, c - 9.0), P(6.0, c - 19.0), P(13.0, c - 24.0), P(26.0, c - 24.0), P(42.0, c - 20.0), P(58.0, c - 14.6), P(67.0, c - 10.6), P(72.0, c - 9.0), P(80.0, c - 7.0), P(83.0, c - 4.6), P(89.0, c - 4.4), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # and the other
    limbs += [top, low]
    limbs.append(rib(f"Belt{k}", f"Fore{k}", [min((K.along(top, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 38.5)), V(38.5, -9.0, -8.0), min((K.along(low, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 38.5))], (1.4, 1.4), 9.0, normal=out))          # a hoop under it: the belly, seen from the side
    prisms += K.plates(low, (0.20, 0.28, 0.36, 0.44), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.01)[0], P(14.0, c), P(40.0, c), P(66.0, c)], (2.0, 2.0), 22.0, normal=out))          # the seam between the wings
    seam = limbs[-1]
    a = rib(f"Case{k}", f"Fore{k}", [K.along(top, t)[0] for t in (0.80, 0.86, 0.92, 0.965)], (1.2, 1.2), 7.0, normal=out)          # a dark collar and head
    b = rib(f"CaseIn{k}", f"Hind{k}", [K.along(low, t)[0] for t in (0.81, 0.87, 0.925, 0.97)], (1.2, 1.2), 7.0, normal=out)
    limbs += [a, b]
    membranes.append(K.web(a, b, 3))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        for q, (r0, z0, w) in enumerate(((18.0, 17.0, 4.0), (19.0, 7.4, 4.0), (36.0, 15.0, 3.6), (38.0, 6.6, 3.6), (55.0, 8.0, 4.0))):          # five solid spots
            t = min((abs(K.along(side, x / 100)[0][2] - (c + s * 20.0)) * 0.0 + math.dist(K.along(side, x / 100)[0], P(r0, c + s * z0)), x / 100) for x in range(8, 80))[1]
            u = K.along(side, t)[0]
            run = [0.0, math.pi / 2, math.pi]
            x = rib(f"Spot{k}_{i}_{q}", f"{name}{k}", [u] + [P(r0 + w * math.sin(v), c + s * (z0 + w * math.cos(v))) for v in run], (1.2, 1.2), 4.4, normal=out)
            y = rib(f"SpotIn{k}_{i}_{q}", f"{name}{k}", [u] + [P(r0 - w * math.sin(v), c + s * (z0 + w * math.cos(v))) for v in run], (1.2, 1.2), 4.4, normal=out)
            limbs += [x, y]
            membranes.append(K.web(x, y, 3))
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [K.along(side, 0.965)[0], P(97.0, c + s * 9.0), P(106.0, c + s * 17.0), P(113.0, c + s * 26.0), P(113.0, c + s * 34.0), P(108.0, c + s * 38.0)], (1.6, 4.4), 5.0, normal=out, sway=WAG))          # a thick feeler, swelling and curling
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=3.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "CaseIn{k}"] + [f"{w}{{k}}_{i}_{q}" for w in ("Spot", "SpotIn") for i in range(2) for q in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "cyanide.", grow=[("stream", "Mask{k}_0", 0.7, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "the next thistle.", grow=[("blade", "Mask{k}_0", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "a little, for the bride.", grow=[("prop", "Hind{k}", 0.25, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "five spots.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "thin": ["Fore", "Hind"],
    "species": "Zygaena",
    "premise": "Two burnet moths, joined at the tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Five-spot burnet moths (Zygaena trifolii)", "kept": ["two narrow moths from above with wings folded, joined at the tail, facing out", "five solid round spots down each wing", "a dark solid collar and head, two thick feelers curling like horns"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Slowly, straight, to the next thistle."},
}
