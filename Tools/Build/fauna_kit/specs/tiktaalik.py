"""The Tiktaalik: two of them, tail to tail.

THE REAL ANIMAL (Tiktaalik roseae): the fish that could do a press-up. Three hundred and seventy five million years ago it lay in a warm shallow stream with its eyes on top of its flat head, watching the bank. It had scales and gills and fins like any fish, and inside the fins a shoulder, an elbow and a wrist; and it had a neck, which no fish had ever had, so it could look round. The people who found it had worked out how old the rock must be and went to the Arctic to look there.

THE HYPERSEA'S: N = 2. Two long flat fish seen from above, tails to the heart, facing out: a flat pointed crocodile's head with two eyes close together on top, a neck, stout front fins bent at the elbow with a solid fringe, small hind fins, and rows of scales across the back.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): push up, and look round.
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
    P = K.domed(a, -8.0, 30.0, 12.0, droop=0.6, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4, c + 2.5), P(18, c + 5), P(34, c + 9), P(50, c + 13), P(62, c + 15), P(72, c + 13), P(78, c + 9), P(82, c + 13), P(92, c + 14), P(104, c + 11), P(114, c + 7), P(120, c + 4), P(123.0, c)], (2.8, 1.8), 5.0)          # one edge: a tapering tail, a flat body, a neck, a crocodile of a head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4, c - 2.5), P(18, c - 5), P(34, c - 9), P(50, c - 13), P(62, c - 15), P(72, c - 13), P(78, c - 9), P(82, c - 13), P(92, c - 14), P(104, c - 11), P(114, c - 7), P(120, c - 4), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    for q, t0 in enumerate((0.12, 0.20, 0.28, 0.36, 0.44, 0.52, 0.60)):          # rows of scales, chevrons across the back
        a0, b0 = K.along(top, t0)[0], K.along(low, t0 + 0.012)[0]
        pa = K.across(P, ang, c, a0, b0)
        m = len(pa) // 2
        pa[m] = P(math.hypot(pa[m][0], pa[m][1]) - 5.0, c)
        limbs.append(rib(f"Bar{k}_{q}", f"Fore{k}", pa, (1.0, 1.0), 8.0, normal=out))
    limbs.append(rib(f"Turn{k}", f"Fore{k}", K.across(P, ang, c, K.along(top, 0.665)[0], K.along(low, 0.677)[0]), (1.4, 1.4), 8.0, normal=out))          # the back of the skull
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        limbs.append(rib(f"Ring{k}_{i}", f"{name}{k}", [K.along(side, 0.80)[0], P(97.0, c + s * 7.0), P(93.5, c + s * 3.0), P(90.0, c + s * 6.0), P(93.5, c + s * 8.5), P(97.0, c + s * 7.0)], (2.0, 2.2), 4.0, normal=out))          # an eye on top of the head
        arm = rib(f"Stride{k}_{i}_0", f"{name}{k}", [K.along(side, 0.60)[0], P(68.0, c + s * 26.0), P(60.0, c + s * 33.0)], (3.6, 2.6), 6.0, normal=out, sway=WALK)          # a front fin with an elbow in it
        limbs.append(arm)
        x = rib(f"Vane{k}_{i}", f"Stride{k}_{i}_0", [K.along(arm, 0.62)[0], P(74.0, c + s * 34.0), P(70.0, c + s * 42.0)], (1.2, 1.0), 6.0, normal=out, sway=WALK)
        y = rib(f"VaneIn{k}_{i}", f"Stride{k}_{i}_0", [K.along(arm, 0.72)[0], P(52.0, c + s * 34.0), P(50.0, c + s * 41.0)], (1.2, 1.0), 6.0, normal=out, sway=WALK)
        u = rib(f"Rachis{k}_{i}", f"{name}{k}", [K.along(side, 0.34)[0], P(42.0, c + s * 20.0), P(34.0, c + s * 27.0)], (1.6, 1.2), 6.0, normal=out, sway=WAG)          # a small hind fin
        v = rib(f"RachisIn{k}_{i}", f"{name}{k}", [K.along(side, 0.27)[0], P(31.0, c + s * 15.0), P(25.0, c + s * 23.0)], (1.4, 1.0), 6.0, normal=out, sway=WAG)
        limbs += [x, y, u, v]
        membranes += [K.web(x, y, 3), K.web(u, v, 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0", "Ring{k}_1", "Turn{k}"] + [f"{w}{{k}}_{i}" for w in ("Vane", "VaneIn", "Rachis", "RachisIn") for i in range(2)] + [f"Bar{{k}}_{q}" for q in range(7)]
FORMS = {
    "Time": K.form(limbs, N, "a press-up.", grow=[("stream", "Stride{k}_0_0", 0.5, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "and the other arm.", grow=[("blade", "Stride{k}_1_0", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "in the shallows.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "looks round.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Tiktaalik",
    "premise": "Two Tiktaalik, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Tiktaalik (Tiktaalik roseae)", "kept": ["two long flat fish from above, tails to the heart, facing out", "a flat pointed crocodile of a head with two eyes close together on top, and a neck", "stout front fins bent at the elbow with a solid fringe, rows of scales across the back"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Push up, and look round."},
}
