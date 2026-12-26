"""The Osteoglossum: two arowanas, mouth to mouth.

THE REAL ANIMAL (Osteoglossum bicirrhosum): in the flooded forest it hangs under the surface and looks up. What it wants is on a branch, and it jumps: a metre, two metres, out of the water and into the tree, for a beetle, or a small bird. They call it the water monkey. The father keeps the eggs in his mouth, and then the young, for two months, and does not eat.
THE HYPERSEA'S: N = 2. Two long ribbons of fish facing, backs as straight as a ruler, jaws like a trapdoor slanting up to the heart, two whiskers on the chin, rows of great round scales, and two long fins that run all the way back to a tail hardly there.

PRISMS: 4 along the belly of each (8) + 1 at the tail of each (2) + 1 sting = 11.
MOTION (science): hang. Look up. Gone.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(8.0, 1.6), P(24.0, 4.0), P(48.0, 5.0), P(72.0, 4.0), P(96.0, 0.0), P(116.0, -7.0), P(130.0, -11.0)], (2.6, 1.8), 5.0)          # a back as straight as a ruler
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(8.0, -9.0), P(16.0, -18.0), P(27.0, -25.0), P(44.0, -28.0), P(64.0, -28.0), P(84.0, -25.0), P(104.0, -20.0), P(120.0, -15.6), K.along(top, 0.985)[0]], (2.6, 1.8), 5.0)          # a jaw like a trapdoor, a long flat belly
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.24, 0.35, 0.46, 0.57), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.90,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.08)[0]] + [P(16.0 - 2.6 * math.cos(q * 2 * math.pi / 7), -3.4 + 2.6 * math.sin(q * 2 * math.pi / 7)) for q in range(8)], (2.4, 2.4), 2.6, normal=out))
    limbs.append(rib(f"Case{k}", f"Hind{k}", [K.along(low, 0.02)[0], P(12.0, -9.0), P(21.0, -13.0), P(23.0, -18.0)], (2.4, 1.2), 4.0, normal=out))          # the slant of the mouth
    limbs.append(rib(f"Fringe{k}", f"Fore{k}", [K.along(top, 0.22)[0], P(33.0, -6.0), P(33.0, -17.0), K.along(low, 0.235)[0]], (1.8, 1.4), 5.0, normal=out))          # a gill
    fin = rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.56)[0], P(80.0, 13.0), P(98.0, 13.0), P(116.0, 6.0), P(128.0, 0.0)], (2.2, 1.0), 6.0, normal=out)          # a fin all the way back
    base = rib(f"CrestIn{k}", f"Fore{k}", [K.along(top, 0.60)[0], P(94.0, 2.0), P(112.0, -4.0), P(127.0, -1.0)], (1.4, 0.8), 6.0, normal=out)
    vent = rib(f"Wake{k}", f"Hind{k}", [K.along(low, 0.48)[0], P(74.0, -38.0), P(94.0, -38.0), P(114.0, -31.0), P(129.0, -23.0)], (2.2, 1.0), 6.0, normal=out)
    seam = rib(f"WakeIn{k}", f"Hind{k}", [K.along(low, 0.53)[0], P(86.0, -26.6), P(108.0, -20.6), P(128.0, -21.6)], (1.4, 0.8), 6.0, normal=out)
    limbs += [fin, base, vent, seam]
    membranes.append(K.web(fin, base, 2))
    membranes.append(K.web(vent, seam, 2))
    limbs.append(rib(f"Claw{k}", f"Fore{k}", [K.along(top, 0.97)[0], P(137.0, -5.0), P(144.0, -10.0), P(138.0, -17.0), K.along(low, 0.965)[0]], (2.2, 1.6), 5.0, normal=out, sway=WAG))          # a tail hardly there
    for q, z in enumerate((-7.4, -10.6, -14.0)):          # its rays
        limbs.append(rib(f"Quill{k}_{q}", f"Fore{k}", [K.along(top, 0.985)[0], P(136.0, z * 0.5 - 5.4), P(142.0, z)], (1.6, 0.8), 6.0, normal=out, sway=WAG))
    for q, r0 in enumerate((44.0, 57.0, 70.0)):          # great round scales
        limbs.append(rib(f"Prop{k}_{q}", f"Fore{k}", [K.along(top, 0.33 + 0.10 * q)[0], P(r0 + 5.0, -3.0), P(r0, -11.0), P(r0 + 5.0, -19.0), K.along(low, 0.335 + 0.10 * q)[0]], (1.4, 1.0), 6.0, normal=out))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Barb{k}_{i}", f"Hind{k}", [K.along(low, 0.025)[0], V(3.6, 3.0 * up, -13.0), V(6.0, 6.0 * up, -24.0), V(4.0, 8.0 * up, -34.0)], (2.8, 0.8), 5.0, sway=WALK))          # a whisker
        limbs.append(rib(f"Mask{k}_{i}", f"Hind{k}", [K.along(low, 0.25)[0], V(44.0, 10.0 * up, -34.0), V(60.0, 18.0 * up, -42.0)], (3.0, 1.0), 5.0, sway=WALK))          # a long side fin
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "CrestIn{k}", "WakeIn{k}", "Fringe{k}"] + [f"Quill{{k}}_{q}" for q in range(3)] + [f"Prop{{k}}_{q}" for q in range(3)] + [f"{w}{{k}}_{i}" for w in ("Barb",) for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "gone.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "a mouth full of children.", grow=[("blade", "Mask{k}_1", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "straight as a ruler.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "look up.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Osteoglossum",
    "premise": "Two arowanas, mouth to mouth.",
    "role": "predator",
    "symmetry": N,
    "lead": 13.5,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Silver arowanas (Osteoglossum bicirrhosum)", "kept": ["two long ribbons of fish facing, backs straight as a ruler", "jaws like a trapdoor slanting up, two whiskers on the chin", "rows of great round scales, two long fins back to a tail hardly there"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Hang. Look up. Gone."},
}
