"""The Eublepharis: two leopard geckos, tail to tail.

THE REAL ANIMAL (Eublepharis macularius): a gecko with eyelids. Most geckos have none and lick their eyes clean; this one blinks, and shuts them to sleep, and the corners of its mouth turn up so that it always looks pleased. It has claws in place of sticky toes, so it walks. Its tail is its larder, as fat as its body in a good year, and it can live on it for weeks.

THE HYPERSEA'S: N = 2. Two lizards seen from above, tails to the heart, facing out: a fat carrot of a tail in broad solid rings, a pinch where it joins, a body covered in round spots, a wide blunt head with two eyes, and four walking legs with toes.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): blink, pleased.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4, c + 3), P(12, c + 6.5), P(24, c + 9.5), P(36, c + 8.5), P(45, c + 4), P(52, c + 8), P(64, c + 11.5), P(76, c + 11), P(85, c + 7), P(92, c + 8.5), P(100, c + 11), P(108, c + 9), P(114, c + 4.5), P(117.0, c)], (2.8, 1.8), 5.0)          # one edge: a fat tail, a pinch, a long body, a neck, a wide head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4, c - 3), P(12, c - 6.5), P(24, c - 9.5), P(36, c - 8.5), P(45, c - 4), P(52, c - 8), P(64, c - 11.5), P(76, c - 11), P(85, c - 7), P(92, c - 8.5), P(100, c - 11), P(108, c - 9), P(114, c - 4.5), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    for q, (t0, t1) in enumerate(((0.05, 0.10), (0.17, 0.22), (0.29, 0.34))):          # broad rings round the fat tail
        u = rib(f"Bar{k}_{q}", f"Fore{k}", K.across(P, ang, c, K.along(top, t0)[0], K.along(low, t0 + 0.012)[0]), (1.2, 1.2), 9.0, normal=out)
        v = rib(f"BarIn{k}_{q}", f"Fore{k}", K.across(P, ang, c, K.along(top, t1)[0], K.along(low, t1 + 0.012)[0]), (1.2, 1.2), 9.0, normal=out)
        limbs += [u, v]
        membranes.append(K.web(u, v, 2))
    for q, (r0, z0) in enumerate(((56.0, 0.0), (64.0, 5.5), (65.0, -5.5), (73.0, 0.5), (80.0, 5.0), (81.0, -5.0))):          # leopard spots
        limbs.append(rib(f"Turn{k}_{q}", f"Fore{k}", [min((K.along(top, i / 60)[0] for i in range(61)), key=lambda p: math.dist(p, P(r0, c + 11.0)))] + [P(r0 + 2.3 * math.cos(x), c + z0 + 2.3 * math.sin(x)) for x in (1.57, 0.0, -1.57, 3.14, 1.57)], (1.0, 1.6), 5.0, normal=out))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        limbs.append(rib(f"Ring{k}_{i}", f"{name}{k}", [K.along(side, 0.90)[0], P(104.0, c + s * 7.0), P(100.5, c + s * 4.5), P(97.0, c + s * 7.0), P(100.5, c + s * 9.0), P(104.0, c + s * 7.0)], (1.8, 1.8), 4.0, normal=out))          # an eye with a lid
        for q, (t, r1, z1, r2, z2, d) in enumerate(((0.47, 46.0, 22.0, 56.0, 32.0, 1.0), (0.73, 90.0, 19.0, 82.0, 31.0, 1.0))):          # legs, elbows out
            leg = rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [K.along(side, t)[0], P(r1, c + s * z1), P(r2, c + s * z2)], (3.4, 2.2), 6.0, normal=out, sway=WALK)
            limbs.append(leg)
            for j in range(4):
                limbs.append(rib(f"Talon{k}_{i}_{q}_{j}", f"Stride{k}_{i}_{q}", [K.along(leg, 1.0)[0], P(r2 - 3.0 + 4.0 * j, c + s * (z2 + 6.5 - abs(j - 1.5)))], (1.0, 0.6), 5.0, normal=out))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0", "Ring{k}_1"] + [f"Turn{{k}}_{q}" for q in range(6)] + [f"{w}{{k}}_{q}" for w in ("Bar", "BarIn") for q in range(3)] + [f"Talon{{k}}_{i}_{q}_{j}" for i in range(2) for q in range(2) for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "walks, having claws.", grow=[("stream", "Stride{k}_0_0", 0.5, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "always looks pleased.", grow=[("blade", "Stride{k}_1_0", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "a tail full of dinner.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "blinks.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Eublepharis",
    "premise": "Two leopard geckos, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Leopard geckos (Eublepharis macularius)", "kept": ["two lizards from above, tails to the heart, facing out", "a fat carrot of a tail in broad solid rings, a pinch where it joins", "a body covered in round spots, a wide blunt head, four walking legs with toes"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Blink, pleased."},
}
