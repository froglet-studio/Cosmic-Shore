"""The Ephemera: two mayfly nymphs, brow to brow.

THE REAL ANIMAL (Ephemera danica): everybody knows it lives one day. It lives two years, in a tunnel in the mud of a river, eating, breathing through a row of feathers along its back that never stop waving. Then all of them, on the same evening in May, swim up and split and fly. They have no working mouth for the day in the air. It was only ever the end of the story.
THE HYPERSEA'S: N = 2. Two slim tapering bodies facing, ringed all the way down, feathery gills standing in a row along each back, six strong digging legs, short feelers, and three long fringed tails spread behind.

PRISMS: 4 along the belly of each (8) + 1 at the tail of each (2) + 1 sting = 11.
MOTION (science): wave the feathers. Dig. Wait for May.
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
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, 3.0), P(10.0, 5.0), P(17.0, 5.6), P(27.0, 8.6), P(37.0, 7.0), P(52.0, 4.0), P(68.0, 1.0), P(84.0, -2.0), P(96.0, -4.6)], (2.6, 1.6), 5.0)          # a head, a thorax with the wings packed in it, a long tapering back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5.0, -7.0), P(12.0, -9.0), P(24.0, -11.0), P(36.0, -10.6), P(52.0, -10.0), P(68.0, -9.4), P(84.0, -8.4), K.along(top, 0.985)[0]], (2.6, 1.6), 5.0)          # a flat belly
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.36, 0.48, 0.60, 0.72), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.88,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.10)[0]] + [P(10.0 - 2.2 * math.cos(q * 2 * math.pi / 6), 0.0 + 2.2 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    for q, (t, u) in enumerate(((0.42, 0.42), (0.53, 0.54), (0.64, 0.65), (0.75, 0.76), (0.86, 0.87))):          # rings
        p, e = K.along(top, t)[0], K.along(low, u)[0]
        limbs.append(rib(f"Case{k}_{q}", f"Fore{k}", [p, [(x + y) / 2 + d for x, y, d in zip(p, e, P(2.4, 0.0))], e], (1.8, 1.4), 6.0, normal=out))
    for q, t in enumerate((0.44, 0.53, 0.62, 0.71, 0.80)):          # feathers along the back
        p = K.along(top, t)[0]
        h = 19.0 - 2.4 * q
        limbs.append(rib(f"Crest{k}_{q}", f"Fore{k}", [p, [x + y for x, y in zip(p, P(3.0, h * 0.6))], [x + y for x, y in zip(p, P(11.0, h))], [x + y for x, y in zip(p, P(9.0, h * 0.4))], K.along(top, t + 0.03)[0]], (2.4, 1.6), 4.0, normal=out, sway=WAG))
    for q, pts in enumerate((((112.0, 2.0), (130.0, 11.0), (146.0, 21.0)), ((114.0, -7.0), (134.0, -9.0), (154.0, -11.0)), ((112.0, -15.0), (130.0, -27.0), (146.0, -40.0)))):          # three tails
        limbs.append(rib(f"Wake{k}_{q}", f"Fore{k}", [K.along(top, 0.95 + 0.016 * q)[0]] + [P(x, z) for x, z in pts], (3.0, 0.8), 5.0, normal=out, sway=WAG))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Fringe{k}_{i}", f"Fore{k}", [K.along(top, 0.05)[0], V(6.0, 6.0 * up, 13.0), V(12.0, 11.0 * up, 24.0)], (2.4, 0.8), 5.0, sway=WALK))          # a feeler
        for q, (t, pts) in enumerate(((0.14, ((9.0, -22.0), (5.0, -32.0))), (0.25, ((26.0, -24.0), (22.0, -37.0))), (0.36, ((44.0, -23.0), (50.0, -36.0))))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"Hind{k}", [K.along(low, t)[0], V(pts[0][0], 13.0 * up, pts[0][1] + 5.0), V(pts[0][0], 16.0 * up, pts[0][1]), V(pts[1][0], 12.0 * up, pts[1][1])], (3.6, 1.4), 5.0, sway=WALK))          # a digging leg
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Case{{k}}_{q}" for q in range(5)] + [f"Crest{{k}}_{q}" for q in range(5)] + [f"{w}{{k}}_{i}" for w in ("Fringe",) for i in range(2)]

K.stout_all(["Fringe#_#", "Wake#_#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "dig.", grow=[("stream", "Stride{k}_0_2", 0.7, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "wait for May.", grow=[("blade", "Stride{k}_0_1", 0.7, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "two years, in fact.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "wave the feathers.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Ephemera",
    "premise": "Two mayfly nymphs, brow to brow.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 27.5,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Mayfly nymphs (Ephemera danica)", "kept": ["two slim tapering bodies facing, ringed all the way down", "feathery gills standing in a row along each back", "six digging legs, and three long tails spread behind"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Wave the feathers. Dig. Wait for May."},
}
