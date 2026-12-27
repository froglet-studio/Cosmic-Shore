"""The Bathypterois: the tripod fish, standing on the bottom of the sea on three stilts and waiting.

THE REAL ANIMAL (Bathypterois grallator): a small fish with fin rays a metre long. It stands on two of them and its tail, faces the current, and feels for its food with its other fins held up like feelers.
THE HYPERSEA'S: N = 2, seen from above. A slim fish; two hugely long stilts swept out and back from the belly and one more from the tail; a spray of long feelers thrown forward.

PRISMS: 4 down the flank a side (8) + 2 on each stilt (4) + 1 sting = 13.
MOTION (science): it does not swim, it leans. The feelers do the looking.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 70.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -24.0], [0, 0, -47.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

STILT = {"dir": [1, 0, 0.4], "amp": 3.0, "waves": 0.2, "pow": 1.5}
FEEL = {"dir": [1, 0, 0.5], "amp": 6.0, "waves": 0.7, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 36.0], [0, 0, -LONG - 74.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 12.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 10.4), P(6.6, 9.0), P(7.4, 14.0), P(5.6, 19.6), P(2.6, 23.0), P(0.3, 23.6)], (2.0, 1.7), 1.6)
    jaw = rib(f"Jaw{k}", f"Face{k}", [K.along(face, 0.90)[0], P(3.4, 19.0), P(2.6, 14.6)], (1.1, 0.8), 1.6)          # a wide mouth
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.52)[0]] + [P(*q) for q in loop(4.8, 16.4, 0.9, 0.9, 7)], (1.0, 1.0), 0.8)          # tiny eyes
    side = rib(f"Side{k}", None, [P(1.8, 10.4), P(6.8, 4.0), P(7.6, -6.0), P(6.8, -18.0), P(5.2, -30.0), P(3.2, -42.0), P(2.4, -50.0), P(1.6, -56.0)], (2.1, 1.7), 1.9)
    limbs += [face, jaw, lamp, side]
    for j in range(6):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (2.0, -8.0, -18.0, -28.0, -38.0, -48.0)[j] - S, 0.95, (1.2, 1.2), 2.6))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -12.0, -LONG + 1.0, step=3.0))
    stilt = rib(f"Stilt{k}", f"Side{k}", [K.along(side, 0.40)[0], P(17.0, -22.0), P(30.0, -34.0), P(42.0, -54.0), P(50.0, -80.0), P(55.0, -112.0)], (2.6, 1.0), 2.4, sway=STILT)          # and on, and on
    pad = rib(f"Pad{k}", f"Stilt{k}", [K.along(stilt, 0.985)[0], P(58.6, -114.0), P(57.0, -119.0), P(53.0, -118.0), P(54.4, -112.6)], (1.8, 1.6), 1.6, sway=STILT)
    limbs += [stilt, pad]
    for j in range(6):          # the spray of feelers, up and forward
        d = 0.95 - 0.21 * j
        l = 34.0 + 1.5 * j
        q = K.along(side, 0.10 + 0.012 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        limbs.append(rib(f"Feeler{k}_{j}", f"Side{k}", [q, P(r0 + 0.52 * l * math.cos(d - 0.16), z0 + 0.52 * l * math.sin(d - 0.16)), P(r0 + l * math.cos(d), z0 + l * math.sin(d) - 2.0)], (1.1, 0.5), 2.8, sway=FEEL))
    for n, (t, u, r1, z1) in enumerate(((0.62, 0.74, 15.0, -44.0),)):          # one small back fin a side
        q0, q1 = K.along(side, t)[0], K.along(side, u)[0]
        fin = rib(f"Fin{k}", f"Side{k}", [q0, P((K.rz(q0)[0] + r1) / 2 + 1.0, (q0[2] + S + z1) / 2 + 1.6), P(r1, z1)], (1.6, 0.8), 1.8)
        back = rib(f"Hem{k}", f"Side{k}", [q1, P((K.rz(q1)[0] + r1) / 2, (q1[2] + S + z1) / 2 - 0.6), P(r1, z1)], (1.2, 0.8), 1.8)
        limbs += [fin, back]
        membranes.append(K.web(f"Fin{k}", f"Hem{k}", 2))
    fan = [rib(f"Fan{k}_{j}", f"Side{k}", [K.along(side, 0.98)[0], P(3.0 + 4.0 * j, -66.0), P(2.0 + 8.0 * j, -76.0 + 1.0 * j)], (1.6, 0.8), 2.0, sway=SWING) for j in range(2)]
    limbs += fan
    membranes.append(K.web(f"Fan{k}_0", f"Fan{k}_1", 2))
    prisms += K.plates(side, (0.24, 0.40, 0.56, 0.72), (0.5, 1.8, 4.2)) + K.plates(stilt, (0.34, 0.62), (0.5, 1.6, 4.2))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 73.6, 5.2))
K.stout_all(["Stilt#"], limbs, membranes, N, (1.6, 1.2), every=6.0)          # wide enough to see in the game
SKIN = ["Ridge{k}", "Lamp{k}", "Jaw{k}", "Hem{k}"] + [f"Hoop{{k}}_{j}" for j in range(6)] + [f"Feeler{{k}}_{j}" for j in range(6)] + [f"Fan{{k}}_{j}" for j in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "standing. It has been standing since you left.", grow=[("stream", "Stilt{k}", 0.7, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "it stepped off. Something is about to be stood on.", grow=[("blade", "Stilt{k}", 0.6, (1.0, 0.0, -0.3), 4.0)], thorns=["Feeler{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "taller. The view has not changed.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the feelers have found you. The legs will be along.", grow=[("thread", "Stilt{k}", 0.7, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Bathypterois",
    "premise": "It has found a good spot. It is not going to be talked out of it.",
    "role": "predator",
    "symmetry": N,
    "lead": 28.0,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Tripod fish (Bathypterois grallator)", "kept": ["stilts longer than the whole fish", "a third stilt from the tail", "a spray of feelers held forward"],
              "changed": ["no up: two faces the same", "the third stilt carries the sting"], "vessel": "no hull stands up"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Lean into the current. Wait. Let it come."},
}
