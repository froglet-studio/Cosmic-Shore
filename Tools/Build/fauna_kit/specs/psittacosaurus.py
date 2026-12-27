"""The Psittacosaurus: two of them, tail to tail.

THE REAL ANIMAL (Psittacosaurus mongoliensis): the parrot lizard, a cousin of Triceratops from before anybody in the family had thought of horns. It was the size of a big dog, ran on two legs, cracked nuts with its beak and swallowed stones to grind them. Along the top of its tail stood a row of long hollow bristles, like a hairbrush, and one was found so well kept that we know it was brown above and pale below. One was found with thirty four young ones round it.

THE HYPERSEA'S: N = 2. Two sturdy animals side on, tails to the heart, facing out: a round deep head with a solid parrot's beak and a horn sticking out of the cheek, a tall row of long separate bristles all along the tail, two strong legs and short arms.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): crack a nut.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(8.0, -3.0), P(24.0, 2.0), P(40.0, 11.0), P(56.0, 13.0), P(70.0, 6.0), P(80.0, -6.0), P(88.0, -14.0), P(99.0, -15.0), P(101.0, -18.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(8.0, -9.0), P(24.0, -14.0), P(42.0, -23.0), P(58.0, -26.0), P(70.0, -32.0), P(79.0, -43.0), P(90.0, -46.0), P(101.0, -41.0), P(108.0, -32.0), P(110.0, -22.0), P(106.0, -14.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    x = rib(f"Vane{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(101.0, -41.0))), P(98.0, -32.0), P(99.0, -22.0)], (1.2, 1.2), 5.0, normal=out)          # the beak, solid
    y = rib(f"VaneIn{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(107.0, -34.0))), P(108.0, -28.0), P(103.0, -16.0)], (1.2, 1.2), 5.0, normal=out)
    m = rib(f"Horn{k}", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(83.0, -9.0))), P(80.0, -18.0), P(70.0, -20.0)], (2.0, 0.8), 5.0, normal=out)          # the horn of the cheek
    n = rib(f"HornIn{k}", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(89.0, -14.0))), P(85.0, -25.0), P(71.0, -21.0)], (2.0, 0.8), 5.0, normal=out)
    limbs += [x, y, m, n]
    membranes += [K.web(x, y, 3), K.web(m, n, 2)]
    for q in range(9):          # the bristles, a tall hairbrush along the tail
        r0 = 9.0 + 4.0 * q
        a0 = min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, -9.0 - 0.36 * (r0 - 8.0))))
        limbs.append(rib(f"Bar{k}_{q}", f"Hind{k}", [a0, P(r0 - 2.0, -28.0 - 0.8 * q), P(r0 - 6.0, -46.0 - 1.0 * q)], (0.9, 0.4), 6.0, normal=out, sway=WAG))
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(89.0, -46.0))), P(89.8, -38.2), P(91.6, -37.5), P(92.2, -35.7), P(91.1, -34.1), P(89.2, -33.9), P(87.9, -35.3), P(88.2, -37.2), P(89.8, -38.2)], (1.4, 1.4), 3.0, normal=out))
    for q, (r0, z0, kn, an, toe) in enumerate(((36.0, 9.0, (48.0, 18.0), (39.0, 25.0), (50.0, 32.0)), (48.0, 13.0, (61.0, 19.0), (53.0, 26.0), (64.0, 32.0)))):          # great bent legs
        a0 = min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, z0)))
        b0 = min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0 + 10.0, z0)))
        x = rib(f"Stride{k}_{q}", f"Fore{k}", [a0, P(kn[0] - 6.0, kn[1]), P(an[0] - 1.0, an[1]), P(*toe)], (2.2, 1.6), 5.0, normal=out)
        y = rib(f"StrideIn{k}_{q}", f"Fore{k}", [b0, P(*kn), P(an[0] + 3.0, an[1] - 1.0), P(toe[0], toe[1] - 1.0)], (2.2, 1.6), 5.0, normal=out)
        limbs += [x, y]
        membranes.append(K.web(x, y, 2))
    for q, (nm, fr, r0, z0, r1, z1) in enumerate((("Fore", top, 68.0, 7.0, 78.0, 17.0), ("Fore", top, 73.0, 3.0, 85.0, 11.0))):          # short arms
        a0 = min((K.along(fr, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, z0)))
        limbs.append(rib(f"Paw{k}_{q}", f"{nm}{k}", [a0, P((r0 + r1) / 2, (z0 + z1) / 2), P(r1, z1)], (2.6, 1.2), 4.0, normal=out))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0", "Vane{k}", "VaneIn{k}", "Horn{k}", "HornIn{k}", "Paw{k}_0", "Paw{k}_1"] + [f"Bar{{k}}_{q}" for q in range(9)]
FORMS = {
    "Time": K.form(limbs, N, "cracks a nut.", grow=[("stream", "Stride{k}_0", 0.28, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "runs on two legs.", grow=[("blade", "Stride{k}_1", 0.28, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a hairbrush of a tail.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "brown above, pale below.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Psittacosaurus",
    "premise": "Two Psittacosaurus, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Psittacosaurus (Psittacosaurus mongoliensis)", "kept": ["two sturdy animals side on, tails to the heart, facing out", "a round deep head with a solid parrot beak and a horn sticking out of the cheek", "a tall row of long separate bristles all along the tail, two strong legs, short arms"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Crack a nut."},
}
