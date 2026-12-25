"""The Earwig: a narrow banded body, two short square wing cases, beaded feelers, and a pair of curved pincers behind that nearly close in a ring.

THE REAL ANIMAL (Forficula auricularia): it squeezes flat into any crack, and the mother sits on her eggs all winter, cleaning them one by one.
THE HYPERSEA'S: N = 2, seen from above.

PRISMS: 1 on the case, 2 on the bands, 1 on the pincer = 4 a side, + 1 sting = 9.
MOTION (science): a quick scuttle; the pincers open as it stops.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 38.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def leg(name, parent, share, joints, a, wide=0.8, hook=1.8, lift=0.12, **own):
    """An insect's limb: one closed thin outline out along `joints` (r, z) and back, with two hooks at the foot."""
    q = K.rz(K.along(parent, share)[0])
    line = [q] + joints
    left, right = [], []
    for i in range(1, len(line)):
        (r0, z0), (r1, z1) = line[i - 1], line[min(i + 1, len(line) - 1)]
        d = math.hypot(r1 - r0, z1 - z0) or 1.0
        w = wide * (1.0 - 0.6 * i / (len(line) - 1))
        left.append((line[i][0] - (z1 - z0) / d * w, line[i][1] + (r1 - r0) / d * w))
        right.append((line[i][0] + (z1 - z0) / d * w, line[i][1] - (r1 - r0) / d * w))
    U = lambda p: K.lifted(p[0], a, p[1], lift * p[0])
    limb = rib(name, parent["name"], [K.along(parent, share)[0]] + [U(p) for p in left + right[::-1]] + [K.along(parent, min(1.0, share + 0.05))[0]], (1.0, 0.8), 1.9, **own)
    (r0, z0), (r1, z1) = line[-2], line[-1]
    d = math.hypot(r1 - r0, z1 - z0)
    ur, uz = (r1 - r0) / d, (z1 - z0) / d
    at = min((K.along(limb, s / 100)[0] for s in range(101)), key=lambda p: math.dist(p, U(line[-1])))
    tip = K.rz(at)
    foot = rib(name + "Hook", name, [at, U((r1 + ur * hook - uz * 1.1, z1 + uz * hook + ur * 1.1)), U((r1 + ur * 0.4, z1 + uz * 0.4)), U((r1 + ur * hook + uz * 1.1, z1 + uz * hook - ur * 1.1))], (0.6, 0.4), 1.6, **own)
    return [limb, foot]


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -13.0], [0, 0, -26.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)

NIP = {"dir": [1, 0, 0], "amp": 1.6, "waves": 0.2, "pow": 1.2}
FEEL = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.8, "pow": 1.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 18.6]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Face{k}", None, [P(0.3, -1.8), P(0.3, 6.6), P(2.0, 6.0), P(3.4, 3.4), P(3.7, 0.4), P(2.9, -2.2), P(0.4, -3.2)], (1.2, 1.0), 1.4)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.68)[0]] + [P(*q) for q in loop(2.7, 1.6, 0.7, 1.2, 7)], (1.2, 1.2), 0.8)
    feel = rib(f"Feel{k}", f"Face{k}", [K.along(face, 0.50)[0], P(6.6, 7.0), P(11.0, 9.8), P(16.4, 11.6), P(22.4, 12.2)], (1.0, 0.6), 1.4, sway=FEEL)
    limbs += [face, lamp, feel]
    for j in range(5):          # beads
        q = K.along(feel, 0.26 + 0.15 * j)[0]
        r, z = K.rz(q)
        limbs.append(rib(f"Bead{k}_{j}", f"Feel{k}", [q] + [P(*w) for w in loop(r, z, 0.8, 0.8, 6)], (0.7, 0.7), 1.2, sway=FEEL))
    neck = rib(f"Neck{k}", "Core", [P(0.4, -3.8), P(2.8, -4.0), P(4.0, -5.4), P(4.0, -8.2), P(2.8, -9.6), P(0.4, -9.8)], (1.2, 1.0), 1.6)
    case = rib(f"Case{k}", "Core", [P(0.5, -10.2), P(3.8, -10.0), P(5.4, -11.6), P(5.6, -16.0), P(5.2, -18.8), P(0.5, -18.4)], (1.3, 1.0), 1.7)
    limbs += [neck, case]
    for j in range(6):
        z, r = -20.4 - 3.0 * j, (4.6, 5.0, 5.2, 5.1, 4.7, 4.0)[j]
        limbs.append(rib(f"Band{k}_{j}", "Core", [P(0.4, z + 0.6), P(r * 0.7, z + 0.6), P(r, z - 0.3), P(r + 0.2, z - 1.6), P(r * 0.7, z - 1.4), P(0.4, z - 1.4)], (1.1, 0.9), 2.0))
    limbs += leg(f"Fore{k}", neck, 0.52, [(8.4, -4.0), (12.0, 0.6), (15.0, 3.0)], a, sway=FORE)
    limbs += leg(f"Mid{k}", case, 0.42, [(9.6, -12.0), (14.4, -12.6), (18.0, -15.0)], a, sway=HIND)
    limbs += leg(f"Hind{k}", case, 0.62, [(9.6, -17.4), (13.6, -22.8), (17.2, -28.0)], a, sway=FORE)
    nip = rib(f"Nip{k}", "Core", [P(0.6, -LONG + 0.2), P(3.6, -LONG - 1.0), P(6.4, -LONG - 5.6), P(6.8, -LONG - 11.0), P(4.8, -LONG - 16.4), P(1.0, -LONG - 19.4), P(3.6, -LONG - 15.4), P(4.8, -LONG - 10.6), P(4.2, -LONG - 6.2), P(1.6, -LONG - 2.6)], (1.3, 1.0), 1.7, sway=NIP)
    tooth = rib(f"Tooth{k}", f"Nip{k}", [K.along(nip, 0.80)[0], P(2.6, -LONG - 7.4), P(3.8, -LONG - 9.0)], (1.0, 0.7), 1.4, sway=NIP)
    limbs += [nip, tooth]
    prisms += K.plates(case, (0.50,), (0.5, 1.5, 3.2)) + K.plates(K.find(limbs, f"Band{k}_1"), (0.50,), (0.5, 1.5, 3.0)) + K.plates(K.find(limbs, f"Band{k}_4"), (0.50,), (0.5, 1.5, 3.0)) + K.plates(nip, (0.32,), (0.5, 1.5, 3.4))
membranes += [K.web("Face0", "Face1", 4), K.web("Neck0", "Neck1", 3), K.web("Case0", "Case1", 3)]
prisms.append(K.sting(tail, -LONG - 19.0, 4.6))
SKIN = ["Face{k}", "Lamp{k}", "Feel{k}", "Neck{k}", "Case{k}", "Nip{k}", "Tooth{k}"] + [f"Band{{k}}_{j}" for j in range(6)] + [f"Bead{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "you lifted the stone, and it had already gone under the next.", grow=[("stream", "Nip{k}", 0.3, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "the ring behind it opens.", grow=[("blade", "Case{k}", 0.55, (1.0, 0.0, -0.3), 7.0)], thorns=["Nip{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a mother in a crack in the ground, and forty eggs, all clean.", grow=[("prop", "Band{k}_3", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "two beaded feelers out of a crack, and then the crack is empty.", grow=[("thread", "Feel{k}", 0.6, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Earwig",
    "premise": "A narrow banded body, two short square wing cases, beaded feelers, and a pair of curved pincers behind that nearly close in a ring.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 13.0,
    "sway_hz": 1.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Common earwig (Forficula auricularia)", "kept": ["the ring of pincers", "short square wing cases", "beaded feelers"],
              "changed": ["no up: two faces the same", "a sting between the pincers"], "vessel": "no hull carries its claws behind"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 28.0, "mouth_reach": 12.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.4, "feel": "A quick low scuttle, dead stops, and the end that bites is the one you are chasing."},
}
