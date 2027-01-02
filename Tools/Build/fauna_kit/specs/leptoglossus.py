"""The Leptoglossus: two leaf-footed bugs, tail to tail.

THE REAL ANIMAL (Leptoglossus occidentalis): a long brown bug that has tied a leaf to each back ankle. The males wrestle with them. If a bird gets hold of one, the leg comes off, leaf and all, and the bug walks away and leaves the bird holding it. Every autumn it comes indoors by the hundred to keep warm and flies about the kitchen like a very small helicopter, and nobody is pleased to see it, though all it wants is to sit on the curtain until spring.

THE HYPERSEA'S: N = 2. Two long narrow bugs seen from above, tails to the heart, facing out: a great flat solid leaf on each long hind leg, a solid white zigzag across the folded wings, square shoulders, a narrow head, long jointed feelers and four thinner legs in front.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): wrestle. Leave the leg behind.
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
    P = K.domed(a, -8.0, 15.0, 11.0, droop=0.35, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, c + 6.0), P(14.0, c + 10.0), P(30.0, c + 13.0), P(46.0, c + 12.0), P(58.0, c + 12.0), P(64.0, c + 17.0), P(68.0, c + 13.0), P(80.0, c + 6.0), P(84.0, c + 5.0), P(94.0, c + 4.0), P(98.0, c)], (2.8, 1.8), 5.0)          # one edge: a narrow body, square shoulders, a small narrow head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, c - 6.0), P(14.0, c - 10.0), P(30.0, c - 13.0), P(46.0, c - 12.0), P(58.0, c - 12.0), P(64.0, c - 17.0), P(68.0, c - 13.0), P(80.0, c - 6.0), P(84.0, c - 5.0), P(94.0, c - 4.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(15.0, -7.5, c), V(33.0, -10.0, c), V(51.0, -6.0, c), P(60.0, c)], (1.6, 1.0), 9.0, normal=out))          # the belly line
    limbs.append(rib(f"Belt{k}", f"Fore{k}", [min((K.along(top, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 33.0)), V(33.0, -10.0, c), min((K.along(low, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 33.0))], (1.4, 1.4), 9.0, normal=out))          # and a hoop under it
    for q, (r0, r1) in enumerate(((36.0, 41.0),)):          # the pale band across the folded wings
        u = rib(f"Bar{k}_{q}", f"Fore{k}", K.across(P, ang, c, min((K.along(top, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r0)), min((K.along(low, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r0))), (1.2, 1.2), 9.0, normal=out)
        v = rib(f"BarIn{k}_{q}", f"Fore{k}", K.across(P, ang, c, min((K.along(top, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r1)), min((K.along(low, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r1))), (1.2, 1.2), 9.0, normal=out)
        limbs += [u, v]
        membranes.append(K.web(u, v, 2))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        near = lambda side, r: min((K.along(side, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - r))
        limbs.append(rib(f"Crest{k}_{i}", f"{name}{k}", [near(side, 60.0), P(50.0, c + s * 6.0), P(43.0, c + s * 1.0)], (1.4, 1.2), 8.0, normal=out))          # the V of the folded wings
        leg = rib(f"Stride{k}_{i}_0", f"{name}{k}", [near(side, 45.0), P(42.0, c + s * 25.0), P(36.0, c + s * 34.0), P(22.0, c + s * 36.0), P(6.0, c + s * 35.0)], (4.0, 1.2), 5.0, normal=out, sway=WALK)          # the hind leg
        x = rib(f"Fan{k}_{i}", f"Stride{k}_{i}_0", [K.along(leg, 0.52)[0], P(31.0, c + s * 42.0), P(20.0, c + s * 42.4), P(12.0, c + s * 38.0)], (1.4, 1.4), 5.0, normal=out, sway=WALK)          # and the leaf tied to it, solid
        y = rib(f"FanIn{k}_{i}", f"Stride{k}_{i}_0", [K.along(leg, 0.52)[0], P(29.0, c + s * 27.0), P(19.0, c + s * 26.0), P(12.0, c + s * 32.0)], (1.4, 1.4), 5.0, normal=out, sway=WALK)
        limbs += [leg, x, y]
        membranes.append(K.web(x, y, 4))
        limbs.append(rib(f"Stride{k}_{i}_1", f"{name}{k}", [near(side, 57.0), P(58.0, c + s * 25.0), P(54.0, c + s * 36.0)], (1.8, 0.8), 7.0, sway=WALK))
        limbs.append(rib(f"Stride{k}_{i}_2", f"{name}{k}", [near(side, 74.0), P(84.0, c + s * 21.0), P(96.0, c + s * 28.0)], (1.8, 0.8), 7.0, sway=WALK))
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [near(side, 94.0), P(106.0, c + s * 11.0), P(122.0, c + s * 20.0)], (1.4, 1.0), 6.0, normal=out, sway=WAG))          # a long feeler
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
K.stout_all(["Stride#_#_#"], limbs, membranes, N, (1.8, 1.2), every=6.0)          # wide enough to see in the game
SKIN = ["Keel{k}", "Belt{k}"] + [f"{w}{{k}}_{i}" for w in ("Crest", "Fan", "FanIn") for i in range(2)] + [f"{w}{{k}}_{q}" for w in ("Bar", "BarIn") for q in range(1)]
FORMS = {
    "Time": K.form(limbs, N, "wrestles.", grow=[("stream", "Stride{k}_0_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "leaves the leg behind.", grow=[("blade", "Stride{k}_1_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "only wants the curtain.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a very small helicopter.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Leptoglossus",
    "premise": "Two leaf-footed bugs, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Leaf-footed bugs (Leptoglossus occidentalis)", "kept": ["two long narrow bugs from above, tails to the heart, facing out", "a great flat solid leaf on each long hind leg", "a pale band across the folded wings, square shoulders, a narrow head, long feelers"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Wrestle. Leave the leg behind."},
}
