"""The Acromyrmex: two leafcutter ants, tail to tail, each carrying a leaf.

THE REAL ANIMAL (Acromyrmex octospinosus): it cuts a piece out of a leaf the way you cut a circle out of paper, holds it over its head like a green sail and walks home along a road its sisters keep swept. It does not eat the leaf. It chews it into a bed and grows mushrooms on it, and has been a farmer for about fifty million years.

THE HYPERSEA'S: N = 2. Two ants side on, tails to the heart, facing out: a round tail, a pinched waist, a spiny back, a big head with elbowed feelers, three jointed legs, and held in the jaws, up over the back, one big solid piece of leaf.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): carry it home.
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
    P = K.domed(a, -8.0, 28.0, 10.0, droop=0.3, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(8.0, 5.0), P(17.0, 9.0), P(27.0, 4.0), P(33.0, -4.0), P(40.0, 1.0), P(51.0, 1.0), P(56.5, -6.0), P(63.0, 4.0), P(73.0, 3.0), P(80.0, -6.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(7.0, -14.0), P(16.0, -25.0), P(26.0, -20.0), P(32.0, -8.0), P(39.0, -16.0), P(49.0, -17.0), P(55.0, -10.0), P(62.0, -19.0), P(73.0, -15.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    stalk = rib(f"Leaf{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(73.0, -15.0))), P(76.0, -24.0), P(76.0, -32.0)], (1.4, 1.4), 5.0, normal=out)          # the stalk of the leaf, in its jaws
    x = rib(f"Band{k}", f"Leaf{k}", [K.along(stalk, 0.97)[0], P(60.0, -33.0), P(46.0, -41.0), P(34.0, -56.0), P(30.0, -71.0)], (1.4, 1.4), 5.0, normal=out)          # the cut edge
    y = rib(f"BandIn{k}", f"Leaf{k}", [K.along(stalk, 0.97)[0], P(84.0, -46.0), P(78.0, -64.0), P(60.0, -75.0), P(32.0, -73.0)], (1.4, 1.4), 5.0, normal=out)          # the round edge
    limbs += [stalk, x, y]
    membranes.append(K.web(x, y, 9))
    for q, (r0, r1, r2) in enumerate(((39.0, 27.0, 19.0), (45.0, 45.0, 42.0), (51.0, 62.0, 68.0))):          # three jointed legs
        limbs.append(rib(f"Stride{k}_{q}", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, 1.0))), P(r1, 13.0), P(r2, 32.0)], (2.4, 1.0), 6.0, normal=out, sway=WALK))
    for i, (z1, r2, z2) in enumerate(((10.0, 97.0, 2.0), (4.0, 100.0, -9.0))):
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(71.0, 3.0))), P(84.0, z1), P(r2, z2)], (1.4, 1.2), 4.5, normal=out, sway=WAG))          # an elbowed feeler
    for q, r0 in enumerate((41.0, 47.0)):
        limbs.append(rib(f"Crest{k}_{q}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, -17.0))), P(r0 - 2.0, -24.0)], (1.6, 0.6), 4.0, normal=out))          # a spine on its back
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Leaf{k}", "Band{k}", "BandIn{k}"]
FORMS = {
    "Time": K.form(limbs, N, "a road kept swept.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "does not eat the leaf.", grow=[("blade", "Stride{k}_2", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a farmer.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "fifty million years.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Acromyrmex",
    "premise": "Two leafcutter ants, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Leafcutter ants (Acromyrmex octospinosus)", "kept": ["two ants side on, tails to the heart, facing out", "a round tail, a pinched waist, a spiny back, a big head with elbowed feelers", "one big solid piece of leaf held in the jaws, up over the back"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Carry it home."},
}
