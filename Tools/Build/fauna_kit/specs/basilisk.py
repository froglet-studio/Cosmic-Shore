"""The Basilisk: a lizard with three sails that runs across water, on the grounds that nobody told it not to.

THE REAL ANIMAL (Basiliscus plumifrons): the plumed basilisk of the Central American rivers. Startled, it drops off its branch and runs over the river on its back legs. Fringes on the long toes open against the water, slap down, and are gone before it notices.
THE HYPERSEA'S: N = 2. In one plane, three sails in a row, a tall lobe on the head, a high one on the back and a long low one down the tail, each on fine rays, and then a whip of a tail. In the other, two great bent running legs with long fringed toes, and two small arms held out.

PRISMS: 2 along the back sail a side (4) + 1 on the head sail a side (2) + 1 on the tail sail a side (2) + 1 on each thigh (2) + 1 sting = 11.
MOTION (science): the legs run turn about and quickly; the sails lean the other way.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 104.0
FORE = {"dir": [0, 0, 1], "amp": 3.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -30.0], [0, 0, -66.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

RUN = {"dir": [0, 0, 1], "amp": 9.0, "waves": 0.3, "pow": 1.2}
LEAN = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 30.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 14.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the legs, the arms, the width of the body
    face = rib(f"Face{k}", None, [P(1.8, 12.4), P(5.6, 13.0), P(6.4, 20.0), P(4.4, 28.0), P(0.3, 35.0)], (2.1, 1.4), 2.4)
    side = rib(f"Side{k}", None, [P(1.8, 12.4), P(4.6, 6.0), P(6.6, -6.0), P(7.6, -20.0), P(6.4, -36.0), P(4.4, -52.0), P(3.0, -70.0), P(1.8, -88.0), P(0.8, -104.0)], (2.3, 1.2), 3.0)
    limbs += [face, side]
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.52)[0]] + [P(*q) for q in loop(4.4, 20.6, 1.4, 1.6, 8)], (1.4, 1.4), 1.2))
    sails = (("Crest", face, "Face", ((0.42, 13.0, 15.0), (0.24, 20.0, 6.0), (0.08, 19.0, -3.0))),
             ("Sail", side, "Side", ((0.13, 18.0, -4.0), (0.19, 25.0, -12.0), (0.25, 28.0, -21.0), (0.32, 25.0, -31.0), (0.38, 17.0, -39.0))),
             ("Keel", side, "Side", ((0.48, 13.0, -53.0), (0.57, 16.0, -64.0), (0.66, 14.0, -75.0), (0.76, 8.0, -85.0))))
    for name, on, par, rays in sails:          # three sails, each on its own rays, with a gap between
        rr = [rib(f"{name}{k}_{j}", f"{par}{k}", [K.along(on, t)[0], P(r, z)], (1.9, 0.7), 4.0, sway=dict(LEAN, phase=0.5 * j)) for j, (t, r, z) in enumerate(rays)]
        limbs += rr
        for j in range(len(rr) - 1):
            membranes.append(K.web(rr[j], rr[j + 1], 3))
        if name == "Sail":
            prisms += K.plates(rr[1], (0.74,), (0.5, 1.9, 4.4)) + K.plates(rr[3], (0.74,), (0.5, 1.9, 4.4))
        else:
            prisms += K.plates(rr[1], (0.72,), (0.5, 1.8, 4.0))
    flank = rib(f"Case{k}", None, [Q(1.8, 12.4), Q(5.4, 2.0), Q(7.0, -14.0), Q(6.6, -32.0), Q(3.4, -48.0), Q(1.6, -70.0)], (1.9, 1.3), 4.0)
    limbs.append(flank)
    arm = rib(f"Arm{k}", f"Case{k}", [K.along(flank, 0.12)[0], Q(14.0, -4.0), Q(18.0, 6.0)], (1.8, 0.9), 2.8, sway=dict(RUN, phase=3.1 * k + 1.5))
    limbs.append(arm)
    limbs += [rib(f"Finger{k}_{i}", f"Arm{k}", [K.along(arm, 0.97)[0], Q(18.0 + d, 13.0 - 0.3 * abs(d))], (1.1, 0.4), 3.0, sway=dict(RUN, phase=3.1 * k + 1.5)) for i, d in enumerate((-3.0, 4.0))]
    leg = rib(f"Stride{k}", f"Case{k}", [K.along(flank, 0.66)[0], Q(18.0, -26.0), Q(30.0, -22.0), Q(33.0, -32.0), Q(34.0, -45.0)], (3.0, 1.2), 2.8, sway=dict(RUN, phase=3.1 * k))
    limbs.append(leg)
    toes = [rib(f"Toe{k}_{i}", f"Stride{k}", [K.along(leg, 0.98)[0], Q(35.0 + d * 0.6, -54.0), Q(35.0 + d, -72.0 + 0.8 * abs(d))], (1.7, 0.5), 3.0, sway=dict(RUN, phase=3.1 * k)) for i, d in enumerate((-9.0, 1.0, 11.0))]
    limbs += toes
    prisms += K.plates(leg, (0.24,), (0.5, 1.9, 4.2))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 29.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "Finger{k}_0", "Finger{k}_1", "Toe{k}_0", "Toe{k}_2", "Crest{k}_2", "Keel{k}_3", "Crest{k}_0", "Keel{k}_0", "Sail{k}_0", "Sail{k}_4", "Arm{k}", "Toe{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "it is already on the other side.", grow=[("stream", "Stride{k}", 0.9, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "the back sail is a row of pins.", grow=[("blade", "Sail{k}_2", 0.9, (1.0, 0.0, -0.3), 7.0)], thorns=["Sail{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "it has stopped running. The water has not noticed yet.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the tail is still on the first bank.", grow=[("thread", "Side{k}", 0.95, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Basilisk",
    "premise": "It runs on water. Nobody told it not to.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 24.0,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Plumed basilisk (Basiliscus plumifrons)", "kept": ["three sails: head, back and tail", "long back legs with fringed toes", "a whip of a tail"],
              "changed": ["sails on both sides, because there is no up", "a sting at the end of the whip"], "vessel": "no hull runs on its toes"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Sit. Startle. Run over the river."},
}
