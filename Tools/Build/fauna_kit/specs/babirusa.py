"""The Babirusa: a pig whose top teeth have grown up through its own nose and are on their way back to see it.

THE REAL ANIMAL (Babyrousa celebensis): a nearly hairless pig on slim legs, from the wet forests of Sulawesi. The upper tusks of the male never go down. They turn round in the jaw, come out through the skin of the snout and curl back over the face towards the eyes. If one is never broken or worn, it can grow until it meets the skull. Nobody has settled what they are for. They are not much use in a fight.
THE HYPERSEA'S: N = 2. In one plane, a long low wedge of a head, and out of the top of the snout a tall tusk that curls right round to the brow, with a shorter blade from the jaw in front of it; then a round smooth back. In the other, a barrel, four slim legs on points, and two small ears.

PRISMS: 3 down each edge of the back (6) + 1 on each leg (4) + 1 sting = 11.
MOTION (science): a trot on points, and a toss of the head that solves nothing.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 114.0
FORE = {"dir": [0, 0, 1], "amp": 3.8, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -30.0], [0, 0, -56.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

TOSS = {"dir": [1, 0, 0], "amp": 3.0, "waves": 0.2, "pow": 1.2}
TROT = {"dir": [0, 0, 1], "amp": 9.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 25.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the barrel, the legs and the ears
    face = rib(f"Face{k}", None, [P(1.8, 23.4), P(12.6, 20.0), P(10.8, 28.0), P(7.0, 36.0), P(5.0, 47.0), P(4.4, 53.0), P(6.2, 56.0), P(5.6, 58.4), P(0.4, 58.8)], (2.4, 1.6), 2.4)
    limbs.append(face)
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.40)[0]] + [P(*q) for q in loop(6.2, 29.0, 1.5, 1.7, 8)], (1.5, 1.5), 1.2))
    great = rib(f"Tusk{k}_0", f"Face{k}", [K.along(face, 0.66)[0], P(13.0, 48.6), P(22.0, 46.0), P(28.0, 38.0), P(27.6, 28.6), P(22.4, 24.6), P(18.4, 28.0)], (3.6, 0.3), 2.4, sway=TOSS)          # up through the snout, round, and back to the brow
    less = rib(f"Tusk{k}_1", f"Face{k}", [K.along(face, 0.74)[0], P(10.0, 53.4), P(15.0, 54.4), P(19.6, 52.4)], (2.8, 0.3), 2.6, sway=TOSS)          # the blade from the jaw
    limbs += [great, less]
    side = rib(f"Side{k}", f"Face{k}", [K.along(face, 0.17)[0], P(14.0, 13.0), P(16.4, 2.0), P(16.0, -16.0), P(17.4, -34.0), P(16.6, -48.0), P(11.0, -58.0), P(3.0, -63.0)], (2.4, 1.5), 3.2)
    limbs.append(side)
    prisms += K.plates(side, (0.24, 0.48, 0.72), (0.5, 2.0, 4.8))
    flank = rib(f"Case{k}", None, [Q(1.8, 23.4), Q(8.0, 18.0), Q(10.0, 4.0), Q(15.0, -14.0), Q(15.4, -36.0), Q(11.0, -54.0), Q(2.4, -62.0)], (2.1, 1.6), 3.6)
    limbs.append(flank)
    ear = [rib(f"Ear{k}_{i}", f"Case{k}", [K.along(flank, 0.09 + 0.05 * i)[0], Q(13.0, 21.0 - 5.0 * i), Q(17.0, 13.0)], (1.4, 0.7), 2.8) for i in range(2)]
    limbs += ear
    membranes.append(K.web(ear[0], ear[1], 2))
    for name, t, pts, ph in (("Fore", 0.36, ((26.0, -9.0), (38.0, -8.0), (51.0, -10.0), (55.0, -9.0)), 0.0), ("Hind", 0.70, ((28.0, -42.0), (38.0, -50.0), (51.0, -47.0), (55.0, -46.0)), 3.1)):
        front = rib(f"{name}{k}", f"Case{k}", [K.along(flank, t)[0]] + [Q(*q) for q in pts], (2.6, 1.3), 2.8, sway=dict(TROT, phase=ph + 3.1 * k))
        back = rib(f"{name}Pillar{k}", f"Case{k}", [K.along(flank, t + 0.14)[0], Q(pts[0][0], pts[0][1] - 9.0), Q(pts[1][0], pts[1][1] - 4.0), Q(pts[2][0] - 2.0, pts[2][1] - 2.4)], (1.8, 1.0), 3.4, sway=dict(TROT, phase=ph + 3.1 * k))
        limbs += [front, back]
        membranes.append(K.web(front, back, 2))
        prisms += K.plates(front, (0.40,), (0.5, 1.8, 4.2))
membranes += [K.web("Side0", "Side1", 3), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "ForePillar{k}", "HindPillar{k}", "Ear{k}_0", "Ear{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "it has trotted off. The tusks are still arriving.", grow=[("stream", "Tusk{k}_0", 0.7, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "they are not much use in a fight. Do not test it.", grow=[("blade", "Tusk{k}_1", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Tusk{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "smooth, round, and quite sure of itself.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "they have reached the brow. They are still growing.", grow=[("thread", "Tusk{k}_0", 0.6, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Babirusa",
    "premise": "Its top teeth went up through its own nose. They are on their way back.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 34.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sulawesi babirusa (Babyrousa celebensis)", "kept": ["upper tusks that curl from the snout round to the brow", "a smooth round pig on slim legs", "a shorter blade from the jaw"],
              "changed": ["tusks on both sides, because there is no up", "a sting behind the tail"], "vessel": "no hull grows towards its own face"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 2.6, "speed_ease": 1.4, "feel": "Trot. Toss. Reconsider."},
}
