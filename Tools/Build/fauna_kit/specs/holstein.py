"""The Holstein: two Friesian cows, tail to tail.

THE REAL ANIMAL (Bos taurus, the Holstein Friesian): a black and white map of nowhere, and no two maps the same. It has one stomach in four rooms, gets up back legs first, has best friends, and gives a bath of milk every two or three days. A field of them will all lie the same way.

THE HYPERSEA'S: N = 2. Two cows side on, tails to the heart, facing out: a long square body on four thin legs, three big solid patches with ragged edges, a heavy blunt head with a dark cheek, an ear, a short horn and a round udder.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): chew.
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
    P = K.domed(a, -8.0, 30.0, 14.0, droop=0.3, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(8.0, 0.0), P(22.0, -3.0), P(40.0, -4.0), P(54.0, -1.0), P(62.0, -7.0), P(70.0, -17.0), P(80.0, -14.0), P(88.0, -9.0), P(94.0, -13.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, -14.0), P(8.0, -31.0), P(14.0, -37.0), P(34.0, -35.0), P(54.0, -37.0), P(66.0, -45.0), P(74.0, -45.0), P(82.0, -34.0), P(91.0, -20.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    x = rib(f"Band{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(12.0, -36.0))), P(9.0, -25.0), P(12.0, -14.0), P(17.0, -9.0)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(22.0, -36.0))), P(25.0, -28.0), P(21.0, -20.0), P(18.0, -10.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 3))
    x = rib(f"Band{k}_1", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(30.0, -35.0))), P(28.0, -26.0), P(34.0, -19.0), P(35.0, -10.0)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_1", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(46.0, -36.0))), P(47.0, -27.0), P(42.0, -17.0), P(38.0, -9.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 3))
    x = rib(f"Band{k}_2", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(56.0, -38.0))), P(53.0, -28.0), P(55.0, -18.0), P(58.0, -10.0)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_2", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(65.0, -44.0))), P(66.0, -34.0), P(65.0, -23.0), P(61.0, -10.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 3))
    x = rib(f"Band{k}_3", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(74.0, -45.0))), P(71.0, -36.0), P(72.0, -26.0), P(76.0, -19.0)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_3", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(83.0, -32.0))), P(81.0, -28.0), P(80.0, -23.0), P(77.5, -18.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    limbs.append(rib(f"Stride{k}_0", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(11.0, -2.0))), P(12.0, 14.0), P(9.0, 31.0)], (2.8, 2.0), 6.0, normal=out, sway=WALK))
    limbs.append(rib(f"Stride{k}_1", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(19.0, -2.0))), P(23.0, 14.0), P(20.0, 31.0)], (2.8, 2.0), 6.0, normal=out, sway=WALK))
    limbs.append(rib(f"Stride{k}_2", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(50.0, -2.0))), P(48.0, 14.0), P(49.0, 31.0)], (2.8, 2.0), 6.0, normal=out, sway=WALK))
    limbs.append(rib(f"Stride{k}_3", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(57.0, -2.0))), P(60.0, 14.0), P(59.0, 31.0)], (2.8, 2.0), 6.0, normal=out, sway=WALK))
    limbs.append(rib(f"Fan{k}", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(23.0, -3.0))), P(24.0, 4.0), P(28.0, 8.0), P(34.0, 7.0), P(37.0, 1.0), P(36.0, -3.0)], (1.6, 1.6), 4.0, normal=out))          # the udder
    limbs.append(rib(f"Mask{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(67.0, -45.0))), P(61.0, -50.0), P(56.0, -49.0), P(62.0, -45.0)], (1.6, 1.4), 4.0, normal=out, sway=WAG))          # an ear
    limbs.append(rib(f"Mask{k}_1", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(72.0, -45.0))), P(73.0, -53.0), P(78.0, -57.0)], (2.0, 0.6), 4.0, normal=out))          # a short horn
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Fan{k}"] + [f"{w}{{k}}_{q}" for w in ("Band", "BandIn") for q in range(4)]

K.stout_all(["Stride#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "best friends.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "back legs first.", grow=[("blade", "Stride{k}_3", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a map of nowhere.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "one stomach, four rooms.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Holstein",
    "premise": "Two Friesian cows, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Friesian cows (Bos taurus, Holstein)", "kept": ["two cows side on, tails to the heart, facing out", "a long square body on four thin legs with three big solid patches", "a heavy blunt head with a dark cheek, an ear, a short horn and an udder"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Chew."},
}
