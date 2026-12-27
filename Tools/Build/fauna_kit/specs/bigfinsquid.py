"""The Bigfin Squid: a small mantle under two sails of fin, and ten limbs that go straight out to the side, bend at a right angle, and hang behind for ever.

THE REAL ANIMAL (Magnapinna): seen a few dozen times, in the deepest dark, standing on nothing. Nobody has watched it eat.
THE HYPERSEA'S: N = 2, seen from above. The Squid's limbs trail in a bundle; here the elbow is the whole picture.

PRISMS: 2 on the fin and 2 on the threads a side, + 1 sting = 9.
MOTION (science): slow beats of the big fins; the threads hardly move.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 44.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -29.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

FIN = {"dir": [0.3, 1, 0], "amp": 6.0, "waves": 0.5, "pow": 1.3}
HANG = {"dir": [1, 0, 0], "amp": 2.0, "waves": 0.6, "pow": 1.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 30.0], [0, 0, -LONG - 76.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 5.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    side = rib(f"Side{k}", None, [P(2.0, 3.0), P(5.0, -3.0), P(6.4, -11.0), P(6.2, -21.0), P(4.6, -27.0)], (1.8, 1.5), 1.9)
    prow = rib(f"Prow{k}", None, [P(2.0, 3.0), P(1.6, 8.0), P(0.3, 12.0)], (1.4, 1.0), 1.6)
    limbs += [side, prow]
    lead = rib(f"Fin{k}", f"Prow{k}", [K.along(prow, 0.60)[0], P(8.0, 10.6), P(17.0, 8.4), P(25.0, 1.0), P(29.0, -9.0)], (1.6, 1.1), 2.2, sway=FIN)
    hem = rib(f"Hem{k}", f"Side{k}", [K.along(side, 0.72)[0], P(11.0, -23.6), P(20.0, -20.0), P(26.4, -14.6), P(29.0, -9.0)], (1.1, 0.8), 2.2, sway=FIN)
    limbs += [lead, hem]
    membranes.append(K.web(lead, hem, 5))
    cap = rib(f"Cap{k}", f"Side{k}", [P(4.6, -27.0), P(3.6, -29.6), P(5.6, -33.0), P(5.4, -37.6), P(3.0, -41.0), P(0.4, -42.6)], (1.6, 1.3), 1.6)          # the small head behind the mantle
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.42)[0]] + [P(*q) for q in loop(5.4, -34.8, 1.9, 2.1, 9)], (1.7, 1.6), 1.1)
    limbs += [cap, lamp]
    for j in range(5):          # out, the elbow, and down
        o = (44.0, 36.0, 28.0, 20.0, 12.0)[j]
        z = (-33.0, -36.4, -39.4, -42.0, -44.4)[j]
        low = (-96.0, -106.0, -100.0, -108.0, -98.0)[j]
        arm = rib(f"Reach{k}_{j}", f"Cap{k}", [K.along(cap, 0.44 + 0.11 * j)[0], P(o * 0.5, z + 0.6), P(o - 2.0, z), P(o, z - 2.4)], (1.7, 1.2), 2.2, sway=HANG)
        line = rib(f"Line{k}_{j}", f"Reach{k}_{j}", [P(o, z - 2.4), P(o + 0.6, z - 20.0), P(o - 1.0, (z + low) / 2 - 8.0), P(o + (1.6 if j % 2 else -1.6), low)], (1.0, 0.5), 3.2, sway=HANG)
        limbs += [arm, line]
        if j in (0, 2):
            prisms += K.plates(line, (0.16,), (0.5, 1.4, 3.8))
    prisms += K.plates(lead, (0.80, 0.94), (0.5, 1.6, 3.8))
membranes += [K.web("Side0", "Side1", 3), K.web("Cap0", "Cap1", 2), K.web("Prow0", "Prow1", 2)]
prisms.append(K.sting(tail, -LONG - 75.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Line{{k}}_{j}" for j in range(5)]

K.stout_all(["Reach#_#", "Line#_#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "one beat, and a long time later the ends of it arrive.", grow=[("stream", "Line{k}_2", 0.4, (0.5, 0.0, -1.0), 10.0)]),
    "Charge": K.form(limbs, N, "ten elbows, and all of them have noticed you.", grow=[("blade", "Side{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Fin{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a bell with sails, trailing its ropes.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "it has been standing here since before the light went.", grow=[("thread", "Reach{k}_0", 0.8, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "BigfinSquid",
    "premise": "Nobody has ever seen it do anything. It has never been seen to mind.",
    "role": "predator",
    "symmetry": N,
    "lead": 7.4,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Bigfin squid (Magnapinna)", "kept": ["limbs bent at a right angle", "threads far longer than the body", "two very big fins"],
              "changed": ["ten limbs in one plane", "no up: two faces the same", "a sting between the threads"], "vessel": "no hull drags a curtain"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Drift, and let the threads find things. Turn slowly or they cross."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
