"""The Pristiophorus: two sawsharks, tail to tail.

THE REAL ANIMAL (Pristiophorus cirratus): a shark with a hedge trimmer on its face. Long tooth, short tooth, long tooth, all down both sides, and halfway along two whiskers hang down, like a moustache on a sword, for feeling about in the sand with. It is not a sawfish, which is a ray, and the two are not related; each of them simply had the idea. The teeth of the young are folded back flat until after they are born. Their mothers are grateful.

THE HYPERSEA'S: N = 2. Two slim sharks seen from above, tails to the heart, facing out: a long narrow saw with long and short teeth by turns down both edges, two long whiskers halfway along it, solid pectoral fins spread like wings, solid pelvic fins behind them and a slim tail.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): feel about in the sand. Then sideways, fast.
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
    P = K.domed(a, -8.0, 14.0, 9.0, droop=0.25, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(3.0, c + 1.6), P(16.0, c + 3.0), P(26.0, c + 5.6), P(38.0, c + 9.0), P(42.0, c + 22.0), P(48.0, c + 30.0), P(54.0, c + 20.0), P(58.0, c + 11.0), P(66.0, c + 12.4), P(74.0, c + 10.0), P(80.0, c + 5.4), P(100.0, c + 4.2), P(118.0, c + 2.6), P(126.0, c)], (2.8, 1.8), 5.0)          # one edge: a tail stock, a pectoral fin, a flat head, a saw
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(3.0, c - 1.6), P(16.0, c - 3.0), P(26.0, c - 5.6), P(38.0, c - 9.0), P(42.0, c - 22.0), P(48.0, c - 30.0), P(54.0, c - 20.0), P(58.0, c - 11.0), P(66.0, c - 12.4), P(74.0, c - 10.0), P(80.0, c - 5.4), P(100.0, c - 4.2), P(118.0, c - 2.6), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(18.5, -6.0, c), V(40.7, -8.0, c), V(62.9, -4.8, c), P(74.0, c)], (1.6, 1.0), 9.0, normal=out))          # the belly line
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        near = lambda side, r: min((K.along(side, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - r))
        for q in range(6):          # long tooth, short tooth
            r0 = 84.0 + 7.0 * q
            limbs.append(rib(f"Thorn{k}_{i}_{q}", f"{name}{k}", [near(side, r0), P(r0 + 2.4, c + s * ((13.0 if q % 2 == 0 else 8.0) - 0.3 * q))], (1.8, 0.5), 7.0, normal=out, sway=WAG))
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [near(side, 97.0), P(99.0, c + s * 14.0), P(94.0, c + s * 24.0)], (1.6, 0.8), 6.0, normal=out, sway=WAG))          # a whisker halfway along
        x = rib(f"Case{k}_{i}", f"{name}{k}", [near(side, r) for r in (56.0, 53.0, 49.0)], (1.3, 1.3), 6.0, normal=out)          # a solid pectoral fin
        y = rib(f"CaseIn{k}_{i}", f"{name}{k}", [near(side, 36.0), P(37.0, c + s * 14.0), P(43.0, c + s * 23.0)], (1.3, 1.3), 6.0, normal=out)
        limbs += [x, y]
        membranes.append(K.web(x, y, 4))
        u = rib(f"Fin{k}_{i}", f"{name}{k}", [near(side, 27.0), P(22.0, c + s * 11.0), P(17.0, c + s * 13.0)], (1.6, 1.2), 6.0, normal=out)          # a solid pelvic fin
        v = rib(f"FinIn{k}_{i}", f"{name}{k}", [near(side, 18.0), P(16.0, c + s * 7.0), P(14.0, c + s * 11.0)], (1.6, 1.2), 6.0, normal=out)
        limbs += [u, v]
        membranes.append(K.web(u, v, 2))
        limbs.append(rib(f"Lamp{k}_{i}", f"{name}{k}", [near(side, 72.0), P(70.0, c + s * 7.0), P(66.0, c + s * 8.6), near(side, 63.0)], (1.6, 1.6), 5.0, normal=out))          # an eye
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Keel{k}"] + [f"{w}{{k}}_{i}" for w in ("Case", "CaseIn", "Fin", "FinIn", "Lamp") for i in range(2)] + [f"Thorn{{k}}_{i}_{q}" for i in range(2) for q in range(6)]
FORMS = {
    "Time": K.form(limbs, N, "a moustache on a sword.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "long tooth, short tooth.", grow=[("blade", "Mask{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "not a sawfish.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "sideways, fast.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Pristiophorus",
    "premise": "Two sawsharks, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Longnose sawsharks (Pristiophorus cirratus)", "kept": ["two slim sharks from above, tails to the heart, facing out", "a long narrow saw with long and short teeth by turns, two whiskers halfway along it", "solid pectoral fins spread like wings, solid pelvic fins, a slim tail"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Feel about in the sand. Then sideways, fast."},
}
