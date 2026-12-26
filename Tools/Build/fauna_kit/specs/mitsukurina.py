"""The Mitsukurina: the goblin shark, a blade for a nose and a mouth that leaves without it.

THE REAL ANIMAL (Mitsukurina owstoni): it lives in deep water. The flat snout feels for the prey, and then the jaws shoot forward out of the face.
THE HYPERSEA'S: N = 2, seen from above. A long flat paddle of a snout; behind it two jaws thrown wide and set with needles; a soft body with small round fins and one long tail lobe.

PRISMS: 5 down the flank a side (10) + 1 sting = 11.
MOTION (science): it hardly swims. Then the jaws arrive.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 104.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -34.0], [0, 0, -70.0], [0, 0, -LONG]], girth=(2.8, 0.9), design="core", step=2.8)

FIN = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
JAW = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.1, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 14.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    snout = rib(f"Snout{k}", None, [P(1.8, 12.4), P(3.0, 18.0), P(4.4, 26.0), P(4.8, 34.0), P(3.2, 40.0), P(0.3, 43.6)], (2.2, 1.7), 1.8)          # a paddle: widest near its end
    jaw = rib(f"Jaw{k}", None, [P(1.8, 12.4), P(8.6, 9.6), P(13.6, 14.0), P(14.6, 21.0), P(12.0, 27.4), P(6.4, 31.6), P(2.6, 32.6)], (3.0, 1.8), 1.7, sway=JAW)          # thrown wide
    lamp = rib(f"Lamp{k}", f"Snout{k}", [K.along(snout, 0.28)[0]] + [P(*q) for q in loop(5.8, 19.0, 1.1, 1.1, 7)], (1.1, 1.1), 0.8)
    side = rib(f"Side{k}", None, [P(1.8, 12.4), P(9.0, 5.0), P(11.6, -6.0), P(11.4, -20.0), P(9.6, -36.0), P(7.0, -52.0), P(4.6, -68.0), P(2.6, -84.0), P(1.4, -90.0)], (2.2, 1.8), 2.0)
    limbs += [snout, jaw, lamp, side]
    for j in range(6):          # needles along the front of the jaws, pointing out
        q = K.along(jaw, 0.46 + 0.095 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        d = 0.15 + 0.26 * j
        limbs.append(rib(f"Tooth{k}_{j}", f"Jaw{k}", [q, P(r0 + 2.3 * math.cos(d), z0 + 2.3 * math.sin(d)), P(r0 + 4.8 * math.cos(d + 0.15), z0 + 4.8 * math.sin(d + 0.15))], (1.5, 0.4), 1.6, sway=JAW))
    for j in range(4):          # gill slits
        z = 0.0 - 3.4 * j
        limbs.append(rib(f"Slit{k}_{j}", "Core", [[0, 0, z - S], P(4.6, z + 0.8), P(8.0, z - 0.6), P(9.6, z - 3.6)], (1.1, 0.8), 2.4))
    for j in range(7):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (1.0, -10.0, -21.0, -32.0, -44.0, -57.0, -72.0)[j] - S, 0.85, (1.3, 1.3), 2.8))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -15.0, -LONG + 1.0, step=3.0))
    for n, (t, u, r1, z1, r2, z2) in enumerate(((0.24, 0.35, 22.0, -18.0, 23.0, -27.0), (0.56, 0.68, 17.0, -52.0, 17.4, -62.0))):          # two pairs of small round fins
        q0, q1 = K.along(side, t)[0], K.along(side, u)[0]
        fin = rib(f"Fin{k}_{n}", f"Side{k}", [q0, P((K.rz(q0)[0] + r1) / 2 + 1.0, (q0[2] + S + z1) / 2 + 2.0), P(r1, z1), P(r2, z2)], (2.0, 1.0), 1.9, sway=FIN)
        back = rib(f"Trail{k}_{n}", f"Side{k}", [q1, P((K.rz(q1)[0] + r2) / 2, (q1[2] + S + z2) / 2 - 1.0), P(r2, z2)], (1.5, 0.9), 2.0, sway=FIN)
        limbs += [fin, back]
        membranes.append(K.web(f"Fin{k}_{n}", f"Trail{k}_{n}", 2))
    lobe = rib(f"Lobe{k}", "Core", [[0, 0, -LONG + 4.0], P(5.0, -98.0), P(7.6, -110.0), P(6.0, -124.0), P(2.6, -132.0)], (2.2, 0.9), 1.9, sway=SWING)          # one long soft leaf of a tail
    limbs.append(lobe)
    prisms += K.plates(side, (0.30, 0.42, 0.54, 0.66, 0.78), (0.6, 2.0, 4.6))
membranes += [K.web("Side0", "Side1", 2), K.web("Snout0", "Snout1", 2), K.web("Lobe0", "Lobe1", 2)]
prisms.append(K.sting(tail, -LONG - 15.6, 5.4))
SKIN = ["Ridge{k}", "Lamp{k}", "Lobe{k}"] + [f"Tooth{{k}}_{j}" for j in range(6)] + [f"Slit{{k}}_{j}" for j in range(4)] + [f"Hoop{{k}}_{j}" for j in range(7)] + [f"Trail{{k}}_{j}" for j in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "the nose was early. The mouth was not.", grow=[("stream", "Side{k}", 0.7, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "the mouth has gone on ahead.", grow=[("blade", "Jaw{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Lobe{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "deep water agrees with it.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "that is the nose. You have a moment.", grow=[("thread", "Lobe{k}", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Mitsukurina",
    "premise": "The nose finds you. The mouth is a separate matter.",
    "role": "predator",
    "symmetry": N,
    "lead": 29.8,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Goblin shark (Mitsukurina owstoni)", "kept": ["a flat blade of a snout", "jaws thrown clear of the face, full of needles", "small round fins and one long tail lobe"],
              "changed": ["no up: two faces the same", "a sting it does not have in life"], "vessel": "no hull throws its mouth"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 2.0, "speed_ease": 1.4, "feel": "Drift. Point the nose. Let the jaws go."},
}
