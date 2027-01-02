"""The Cardinalis: two northern cardinals, tail to tail.

THE REAL ANIMAL (Cardinalis cardinalis): red all over, winter and summer, with a black mask round a beak that cracks seeds, and named after the hats. In spring he fights the bird in the window for hours and it never gives in. When they are courting he feeds her a seed, beak to beak. Seven American states have chosen it and none of them will change.

THE HYPERSEA'S: N = 2. Two birds side on, long tails to the heart, facing out: a tall pointed crest, a short thick cone of a beak with a solid mask all round the foot of it, a solid folded wing and a long narrow tail.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): fight the window.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(12.0, -1.5), P(26.0, -2.0), P(35.0, 4.0), P(48.0, 9.0), P(60.0, 5.0), P(68.0, -8.0), P(74.0, -22.0), P(79.0, -27.0), P(89.0, -32.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(12.0, -10.0), P(26.0, -14.0), P(38.0, -22.0), P(49.0, -32.0), P(55.0, -43.0), P(55.0, -54.0), P(52.0, -66.0), P(62.0, -57.0), P(71.0, -46.0), P(78.0, -41.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    x = rib(f"Vane{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(52.0, -37.0))), P(44.0, -24.0), P(32.0, -14.0), P(18.0, -8.0)], (1.4, 1.2), 5.0, normal=out)          # the folded wing, solid
    y = rib(f"VaneIn{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(56.0, -45.0))), P(59.0, -28.0), P(52.0, -10.0), P(38.0, -4.0), P(19.0, -6.0)], (1.4, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 5))
    x = rib(f"Band{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(70.0, -47.0))), P(69.0, -38.0), P(70.0, -29.0), P(75.0, -23.5)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(78.5, -40.5))), P(80.0, -35.0), P(80.5, -30.0), P(77.0, -24.5)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 3))
    limbs.append(rib(f"Crest{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(78.0, -41.0))), P(80.0, -35.0), P(80.6, -28.0)], (1.4, 1.4), 4.0, normal=out))          # where the beak begins
    limbs.append(rib(f"Edge{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(55.0, -52.0))), P(59.0, -50.0), P(66.0, -46.0)], (1.4, 0.8), 5.0, normal=out))          # a feather in the crest
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(66.0, -51.0))), P(65.2, -43.8), P(66.5, -43.0), P(66.7, -41.4), P(65.6, -40.3), P(64.0, -40.5), P(63.2, -41.8), P(63.7, -43.3), P(65.2, -43.8)], (1.4, 1.4), 3.0, normal=out))
    leg = rib(f"Stride{k}_0", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(42.0, 7.0))), P(42.0, 18.0), P(38.0, 29.0)], (1.8, 1.2), 5.0, normal=out, sway=WALK)
    limbs += [leg, rib(f"Paw{k}_0", f"Stride{k}_0", [K.along(leg, 0.96)[0], P(47.0, 31.0)], (1.4, 0.8), 4.0, normal=out, sway=WALK)]
    leg = rib(f"Stride{k}_1", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(50.0, 9.0))), P(51.5, 19.0), P(49.0, 29.0)], (1.8, 1.2), 5.0, normal=out, sway=WALK)
    limbs += [leg, rib(f"Paw{k}_1", f"Stride{k}_1", [K.along(leg, 0.96)[0], P(58.0, 31.0)], (1.4, 0.8), 4.0, normal=out, sway=WALK)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0", "Vane{k}", "VaneIn{k}", "Band{k}_0", "BandIn{k}_0", "Crest{k}", "Edge{k}", "Paw{k}_0", "Paw{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "fights the window.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "a seed, beak to beak.", grow=[("blade", "Stride{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "named after the hats.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "seven states.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Cardinalis",
    "premise": "Two northern cardinals, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Northern cardinals (Cardinalis cardinalis)", "kept": ["two birds side on, long tails to the heart, facing out", "a tall pointed crest, a short thick beak with a solid mask round the foot of it", "a solid folded wing and a long narrow tail"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Fight the window."},
}
