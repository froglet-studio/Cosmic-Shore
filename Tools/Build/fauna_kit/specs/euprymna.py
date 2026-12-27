"""The Euprymna: a bobtail squid, a small round pudding with ears that wears the moon.

THE REAL ANIMAL (Euprymna scolopes): it is the size of a thumb and hunts at night in water so shallow that the moon would give it a shadow. So it keeps glowing bacteria in its belly, and shines downwards, exactly as bright as the moon is that night, and has no shadow. At dawn it throws most of them out, buries itself in the sand, pulls the last grains over its own eyes with two arms, and grows more.
THE HYPERSEA'S: N = 2. A short round body like a pudding, two round fins on it like ears, a wide face with two enormous eyes, and eight short curling arms in a bunch.

PRISMS: 2 on each fin (4) + 2 on each side of the body (4) + 1 behind each eye (2) + 1 sting = 11.
MOTION (science): the ears flap. It hovers. There is no shadow.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 98.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -66.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

FLAP = {"dir": [0, 1, 0], "amp": 11.0, "waves": 0.2, "pow": 1.1}
CURL = {"dir": [0, 1, 0], "amp": 5.0, "waves": 0.6, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 34.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.10 * r)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 32.4), P(10.0, 31.0), P(20.0, 24.0), P(24.0, 14.0), P(21.0, 4.0), P(17.0, -2.0)], (3.0, 2.6), 3.4)          # a wide face
    limbs.append(face)
    e = K.along(face, 0.62)[0]
    eye = rib(f"Lamp{k}", f"Face{k}", [e] + [P(17.0 + 8.4 * math.cos(q * math.pi / 5), 14.0 + 8.4 * math.sin(q * math.pi / 5)) for q in range(11)], (2.8, 2.8), 2.8)          # an enormous eye
    lens = rib(f"Lens{k}", f"Lamp{k}", [K.along(eye, 0.12)[0]] + [P(17.0 + 3.6 * math.cos(q * math.pi / 4), 14.0 + 3.6 * math.sin(q * math.pi / 4)) for q in range(9)], (2.4, 2.4), 2.0)
    limbs += [eye, lens]
    membranes.append(K.web(eye, lens, 2))
    prisms += K.plates(face, (0.86,), (0.5, 1.9, 4.0))
    side = rib(f"Side{k}", f"Face{k}", [K.along(face, 0.97)[0], P(25.0, -8.0), P(30.0, -22.0), P(29.0, -38.0), P(20.0, -53.0), P(0.8, -61.0)], (3.0, 2.4), 3.8)          # a pudding
    limbs.append(side)
    prisms += K.plates(side, (0.22, 0.72), (0.5, 2.1, 4.8))
    ear = rib(f"Fin{k}", f"Side{k}", [K.along(side, 0.30)[0], U(40.0, -8.0), U(54.0, -11.0), U(62.0, -24.0), U(58.0, -40.0), U(44.0, -46.0)], (2.8, 1.8), 4.0, sway=FLAP)          # and a round ear on it
    hem = rib(f"FinHem{k}", f"Side{k}", [K.along(side, 0.42)[0], U(33.0, -26.0), U(34.0, -32.0), U(35.0, -38.0), U(38.0, -43.0), U(43.0, -46.0)], (1.8, 1.4), 4.0, sway=FLAP)
    limbs += [ear, hem]
    membranes.append(K.web(ear, hem, 2))
    prisms += K.plates(ear, (0.44, 0.70), (0.5, 1.9, 4.6))
    for i, (r1, r2, r3, h) in enumerate(((3.4, 6.0, 5.0, 4.0), (8.0, 15.0, 14.0, 2.0), (13.0, 24.0, 25.0, -2.0), (18.0, 32.0, 37.0, -4.0))):          # eight short arms
        top = 62.0 - 3.4 * i
        pts = [P(1.8, 32.4) if i == 0 else K.along(face, 0.12 + 0.09 * i)[0]]
        for r, z in ((r1, 38.0), (r2, 48.0), (r2 + 1.0, 56.0), (r3, top)):
            pts.append([r * math.cos(a) - h * math.sin(a), r * math.sin(a) + h * math.cos(a), z - S])
        limbs.append(rib(f"Curl{k}_{i}", f"Face{k}" if i else None, pts, (5.6, 1.4), 2.8, sway=dict(CURL, phase=0.8 * i)))
    limbs.append(rib(f"Case{k}", None, [Q(1.8, 32.4), Q(12.0, 20.0), Q(14.0, 2.0), Q(20.0, -20.0), Q(17.0, -42.0), Q(0.8, -61.0)], (2.0, 1.6), 6.0))
membranes += [K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = ["Lamp{k}", "Lens{k}", "FinHem{k}", "Case{k}"]
FORMS = {
    "Time": K.form(limbs, N, "there is no shadow. That is how you will not know.", grow=[("stream", "Fin{k}", 0.9, (0.5, 0.0, -1.0), 10.0)]),
    "Charge": K.form(limbs, N, "the moon is lower than it should be, and it is coming this way.", grow=[("blade", "Curl{k}_3", 0.95, (1.0, 0.0, -0.3), 5.0)], thorns=["Fin{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a pudding, with ears.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "exactly as bright as the moon, tonight.", grow=[("thread", "Curl{k}_2", 0.95, (1.0, 0.0, 0.3), 12.0)]),
}


SPEC = {
    "species": "Euprymna",
    "premise": "A small round pudding with ears that wears the moon.",
    "role": "predator",
    "symmetry": N,
    "lead": 28.6,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Hawaiian bobtail squid (Euprymna scolopes)", "kept": ["a short round body with two round fins like ears", "two enormous eyes", "eight short arms in a bunch"],
              "changed": ["no top and no underside, because there is no up", "a sting behind the pudding"], "vessel": "no hull is a pudding"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 2.6, "speed_ease": 1.4, "feel": "The ears flap. It hovers. No shadow."},
}
