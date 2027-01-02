"""The Macrosiphum: two aphids, head to head.

THE REAL ANIMAL (Macrosiphum rosae): she has no use for a father, and her daughters are born alive, already pregnant. One in April could be millions by August if nothing ate them, and so everything does. She taps a stem and lets the pressure feed her, and what she can't use comes out as syrup, which ants will herd her for. The two pipes on her back put out an alarm.
THE HYPERSEA'S: N = 2. Two pear-shaped bodies facing, small heads at the heart, a beak folded under each, long feelers swept right back over the body, two pipes standing up behind, and six legs like bent wires.

PRISMS: 4 round the belly of each (8) + 1 at the tail of each (2) + 1 sting = 11.
MOTION (science): tap. Drink. Another daughter.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(3.0, 3.6), P(8.0, 6.6), P(15.0, 7.0), P(23.0, 11.0), P(36.0, 16.0), P(51.0, 17.0), P(65.0, 12.0), P(76.0, 2.0), P(83.0, -9.0), P(90.0, -13.0)], (2.6, 2.0), 5.0)          # a small head, a pear of a back, the point of a tail
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, -6.0), P(11.0, -9.0), P(19.0, -12.0), P(30.0, -21.0), P(44.0, -29.0), P(58.0, -31.0), P(71.0, -27.0), P(81.0, -19.0), K.along(top, 0.985)[0]], (2.6, 2.0), 5.0)          # a chin, a round belly
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.34, 0.47, 0.60, 0.73), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.88,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.08)[0]] + [P(9.0 - 1.8 * math.cos(q * 2 * math.pi / 6), 0.6 + 1.8 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    for q, (t, u) in enumerate(((0.36, 0.38), (0.50, 0.53), (0.64, 0.69))):          # the folds of the body
        p, e = K.along(top, t)[0], K.along(low, u)[0]
        mid = [(x + y) / 2 for x, y in zip(p, e)]
        limbs.append(rib(f"Case{k}_{q}", f"Fore{k}", [p, [m + d for m, d in zip(mid, P(5.0, 0.0))], e], (1.8, 1.4), 6.0, normal=out))
    limbs.append(rib(f"Barb{k}", f"Hind{k}", [K.along(low, 0.05)[0], P(7.0, -13.0), P(17.0, -20.0)], (3.0, 1.0), 4.0, normal=out))          # the beak, folded under
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Fringe{k}_{i}", f"Fore{k}", [K.along(top, 0.07)[0], V(5.0, 7.0 * up, 14.0), V(13.0, 15.0 * up, 24.0), V(28.0, 24.0 * up, 30.0), V(46.0, 32.0 * up, 30.0)], (2.4, 0.8), 6.0, sway=WALK))          # a feeler, right back over the body
        pipe = rib(f"Crest{k}_{i}", f"Fore{k}", [K.along(top, 0.66)[0], V(70.0, 8.0 * up, 17.0), V(80.0, 12.0 * up, 24.0), V(91.0, 16.0 * up, 30.0)], (3.0, 2.2), 5.0)          # a pipe
        side = rib(f"Prop{k}_{i}", f"Fore{k}", [K.along(top, 0.72)[0], V(74.0, 8.0 * up, 13.6), V(83.6, 12.0 * up, 20.8), V(93.6, 16.0 * up, 27.4), V(91.4, 16.0 * up, 29.6)], (2.4, 1.6), 5.0)
        limbs += [pipe, side]
        membranes.append(K.web(pipe, side, 2))
        for q, (t, pts) in enumerate(((0.20, ((10.0, -28.0), (4.6, -52.0))), (0.38, ((38.0, -44.0), (30.0, -70.0))), (0.56, ((72.0, -48.0), (76.0, -78.0))))):
            leg = rib(f"Stride{k}_{i}_{q}", f"Hind{k}", [K.along(low, t)[0], V(pts[0][0], 17.0 * up, pts[0][1] + 12.0), V(pts[0][0], 22.0 * up, pts[0][1]), V(pts[1][0] + 5.0, 20.0 * up, pts[1][1] + 12.0), V(pts[1][0], 19.0 * up, pts[1][1])], (2.8, 1.2), 6.0, sway=WALK)          # a leg like a bent wire
            limbs.append(leg)
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Case{{k}}_{q}" for q in range(3)] + [f"{w}{{k}}_{i}" for w in ("Fringe",) for i in range(2)]

K.stout_all(["Stride#_#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "sound the alarm.", grow=[("stream", "Crest{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "another daughter.", grow=[("blade", "Stride{k}_0_2", 0.8, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1_2"], bare=SKIN),
    "Mass": K.form(limbs, N, "full of syrup.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "tap. drink.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Macrosiphum",
    "premise": "Two aphids, head to head, pipes up.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 31.5,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Rose aphids (Macrosiphum rosae)", "kept": ["two pear-shaped bodies facing, small heads touching", "long feelers swept back over the body, two pipes standing up behind", "six legs like bent wires"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Tap. Drink. Another daughter."},
}
