"""The Theraphosa: the goliath birdeater, a spider the size of a dinner plate, all of it hairy.

THE REAL ANIMAL (Theraphosa blondi): the heaviest spider there is. It hisses by rubbing its legs together and kicks barbed hairs off its own back.
THE HYPERSEA'S: N = 2, seen from above. Eight thick legs of one width from end to end, two feelers nearly as thick, a big round abdomen in fur, two fangs folded in front.

PRISMS: 3 round the abdomen a side (6) + 1 on each of the three back legs a side (6) + 1 sting = 13.
MOTION (science): four legs move while four wait. Nothing hurries.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 82.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -24.0], [0, 0, -49.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

WALK = lambda j: {"dir": [0, 0, 1], "amp": 4.5, "waves": 0.2, "pow": 1.4, "phase": 3.14 * (j % 2)}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 12.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 20.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    brow = rib(f"Brow{k}", None, [P(1.8, 18.4), P(6.6, 17.6), P(8.4, 13.0), P(9.6, 9.0)], (2.0, 1.9), 1.7)
    face = rib(f"Face{k}", f"Brow{k}", [K.along(brow, 0.98)[0], P(12.0, 4.0), P(12.6, 0.0), P(12.0, -7.0), P(6.0, -13.0), P(1.0, -15.0)], (2.4, 2.0), 1.9)          # the front shield, seen from above
    fang = rib(f"Fang{k}", f"Brow{k}", [K.along(brow, 0.42)[0], P(7.4, 22.6), P(5.6, 27.0), P(2.4, 29.0)], (4.2, 0.7), 1.7)
    limbs += [face, brow, fang]
    limbs.append(rib(f"Lamp{k}", f"Brow{k}", [K.along(brow, 0.12)[0]] + [P(*q) for q in loop(2.4, 13.6, 1.1, 1.2, 7)], (1.0, 1.0), 0.9))
    for j in range(3):          # lines pressed into the shield
        d = 0.9 - 0.8 * j
        limbs.append(rib(f"Line{k}_{j}", "Core", [[0, 0, -4.0 - S], P(4.6 * math.cos(d), -4.0 + 4.6 * math.sin(d)), P(8.8 * math.cos(d), -4.0 + 8.8 * math.sin(d))], (0.7, 0.5), 2.0))
    side = rib(f"Side{k}", "Core", [[0, 0, -15.0 - S], P(6.0, -18.0), P(15.0, -24.0), P(19.0, -35.0), P(17.6, -47.0), P(10.6, -56.0), P(0.3, -60.0)], (2.4, 2.0), 2.0)
    limbs.append(side)
    for j in range(5):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (-22.0, -29.0, -37.0, -45.0, -53.0)[j] - S, 0.70, (1.3, 1.3), 2.8))
    for j in range(6):          # fur
        q = K.along(side, 0.32 + 0.12 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        d = 0.15 - 0.28 * j
        limbs.append(rib(f"Fur{k}_{j}", f"Side{k}", [q, P(r0 + 6.4 * math.cos(d), z0 + 6.4 * math.sin(d) - 1.4)], (0.9, 0.3), 3.4))
    legs = (((14.0, 19.0), (20.0, 33.0), (31.0, 34.6), (40.0, 27.0)), ((23.0, 10.0), (36.0, 17.0), (48.0, 12.0), (57.0, 2.0)), ((24.0, -5.0), (38.0, -9.0), (50.0, -19.0), (57.0, -31.0)), ((22.0, -16.0), (32.0, -34.0), (40.0, -52.0), (43.0, -70.0)))
    for j, pts in enumerate(legs):          # one width from end to end, a pad on the foot
        name = f"Stride{k}_{j}"
        leg = rib(name, f"Face{k}", [K.along(face, (0.06, 0.22, 0.42, 0.60)[j])[0], *(P(*p) for p in pts)], (4.4, 2.8), 2.4, sway=WALK(j))
        limbs.append(leg)
        if j:
            prisms += K.plates(leg, ((0, 0.28, 0.42, 0.42)[j],), (0.6, 2.0, 4.6))
        for i in range(2):          # hairs
            q = K.along(leg, 0.50 + 0.25 * i)[0]
            r0, z0 = K.rz(q)[0], q[2] + S
            s = 1 if j < 2 else -1
            limbs.append(rib(f"Hair{k}_{j}_{i}", name, [q, P(r0 + 1.4, z0 + s * 4.4)], (0.7, 0.3), 3.4, sway=WALK(j)))
    prisms += K.plates(side, (0.34, 0.50, 0.66), (0.5, 2.0, 4.4))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2), K.web("Brow0", "Brow1", 2)]
prisms.append(K.sting(tail, -LONG - 11.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Hoop{{k}}_{j}" for j in range(5)] + [f"Fur{{k}}_{j}" for j in range(6)] + [f"Line{{k}}_{j}" for j in range(3)] + [f"Hair{{k}}_{j}_{i}" for j in range(4) for i in range(2)]

K.stout_all(["Stride#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "each foot is asked before it is moved.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "it has kicked its hairs at you. You will notice shortly.", grow=[("blade", "Fang{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Lamp{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "somebody's dinner plate has got up.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "the legs are here. The rest is only the size you feared.", grow=[("thread", "Stride{k}_1", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Theraphosa",
    "premise": "It has never eaten a bird that it can remember. The name was somebody else's idea.",
    "role": "predator",
    "symmetry": N,
    "lead": 20.6,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Goliath birdeater (Theraphosa blondi)", "kept": ["eight thick legs of one width from end to end", "a big round furred abdomen", "two folded fangs in front"],
              "changed": ["no up: two faces the same", "the spinnerets are a sting"], "vessel": "no hull has fur"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Four feet, then the other four."},
}
