"""The Kerygmachela: eight pairs of soft flaps, two spiny arms, and a tail that is one long needle.

THE REAL ANIMAL (Kerygmachela kierkegaardi): from the oldest rocks of Greenland, a cousin of everything with joints from before anybody had any. It was named for a philosopher. It did not say what it thought about that.
THE HYPERSEA'S: N = 2, seen from above. A small round face, two long front arms fringed with spines on the inner side and ending in whips, eight leaf flaps down each side (it had eleven), and one long straight tail.

PRISMS: 1 on each of the first six flaps a side (12) + 1 sting = 13.
MOTION (science): the flaps row in a wave from back to front, the arms trail wide, the needle does not bend.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 110.0
FORE = {"dir": [0, 0, 1], "amp": 3.2, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -36.0], [0, 0, -74.0], [0, 0, -LONG]], girth=(1.9, 0.9), design="core", step=2.8)

ROW = {"dir": [0.2, 1, 0], "amp": 4.6, "waves": 0.3, "pow": 1.3}
ARMS = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.4, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 24.0], [0, 0, -LONG - 50.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 12.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 10.4), P(7.0, 11.4), P(8.6, 16.0), P(6.4, 21.0), P(0.3, 22.4)], (1.9, 1.6), 1.7)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.40)[0], P(6.0, 14.4), P(3.4, 15.0), P(4.6, 18.6), P(6.8, 17.4)], (1.4, 1.2), 1.2)          # a slit of an eye
    arm = rib(f"Horn{k}", f"Face{k}", [K.along(face, 0.60)[0], P(15.0, 24.0), P(24.0, 31.0), P(32.0, 36.0), P(41.0, 38.0), P(52.0, 35.0), P(62.0, 28.0)], (5.0, 1.0), 3.0, sway=ARMS)
    side = rib(f"Side{k}", None, [P(1.8, 10.4), P(6.0, 6.0), P(7.4, -10.0), P(7.0, -40.0), P(5.4, -70.0), P(2.4, -94.0), P(0.3, -98.0)], (1.6, 1.2), 2.4)
    limbs += [face, lamp, arm, side]
    for j in range(3):          # spines on the inner side of the arm
        q = K.along(arm, 0.28 + 0.17 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        limbs.append(rib(f"Spike{k}_{j}", f"Horn{k}", [q, P(r0 - 4.4 + 1.2 * j, z0 + 9.4 - 0.8 * j)], (2.2, 0.5), 4.0, sway=ARMS))
    for j in range(8):          # the flaps, close together, each its own leaf
        u = j / 7.0
        L = 27.0 * math.sin(math.pi * (0.24 + 0.64 * u)) ** 0.8 + 3.0
        q = K.along(side, 0.07 + 0.112 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        wave = dict(ROW, phase=0.8 * j)
        limbs.append(rib(f"Petal{k}_{j}_0", f"Side{k}", [q, P(r0 + 0.36 * L, z0 + 2.8), P(r0 + 0.76 * L, z0 - 1.8), P(r0 + L, z0 - 11.0)], (1.7, 1.0), 4.2, sway=wave))
        limbs.append(rib(f"Petal{k}_{j}_1", f"Side{k}", [q, P(r0 + 0.32 * L, z0 - 6.8), P(r0 + 0.66 * L, z0 - 11.0), P(r0 + L, z0 - 11.0)], (1.2, 0.8), 6.0, sway=wave))
        membranes.append(K.web(f"Petal{k}_{j}_0", f"Petal{k}_{j}_1", 2))
        if j < 6:
            prisms += K.plates(limbs[-2], (0.60,), (0.5, 1.6, 4.2))
membranes += [K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 49.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Spike{{k}}_{j}" for j in range(3)] + [f"Petal{{k}}_{j}_1" for j in range(8)] + [f"Petal{{k}}_{j}_0" for j in (5, 6, 7)]

K.stout_all(["Side#", "Horn#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "half a billion years, and it is still leaving.", grow=[("stream", "Side{k}", 0.8, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "both arms were made for holding on.", grow=[("blade", "Horn{k}", 0.7, (1.0, 0.0, -0.3), 8.0)], thorns=["Spike{k}_2"], bare=SKIN),
    "Mass": K.form(limbs, N, "it has eaten. Nobody saw what, there was nobody yet.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a thought with eight pairs of oars.", grow=[("thread", "Side{k}", 0.9, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Kerygmachela",
    "premise": "It was named for a philosopher. It has not commented.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Kerygmachela kierkegaardi, Sirius Passet", "kept": ["a row of soft flaps down each side", "two long spiny arms that end in whips", "one long needle of a tail"],
              "changed": ["eight flaps a side, not eleven", "no up: two faces the same", "the sting is at the tip of the needle"], "vessel": "no hull rows with flaps"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Row. Reach. Hold."},
}
