"""The Clytus: two wasp beetles, tail to tail.

THE REAL ANIMAL (Clytus arietis): a beetle that lives in dead wood and would like you to think it is a wasp. It has the yellow bands, and it has learned the walk: short nervous dashes, feelers tapping, exactly as a wasp goes over a leaf. Pick it up and it buzzes, by rubbing its neck. It could not sting you if it wanted to. Hardly anybody has ever stayed to find out.

THE HYPERSEA'S: N = 2. Two long narrow beetles seen from above, tails to the heart, facing out: a cross bar and a curved bow drawn solid on the back, a solid tip to the tail, a round ball of a shield with a solid band at its front, short thick feelers and long hind legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): a nervous dash, a stop, a dash.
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
    P = K.domed(a, -8.0, 17.0, 12.0, droop=0.6, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, c + 9.0), P(16.0, c + 15.0), P(32.0, c + 16.4), P(48.0, c + 16.6), P(60.0, c + 15.0), P(63.0, c + 9.0), P(71.0, c + 12.4), P(80.0, c + 8.4), P(83.0, c + 6.4), P(92.0, c + 6.0), P(96.0, c)], (2.8, 1.8), 5.0)          # one edge: wing case, round shield, small head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(6.0, c - 9.0), P(16.0, c - 15.0), P(32.0, c - 16.4), P(48.0, c - 16.6), P(60.0, c - 15.0), P(63.0, c - 9.0), P(71.0, c - 12.4), P(80.0, c - 8.4), P(83.0, c - 6.4), P(92.0, c - 6.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(21.0, -6.8, c), V(46.2, -9.0, c), V(71.4, -5.4, c), P(84.0, c)], (1.6, 1.0), 9.0, normal=out))          # the belly line
    limbs.append(rib(f"Belt{k}", f"Fore{k}", [min((K.along(top, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 46.2)), V(46.2, -9.0, c), min((K.along(low, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 46.2))], (1.4, 1.4), 9.0, normal=out))          # and a hoop under it
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", K.across(P, ang, c, K.along(top, 0.615)[0], K.along(low, 0.63)[0]), (1.8, 1.8), 6.0, normal=out))          # where the wing cases end
    for q, (t0, t1, m0, m1) in enumerate(((0.07, 0.15, 9.0, 17.0), (0.255, 0.31, 34.0, 41.0), (0.41, 0.47, 43.0, 50.0), (0.79, 0.85, 80.0, 84.0))):          # a solid tail tip, a bow, a bar, and a band on the shield
        x, y, mid = K.along(top, t0)[0], K.along(low, t0 + 0.012)[0], P(m0, c)
        x1, y1, mid1 = K.along(top, t1)[0], K.along(low, t1 + 0.012)[0], P(m1, c)
        u = rib(f"Bar{k}_{q}", f"Fore{k}", [x, mid, y], (1.2, 1.2), 9.0, normal=out)
        v = rib(f"BarIn{k}_{q}", f"Fore{k}", [x1, mid1, y1], (1.2, 1.2), 9.0, normal=out)
        limbs += [u, v]
        membranes.append(K.web(u, v, 2))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [K.along(side, 0.95)[0], P(101.0, c + s * 13.0), P(105.0, c + s * 23.0), P(100.0, c + s * 32.0), P(90.0, c + s * 37.0)], (2.6, 2.0), 5.0, normal=out, sway=WAG))          # a thick feeler, bent back
        for q, (t, r0, z0, dr) in enumerate(((0.33, 32.0, 16.4, -9.0), (0.52, 54.0, 16.0, -2.0), (0.76, 72.0, 12.0, 7.0))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [K.along(side, t)[0], P(r0 + 0.7 * dr, c + s * (z0 + 9.0)), P(r0 + 1.6 * dr, c + s * (z0 + 14.0)), P(r0 + 3.0 * dr, c + s * min(42.4, z0 + 23.0))], (2.8, 1.0), 6.0, sway=WALK))          # a leg
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{q}" for w in ("Bar", "BarIn") for q in range(4)]

K.stout_all(["Stride#_#_#", "Mask#_#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "a nervous dash.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "exactly like a wasp.", grow=[("blade", "Stride{k}_0_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "two years in dead wood.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "nobody stays to find out.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Clytus",
    "premise": "Two wasp beetles, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Wasp beetles (Clytus arietis)", "kept": ["two long narrow beetles from above, tails to the heart, facing out", "a solid tail tip, a solid bow and a solid bar across the back, a band on a round shield", "short thick bent feelers, long hind legs"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "A nervous dash, a stop, a dash."},
}
