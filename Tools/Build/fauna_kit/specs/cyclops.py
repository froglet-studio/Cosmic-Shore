"""The Cyclops: two mothers, tail to tail.

THE REAL ANIMAL (Cyclops strenuus): a crumb of a crustacean in every pond and most ditches, a pear with one red eye in the middle of its forehead, which is how it got the giant's name. It rows with its feelers in jerks, a hop at a time. The mother carries her eggs in two bags, one at each hip, like panniers on a donkey, and a glass of pond water held to the light has a dozen of them hopping in it.

THE HYPERSEA'S: N = 2. Two pears seen from above, tails to the heart, facing out: one solid eye in the middle of the front, two long feelers swept out and back with hairs on them, a body in rings, and at the hips two solid bags of eggs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): hop.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6, c + 2.2), P(16, c + 3.5), P(28, c + 4.2), P(38, c + 5.5), P(46, c + 10), P(58, c + 15), P(74, c + 17.5), P(88, c + 15.5), P(99, c + 10), P(106, c + 4), P(109.0, c)], (2.8, 1.8), 5.0)          # one edge: a thin jointed tail, then a drop, widest near the front
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(6, c - 2.2), P(16, c - 3.5), P(28, c - 4.2), P(38, c - 5.5), P(46, c - 10), P(58, c - 15), P(74, c - 17.5), P(88, c - 15.5), P(99, c - 10), P(106, c - 4), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    for q, t0 in enumerate((0.47, 0.62)):          # the rings of the body
        limbs.append(rib(f"Turn{k}_{q}", f"Fore{k}", K.across(P, ang, c, K.along(top, t0)[0], K.along(low, t0 + 0.012)[0]), (1.2, 1.2), 7.0, normal=out))
    a0 = K.along(top, 0.985)[0]
    e0 = rib(f"Ring{k}", f"Fore{k}", [a0, P(103.0, c + 4.5), P(97.5, c + 4.5), P(94.0, c)], (1.4, 1.2), 5.0, normal=out)          # the one eye, solid
    e1 = rib(f"RingIn{k}", f"Fore{k}", [a0, P(103.0, c - 4.5), P(97.5, c - 4.5), P(94.0, c)], (1.4, 1.2), 5.0, normal=out)
    limbs += [e0, e1]
    membranes.append(K.web(e0, e1, 3))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        prev, par = K.along(side, 0.36)[0], f"{name}{k}"          # a bag of eggs at the hip: solid round eggs in a string
        for q, (r0, z0) in enumerate(((39.0, 13.5), (30.0, 17.5), (21.0, 21.0), (12.5, 24.0))):
            e = P(r0 - 5.0, c + s * (z0 + 1.6))
            g0 = rib(f"Lobe{k}_{i}_{q}", par, [prev, P(r0 + 1.0, c + s * (z0 - 5.0)), P(r0 - 4.0, c + s * (z0 - 3.0)), e], (1.2, 1.0), 5.0, normal=out)
            g1 = rib(f"LobeIn{k}_{i}_{q}", par, [prev, P(r0 + 3.5, c + s * (z0 + 4.0)), P(r0 - 2.0, c + s * (z0 + 6.0)), e], (1.2, 1.0), 5.0, normal=out)
            limbs += [g0, g1]
            membranes.append(K.web(g0, g1, 2))
            prev, par = e, f"Lobe{k}_{i}_{q}"
        f = rib(f"Whip{k}_{i}", f"{name}{k}", [K.along(side, 0.94)[0], P(110.0, c + s * 14.0), P(110.0, c + s * 25.0), P(100.0, c + s * 34.0), P(82.0, c + s * 37.0)], (2.8, 1.0), 6.0, normal=out, sway=WALK)          # the long feeler, swept back
        limbs.append(f)
        for q, tt in enumerate((0.6, 0.95)):
            p0 = K.along(f, tt)[0]
            r0 = math.hypot(p0[0], p0[1])
            limbs.append(rib(f"Quill{k}_{i}_{q}", f"Whip{k}_{i}", [p0, P(r0 - 1.0, p0[2] + s * 2.4), P(r0 - 4.0, p0[2] + s * 4.6)], (0.8, 0.4), 5.0, normal=out))
        limbs.append(rib(f"Stride{k}_{i}", f"{name}{k}", [K.along(side, 0.97)[0], P(116.0, c + s * 8.0), P(122.0, c + s * 15.0)], (1.6, 0.6), 5.0, normal=out))          # the short feeler
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}", "RingIn{k}"] + [f"Turn{{k}}_{q}" for q in range(2)] + [f"Quill{{k}}_{i}_{q}" for i in range(2) for q in range(2)] + [f"{w}{{k}}_{i}_{q}" for w in ("Lobe", "LobeIn") for i in range(2) for q in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "hops.", grow=[("stream", "Whip{k}_0", 0.5, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "rows with its feelers.", grow=[("blade", "Whip{k}_1", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Whip{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "one eye.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "two bags of eggs.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Cyclops",
    "premise": "Two mothers with their eggs, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Cyclops (Cyclops strenuus)", "kept": ["two pears from above, tails to the heart, facing out", "one solid eye in the middle of the front, two long feelers swept out and back", "a body in rings, two long bags of solid round eggs at the hips"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Hop."},
}
