"""The Diaethria: two eighty-eight butterflies, tail to tail.

THE REAL ANIMAL (Diaethria clymena): folded up, it is a small white butterfly with the number 88 written on it, twice round in black, as if it were in a race. Nobody knows what it counts. Some of them say 89, or 80. It drinks sweat, and will stand on a walker's arm for the salt.

THE HYPERSEA'S: N = 2. Two butterflies side on with their wings folded, tails to the heart, facing out: a round hind wing with a bold 88 on it, a ring drawn round the number, a taller front wing with a solid bar across its tip, a small head and two clubbed feelers.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): drink the salt.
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
    P = K.domed(a, -8.0, 26.0, 9.0, droop=0.3, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(8.0, 4.0), P(22.0, 8.0), P(38.0, 9.0), P(52.0, 7.0), P(62.0, 5.0), P(70.0, 1.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(8.0, -12.0), P(11.0, -30.0), P(20.0, -46.0), P(34.0, -53.0), P(46.0, -49.0), P(52.0, -60.0), P(64.0, -70.0), P(75.0, -66.0), P(75.0, -48.0), P(68.0, -24.0), P(61.0, -6.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    edge = lambda r0, z0: min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, z0)))
    ring = rib(f"Ring{k}", f"Hind{k}", [edge(10.0, -26.0), P(14.0, -22.0), P(20.0, -9.0), P(33.0, -4.0), P(46.0, -10.0), P(50.0, -25.0), P(46.0, -39.0), P(33.0, -46.0), P(20.0, -40.0), P(14.6, -27.0)], (1.4, 1.4), 5.0, normal=out)          # the ring round the number
    limbs.append(ring)
    for q, r0 in enumerate((25.0, 40.0)):          # an 8, and another 8
        start = min((K.along(ring, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, -45.0)))
        limbs.append(rib(f"Bar{k}_{q}", f"Ring{k}", [start, P(r0, -39.0), P(r0 - 4.6, -34.0), P(r0 - 3.4, -28.6), P(r0 + 3.4, -23.0), P(r0 + 5.4, -17.0), P(r0, -11.0), P(r0 - 5.4, -17.0), P(r0 - 3.4, -23.0), P(r0 + 3.4, -28.6), P(r0 + 4.6, -34.0), P(r0 + 0.6, -38.6)], (3.4, 3.4), 3.6, normal=out))
    x = rib(f"Band{k}", f"Hind{k}", [edge(56.0, -65.0), P(64.0, -54.0), P(74.0, -44.0)], (1.3, 1.3), 5.0, normal=out)          # a solid bar over the tip of the front wing
    y = rib(f"BandIn{k}", f"Hind{k}", [edge(52.0, -60.0), P(60.0, -46.0), P(71.0, -34.0)], (1.3, 1.3), 5.0, normal=out)
    limbs += [x, y, rib(f"Vein{k}", f"Hind{k}", [edge(47.0, -49.0), P(56.0, -34.0), P(58.0, -14.0), P(54.0, 5.0)], (1.4, 1.4), 7.0, normal=out)]          # where the front wing goes behind
    membranes.append(K.web(x, y, 3))
    for i, s in enumerate((-1.0, 1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.96)[0], P(80.0, -4.0 + s * 4.0), P(92.0, -6.0 + s * 9.0)], (0.9, 2.8), 4.0, normal=out, sway=WAG))          # a clubbed feeler
    for q, r0 in enumerate((50.0, 58.0)):
        limbs.append(rib(f"Stride{k}_{q}", f"Fore{k}", [min((K.along(top, v / 80)[0] for v in range(81)), key=lambda p: math.dist(p, P(r0, 7.0))), P(r0 + 3.0, 16.0), P(r0 + 1.0, 25.0)], (1.6, 0.9), 6.0, normal=out))          # a leg to stand on
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}", "Vein{k}", "Band{k}", "BandIn{k}", "Bar{k}_0", "Bar{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "some say 89.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "drinks sweat.", grow=[("blade", "Mask{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "as if in a race.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "nobody knows what it counts.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "thin": ["Fore", "Hind"],
    "species": "Diaethria",
    "premise": "Two eighty-eight butterflies, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Eighty-eight butterflies (Diaethria clymena)", "kept": ["two butterflies side on with their wings folded, tails to the heart, facing out", "a bold 88 on the hind wing with a ring drawn round it", "a taller front wing with a solid bar across its tip"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Drink the salt."},
}
