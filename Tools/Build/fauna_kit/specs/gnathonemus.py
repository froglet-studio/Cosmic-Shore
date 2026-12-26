"""The Gnathonemus: an elephantnose fish, which feels its way about in the dark by humming.

THE REAL ANIMAL (Gnathonemus petersii): it lives in brown rivers at night and does not look for things. It hums a small electric field and feels what bends it. The long soft finger on its chin does the reading. For its size it has a larger brain than you, and it spends most of its energy on it.
THE HYPERSEA'S: N = 2. In one plane, a slim deep leaf of a body, one long bending finger in front, one fin above and one below set far back like the feathers of an arrow, a stalk as thin as a twig and a deeply forked tail. In the other, how narrow it is, and two small paddles.

PRISMS: 3 on each edge of the body (6) + 1 on each far fin (2) + 1 on each lobe of the tail (2) + 1 sting = 11.
MOTION (science): hum. Tap. Hum. That is a worm.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 150.0
FORE = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -26.0], [0, 0, -108.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

TAP = {"dir": [1, 0, 0], "amp": 7.0, "waves": 0.3, "pow": 1.4}
FAN = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 18.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: how thin it is
    limbs.append(rib(f"Finger{k}", None, [P(1.0, 16.4), P(1.0, 28.0), P(1.2, 40.0), P(1.0, 52.0), P(0.3, 60.0)], (2.2, 1.6), 2.6, sway=dict(TAP, phase=3.14159 * k)))          # the finger on its chin
    edge = rib(f"Side{k}", None, [P(1.8, 16.4), P(3.0, 29.0), P(8.0, 27.0), P(14.0, 18.0), P(18.6, 4.0), P(20.0, -14.0), P(18.0, -38.0), P(12.0, -62.0), P(4.0, -82.0), P(2.4, -98.0)], (2.8, 1.6), 3.4)
    limbs.append(edge)
    prisms += K.plates(edge, (0.32, 0.45, 0.58), (0.5, 2.0, 4.8))
    limbs.append(rib(f"Lamp{k}", f"Side{k}", [K.along(edge, 0.15)[0]] + [P(*q) for q in loop(9.0, 15.0, 1.8, 2.0, 8)], (1.6, 1.6), 1.3))
    rays = []
    for j, (t, r, z) in enumerate(((0.52, 40.0, -44.0), (0.61, 33.0, -58.0), (0.70, 25.0, -70.0), (0.77, 18.0, -80.0))):          # one fin above and one below, far back
        rays.append(rib(f"Ray{k}_{j}", f"Side{k}", [K.along(edge, t)[0], P(r, z)], (2.0, 0.6), 3.4, sway=dict(FAN, phase=0.6 * j)))
    limbs += rays
    prisms += K.plates(rays[0], (0.5,), (0.5, 1.7, 4.0))
    membranes += [K.web(rays[j], rays[j + 1], 2) for j in range(3)]
    lobe = [rib(f"Fan{k}_{j}", f"Side{k}", [K.along(edge, 0.985)[0], P(r1, z1), P(r, z)], (2.2, 0.5), 3.4, sway=FAN) for j, (r1, z1, r, z) in enumerate(((14.0, -108.0, 28.0, -128.0), (7.0, -108.0, 14.0, -116.0)))]
    limbs += lobe
    prisms += K.plates(lobe[0], (0.55,), (0.5, 1.7, 4.0))
    membranes.append(K.web(lobe[0], lobe[1], 2))
    flank = rib(f"Case{k}", None, [Q(1.8, 16.4), Q(6.4, 10.0), Q(8.0, -8.0), Q(6.4, -40.0), Q(1.6, -92.0)], (2.0, 1.4), 4.4)
    limbs.append(flank)
    palm = [rib(f"Palm{k}_{j}", f"Case{k}", [K.along(flank, 0.14)[0], Q(r, z)], (1.8, 0.6), 3.4, sway=FAN) for j, (r, z) in enumerate(((27.0, -4.0), (22.0, -16.0)))]
    limbs += palm
    membranes.append(K.web(palm[0], palm[1], 2))
membranes += [K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Case{k}", "Lamp{k}", "Palm{k}_0", "Palm{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "tap.", grow=[("stream", "Fan{k}_0", 0.95, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "it already knew you were there. You bent the hum.", grow=[("blade", "Ray{k}_0", 0.95, (1.0, 0.0, -0.3), 8.0)], thorns=["Fan{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "for its size, a larger brain than yours.", grow=[("prop", "Side{k}", 0.45, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "one finger, and everything it needs to know.", grow=[("thread", "Ray{k}_1", 0.95, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Gnathonemus",
    "premise": "It feels its way about in the dark by humming.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 42.4,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Elephantnose fish (Gnathonemus petersii)", "kept": ["one long bending finger on the chin", "one fin above and one below, set far back", "a stalk as thin as a twig and a deeply forked tail"],
              "changed": ["the finger points straight ahead, because there is no down", "a sting behind the fork"], "vessel": "no hull hums to see"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Hum. Tap. Hum. A worm."},
}
