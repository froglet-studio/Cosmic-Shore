"""The Alaus: two eyed click beetles, tail to tail.

THE REAL ANIMAL (Alaus oculatus): it has two enormous black eyes ringed in white, and they are not eyes. They are paint. The real ones are very small and further forward and are doing the looking. If that does not work it falls on its back and plays dead, and if that does not work it bends itself like a mousetrap, says CLICK, and is suddenly thirty centimetres up in the air, turning over, with no more idea than you have of where it is going to come down.

THE HYPERSEA'S: N = 2. Two long narrow beetles seen from above, tails to the heart, facing out: two great solid ringed eyespots on a shield as big as a third of it, a spike at each back corner of the shield, long wing cases tapering to a point with a seam down the middle, a small head, saw feelers and six short legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): nothing. Nothing. CLICK.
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
    P = K.domed(a, -8.0, 19.0, 12.0, droop=0.45, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, c + 5.0), P(16.0, c + 11.0), P(32.0, c + 15.0), P(48.0, c + 17.0), P(58.0, c + 16.6), P(60.0, c + 20.0), P(63.0, c + 16.4), P(76.0, c + 18.0), P(90.0, c + 14.0), P(96.0, c + 8.0), P(101.0, c)], (2.8, 1.8), 5.0)          # one edge: long tapering wing cases, a spike at the corner of a great shield, a small head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, c - 5.0), P(16.0, c - 11.0), P(32.0, c - 15.0), P(48.0, c - 17.0), P(58.0, c - 16.6), P(60.0, c - 20.0), P(63.0, c - 16.4), P(76.0, c - 18.0), P(90.0, c - 14.0), P(96.0, c - 8.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(12.5, -7.5, c), V(27.5, -10.0, c), V(42.5, -6.0, c), P(50.0, c)], (1.6, 1.0), 9.0, normal=out))          # the belly line
    limbs.append(rib(f"Belt{k}", f"Fore{k}", [min((K.along(top, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 27.5)), V(27.5, -10.0, c), min((K.along(low, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 27.5))], (1.4, 1.4), 9.0, normal=out))          # and a hoop under it
    limbs.append(rib(f"Crest{k}", f"Fore{k}", K.across(P, ang, c, min((K.along(top, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - 57.0)), min((K.along(low, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - 57.0))), (1.8, 1.8), 6.0, normal=out))          # the back of the shield
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        near = lambda side, r: min((K.along(side, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - r))
        x = rib(f"Bar{k}_{i}", f"{name}{k}", [near(side, 76.0), P(82.0, c + s * 13.0), P(84.6, c + s * 8.6), P(82.0, c + s * 4.0), P(76.0, c + s * 2.4)], (1.4, 1.4), 4.0, normal=out)          # a great painted eye, solid
        y = rib(f"BarIn{k}_{i}", f"{name}{k}", [near(side, 75.0), P(69.0, c + s * 13.0), P(66.4, c + s * 8.6), P(69.0, c + s * 4.0), P(75.0, c + s * 2.4)], (1.4, 1.4), 4.0, normal=out)
        limbs += [x, y]
        membranes.append(K.web(x, y, 3))
        limbs.append(rib(f"Plate{k}_{i}", f"{name}{k}", [near(side, 50.0), P(40.0, c + s * 8.0), P(14.0, c + s * 5.0)], (1.2, 1.0), 9.0, normal=out))          # a groove down a wing case
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [near(side, 98.0), P(106.0, c + s * 12.0), P(112.0, c + s * 20.0), P(110.0, c + s * 28.0)], (1.4, 2.2), 4.0, normal=out, sway=WAG))          # a saw of a feeler
        for q, (t, r0, z0, dr) in enumerate(((0.30, 26.0, 14.0, -8.0), (0.46, 46.0, 17.0, 0.0), (0.74, 80.0, 17.0, 5.0))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [K.along(side, t)[0], P(r0 + 0.7 * dr, c + s * (z0 + 9.0)), P(r0 + 1.6 * dr, c + s * (z0 + 14.0)), P(r0 + 3.0 * dr, c + s * min(42.4, z0 + 23.0))], (2.8, 1.0), 6.0, sway=WALK))          # a leg
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Keel{k}", "Belt{k}", "Crest{k}"] + [f"{w}{{k}}_{i}" for w in ("Bar", "BarIn", "Plate") for i in range(2)]

K.stout_all(["Stride#_#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "nothing. nothing.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "CLICK.", grow=[("blade", "Mask{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "not eyes. paint.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "no idea where.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Alaus",
    "premise": "Two eyed click beetles, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Eyed click beetles (Alaus oculatus)", "kept": ["two long narrow beetles from above, tails to the heart, facing out", "two great solid eyespots on a big shield with a spike at each back corner", "long tapering wing cases, a small head, saw feelers"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Nothing. Nothing. CLICK."},
}
