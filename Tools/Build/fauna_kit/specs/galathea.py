"""The Galathea: two squat lobsters, tail to tail.

THE REAL ANIMAL (Galathea strigosa): it is not a lobster, it is a hermit crab's cousin that gave up on shells and decided to be flat instead. It lives upside down on the ceiling of a crack in the rock, with its tail tucked under it and its arms, which are twice as long as the rest of it, folded in front. It is orange with electric blue stripes, for reasons it has never explained. Reach in, and it shoots backwards into the dark so fast that all you have is the memory of the blue.

THE HYPERSEA'S: N = 2. Two broad pear-shaped shells seen from above, tails to the heart, facing out: four solid bars across the shell, a long spike between two round eyes, two very long thorny arms with narrow claws held forward, three pairs of legs, and long whip feelers.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): hang from the ceiling. Then gone, backwards.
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
    P = K.domed(a, -8.0, 27.0, 15.0, droop=0.6, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5.0, c + 13.0), P(10.0, c + 20.0), P(20.0, c + 25.6), P(33.0, c + 26.6), P(45.0, c + 23.0), P(55.0, c + 17.0), P(61.0, c + 11.0), P(62.0, c + 4.0), P(84.0, c)], (2.8, 1.8), 5.0)          # one edge: a broad pear of a shell, the tail tucked out of sight, and a spike between the eyes
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5.0, c - 13.0), P(10.0, c - 20.0), P(20.0, c - 25.6), P(33.0, c - 26.6), P(45.0, c - 23.0), P(55.0, c - 17.0), P(61.0, c - 11.0), P(62.0, c - 4.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Belt{k}", f"Fore{k}", [min((K.along(top, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 33.0)), V(33.0, -11.0, c), min((K.along(low, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 33.0))], (1.4, 1.4), 9.0, normal=out))          # and a hoop under it
    for q, (t0, t1) in enumerate(((0.13, 0.19), (0.27, 0.33), (0.40, 0.46), (0.53, 0.59))):          # four solid bars across the shell
        u = rib(f"Bar{k}_{q}", f"Fore{k}", K.across(P, ang, c, K.along(top, t0)[0], K.along(low, t0 + 0.012)[0]), (1.2, 1.2), 9.0, normal=out)
        v = rib(f"BarIn{k}_{q}", f"Fore{k}", K.across(P, ang, c, K.along(top, t1)[0], K.along(low, t1 + 0.012)[0]), (1.2, 1.2), 9.0, normal=out)
        limbs += [u, v]
        membranes.append(K.web(u, v, 2, every=4.0))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        arm = rib(f"Claw{k}_{i}", f"{name}{k}", [K.along(side, 0.60)[0], P(66.0, c + s * 27.0), P(90.0, c + s * 36.0), P(96.0, c + s * 31.0), P(124.0, c + s * 22.0), P(146.0, c + s * 13.0)], (3.6, 1.4), 6.0, normal=out, sway=WAG)          # an arm twice as long as the rest of it
        limbs += [arm, rib(f"Thumb{k}_{i}", f"Claw{k}_{i}", [K.along(arm, 0.70)[0], P(128.0, c + s * 12.0), P(144.0, c + s * 6.0)], (2.4, 1.0), 6.0, normal=out, sway=WAG)]          # a narrow claw
        for q, t in enumerate((0.24, 0.46)):
            at = K.along(arm, t)[0]
            r0, z0 = at[0] * math.cos(ang) + at[1] * math.sin(ang), at[2]
            limbs.append(rib(f"Thorn{k}_{i}_{q}", f"Claw{k}_{i}", [at, P(r0 + 4.0, z0 + s * 6.5)], (2.4, 0.6), 5.0, normal=out, sway=WAG))          # thorns along it
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [K.along(side, 0.73)[0], P(68.0, c + s * 12.0), P(71.0, c + s * 7.0)], (3.2, 3.2), 3.0, normal=out))          # an eye
        for q, (t, r0, z0, dr) in enumerate(((0.29, 22.0, 25.6, -7.0), (0.41, 34.0, 26.4, -2.0), (0.52, 46.0, 22.8, 3.0))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [K.along(side, t)[0], P(r0 + 0.7 * dr, c + s * (z0 + 9.0)), P(r0 + 1.6 * dr, c + s * (z0 + 14.0)), P(r0 + 3.0 * dr, c + s * min(42.4, z0 + 23.0))], (2.8, 1.0), 6.0, sway=WALK))          # a leg
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=4.0))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
K.stout_all(["Claw#_#"], limbs, membranes, N, (2.4, 1.8), every=6.0)          # wide enough to see in the game
SKIN = [f"{w}{{k}}_{q}" for w in ("Bar", "BarIn") for q in range(4)] + [f"Thorn{{k}}_{i}_{q}" for i in range(2) for q in range(2)] + ["Belt{k}", "Mask{k}_0", "Mask{k}_1", "Stride{k}_0_0", "Stride{k}_1_0"]
FORMS = {
    "Time": K.form(limbs, N, "the memory of the blue.", grow=[("stream", "Thumb{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "arms twice its length.", grow=[("blade", "Claw{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Thumb{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "upside down in a crack.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "gone, backwards.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Galathea",
    "premise": "Two squat lobsters, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Spiny squat lobsters (Galathea strigosa)", "kept": ["two squat spiny bodies from above, tails to the heart, facing out", "four solid bars across the shell, a long spike between two eyes", "two very long thorny arms with narrow claws held forward, three pairs of legs"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Hang from the ceiling. Then gone, backwards."},
}
