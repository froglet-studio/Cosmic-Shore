"""The Loxia: two crossbills, tail to tail.

THE REAL ANIMAL (Loxia curvirostra): the tips of the beak cross, and it is not a mistake. It slides them under the scale of a pine cone, closes them, which pushes the scale open, and takes the seed with its tongue. Some cross to the left and some to the right. There is so much food in a good cone year that they nest in January in the snow.

THE HYPERSEA'S: N = 2. Two thickset birds side on, notched tails to the heart, facing out: a heavy head and a big solid beak whose two long hooked tips cross like scissors, a plain dark folded wing and strong feet.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): open the cone.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(8.0, -4.0), P(22.0, -1.0), P(34.0, 8.0), P(50.0, 13.0), P(64.0, 10.0), P(74.0, 0.0), P(80.0, -9.0), P(88.0, -14.0), P(98.0, -20.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(8.0, -13.0), P(22.0, -14.0), P(36.0, -23.0), P(50.0, -32.0), P(62.0, -40.0), P(74.0, -45.0), P(84.0, -42.0), P(92.0, -36.0), P(102.0, -28.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    x = rib(f"Vane{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(50.0, -32.0))), P(42.0, -22.0), P(30.0, -13.0), P(14.0, -9.0)], (1.4, 1.2), 5.0, normal=out)          # the folded wing, solid
    y = rib(f"VaneIn{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(56.0, -36.0))), P(58.0, -22.0), P(50.0, -7.0), P(34.0, -4.0), P(16.0, -6.0)], (1.4, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 4))
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(80.0, -43.0))), P(79.2, -36.2), P(80.9, -35.2), P(81.1, -33.3), P(79.7, -31.9), P(77.8, -32.1), P(76.8, -33.8), P(77.4, -35.6), P(79.2, -36.2)], (1.4, 1.4), 3.0, normal=out))
    x = rib(f"Band{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(88.0, -39.0))), P(98.0, -36.0), P(108.0, -26.0), P(114.0, -10.0)], (1.6, 1.2), 4.0, normal=out)          # the upper beak, hooked down past the lower
    y = rib(f"BandIn{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(91.0, -36.0))), P(94.0, -27.0), P(103.0, -22.0), P(113.0, -10.0)], (1.6, 1.2), 4.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 3))
    u = rib(f"Band{k}_1", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(82.0, -10.0))), P(94.0, -9.0), P(106.0, -14.0), P(113.0, -34.0)], (1.6, 1.2), 4.0, normal=out)          # the lower beak, hooked up past the upper
    v = rib(f"BandIn{k}_1", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(86.0, -13.0))), P(94.0, -19.0), P(102.0, -20.0), P(112.0, -34.0)], (1.6, 1.2), 4.0, normal=out)
    limbs += [u, v]
    membranes.append(K.web(u, v, 2))
    leg = rib(f"Stride{k}_0", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(44.0, 12.0))), P(44.0, 20.5), P(40.0, 29.0)], (1.8, 1.2), 5.0, normal=out, sway=WALK)
    limbs += [leg, rib(f"Paw{k}_0", f"Stride{k}_0", [K.along(leg, 0.96)[0], P(49.0, 31.0)], (1.4, 0.8), 4.0, normal=out, sway=WALK)]
    leg = rib(f"Stride{k}_1", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(54.0, 13.0))), P(56.0, 21.0), P(54.0, 29.0)], (1.8, 1.2), 5.0, normal=out, sway=WALK)
    limbs += [leg, rib(f"Paw{k}_1", f"Stride{k}_1", [K.along(leg, 0.96)[0], P(63.0, 31.0)], (1.4, 0.8), 4.0, normal=out, sway=WALK)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0", "Vane{k}", "VaneIn{k}", "Paw{k}_0", "Paw{k}_1"] + [f"{w}{{k}}_{q}" for w in ("Band", "BandIn") for q in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "opens the cone.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "not a mistake.", grow=[("blade", "Stride{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "nests in the snow.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "left or right.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Loxia",
    "premise": "Two crossbills, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Crossbills (Loxia curvirostra)", "kept": ["two thickset birds side on, tails to the heart, facing out", "a big solid beak whose two long hooked tips cross like scissors", "a solid folded wing, strong feet"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Open the cone."},
}
