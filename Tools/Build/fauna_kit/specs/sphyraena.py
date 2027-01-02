"""The Sphyraena: two great barracuda, tail to tail.

THE REAL ANIMAL (Sphyraena barracuda): a silver plank with a mouth at one end. It hangs still in the water and looks at you, and follows, and is only curious. Then something small flashes and it crosses the whole reef in one stroke. The teeth of each jaw fit into holes in the other, so the mouth can shut.

THE HYPERSEA'S: N = 2. Two long straight fish side on, tails to the heart, facing out: a forked tail, a small solid fin at the front of the back and another a long way behind it, solid short bars along the back, a long head and an open jaw full of long teeth with the lower one sticking out.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): hang still, then one stroke.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, 16.0), P(12.0, 20.0), P(17.0, 2.0), P(24.0, 2.0), P(38.0, 5.0), P(74.0, 5.0), P(92.0, 5.0), P(108.0, 4.0), P(121.0, -1.0), P(94.0, -7.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, -30.0), P(10.0, -38.0), P(17.0, -16.0), P(24.0, -17.0), P(38.0, -21.0), P(74.0, -22.0), P(90.0, -22.0), P(104.0, -20.0), P(116.0, -16.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    x = rib(f"Crest{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(62.0, -21.0))), P(56.0, -33.0)], (1.4, 1.2), 5.0, normal=out, sway=WAG)          # the first back fin
    y = rib(f"CrestIn{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(52.0, -20.5))), P(53.0, -32.0)], (1.4, 1.2), 5.0, normal=out, sway=WAG)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    x = rib(f"Crest{k}_1", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(36.0, -18.0))), P(27.0, -31.0)], (1.4, 1.2), 5.0, normal=out, sway=WAG)          # the second, far behind
    y = rib(f"CrestIn{k}_1", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(27.0, -16.0))), P(24.5, -29.0)], (1.4, 1.2), 5.0, normal=out, sway=WAG)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    x = rib(f"Crest{k}_2", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(36.0, 3.0))), P(27.0, 16.0)], (1.4, 1.2), 5.0, normal=out, sway=WAG)          # the fin under it
    y = rib(f"CrestIn{k}_2", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(27.0, 2.0))), P(24.5, 14.0)], (1.4, 1.2), 5.0, normal=out, sway=WAG)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    x = rib(f"Band{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(45.0, -20.0))), P(44.0, -11.0)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(49.0, -20.0))), P(47.0, -11.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    x = rib(f"Band{k}_1", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(70.0, -21.0))), P(69.0, -11.0)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_1", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(74.0, -21.0))), P(72.0, -11.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(86.0, -22.0))), P(86.0, -17.2), P(88.5, -16.0), P(89.1, -13.3), P(87.4, -11.1), P(84.6, -11.1), P(82.9, -13.3), P(83.5, -16.0), P(86.0, -17.2)], (1.4, 1.4), 3.0, normal=out))
    for i, (r0, z0) in enumerate(((113.0, -16.5), (105.0, -19.5))):          # long teeth above and below
        limbs.append(rib(f"Tooth{k}_{i}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, z0))), P(r0 + 0.5, z0 + 9.0)], (2.6, 0.5), 3.0, normal=out))
    for i, (r0, z0) in enumerate(((118.0, 1.0), (109.0, 3.5))):
        limbs.append(rib(f"Tooth{k}_{i + 2}", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, z0))), P(r0 - 0.5, z0 - 9.0)], (2.6, 0.5), 3.0, normal=out))
    limbs.append(rib(f"Mask{k}", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(80.0, 4.0))), P(72.0, 11.0), P(66.0, 9.0), P(72.0, 5.0)], (1.4, 1.4), 5.0, normal=out, sway=WAG))          # the breast fin
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0", "Tooth{k}_0", "Tooth{k}_1", "Tooth{k}_2", "Tooth{k}_3"] + [f"{w}{{k}}_{q}" for w in ("Crest", "CrestIn") for q in range(3)] + [f"{w}{{k}}_{q}" for w in ("Band", "BandIn") for q in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "one stroke.", grow=[("stream", "Mask{k}", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "only curious.", grow=[("blade", "Tooth{k}_0", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the mouth can shut.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "hangs still.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Sphyraena",
    "premise": "Two great barracuda, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Barracudas (Sphyraena barracuda)", "kept": ["two long straight fish side on, tails to the heart, facing out", "two small back fins a long way apart, short solid bars along the back, a forked tail", "a long head and an open jaw full of long teeth, the lower one sticking out"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Hang still, then one stroke."},
}
