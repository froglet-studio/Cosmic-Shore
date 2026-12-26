"""The Argyropelecus: two hatchetfish, lip to lip.

THE REAL ANIMAL (Argyropelecus hemigymnus): it is the size of a coin and nearly as thin, and it lives where the last of the daylight gives out. Its eyes are tubes that only look up, for the shapes of things passing over. Anything below that looks up in the same way sees nothing, because a row of lamps along its keel shines down exactly as brightly as the sea above it.
THE HYPERSEA'S: N = 2. Two thin fish facing, upturned mouths touching at the heart, a body like the head of a hatchet that drops to a deep sharp keel and stops, a thin handle of a tail with a fork at its end, a great round eye looking up, and a row of lamps along the keel.

PRISMS: 4 along the keel of each (8) + 1 on the tail of each (2) + 1 sting = 11.
MOTION (science): hang still. Match the light. Look up.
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
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5.0, 6.0), P(12.0, 12.0), P(23.0, 16.0), P(36.0, 17.0), P(49.0, 15.0), P(60.0, 8.0), P(70.0, 1.0), P(82.0, -2.0), P(94.0, -3.0)], (2.4, 1.6), 5.0)          # a steep face, a flat back, the handle
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, -10.0), P(8.0, -24.0), P(15.0, -40.0), P(25.0, -53.0), P(38.0, -58.0), P(49.0, -51.0), P(54.0, -35.0), P(58.0, -19.0), P(66.0, -9.0), P(80.0, -8.0), K.along(top, 0.985)[0]], (2.4, 1.6), 5.0)          # a chin that drops to a keel, and stops
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.24, 0.36, 0.48, 0.58), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.86,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.13)[0]] + [P(16.0 - 5.0 * math.cos(q * 2 * math.pi / 8), 4.0 + 5.0 * math.sin(q * 2 * math.pi / 8)) for q in range(9)], (2.6, 2.6), 2.8, normal=out))          # an eye that looks up
    for q, u in enumerate((0.19, 0.27, 0.35, 0.43, 0.51)):          # the lamps along the keel
        p = K.along(low, u)[0]
        c = [x + (y - x) * 0.13 for x, y in zip(p, P(32.0, -10.0))]
        o = K.polar(1.0, a, 0.0)
        limbs.append(rib(f"Case{k}_{q}", f"Hind{k}", [p] + [[c[0] + 2.4 * math.cos(w) * o[0], c[1] + 2.4 * math.cos(w) * o[1], c[2] + 2.4 * math.sin(w)] for w in (j * math.pi / 3 for j in range(7))], (1.8, 1.8), 2.6, normal=out))
    fin = rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.42)[0], P(47.0, 25.0), P(55.0, 27.0)], (2.8, 1.0), 4.0, normal=out)          # a blade of a fin
    base = rib(f"Fringe{k}", f"Fore{k}", [K.along(top, 0.56)[0], P(57.0, 18.0), P(55.6, 26.4)], (1.8, 0.8), 4.0, normal=out)
    limbs += [fin, base]
    membranes.append(K.web(fin, base, 2))
    for w, z0, z1 in (("Wake", 6.0, 13.0), ("Barb", -14.0, -21.0)):          # a forked tail
        edge = rib(f"{w}{k}", f"Fore{k}", [K.along(top, 0.94)[0], P(101.0, z0), P(113.0, z1)], (2.4, 1.0), 4.0, normal=out, sway=WAG)
        notch = rib(f"{w}In{k}", f"Fore{k}", [K.along(top, 0.985)[0], P(102.0, (z0 - 4.0) / 2.0), P(112.0, z1 * 0.9 - 0.4)], (1.8, 0.8), 4.0, normal=out, sway=WAG)
        limbs += [edge, notch]
        membranes.append(K.web(edge, notch, 2))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Hind{k}", [K.along(low, 0.13)[0], V(18.0, 9.0 * up, -20.0), V(30.0, 21.0 * up, -14.0), V(39.0, 28.0 * up, -8.0)], (2.8, 0.8), 5.0, sway=WALK))          # a side fin
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Fringe{k}"] + [f"Case{{k}}_{q}" for q in range(5)] + [f"{w}{{k}}_{i}" for w in ("Mask",) for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "look up. look up.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "a blade, for a coin.", grow=[("blade", "Mask{k}_1", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "as bright as the sea above.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the head of a hatchet.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Argyropelecus",
    "premise": "Two hatchetfish, lip to lip, lamps lit.",
    "role": "predator",
    "symmetry": N,
    "lead": 27.5,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Hatchetfish (Argyropelecus hemigymnus)", "kept": ["two thin fish facing, upturned mouths touching", "a body like the head of a hatchet, dropping to a deep sharp keel, on a thin handle of a tail", "a great round eye looking up, a row of lamps along the keel"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Hang still. Match the light. Look up."},
}
