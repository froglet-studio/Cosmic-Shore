"""The Lambeosaurus: two of them, tail to tail.

THE REAL ANIMAL (Lambeosaurus lambei): a duck-billed dinosaur with a hatchet on its head, blade forward and handle back. The blade is hollow. Its breath went up through it and round and down again, so that every note it made came out through its own trumpet, and the young ones, with their small crests, must have squeaked. Under the bill it kept a thousand teeth, most of them waiting.

THE HYPERSEA'S: N = 2. Two heavy plant eaters side on, tails to the heart, facing out: a big solid crest like the head of a hatchet, leaning forward over the brow, with a solid spike of a handle behind it, a long flat duck's bill, great hind legs and thin front ones.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): blow the trumpet.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(10.0, -2.0), P(24.0, 3.0), P(40.0, 12.0), P(56.0, 12.0), P(68.0, 4.0), P(76.0, -9.0), P(84.0, -22.0), P(96.0, -21.0), P(110.0, -17.0), P(119.0, -15.0), P(123.0, -19.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(10.0, -10.0), P(24.0, -16.0), P(42.0, -25.0), P(56.0, -24.0), P(66.0, -31.0), P(74.0, -44.0), P(84.0, -48.0), P(96.0, -41.0), P(108.0, -29.0), P(119.0, -25.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    x = rib(f"Crest{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(79.0, -47.0))), P(80.0, -58.0), P(84.0, -70.0), P(94.0, -73.0), P(103.0, -68.0)], (1.6, 1.2), 5.0, normal=out)          # the hatchet, leaning forward
    y = rib(f"CrestIn{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(93.0, -43.0))), P(94.0, -48.0), P(98.0, -52.0), P(103.0, -55.0), P(105.0, -62.0)], (1.6, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 3))
    limbs.append(rib(f"Turn{k}", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(118.0, -15.0))), P(108.0, -21.0), P(96.0, -26.0)], (1.0, 1.0), 4.0, normal=out))          # the mouth
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(89.0, -45.0))), P(88.2, -38.0), P(89.7, -37.1), P(89.9, -35.3), P(88.7, -34.1), P(86.9, -34.3), P(86.0, -35.8), P(86.6, -37.4), P(88.2, -38.0)], (1.4, 1.4), 3.0, normal=out))
    x = rib(f"Peak{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(71.0, -41.0))), P(57.6, -62.0)], (1.4, 1.2), 4.0, normal=out, sway=WAG)          # a solid ear
    y = rib(f"PeakIn{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(78.0, -46.0))), P(58.4, -62.0)], (1.4, 1.2), 4.0, normal=out, sway=WAG)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    for q, (r0, z0, kn, an, toe) in enumerate(((32.0, 6.0, (45.0, 18.0), (36.0, 25.0), (47.0, 32.0)), (43.0, 10.0, (57.0, 18.0), (48.0, 25.0), (59.0, 32.0)))):          # great bent legs
        a0 = min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, z0)))
        b0 = min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0 + 10.0, z0)))
        x = rib(f"Stride{k}_{q}", f"Fore{k}", [a0, P(kn[0] - 6.0, kn[1]), P(an[0] - 1.0, an[1]), P(*toe)], (2.2, 1.6), 5.0, normal=out)
        y = rib(f"StrideIn{k}_{q}", f"Fore{k}", [b0, P(*kn), P(an[0] + 3.0, an[1] - 1.0), P(toe[0], toe[1] - 1.0)], (2.2, 1.6), 5.0, normal=out)
        limbs += [x, y]
        membranes.append(K.web(x, y, 2))
    for q, (r0, f) in enumerate(((62.0, 3.0), (69.0, 5.0))):          # four legs, each a post with a foot
        a0, a1 = (min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0 + d, 0.0))) for d in (-1.8, 1.8))
        limbs.append(rib(f"Paw{k}_{q}", f"Fore{k}", [a0, P(r0 - 1.3 + f, 15.0), P(r0 - 1.3 + f, 30.0), P(r0 + 2.7 + f, 30.0), P(r0 + 1.1 + f, 24.0), P(r0 + 1.1 + f, 12.6), a1], (1.8, 1.8), 7.0, normal=out, sway=WALK))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Paw{k}_0", f"Paw{k}_1",):
        K.fill(outline, limbs, membranes, prisms)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0", "Turn{k}", "Crest{k}", "CrestIn{k}", "Peak{k}_0", "PeakIn{k}_0"]
FORMS = {
    "Time": K.form(limbs, N, "walks to the river.", grow=[("stream", "Stride{k}_0", 0.28, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "blows the trumpet.", grow=[("blade", "Crest{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a thousand teeth.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the young ones squeak.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Lambeosaurus",
    "premise": "Two Lambeosaurus, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Lambeosaurus (Lambeosaurus lambei)", "kept": ["two heavy plant eaters side on, tails to the heart, facing out", "a big solid crest like the head of a hatchet leaning forward, a solid spike of a handle behind it", "a long flat duck bill, great hind legs and thin front ones"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Blow the trumpet."},
}
