"""The Trochophore: two spinning tops, point to point.

THE REAL ANIMAL (the trochophore larva of a bristle worm, Spirobranchus lamarcki): a child shaped like a spinning top, wearing a belt of beating hairs, with a tuft on its crown to feel the way. Its gut is a bent tube you can see right through it. Snails, clams, bristle worms and peanut worms all begin as this same top and then go their very different ways, so it is a photograph of a cousin all of them had, half a billion years ago.

THE HYPERSEA'S: N = 2. Two tops, points to the heart, crowns outward: a double belt of long close hairs round the widest part, a tall tuft of hairs on the crown, and a solid gut inside.

PRISMS: 4 along one edge of each (8) + 1 near each point (2) + 1 sting = 11.
MOTION (science): spin.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5, c + 3), P(14, c + 11), P(26, c + 18), P(38, c + 23), P(48, c + 25), P(58, c + 23), P(70, c + 18), P(82, c + 11), P(90, c + 4), P(91.0, c)], (2.8, 1.8), 5.0)          # one edge: a spinning top
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5, c - 3), P(14, c - 11), P(26, c - 18), P(38, c - 23), P(48, c - 25), P(58, c - 23), P(70, c - 18), P(82, c - 11), P(90, c - 4), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    b0 = rib(f"Bar{k}", f"Fore{k}", K.across(P, ang, c, K.along(top, 0.50)[0], K.along(low, 0.512)[0]), (1.6, 1.6), 9.0, normal=out)          # the belt
    b1 = rib(f"BarIn{k}", f"Fore{k}", K.across(P, ang, c, K.along(top, 0.60)[0], K.along(low, 0.612)[0]), (1.6, 1.6), 9.0, normal=out)
    limbs += [b0, b1]
    membranes.append(K.web(b0, b1, 2))
    m = K.along(b0, 0.5)[0]
    g0 = rib(f"Lobe{k}", f"Bar{k}", [m, P(38.0, c + 9.0), P(26.0, c + 7.0), P(14.0, c + 1.0)], (1.4, 1.2), 5.0, normal=out)          # the gut, solid
    g1 = rib(f"LobeIn{k}", f"Bar{k}", [m, P(38.0, c - 9.0), P(26.0, c - 7.0), P(14.0, c - 1.0)], (1.4, 1.2), 5.0, normal=out)
    limbs += [g0, g1]
    membranes.append(K.web(g0, g1, 4))
    for q, (r2, z2) in enumerate(((112.0, -9.0), (118.0, -3.0), (118.0, 3.0), (112.0, 9.0))):          # the tuft on the crown
        limbs.append(rib(f"Whip{k}_{q}", f"Fore{k}" if z2 > 0 else f"Hind{k}", [K.along(top if z2 > 0 else low, 0.985)[0], P(102.0, c + z2 * 0.4), P(r2, c + z2)], (1.0, 0.4), 6.0, normal=out, sway=WALK))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        for q, (t, r2, z2) in enumerate(((0.42, 33.0, 37.0), (0.47, 41.0, 39.5), (0.52, 48.0, 40.0), (0.57, 55.0, 39.5), (0.62, 63.0, 37.0))):          # the hairs of the belt, standing out at the sides
            a0 = K.along(side, t)[0]
            limbs.append(rib(f"Quill{k}_{i}_{q}", f"{name}{k}", [a0, K.lerp(a0, P(r2, c + s * z2), 0.5), P(r2, c + s * z2)], (1.0, 0.4), 5.0, normal=out))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Bar{k}", "BarIn{k}", "Lobe{k}", "LobeIn{k}"] + [f"Quill{{k}}_{i}_{q}" for i in range(2) for q in range(5)] + [f"Whip{{k}}_{q}" for q in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "spins.", grow=[("stream", "Hind{k}", 0.5, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "feels the way.", grow=[("blade", "Whip{k}_1", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Whip{k}_2"], bare=SKIN),
    "Mass": K.form(limbs, N, "wears a belt.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "cousin of snails.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Trochophore",
    "premise": "Two spinning-top larvae, point to point.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Trochophore larvae (Spirobranchus lamarcki)", "kept": ["two tops, points to the heart, crowns outward", "a belt of long close hairs round the widest part", "a tall tuft of hairs on the crown, a solid gut inside"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Spin."},
}
