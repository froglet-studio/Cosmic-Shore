"""The Ocypus: two devil's coach horses, tail to tail.

THE REAL ANIMAL (Ocypus olens): a beetle that has folded its wings into two little squares, like a map, so that the whole rest of it can bend. Come near and it does not run. It opens its jaws, curls its long black tail up over its back like a scorpion, and stands there, two and a half centimetres long, waiting for you to think better of it. In Ireland they said it had eaten the core of Eve's apple. It has a very bad smell and it is perfectly sure of itself.

THE HYPERSEA'S: N = 2. Two very long narrow beetles seen from above, tails to the heart, facing out: a long bare tail of five solid rings, two short square wing cases, a round solid shield, a thin neck, a great square head with sickle jaws wide open, and six short strong legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): curl the tail. Open the jaws. Do not run.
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
    P = K.domed(a, -8.0, 12.0, 9.0, droop=0.5, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5.0, c + 3.4), P(14.0, c + 7.4), P(28.0, c + 9.4), P(44.0, c + 9.6), P(56.0, c + 8.6), P(58.0, c + 11.0), P(70.0, c + 11.4), P(72.0, c + 8.0), P(76.0, c + 10.4), P(86.0, c + 9.4), P(88.0, c + 5.4), P(92.0, c + 10.6), P(104.0, c + 10.0), P(107.0, c + 5.0), P(108.0, c)], (2.8, 1.8), 5.0)          # one edge: a long jointed tail, short wing cases, shield, neck, a square head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5.0, c - 3.4), P(14.0, c - 7.4), P(28.0, c - 9.4), P(44.0, c - 9.6), P(56.0, c - 8.6), P(58.0, c - 11.0), P(70.0, c - 11.4), P(72.0, c - 8.0), P(76.0, c - 10.4), P(86.0, c - 9.4), P(88.0, c - 5.4), P(92.0, c - 10.6), P(104.0, c - 10.0), P(107.0, c - 5.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(21.0, -6.0, c), V(46.2, -8.0, c), V(71.4, -4.8, c), P(84.0, c)], (1.6, 1.0), 9.0, normal=out))          # the belly line
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", K.across(P, ang, c, K.along(top, 0.65)[0], K.along(low, 0.66)[0]), (1.8, 1.8), 6.0, normal=out))          # the back of the shield
    for q, (r0, r1) in enumerate(((11.0, 17.0), (22.0, 28.0), (33.0, 39.0), (44.0, 50.0), (76.0, 86.0))):          # solid rings down the tail, and a solid shield
        u = rib(f"Bar{k}_{q}", f"Fore{k}", K.across(P, ang, c, min((K.along(top, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r0)), min((K.along(low, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r0))), (1.2, 1.2), 9.0, normal=out)
        v = rib(f"BarIn{k}_{q}", f"Fore{k}", K.across(P, ang, c, min((K.along(top, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r1)), min((K.along(low, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r1))), (1.2, 1.2), 9.0, normal=out)
        limbs += [u, v]
        membranes.append(K.web(u, v, 2))
    limbs.append(rib(f"Crest{k}", f"Lamp{k}", [K.along(limbs[-1 - 2 * 5], 0.5)[0] if False else K.along(next(m for m in limbs if m["name"] == f"Lamp{k}"), 0.5)[0], P(64.0, c), P(57.0, c)], (1.6, 1.6), 9.0, normal=out))          # the seam between two short wing cases
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        limbs.append(rib(f"Fang{k}_{i}", f"{name}{k}", [K.along(side, 0.965)[0], P(116.0, c + s * 9.0), P(122.0, c + s * 3.0), P(123.0, c - s * 3.0)], (3.4, 1.0), 4.0, normal=out, sway=WAG))          # a sickle jaw
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [K.along(side, 0.925)[0], P(110.0, c + s * 19.0), P(117.0, c + s * 25.0), P(113.0, c + s * 32.0)], (1.8, 1.4), 5.0, normal=out, sway=WAG))          # a feeler, elbowed
        for q, (t, r0, z0, dr) in enumerate(((0.49, 52.0, 9.2, -9.0), (0.60, 66.0, 11.2, -2.0), (0.73, 82.0, 9.8, 6.0))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [K.along(side, t)[0], P(r0 + 0.7 * dr, c + s * (z0 + 9.0)), P(r0 + 1.6 * dr, c + s * (z0 + 14.0)), P(r0 + 3.0 * dr, c + s * min(42.4, z0 + 23.0))], (2.8, 1.0), 6.0, sway=WALK))          # a leg
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Crest{k}", "Keel{k}"] + [f"{w}{{k}}_{q}" for w in ("Bar", "BarIn") for q in range(5)]

K.stout_all(["Mask#_#", "Stride#_#_#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "curls the tail.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "opens the jaws.", grow=[("blade", "Fang{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Fang{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "does not run.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "think better of it.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Ocypus",
    "premise": "Two devil's coach horses, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Devil's coach horses (Ocypus olens)", "kept": ["two very long narrow beetles from above, tails to the heart, facing out", "a long bare tail of solid rings, two short square wing cases, a solid shield", "a square head with sickle jaws wide open, elbowed feelers"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Curl the tail. Open the jaws. Do not run."},
}
