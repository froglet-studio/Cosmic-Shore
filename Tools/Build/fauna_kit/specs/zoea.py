"""The Zoea: two of them, tail to tail.

THE REAL ANIMAL (the zoea larva of the shore crab, Carcinus maenas): what a crab is before it is a crab. It is a round helmet with a very long spike standing up from the back and another pointing down from the nose, two eyes far too large for it, and a thin jointed tail with a fork at the end, and it hangs in the open sea among a million others. The spikes keep it from sinking and from being swallowed. A scientist once named it as a new animal, and it kept that name after somebody watched one turn into a crab in a jar.

THE HYPERSEA'S: N = 2. Two larvae side on, tails to the heart, facing out: a round open helmet, one huge solid eye, a long solid spike curving up from the back and another down from the nose, a thin jointed tail, and feathery rowing legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): hang in the sea.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(8.0, 0.0), P(20.0, -1.0), P(34.0, -1.0), P(47.0, 1.0), P(56.0, 8.0), P(68.0, 12.0), P(82.0, 11.0), P(94.0, 4.0), P(100.0, -6.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(8.0, -8.0), P(20.0, -10.5), P(34.0, -11.5), P(46.0, -14.5), P(55.0, -21.0), P(68.0, -27.0), P(82.0, -26.0), P(94.0, -17.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    x = rib(f"Horn{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(60.0, -23.5))), P(56.0, -34.0), P(44.0, -41.5)], (1.8, 0.6), 5.0, normal=out)          # the spike on the back
    y = rib(f"HornIn{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(72.0, -27.0))), P(62.0, -38.5), P(44.5, -42.0)], (1.8, 0.6), 5.0, normal=out)
    u = rib(f"Crest{k}", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(97.0, 1.0))), P(108.0, 10.0), P(114.0, 28.0)], (1.8, 0.6), 5.0, normal=out)          # the spike on the nose
    v = rib(f"CrestIn{k}", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(88.0, 8.0))), P(100.0, 14.0), P(113.5, 28.5)], (1.8, 0.6), 5.0, normal=out)
    limbs += [x, y, u, v]
    membranes += [K.web(x, y, 3), K.web(u, v, 3)]
    g0 = rib(f"Ring{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(95.0, -16.0))), P(88.0, -17.0), P(80.0, -13.0), P(79.0, -5.0), P(85.0, 0.0)], (1.4, 1.2), 5.0, normal=out)          # the huge eye, solid
    g1 = rib(f"RingIn{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(95.0, -16.0))), P(96.0, -9.0), P(94.0, -3.0), P(90.0, 0.5), P(85.0, 0.0)], (1.4, 1.2), 5.0, normal=out)
    limbs += [g0, g1]
    membranes.append(K.web(g0, g1, 5))
    for q, (r0, z0, z1) in enumerate(((17.0, -1.0, -10.0), (26.0, -1.0, -11.0), (35.0, -1.0, -11.5), (44.0, 0.0, -14.0))):          # the joints of the tail
        a0 = min((K.along(top, s / 120)[0] for s in range(121)), key=lambda p: math.dist(p, P(r0, z0)))
        b0 = min((K.along(low, s / 120)[0] for s in range(121)), key=lambda p: math.dist(p, P(r0, z1)))
        limbs.append(rib(f"Turn{k}_{q}", f"Fore{k}", [a0, K.lerp(a0, b0, 0.5), b0], (1.2, 1.2), 5.0, normal=out))
    for q, (r0, r1, z1, r2, z2) in enumerate(((58.0, 56.0, 20.0, 47.0, 28.0), (68.0, 69.0, 23.0, 62.0, 31.0), (78.0, 81.0, 22.0, 80.0, 31.0))):          # feathery rowing legs
        a0 = min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, 11.0)))
        g = rib(f"Stride{k}_{q}", f"Fore{k}", [a0, P(r1, z1), P(r2, z2)], (2.2, 1.2), 5.0, normal=out)
        limbs.append(g)
        for j, (dr, dz) in enumerate(((-7.0, 0.5), (-3.0, 3.5), (3.0, 3.0))):
            limbs.append(rib(f"Quill{k}_{q}_{j}", f"Stride{k}_{q}", [K.along(g, 0.96)[0], P(r2 + dr * 0.5, z2 + dz * 0.5), P(r2 + dr, z2 + dz)], (0.8, 0.4), 5.0, normal=out))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = [f"{w}{{k}}" for w in ("Horn", "HornIn", "Crest", "CrestIn", "Ring", "RingIn")] + [f"Turn{{k}}_{q}" for q in range(4)] + [f"Quill{{k}}_{q}_{j}" for q in range(3) for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "rows.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "too spiky to eat.", grow=[("blade", "Stride{k}_2", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "not yet a crab.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "hangs in the sea.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Zoea",
    "premise": "Two crab larvae, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Crab larvae (Carcinus maenas, the zoea)", "kept": ["two larvae side on, tails to the heart, facing out", "a round open helmet, one huge solid eye, a long spike up from the back and another down from the nose", "a thin jointed tail and feathery rowing legs"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Hang in the sea."},
}
