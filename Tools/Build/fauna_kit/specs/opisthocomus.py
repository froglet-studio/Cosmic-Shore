"""The Opisthocomus: the hoatzin, a bird with a mohican and a smell, whose chicks have claws on their wings.

THE REAL ANIMAL (Opisthocomus hoazin): it eats leaves and ferments them like a cow. The chicks climb with two claws at the bend of each wing.
THE HYPERSEA'S: N = 2, seen from above. A small head under a wild fan of a crest, two hooked claws at the bend of each round wing, a wide tail with a pale band at its end.

PRISMS: 3 along each wing (6) + 2 down the flank a side (4) + 1 sting = 11.
MOTION (science): it flaps hard and gets nowhere quickly; the crest never lies down.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 66.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -22.0], [0, 0, -44.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

BEAT = {"dir": [0, 1, 0.3], "amp": 8.0, "waves": 0.2, "pow": 1.4}
CREST = {"dir": [1, 0, 0.3], "amp": 2.6, "waves": 0.4, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 19.0], [0, 0, -LONG - 40.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 14.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.6, 12.4), P(4.6, 15.0), P(5.2, 19.4), P(3.6, 23.0), P(2.4, 25.6), P(0.3, 28.6)], (1.9, 1.4), 1.6)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.42)[0]] + [P(*q) for q in loop(6.4, 19.8, 1.5, 1.6, 8)], (1.3, 1.3), 0.9)
    side = rib(f"Side{k}", None, [P(1.6, 12.4), P(4.0, 8.0), P(5.0, 2.0), P(9.4, -6.0), P(10.4, -16.0), P(7.4, -28.0), P(4.0, -38.0)], (2.1, 1.7), 1.8)
    limbs += [face, lamp, side]
    for j in range(6):          # the crest: loose plumes thrown out from the back of the head
        d = 0.62 - 0.36 * j
        r1, z1 = 4.0 + 17.0 * math.cos(d), 15.0 + (15.0 - 0.8 * j) * math.sin(d)
        limbs.append(rib(f"Plume{k}_{j}", f"Face{k}", [K.along(face, 0.34 - 0.05 * j)[0], P((4.2 + r1) / 2, (15.0 + z1) / 2 + 1.2), P(r1, z1)], (0.9, 1.7), 2.4, sway=CREST))
    for j in range(4):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (3.0, -8.0, -18.0, -29.0)[j] - S, 0.85, (1.2, 1.2), 2.6))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -10.0, -LONG + 14.0, step=3.0))
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.13 * r)
    wing = rib(f"Span{k}", f"Side{k}", [K.along(side, 0.36)[0], U(19.0, 1.0), U(30.0, 4.6), U(40.0, -1.0), U(46.0, -10.0)], (3.0, 1.4), 2.2, sway=BEAT)
    limbs.append(wing)
    for j in range(2):          # two hooked claws at the bend
        q = K.along(wing, 0.50 + 0.10 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        limbs.append(rib(f"Claw{k}_{j}", f"Span{k}", [q, U(r0 + 1.0, z0 + 5.6), U(r0 + 4.0, z0 + 9.4), U(r0 + 7.6, z0 + 8.6)], (2.0, 0.6), 1.7, sway=BEAT))
    for j in range(7):          # a short round wing
        t = 0.06 + 0.154 * j
        q = K.along(wing, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        o = j / 6.0
        limbs.append(rib(f"Vane{k}_{j}", f"Span{k}", [q, U(r0 + 0.8 + 2.4 * o, z0 - 11.0 + 1.0 * o), U(r0 + 0.4 + 5.0 * o, z0 - 20.0 + 3.0 * o)], (1.9, 1.2), 3.0, sway=BEAT))
    membranes += [K.web(f"Vane{k}_{j}", f"Vane{k}_{j + 1}", 2) for j in range(6)]
    fan = [rib(f"Fan{k}_{j}", f"Side{k}", [K.along(side, 0.98 - 0.03 * j)[0], P(2.4 + 5.0 * j, -54.0 + 0.8 * j), P(2.0 + 8.0 * j, -78.0 + 2.4 * j)], (1.7, 1.2), 2.4, sway=SWING) for j in range(3)]
    limbs += fan
    membranes += [K.web(f"Fan{k}_{j}", f"Fan{k}_{j + 1}", 2) for j in range(2)]
    prisms += K.plates(wing, (0.26, 0.50, 0.76), (0.5, 1.9, 4.2)) + K.plates(side, (0.56, 0.76), (0.5, 1.8, 4.2))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 39.6, 5.2))
SKIN = ["Ridge{k}", "Lamp{k}"] + [f"Plume{{k}}_{j}" for j in range(6)] + [f"Hoop{{k}}_{j}" for j in range(4)] + [f"Fan{{k}}_{j}" for j in range(3)] + [f"Claw{{k}}_{j}" for j in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "the smell got here a minute ago.", grow=[("stream", "Span{k}", 0.7, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "there are claws on that wing. There were always claws.", grow=[("blade", "Claw{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Fan{k}_2"], bare=SKIN),
    "Mass": K.form(limbs, N, "it has been digesting this since Tuesday.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the hair has arrived.", grow=[("thread", "Plume{k}_0", 0.7, (1.0, 0.0, 0.3), 16.0)]),
}


SPEC = {
    "species": "Opisthocomus",
    "premise": "It flies like something that has just been told it can.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 15.6,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Hoatzin (Opisthocomus hoazin)", "kept": ["a wild fan of a crest", "two claws at the bend of each wing", "a wide round tail"],
              "changed": ["no up: two faces the same", "the grown bird keeps the chick's claws", "a sting on the end of the tail"], "vessel": "no hull has hair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Flap hard, give up, hang on by the claws."},
}
