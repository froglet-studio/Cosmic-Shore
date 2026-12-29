"""The Glyptodon: a mammal the size of a car, and shaped like one.

THE REAL ANIMAL (Glyptodon clavipes and its cousin Doedicurus): a dome of a thousand bone rosettes that did not bend anywhere, a bone cap on the head to close the front door, and a tail in rings of spikes. People may have sheltered under the empty ones.
THE HYPERSEA'S: N = 2, seen from above. A near-round dome laid out in rosettes with a scalloped edge, a small capped face, four short clawed feet, and a ringed tail with a spiked club.

PRISMS: 4 round the edge of the dome a side (8) + 1 on each side of the club (2) + 1 sting = 11.
MOTION (science): the dome does not move. Everything that moves is under it, except the tail, which should be watched.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 134.0
FORE = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -45.0], [0, 0, -90.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

WALK = {"dir": [0, 0, 1], "amp": 3.5, "waves": 0.2, "pow": 1.3}
CLUB = {"dir": [1, 0, 0], "amp": 3.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 18.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 16.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    side = rib(f"Side{k}", None, [P(1.8, 14.4), P(14.0, 13.0), P(26.0, 4.0), P(34.0, -12.0), P(36.0, -30.0), P(31.0, -50.0), P(19.0, -65.0), P(6.4, -70.0)], (2.8, 2.6), 2.1)          # the dome
    face = rib(f"Face{k}", None, [P(1.8, 14.4), P(8.0, 15.6), P(9.6, 22.0), P(8.0, 30.0), P(5.6, 36.0), P(0.3, 38.0)], (2.2, 1.8), 1.7)
    cap = rib(f"Mark{k}", f"Face{k}", [K.along(face, 0.42)[0], P(5.4, 27.0), P(3.0, 31.0), P(0.3, 31.6)], (1.3, 1.1), 1.6)          # the bone cap
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.62)[0]] + [P(*q) for q in loop(5.6, 31.6, 0.9, 1.1, 7)], (1.0, 1.0), 0.8)
    limbs += [side, face, cap, lamp]
    for j, (r, z, w) in enumerate(((8.4, 2.0, 5.6), (8.6, -13.0, 6.0), (8.8, -28.4, 6.2), (8.6, -43.6, 6.0), (22.0, -5.4, 5.6), (24.0, -20.6, 6.0), (23.6, -36.0, 5.8), (19.6, -50.4, 5.0))):          # rosettes
        limbs.append(rib(f"Scale{k}_{j}", "Core", [[0, 0, z - S]] + [P(*q) for q in loop(r, z, w, w * 1.08, 6)], (1.6, 1.6), 3.0))
    for j in range(6):          # the scalloped edge
        t = 0.17 + 0.137 * j
        q0, q1 = K.along(side, t)[0], K.along(side, t + 0.112)[0]
        rm, zm = (K.rz(q0)[0] + K.rz(q1)[0]) / 2, (q0[2] + q1[2]) / 2 + S
        ang = math.atan2(zm + 28.0, rm * 1.1)
        limbs.append(rib(f"Hem{k}_{j}", f"Side{k}", [q0, P(rm + 5.6 * math.cos(ang), zm + 5.6 * math.sin(ang)), q1], (1.6, 1.4), 2.8))
    limbs.append(K.hoop(f"Hoop{k}_0", side, a, -28.0 - S, 0.80, (1.5, 1.5), 3.4))
    stem = rib(f"Fluke{k}", f"Side{k}", [K.along(side, 0.985)[0], P(7.0, -78.0), P(5.4, -90.0), P(6.4, -100.0), P(10.4, -108.0), P(10.0, -116.0), P(4.0, -121.0), P(0.4, -121.6)], (2.4, 1.8), 2.0, sway=CLUB)
    limbs.append(stem)
    for j in range(2):          # rings round the tail
        z = -78.0 - 9.0 * j
        w = (6.8, 5.6)[j]
        limbs.append(rib(f"Bar{k}_{j}", "Core", [[0, 0, z - S], P(w * 0.5, z - 0.6), P(w, z)], (1.5, 1.3), 2.6))
    for j, (t, r, z) in enumerate(((0.58, 16.4, -103.0), (0.74, 16.6, -116.6))):          # spikes on the club
        limbs.append(rib(f"Spike{k}_{j}", f"Fluke{k}", [K.along(stem, t)[0], P(r, z)], (2.4, 0.5), 1.8, sway=CLUB))
    for j, (t, r1, z1, r2, z2) in enumerate(((0.24, 34.0, 8.0, 37.0, 16.0), (0.76, 36.0, -56.0, 40.0, -62.0))):
        paw = rib(f"Reach{k}_{j}", f"Side{k}", [K.along(side, t)[0], P(r1, z1), P(r2, z2)], (5.0, 3.6), 2.2, sway=WALK)
        limbs.append(paw)
        s = 1 if j == 0 else -1
        for i, d in enumerate((-2.0, 2.4)):
            limbs.append(rib(f"Toe{k}_{j}_{i}", f"Reach{k}_{j}", [K.along(paw, 0.98)[0], P(r2 + d, z2 + s * 5.4)], (2.2, 0.7), 2.4, sway=WALK))
    prisms += K.plates(side, (0.30, 0.45, 0.60, 0.75), (0.5, 2.1, 4.8)) + K.plates(stem, (0.24,), (0.5, 1.9, 4.2))
membranes += [K.web("Side0", "Side1", 2), K.web("Fluke0", "Fluke1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 17.6, 5.0))
SKIN = ["Lamp{k}", "Mark{k}"] + [f"Scale{{k}}_{j}" for j in range(8)] + [f"Hem{{k}}_{j}" for j in range(6)] + [f"Bar{{k}}_{j}" for j in range(2)] + [f"Toe{{k}}_{j}_{i}" for j in range(2) for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "still parked where it was parked.", grow=[("stream", "Fluke{k}", 0.6, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "it has no quarrel with you. The far end of it might.", grow=[("blade", "Side{k}", 0.5, (1.0, 0.0, -0.3), 7.0)], thorns=["Spike{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "the same car, with the family in it.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "people used to live in the empty ones.", grow=[("thread", "Side{k}", 0.6, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Glyptodon",
    "premise": "It brought its own ceiling.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 22.4,
    "sway_hz": 0.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Glyptodon clavipes, with the club of Doedicurus", "kept": ["a dome laid out in bone rosettes", "a small capped face", "a ringed tail with a spiked club"],
              "changed": ["no up: two faces the same", "the sting comes out of the club"], "vessel": "no hull is a dome"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 10.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 1.6, "speed_ease": 1.4, "feel": "Shut the door. Swing the back."},
}
