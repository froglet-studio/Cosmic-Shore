"""The Cyanocitta: two blue jays, tail to tail.

THE REAL ANIMAL (Cyanocitta cristata): there is no blue in a blue jay. The feathers are brown inside and built so that only blue light gets out. It buries thousands of acorns and forgets some of them, so oak woods have followed jays about since the ice. It can do a very good hawk, which clears the bird table, and when it is pleased with itself the crest goes up.

THE HYPERSEA'S: N = 2. Two birds side on, long tails to the heart, facing out: a swept-back crest, a strong straight beak, a solid black necklace from the back of the head round the throat, a folded wing and a long tail both barred across.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): do the hawk.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(12.0, -1.5), P(30.0, -1.0), P(42.0, 6.0), P(54.0, 11.0), P(66.0, 7.0), P(74.0, -5.0), P(79.0, -18.0), P(84.0, -25.0), P(104.0, -31.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(12.0, -12.0), P(30.0, -13.0), P(44.0, -21.0), P(56.0, -30.0), P(61.0, -42.0), P(59.0, -54.0), P(55.0, -65.0), P(67.0, -57.0), P(77.0, -49.0), P(85.0, -41.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Edge{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(60.0, -37.0))), P(65.0, -20.0), P(59.0, -7.0), P(46.0, -4.0), P(30.0, -7.0)], (1.6, 1.4), 5.0, normal=out))          # the edge of the folded wing
    x = rib(f"Band{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(61.0, -44.0))), P(67.0, -30.0), P(72.0, -11.0)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(60.5, -49.0))), P(69.0, -34.0), P(76.0, -14.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    x = rib(f"Band{k}_1", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(38.0, -18.0))), P(37.0, -12.0), P(37.0, -6.0)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_1", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(42.0, -20.0))), P(42.0, -12.0), P(42.0, -5.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    x = rib(f"Band{k}_2", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(47.0, -23.0))), P(46.0, -14.0), P(46.0, -5.0)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_2", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(51.0, -26.0))), P(51.0, -14.0), P(52.0, -6.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(75.0, -51.0))), P(75.0, -43.0), P(76.6, -42.2), P(76.9, -40.6), P(75.9, -39.2), P(74.1, -39.2), P(73.1, -40.6), P(73.4, -42.2), P(75.0, -43.0)], (1.4, 1.4), 3.0, normal=out))
    for q, r0 in enumerate((10.0, 17.0, 24.0, 31.0)):          # bars across the long tail
        limbs.append(rib(f"Turn{k}_{q}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, -12.5))), min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, -1.0)))], (2.4, 2.4), 4.0, normal=out))
    limbs.append(rib(f"Crest{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(85.0, -41.0))), P(86.0, -34.0), P(84.0, -26.0)], (1.4, 1.4), 4.0, normal=out))          # where the beak begins
    limbs.append(rib(f"Crest{k}_1", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(57.0, -60.0))), P(64.0, -52.0), P(71.0, -47.0)], (1.4, 0.8), 5.0, normal=out))          # a feather in the crest
    leg = rib(f"Stride{k}_0", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(50.0, 10.0))), P(50.0, 19.5), P(46.0, 29.0)], (1.8, 1.2), 5.0, normal=out, sway=WALK)
    limbs += [leg, rib(f"Paw{k}_0", f"Stride{k}_0", [K.along(leg, 0.96)[0], P(55.0, 31.0)], (1.4, 0.8), 4.0, normal=out, sway=WALK)]
    leg = rib(f"Stride{k}_1", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(59.0, 10.0))), P(60.5, 19.5), P(58.0, 29.0)], (1.8, 1.2), 5.0, normal=out, sway=WALK)
    limbs += [leg, rib(f"Paw{k}_1", f"Stride{k}_1", [K.along(leg, 0.96)[0], P(67.0, 31.0)], (1.4, 0.8), 4.0, normal=out, sway=WALK)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Edge{k}", "Paw{k}_0", "Paw{k}_1", "Ring{k}_0", "Crest{k}", "Crest{k}_1", "Turn{k}_0", "Turn{k}_1", "Turn{k}_2", "Turn{k}_3"] + [f"{w}{{k}}_{q}" for w in ("Band", "BandIn") for q in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "does the hawk.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "forgets some acorns.", grow=[("blade", "Stride{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "not actually blue.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "crest up.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Cyanocitta",
    "premise": "Two blue jays, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Blue jays (Cyanocitta cristata)", "kept": ["two birds side on, long tails to the heart, facing out", "a swept-back crest, a strong straight beak, a solid necklace from the back of the head round the throat", "a folded wing and a long tail, both barred across"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Do the hawk."},
}
