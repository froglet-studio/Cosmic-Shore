"""The Chimaera: the ghost shark, great wings of fins, a whip for a tail, and seams on its face as if it had been sewn.

THE REAL ANIMAL (Hydrolagus colliei): older than the sharks it is related to. It flies with its front fins, and the lines on its head are its sense of electricity.
THE HYPERSEA'S: N = 2, seen from above. A blunt round head with huge eyes and stitched seams, two broad pointed wings of fins close behind it, and a body that thins away into a very long whip.

PRISMS: 3 along each great fin (6) + 3 down the flank a side (6) + 1 sting = 13.
MOTION (science): it rows with its wings, slowly, and the whip only trails.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 112.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -37.0], [0, 0, -75.0], [0, 0, -LONG]], girth=(4.0, 0.9), design="core", step=2.8)

ROW = {"dir": [0, 1, 0.4], "amp": 8.0, "waves": 0.25, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 34.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 12.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 10.4), P(9.6, 8.0), P(12.0, 14.0), P(11.0, 21.0), P(7.4, 26.6), P(3.4, 29.0), P(0.3, 29.6)], (2.2, 1.9), 1.6)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.40)[0]] + [P(*q) for q in loop(9.4, 17.0, 2.6, 3.0, 10)], (1.6, 1.6), 1.0)
    limbs += [face, lamp]
    for j in range(3):          # the seams, stitched right across the face
        q = K.along(face, 0.56 + 0.14 * j)[0]
        z1 = (17.6, 21.4, 25.0)[j]
        limbs.append(rib(f"Seam{k}_{j}", f"Face{k}", [q, P(3.6, z1 + 0.8), P(0.3, z1 - 1.4)], (1.0, 1.0), 1.4))
    side = rib(f"Side{k}", f"Face{k}", [K.along(face, 0.12)[0], P(11.4, 0.0), P(11.4, -10.0), P(8.6, -24.0), P(5.6, -40.0), P(3.6, -56.0), P(2.4, -74.0), P(1.6, -92.0), P(1.2, -100.0)], (2.1, 1.4), 2.0)          # and on into the whip
    limbs.append(side)
    for j in range(7):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (3.0, -8.0, -19.0, -30.0, -42.0, -56.0, -74.0)[j] - S, 0.90, (1.2, 1.2), 2.8))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -11.0, -LONG + 24.0, step=3.2))
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.12 * r)
    fin = rib(f"Span{k}", f"Side{k}", [K.along(side, 0.10)[0], U(24.0, 2.0), U(37.0, -7.0), U(47.0, -20.0)], (3.0, 1.2), 2.2, sway=ROW)          # a great pointed wing
    limbs.append(fin)
    ends = ((40.0, -24.0), (32.0, -27.0), (24.0, -28.0), (17.0, -27.0))
    prev = f"Span{k}"
    for j, (r, z) in enumerate(ends):
        q = K.along(side, 0.115 + 0.022 * j)[0]
        limbs.append(rib(f"Vane{k}_{j}", f"Side{k}", [q, U((K.rz(q)[0] + r) / 2 + 2.6 - 0.5 * j, (q[2] + S + z) / 2 + 3.4 - 0.6 * j), U(r, z)], (1.4, 0.8), 2.4, sway=ROW))
        membranes.append(K.web(prev, f"Vane{k}_{j}", 2))
        prev = f"Vane{k}_{j}"
    q0, q1 = K.along(side, 0.36)[0], K.along(side, 0.45)[0]          # the small second pair
    hip = rib(f"Fin{k}", f"Side{k}", [q0, P(15.0, -38.0), P(20.0, -48.0)], (2.0, 0.9), 1.9, sway=ROW)
    hem = rib(f"Hem{k}", f"Side{k}", [q1, P(11.0, -47.6), P(20.0, -48.0)], (1.3, 0.8), 1.9, sway=ROW)
    limbs += [hip, hem]
    membranes.append(K.web(f"Fin{k}", f"Hem{k}", 2))
    prisms += K.plates(fin, (0.34, 0.58, 0.80), (0.5, 1.8, 4.2)) + K.plates(side, (0.24, 0.40, 0.54), (0.5, 1.8, 4.4))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 33.6, 5.2))
SKIN = ["Ridge{k}", "Lamp{k}", "Hem{k}"] + [f"Seam{{k}}_{j}" for j in range(3)] + [f"Hoop{{k}}_{j}" for j in range(7)] + [f"Vane{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "it was here before the sharks. It can wait.", grow=[("stream", "Span{k}", 0.7, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "the seams are pulling tight.", grow=[("blade", "Span{k}", 0.7, (1.0, 0.0, -0.3), 5.0)], thorns=["Fin{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "somebody has let out the stitching.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the face has come through the dark. The tail is still in it.", grow=[("thread", "Side{k}", 0.7, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Chimaera",
    "premise": "Somebody sewed that face on. It is not saying who.",
    "role": "predator",
    "symmetry": N,
    "lead": 18.0,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ghost shark (Chimaera; Hydrolagus colliei)", "kept": ["huge pointed wings of fins close behind the head", "stitched seams across a blunt face", "a body that thins away to a whip"],
              "changed": ["no up: two faces the same", "a sting at the end of the whip"], "vessel": "no hull is stitched"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Row. Glide. Row again when you remember to."},
}
