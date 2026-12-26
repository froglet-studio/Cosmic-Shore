"""The Notonecta: a backswimmer, a small boat that has turned over and prefers it.

THE REAL ANIMAL (Notonecta glauca): a bug the length of a fingernail that lives its whole life upside down under the skin of the pond. Its back is a keel. Its hind legs are oars, longer than the rest of it and fringed with hairs that open on the pull and fold on the return. It carries its air with it in a silver film. It bites, and people remember.
THE HYPERSEA'S: N = 2. In one plane, two enormous fringed oars held out like a rower's, a blunt head with two great eyes, a wedge of a body and four short legs for holding on. In the other, the keel.

PRISMS: 2 on each oar (4) + 1 on each wing case (2) + 1 on each edge of the keel, twice (4) + 1 sting = 11.
MOTION (science): one long pull, and a glide it has not earned.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 96.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -30.0], [0, 0, -44.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

ROW = {"dir": [0, 0, 1], "amp": 15.0, "waves": 0.15, "pow": 1.2}
GRIP = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 12.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the keel
    face = rib(f"Face{k}", None, [P(1.8, 10.4), P(13.0, 9.0), P(15.6, 14.0), P(13.0, 20.0), P(7.0, 24.0), P(0.3, 25.6)], (2.2, 1.5), 2.2)
    limbs.append(face)
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.52)[0]] + [P(*q) for q in loop(11.6, 14.6, 2.8, 3.8, 11)], (1.8, 1.8), 1.3))          # the great eyes
    side = rib(f"Side{k}", f"Face{k}", [K.along(face, 0.34)[0], P(17.6, 2.0), P(18.6, -12.0), P(17.0, -30.0), P(12.0, -48.0), P(5.0, -60.0), P(0.6, -64.0)], (2.4, 1.5), 3.2)
    seam = rib(f"Seam{k}", f"Side{k}", [K.along(side, 0.16)[0], P(9.0, -12.0), P(4.0, -24.0), P(1.6, -40.0), P(0.8, -58.0)], (1.4, 0.9), 3.6)          # where the wing cases cross
    limbs += [side, seam]
    membranes.append(K.web(side, seam, 2))
    prisms += K.plates(side, (0.50,), (0.5, 2.0, 4.8))
    oar = rib(f"Oar{k}", f"Side{k}", [K.along(side, 0.34)[0], P(36.0, -4.0), P(54.0, 0.0), P(72.0, -10.0), P(88.0, -26.0), P(98.0, -44.0)], (2.4, 0.8), 3.2, sway=ROW)
    limbs.append(oar)
    prisms += K.plates(oar, (0.30, 0.56), (0.5, 2.0, 4.8))
    for j in range(9):          # the fringe that opens on the pull: hairs, not a skin
        q = K.along(oar, 0.50 + 0.058 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        limbs.append(rib(f"Hair{k}_{j}", f"Oar{k}", [q, P(r0 - 7.0, z0 - 11.0)], (1.1, 0.3), 6.0, sway=ROW))
    for j, (t, pts) in enumerate(((0.08, ((26.0, 11.0), (32.0, 21.0), (28.0, 27.0))), (0.22, ((30.0, 0.0), (39.0, 9.0), (38.0, 17.0))))):          # four short legs for holding on
        limbs.append(rib(f"Grip{k}_{j}", f"Side{k}", [K.along(side, t)[0]] + [P(*q) for q in pts], (1.9, 0.5), 3.0, sway=dict(GRIP, phase=1.5 * j)))
    keel = rib(f"Case{k}", None, [Q(1.8, 10.4), Q(8.0, 4.0), Q(12.0, -12.0), Q(11.0, -32.0), Q(6.0, -50.0), Q(0.8, -62.0)], (2.0, 1.5), 3.6)
    limbs.append(keel)
    prisms += K.plates(keel, (0.40, 0.66), (0.5, 1.8, 4.4))
membranes += [K.web("Face0", "Face1", 3), K.web("Case0", "Case1", 3)]
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = ["Lamp{k}", "Seam{k}", "Grip{k}_0", "Grip{k}_1"] + [f"Hair{{k}}_{j}" for j in range(9)]
FORMS = {
    "Time": K.form(limbs, N, "one pull was enough for the whole afternoon.", grow=[("stream", "Oar{k}", 0.95, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "people remember.", grow=[("blade", "Grip{k}_0", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Grip{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "it brought its own air.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the oars are out. The boat is still upside down.", grow=[("thread", "Oar{k}", 0.95, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "Notonecta",
    "premise": "A small boat that turned over and prefers it. Two oars. One very good bite.",
    "role": "predator",
    "symmetry": N,
    "lead": 15.2,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Common backswimmer (Notonecta glauca)", "kept": ["two enormous fringed oars", "a wedge of a body with great eyes", "a keel for a back"],
              "changed": ["a keel above and below, because there is no upside down", "a sting behind the wedge"], "vessel": "no hull rows itself"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 3.4, "speed_ease": 1.4, "feel": "Pull. Glide. Wait under the skin of it."},
}
