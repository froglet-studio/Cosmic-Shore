"""The Latimeria: a coelacanth, a heavy old fish that rows with fins on stalks and was declared extinct a little early.

THE REAL ANIMAL (Latimeria chalumnae): known only from rocks, and gone for sixty-six million years, until one came up in a net in 1938. It hangs in caves by day. Its fins stand on fleshy stalks and move like a trotting horse's legs, though it never walks.
THE HYPERSEA'S: N = 2. In one plane, a deep body, a stiff fan of a back fin, a second fin on a stalk, and a broad tail in lobes with a small extra tail in the middle. In the other, two pairs of paddles on stalks. A coat of big scales.

PRISMS: 4 down each side (8) + 1 on the tall fan a side (2) + 1 sting = 11.
MOTION (science): the paddles trot, one and the opposite one; the big tail mostly just steers.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 112.0
FORE = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -36.0], [0, 0, -74.0], [0, 0, -LONG]], girth=(2.4, 0.9), design="core", step=2.8)

TROT = {"dir": [0, 0, 1], "amp": 6.0, "waves": 0.2, "pow": 1.3}
FAN = {"dir": [1, 0, 0], "amp": 2.6, "waves": 0.3, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 18.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the paired paddles, and the width of the body
    side = rib(f"Side{k}", None, [P(1.8, 16.4), P(1.0, 33.0), P(6.4, 31.0), P(11.4, 21.0), P(16.4, 6.0), P(18.0, -14.0), P(16.0, -36.0), P(11.6, -56.0), P(9.4, -68.0)], (2.4, 1.9), 4.2)
    flank = rib(f"Case{k}", None, [Q(1.8, 16.4), Q(1.0, 32.0), Q(6.0, 28.0), Q(9.6, 16.0), Q(11.0, -4.0), Q(9.6, -30.0), Q(5.4, -56.0), Q(1.0, -74.0)], (2.0, 1.5), 4.6)
    limbs += [side, flank]
    limbs.append(rib(f"Lamp{k}", f"Side{k}", [K.along(side, 0.24)[0]] + [P(*q) for q in loop(5.4, 22.0, 2.0, 2.4, 6)], (1.5, 1.5), 1.2))
    limbs.append(rib(f"Slit{k}", f"Side{k}", [K.along(side, 0.40)[0], P(9.0, 5.0), P(3.4, 6.4), P(0.4, 10.0)], (1.7, 1.3), 2.4))          # the edge of the great cheek plate
    for j, (r, z) in enumerate(((5.4, -6.0), (11.8, -15.0), (5.4, -26.0), (10.4, -36.0))):          # big scales
        w = 4.8
        limbs.append(rib(f"Scale{k}_{j}", "Core", [[0, 0, z - S], P(r - w, z + 0.6), P(r - 0.7 * w, z - 0.8 * w), P(r, z - 1.2 * w), P(r + 0.7 * w, z - 0.8 * w), P(r + w, z + 0.6)], (1.2, 1.0), 5.2))
    rays = []
    for j, (t, q1, q2) in enumerate(((0.50, (25.0, 6.0), (33.0, 3.0)), (0.55, (28.0, -8.0), (37.0, -14.0)), (0.59, (25.0, -18.0), (32.0, -28.0)))):          # the stiff fan on its back
        rays.append(rib(f"Ray{k}_{j}", f"Side{k}", [K.along(side, t)[0], P(*q1), P(*q2)], (2.0, 0.8), 3.0, sway=FAN))
        if j:
            membranes.append(K.web(rays[-2], rays[-1], 2))
    limbs += rays
    prisms += K.plates(rays[1], (0.74,), (0.5, 2.0, 4.6))

    def paddle(name, host, t, F, stalk, tip, wide):          # a fin on a stalk: the fleshy arm, then a leaf round the end of it
        r1, z1 = stalk
        r2, z2 = tip
        d = math.hypot(r2 - r1, z2 - z1)
        nr, nz = -(z2 - z1) / d, (r2 - r1) / d
        m = lambda f, h: F(r1 + (r2 - r1) * f + nr * h, z1 + (z2 - z1) * f + nz * h)
        arm = rib(f"{name}_0", host["name"], [K.along(host, t)[0], F(r1, z1), m(0.45, 0.0)], (3.4, 1.8), 2.8, sway=TROT)
        leaf = [rib(f"{name}_{i + 1}", f"{name}_0", [K.along(arm, 0.45)[0], m(0.10, s * wide * 0.8), m(0.55, s * wide), m(1.0, 0.0)], (1.5, 0.8), 4.0, sway=TROT) for i, s in enumerate((-1, 1))]
        limbs.extend([arm] + leaf)
        membranes.append(K.web(leaf[0], leaf[1], 3))
    paddle(f"Fin{k}", side, 0.84, P, (18.0, -51.0), (36.0, -69.0), 5.6)
    paddle(f"Oar{k}", flank, 0.42, Q, (17.0, 3.0), (39.0, -13.0), 6.4)
    paddle(f"Vane{k}", flank, 0.70, Q, (13.0, -36.0), (31.0, -53.0), 5.4)
    lobe = rib(f"Fluke{k}_0", f"Side{k}", [K.along(side, 0.98)[0], P(17.0, -74.0), P(21.0, -86.0), P(18.0, -98.0), P(7.0, -105.0)], (2.2, 1.2), 2.6, sway=FAN)          # the broad tail
    root = rib(f"Fluke{k}_1", "Core", [[0, 0, -66.0 - S], P(3.0, -78.0), P(3.4, -92.0), P(7.0, -105.0)], (1.6, 1.0), 3.0)
    knob = rib(f"Hem{k}", "Core", [[0, 0, -94.0 - S], P(4.4, -110.0), P(5.4, -118.0), P(0.4, -124.0)], (1.6, 1.0), 2.6)          # and the small extra one in the middle
    limbs += [lobe, root, knob]
    membranes.append(K.web(lobe, root, 3))
    prisms += K.plates(side, (0.48, 0.60, 0.70, 0.80), (0.5, 2.2, 5.0))
membranes += [K.web("Side0", "Side1", 2), K.web("Hem0", "Hem1", 2)]
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Lamp{k}", "Slit{k}", "Case{k}", "Fluke{k}_1"] + [f"Scale{{k}}_{j}" for j in range(4)] + ["Fin{k}_2", "Oar{k}_2", "Vane{k}_2", "Hem{k}"]
FORMS = {
    "Time": K.form(limbs, N, "sixty-six million years late, and not sorry.", grow=[("stream", "Fluke{k}_0", 0.8, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "a net is only a net once.", grow=[("blade", "Ray{k}_1", 0.8, (1.0, 0.0, -0.3), 7.0)], thorns=["Fin{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "it has been in the same cave the whole time.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "somebody has just looked in the right place.", grow=[("thread", "Oar{k}_1", 0.95, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Latimeria",
    "premise": "It was extinct. It has asked not to be told.",
    "role": "predator",
    "symmetry": N,
    "lead": 19.6,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Coelacanth (Latimeria chalumnae)", "kept": ["paddles on fleshy stalks", "a tail in three lobes, the middle one small", "a coat of big scales"],
              "changed": ["fins on both sides, because there is no up", "a sting behind the middle lobe"], "vessel": "no hull rows with paddles on stalks"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 17.0, "attack": "whip", "turn_rate": 2.6, "speed_ease": 1.4, "feel": "Hang. Trot. Be found."},
}
