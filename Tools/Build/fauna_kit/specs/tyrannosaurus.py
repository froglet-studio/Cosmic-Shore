"""The Tyrannosaurus: a very large mouth, two very small arms, and everything else arranged to carry the mouth about.

THE REAL ANIMAL (Tyrannosaurus rex): its bite could split a leg bone. Each arm had two fingers and was as strong as it was useless-looking.
THE HYPERSEA'S: N = 2, seen from above. A long heavy box of a face set all round with teeth, a short neck, two tiny two-clawed arms, a deep body, two enormous hind limbs with three-toed feet, a thick tail held straight out.

PRISMS: 3 down the flank (6) + 2 down the thick tail a side (4) + 1 on each thigh (2) + 1 sting = 13.
MOTION (science): it strides, one great foot after the other, with the face and the tail in balance.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 128.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -43.0], [0, 0, -86.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

WALK = {"dir": [0, 0, 1], "amp": 6.5, "waves": 0.2, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 22.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 26.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 24.4), P(8.0, 20.0), P(14.0, 23.0), P(13.0, 31.0), P(8.6, 38.0), P(8.0, 48.0), P(7.0, 56.0), P(3.4, 60.6), P(0.3, 61.4)], (2.6, 2.0), 1.9)          # wide at the back, a long blunt snout
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.42)[0]] + [P(*q) for q in loop(7.6, 32.0, 1.6, 1.8, 7)], (1.3, 1.3), 1.0)
    limbs += [face, lamp]
    for j in range(6):          # teeth along the jaw
        q = K.along(face, 0.52 + 0.075 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        limbs.append(rib(f"Tooth{k}_{j}", f"Face{k}", [q, P(r0 + 2.4, z0 + 0.4), P(r0 + 3.8, z0 + 1.0 + 0.5 * j)], (1.3, 0.4), 1.4))
    side = rib(f"Side{k}", None, [P(1.8, 24.4), P(7.0, 17.0), P(10.4, 8.0), P(16.6, -6.0), P(19.4, -22.0), P(17.0, -38.0), P(11.0, -54.0), P(7.4, -70.0), P(4.6, -86.0), P(1.6, -101.0)], (2.6, 1.8), 2.1)
    limbs.append(side)
    for j in range(4):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (4.0, -20.0, -42.0, -68.0)[j] - S, 0.92, (1.4, 1.4), 3.2))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -20.0, -S - 84.0, step=4.0))
    arm = rib(f"Reach{k}", f"Side{k}", [K.along(side, 0.17)[0], P(17.0, 6.6), P(19.6, 11.0)], (1.5, 1.0), 1.7)          # the tiny arm, two claws
    limbs.append(arm)
    for i, d in enumerate((-1.2, 1.2)):
        limbs.append(rib(f"Claw{k}_{i}", f"Reach{k}", [K.along(arm, 0.96)[0], P(19.4 + d, 13.4), P(18.6 + 1.6 * d, 15.8)], (0.9, 0.4), 1.4))
    thigh = rib(f"Dome{k}", f"Side{k}", [K.along(side, 0.30)[0], P(26.0, -12.0), P(37.0, -12.0), P(44.0, -17.0)], (2.4, 1.8), 2.2, sway=WALK)          # the great hind limb: two edges, wide at the hip
    ham = rib(f"Ham{k}", f"Side{k}", [K.along(side, 0.50)[0], P(26.0, -38.0), P(38.0, -33.0), P(46.0, -21.0)], (2.4, 1.8), 2.2, sway=WALK)
    membranes.append(K.web(f"Dome{k}", f"Ham{k}", 2))
    shin = rib(f"Stride{k}", f"Dome{k}", [K.along(thigh, 0.97)[0], P(46.6, -9.0), P(44.0, 0.0)], (3.4, 2.6), 2.1, sway=WALK, normal=[1.0, 0.0, 0.0])          # and forward to the foot
    limbs += [thigh, ham, shin]
    for i in range(3):          # three long spread toes, two edges each
        ang = 1.62 + 0.62 * (i - 1)
        L = (15.0, 18.0, 15.0)[i]
        E = lambda u, e: P(44.0 + L * u * math.cos(ang) - e * math.sin(ang), 0.0 + L * u * math.sin(ang) + e * math.cos(ang))
        for e in (1, -1):
            limbs.append(rib(f"Toe{k}_{i}_{(1 - e) // 2}", f"Stride{k}", [K.along(shin, 0.97)[0], E(0.25, 1.5 * e), E(0.7, 1.4 * e), E(1.0, 0.0)], (1.1, 0.5), 2.0, sway=WALK))
        membranes.append(K.web(f"Toe{k}_{i}_0", f"Toe{k}_{i}_1", 2))
    prisms += K.plates(side, (0.27, 0.37, 0.52), (0.5, 2.2, 5.0)) + K.plates(side, (0.66, 0.80), (0.5, 1.9, 4.4)) + K.plates(thigh, (0.34,), (0.5, 2.4, 5.0))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 21.6, 5.0))
SKIN = ["Ridge{k}", "Lamp{k}", "Reach{k}", "Ham{k}"] + [f"Tooth{{k}}_{j}" for j in range(6)] + [f"Hoop{{k}}_{j}" for j in range(4)] + [f"Claw{{k}}_{i}" for i in range(2)] + [f"Toe{{k}}_{i}_{e}" for i in range(3) for e in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "you can hear it from here. That is on purpose.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "the arms are waving. Do not look at the arms.", grow=[("blade", "Stride{k}", 0.6, (1.0, 0.0, -0.3), 7.0)], thorns=["Dome{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "four tons of appetite and one pair of mittens.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "one more step and it is behind you as well.", grow=[("thread", "Stride{k}", 0.8, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Tyrannosaurus",
    "premise": "It has heard every joke about the arms. It has eaten most of the people who told them.",
    "role": "predator",
    "symmetry": N,
    "lead": 36.6,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Tyrannosaurus rex", "kept": ["a huge blunt face set with teeth", "two tiny two-clawed arms", "great hind limbs with three-toed feet"],
              "changed": ["no up: two faces the same", "a sting on the end of the tail"], "vessel": "no hull is mostly mouth"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 42.0, "attack": "whip", "turn_rate": 2.6, "speed_ease": 1.4, "feel": "One foot. The other foot. Now."},
}
