"""The Chitala: two clown knifefish, nose to nose.

THE REAL ANIMAL (Chitala ornata): all of its swimming is done by one fin, a ribbon that runs the whole length underneath and joins the tail, and a wave sent down it one way goes forward and sent the other way goes back, without the fish so much as bending. The proper back fin has shrunk to a feather. It breathes air at the surface with a gulp, and the row of ringed spots is different on every one.
THE HYPERSEA'S: N = 2. Two blades of fish facing, small heads low at the heart, a back that dips behind the head and then humps, a single feather of a fin, a row of ringed spots, and a ribbon along the whole underside that tapers to nothing.

PRISMS: 4 along the ribbon of each (8) + 1 at its end (2) + 1 sting = 11.
MOTION (science): ripple forward. Stop. Ripple back.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, 2.0), P(14.0, 4.0), P(22.0, 5.0), P(29.0, 13.0), P(38.0, 21.0), P(50.0, 22.6), P(66.0, 18.0), P(86.0, 10.0), P(108.0, 1.0), P(130.0, -8.0), P(150.0, -14.0)], (2.4, 1.6), 5.0)          # a small head, a dip, a hump, a long point
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5.0, -6.4), P(14.0, -9.0), P(24.0, -12.0), P(33.0, -20.0), P(44.0, -30.0), P(60.0, -36.0), P(80.0, -38.0), P(100.0, -35.0), P(120.0, -29.0), P(138.0, -21.0), K.along(top, 0.985)[0]], (2.4, 1.6), 5.0)          # a chin, and the edge of the ribbon
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.36, 0.49, 0.62, 0.75), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.90,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.06)[0]] + [P(11.0 - 1.8 * math.cos(q * 2 * math.pi / 6), -0.6 + 1.8 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    hem = rib(f"Case{k}", f"Hind{k}", [K.along(low, 0.21)[0], P(46.0, -20.0), P(64.0, -23.0), P(84.0, -23.6), P(104.0, -22.0), P(124.0, -18.4), P(142.0, -14.6)], (1.8, 1.0), 6.0, normal=out)          # where the ribbon is sewn on
    limbs.append(hem)
    for q in range(9):          # the rays of it
        limbs.append(rib(f"Barb{k}_{q}", hem["name"], [K.along(hem, 0.10 + 0.09 * q)[0], K.along(low, 0.32 + 0.066 * q)[0]], (1.2, 0.8), 5.0, normal=out))
    for q, (r0, z0, s0) in enumerate(((58.0, -7.0, 4.4), (74.0, -9.0, 4.2), (89.0, -11.0, 3.8), (103.0, -12.6, 3.2))):          # ringed spots
        limbs.append(rib(f"Fringe{k}_{q}", hem["name"], [K.along(hem, 0.20 + 0.145 * q)[0]] + [P(r0 + s0 * math.sin(w), z0 - s0 * math.cos(w)) for w in (j * math.pi / 4 for j in range(9))], (2.0, 2.0), 3.0, normal=out))
    feather = rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.47)[0], P(73.0, 27.0), P(79.0, 32.0)], (3.0, 1.0), 4.0, normal=out)          # a feather of a fin
    vane = rib(f"CrestIn{k}", f"Fore{k}", [K.along(top, 0.51)[0], P(79.0, 23.0), P(82.0, 30.6)], (1.8, 0.8), 4.0, normal=out)
    limbs += [feather, vane]
    membranes.append(K.web(feather, vane, 2))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Hind{k}", [K.along(low, 0.14)[0], V(30.0, 8.0 * up, -8.0), V(41.0, 15.0 * up, -7.0)], (3.4, 1.2), 5.0, sway=WALK))          # a side fin
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}"] + [f"Barb{{k}}_{q}" for q in range(9)] + [f"Fringe{{k}}_{q}" for q in range(4)] + [f"{w}{{k}}_{i}" for w in ("Mask",) for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "ripple back.", grow=[("stream", "Crest{k}", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "a gulp of air.", grow=[("blade", "Mask{k}_1", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "one fin does it all.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a blade, humped.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Chitala",
    "premise": "Two clown knifefish, nose to nose.",
    "role": "predator",
    "symmetry": N,
    "lead": 32.5,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Clown knifefish (Chitala ornata)", "kept": ["two blades of fish facing, small heads low", "a back that dips behind the head and then humps, a single feather of a fin", "a row of ringed spots and a ribbon along the whole underside that tapers to nothing"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Ripple forward. Stop. Ripple back."},
}
