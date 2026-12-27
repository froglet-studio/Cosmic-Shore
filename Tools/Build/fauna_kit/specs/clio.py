"""The Clio: a sea butterfly, which is a snail that gave up the ground, unrolled its shell and flies.

THE REAL ANIMAL (Clio pyramidata): a snail the size of a fingernail. Its foot has become two wings and its shell a clear straight pyramid, thin as a soap film, with ridges down it. It rows through the open sea. When it is frightened it folds its wings and falls.
THE HYPERSEA'S: N = 2. In one plane, a long clear cone of a shell, flared at the mouth, spined at the shoulders, ribbed across like a tower and drawn out to a needle. In the other, two broad round wings with a notch in the edge, and the shell's narrow side.

PRISMS: 3 down each edge of the shell (6) + 2 on each wing (4) + 1 sting = 11.
MOTION (science): the wings row in a figure of eight; the shell swings under them like a bell.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 104.0
FORE = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -30.0], [0, 0, -64.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

ROW = {"dir": [0, 1, 0], "amp": 12.0, "waves": 0.4, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 22.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 12.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the wings
    brow = rib(f"Face{k}", None, [P(1.8, 10.4), P(4.4, 14.0), P(5.6, 20.0), P(2.6, 24.0), P(0.3, 25.0)], (2.0, 1.4), 2.2)          # a small round head
    limbs.append(brow)
    limbs.append(rib(f"Horn{k}", f"Face{k}", [K.along(brow, 0.50)[0], P(9.0, 25.0), P(11.0, 29.0)], (1.6, 0.4), 2.2))          # two feelers
    lip = rib(f"Lip{k}", "Core", [[0, 0, -2.0 - S], P(7.0, -8.0), P(16.0, -15.0), P(29.0, -20.0)], (2.4, 1.2), 2.6)          # the flared mouth and its shoulder spine
    limbs.append(lip)
    edge = rib(f"Side{k}", f"Lip{k}", [K.along(lip, 0.98)[0], P(19.0, -27.0), P(16.0, -44.0), P(10.6, -66.0), P(5.0, -88.0), P(0.9, -103.0)], (2.8, 1.6), 3.0)
    limbs.append(edge)
    keel = rib(f"Keel{k}", "Core", [[0, 0, -10.0 - S], P(5.0, -26.0), P(5.6, -46.0), P(3.8, -68.0), P(1.6, -90.0)], (1.4, 1.1), 4.0)          # a ridge down the face of it
    limbs.append(keel)
    prisms += K.plates(edge, (0.16, 0.38, 0.60), (0.5, 2.1, 4.8))
    narrow = rib(f"Case{k}", None, [Q(1.8, 10.4), Q(4.6, 2.0), Q(8.0, -12.0), Q(8.6, -30.0), Q(5.0, -64.0), Q(1.0, -100.0)], (1.8, 1.3), 4.0)
    limbs.append(narrow)
    lead = rib(f"Fore{k}", f"Case{k}", [K.along(narrow, 0.06)[0], Q(14.0, 3.0), Q(28.0, 6.0), Q(42.0, 4.0), Q(52.0, -4.0)], (2.4, 1.1), 2.8, sway=ROW)          # the wings: broad, round, with a notch
    trail = rib(f"Fan{k}", f"Case{k}", [K.along(narrow, 0.18)[0], Q(18.0, -21.0), Q(32.0, -28.0), Q(45.0, -27.0), Q(51.0, -19.0), Q(46.0, -13.0), Q(52.0, -4.0)], (2.0, 1.0), 2.8, sway=ROW)
    limbs += [lead, trail]
    membranes.append(K.web(lead, trail, 4))
    for j, (t, e) in enumerate(((0.34, (24.0, -24.0)), (0.62, (37.0, -28.0)))):
        limbs.append(rib(f"Ray{k}_{j}", f"Fore{k}", [K.along(lead, t)[0], Q(*e)], (1.1, 0.8), 4.0, sway=ROW))
    prisms += K.plates(lead, (0.44, 0.72), (0.5, 2.0, 4.6))
for j, (t0, t1) in enumerate(((0.10, 0.06), (0.24, 0.20), (0.38, 0.35), (0.52, 0.50), (0.66, 0.65), (0.80, 0.80))):          # growth lines across the shell, each a shallow bow
    for k, a in enumerate(K.angles(N)):
        e = next(l for l in limbs if l["name"] == f"Side{k}")
        q = K.along(e, t0)[0]
        limbs.append(rib(f"Band{k}_{j}", f"Side{k}", [q, K.polar(K.rz(q)[0] * 0.5, a, q[2] - 2.6), [0, 0, q[2] - 3.4]], (1.2, 0.9), 3.4))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2), K.web("Lip0", "Lip1", 2)]
prisms.append(K.sting(tail, -LONG - 21.6, 5.0))
SKIN = ["Case{k}", "Keel{k}", "Horn{k}", "Ray{k}_0", "Ray{k}_1", "Fan{k}"] + [f"Band{{k}}_{j}" for j in range(6)]
FORMS = {
    "Time": K.form(limbs, N, "the shell is still falling. The wings have gone.", grow=[("stream", "Fore{k}", 0.95, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "the shoulders of the shell are for you.", grow=[("blade", "Lip{k}", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "somebody has put something in the shell.", grow=[("prop", "Side{k}", 0.3, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the point of it is still on the sea floor.", grow=[("thread", "Fore{k}", 0.95, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Clio",
    "premise": "It is a snail. It unrolled the shell and it flies.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 17.4,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sea butterfly (Clio pyramidata)", "kept": ["two broad notched wings made from a foot", "a clear straight cone of a shell with growth lines", "spines at the shell's shoulders"],
              "changed": ["the cone hangs behind, not below", "a sting at the needle's point"], "vessel": "no hull is a snail that flies"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 2.8, "speed_ease": 1.4, "feel": "Row. Swing. Fold and fall."},
}
