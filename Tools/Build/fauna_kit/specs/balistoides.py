"""The Balistoides: a clown triggerfish, painted by someone who could not agree with themselves, and locked.

THE REAL ANIMAL (Balistoides conspicillum): half of it is large white spots on black, the other half is not, and the mouth is a yellow ring full of teeth that go through crab shell. It swims by rippling the fin above and the fin below, and uses its tail only for leaving. At night it backs into a hole, stands up its first spine and locks it with the second. Nothing can pull it out.
THE HYPERSEA'S: N = 2. In one plane, a deep diamond of a body with a long cone of a face, a small ringed mouth, great round spots along the lower half, two tall rippling fins set far back and a spine standing locked in front of each. In the other, how narrow it is.

PRISMS: 2 on each edge of the body (4) + 1 on each spine (2) + 2 along each rippling fin (4) + 1 sting = 11.
MOTION (science): it ripples. It ripples. It has your finger.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 148.0
FORE = {"dir": [0, 0, 1], "amp": 3.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -30.0], [0, 0, -94.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

RIP = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.8, "pow": 1.0}
FAN = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 34.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: how thin it is
    face = rib(f"Face{k}", None, [P(1.8, 32.4), P(12.0, 38.0), P(22.0, 38.0), P(14.0, 53.0), P(6.6, 67.0), P(6.0, 73.0), P(0.6, 74.0)], (2.8, 2.2), 3.0)          # a long cone, and a small mouth
    limbs.append(face)
    edge = rib(f"Side{k}", None, [P(1.8, 32.4), P(12.0, 36.0), P(22.0, 36.0), P(33.0, 17.0), P(37.0, -4.0), P(27.0, -26.0), P(13.0, -46.0), P(7.0, -58.0), P(7.0, -66.0)], (2.8, 1.8), 3.4)
    limbs.append(edge)
    prisms += K.plates(edge, (0.36, 0.50), (0.5, 2.1, 5.0))
    limbs.append(rib(f"Ring{k}", f"Face{k}", [K.along(face, 0.74)[0]] + [P(*q) for q in ((10.0, 68.0), (10.0, 73.0), (6.0, 76.6), (0.6, 77.0))], (2.0, 2.0), 2.6))          # the lips
    limbs.append(rib(f"Lamp{k}", f"Side{k}", [K.along(edge, 0.16)[0]] + [P(*q) for q in loop(16.0, 27.0, 4.0, 4.0, 12)], (2.4, 2.4), 1.6))
    for j, (r, z, w) in enumerate(((24.0, 11.0, 5.0), (25.0, -5.0, 5.0), (18.0, -20.0, 4.4), (11.0, 4.0, 5.0), (10.0, -12.0, 4.6))):          # the spots
        c = K.along(edge, 0.30 + 0.09 * j)[0] if j < 3 else K.along(core, 0.16 + 0.10 * (j - 3))[0]
        limbs.append(rib(f"Spot{k}_{j}", f"Side{k}" if j < 3 else "Core", [c] + [P(*q) for q in loop(r, z, w, w, 12)], (1.8, 1.8), 1.9))
    spine = rib(f"Lock{k}", f"Side{k}", [K.along(edge, 0.33)[0], P(43.0, 13.0), P(56.0, 6.0)], (3.6, 0.6), 3.4)          # stood up, and locked
    limbs.append(spine)
    prisms += K.plates(spine, (0.42,), (0.5, 1.7, 4.0))
    pin = rib(f"Pin{k}", f"Side{k}", [K.along(edge, 0.41)[0], P(46.0, -3.0)], (2.6, 0.6), 3.4)
    limbs.append(pin)
    membranes.append(K.web(f"Lock{k}", f"Pin{k}", 2))
    rays = []
    for j, (t, r, z) in enumerate(((0.55, 58.0, -22.0), (0.63, 55.0, -36.0), (0.71, 47.0, -49.0), (0.79, 34.0, -58.0))):          # the fin that does the swimming
        ray = rib(f"Ray{k}_{j}", f"Side{k}", [K.along(edge, t)[0], P(r, z)], (2.0, 0.7), 3.6, sway=dict(RIP, phase=0.9 * j))
        limbs.append(ray); rays.append(ray)
        if j in (0, 2):
            prisms += K.plates(ray, (0.46,), (0.5, 1.7, 4.0))
    for j in range(3):
        membranes.append(K.web(rays[j], rays[j + 1], 2))
    fan = [rib(f"Fan{k}_{j}", f"Side{k}", [K.along(edge, 0.985)[0], P(r, z)], (2.0, 0.8), 3.6, sway=FAN) for j, (r, z) in enumerate(((22.0, -96.0), (9.0, -92.0)))]
    limbs += fan
    membranes.append(K.web(fan[0], fan[1], 2))
    flank = rib(f"Case{k}", None, [Q(1.8, 32.4), Q(8.0, 20.0), Q(10.0, -4.0), Q(6.0, -32.0), Q(1.6, -62.0)], (2.0, 1.4), 4.4)
    limbs.append(flank)
    palm = [rib(f"Palm{k}_{j}", f"Case{k}", [K.along(flank, 0.32)[0], Q(r, z)], (1.8, 0.6), 3.6, sway=FAN) for j, (r, z) in enumerate(((27.0, 8.0), (26.0, -8.0)))]
    limbs += palm
    membranes.append(K.web(palm[0], palm[1], 2))
membranes += [K.web("Fan0_1", "Fan1_1", 2)]
membranes.append(K.web(f"Case0", f"Case1", 4, every=2.6))
membranes.append(K.web(f"Face0", f"Face1", 4, every=2.6))
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Case{k}", "Ring{k}", "Lamp{k}", "Palm{k}_0", "Palm{k}_1"] + [f"Spot{{k}}_{j}" for j in range(5)]

K.stout_all(["Side#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "ripple.", grow=[("stream", "Ray{k}_1", 0.95, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "the first spine is up, and the second has locked it.", grow=[("blade", "Lock{k}", 0.95, (1.0, 0.0, -0.3), 8.0)], thorns=["Ray{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "half of it is spots. The other half was not told.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the tail is only for leaving.", grow=[("thread", "Ray{k}_0", 0.95, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Balistoides",
    "premise": "Painted by someone who could not agree with themselves, and locked.",
    "role": "predator",
    "symmetry": N,
    "lead": 43.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Clown triggerfish (Balistoides conspicillum)", "kept": ["a deep diamond with a long cone of a face and a ringed mouth", "great round spots", "tall rippling fins set far back, and a locked spine before each"],
              "changed": ["it is locked above and below, because there is no up", "a sting behind the tail"], "vessel": "no hull locks itself in"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Ripple. Ripple. It has your finger."},
}
