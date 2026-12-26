"""The Nyctosaurus: a small glider under a crest taller than it is long, like a mast nobody got round to putting a sail on.

THE REAL ANIMAL (Nyctosaurus gracilis): it lived over the inland sea of Kansas and hardly ever came down. It gave up the last of its fingers, so once landed it could barely walk. Out of its skull grew a forked spar half a metre tall. People keep adding a sail to it. No sail was ever found.
THE HYPERSEA'S: N = 2. In one plane, two very long narrow wings, each held out on one enormous finger. In the other, the crest: one stem that forks into a long spar and a shorter one, and the same again opposite. A long straight beak and two thin legs.

PRISMS: 4 along each wing (8) + 1 on each crest (2) + 1 sting = 11.
MOTION (science): it does not flap if it can help it; the wingtips trail, the crest leans into the turn.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 66.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 1.8, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -22.0], [0, 0, -44.0], [0, 0, -LONG]], girth=(1.7, 0.9), design="core", step=2.8)

SOAR = {"dir": [0, 1, 0], "amp": 9.0, "waves": 0.3, "pow": 1.6}
LEAN = {"dir": [1, 0, 0], "amp": 2.6, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 18.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 26.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the crest, and the depth of the head
    face = rib(f"Face{k}", None, [P(1.8, 24.4), P(4.4, 19.0), P(5.0, 24.0), P(3.0, 32.0), P(1.6, 38.0), P(0.2, 46.0)], (1.8, 1.1), 2.0)
    limbs.append(face)
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.34)[0]] + [P(*q) for q in loop(3.6, 24.0, 1.2, 1.5, 8)], (1.3, 1.3), 0.9))
    brow = rib(f"Brow{k}", None, [Q(1.8, 24.4), Q(5.0, 17.0), Q(5.6, 22.0), Q(3.6, 31.0), Q(0.2, 46.0)], (1.8, 1.1), 2.2)          # the head is deeper than it is wide
    limbs.append(brow)
    stem = rib(f"Horn{k}_0", f"Brow{k}", [K.along(brow, 0.24)[0], Q(12.0, 13.0), Q(20.0, 9.0), Q(34.0, 9.0), Q(50.0, 13.0), Q(67.0, 19.0)], (2.8, 1.0), 2.8, sway=LEAN)          # the crest: the long spar
    fork = rib(f"Horn{k}_1", f"Horn{k}_0", [K.along(stem, 0.27)[0], Q(25.0, -2.0), Q(31.0, -20.0), Q(36.0, -40.0)], (2.2, 0.9), 2.8, sway=LEAN)          # and the one that points back
    limbs += [stem, fork]
    prisms += K.plates(stem, (0.78,), (0.5, 1.8, 4.2))
    neck = rib(f"Collar{k}", None, [P(1.8, 24.4), P(3.0, 16.0), P(2.8, 8.0), P(5.6, 2.0)], (1.6, 1.4), 2.4)
    side = rib(f"Side{k}", f"Collar{k}", [K.along(neck, 0.98)[0], P(7.8, -4.0), P(7.4, -14.0), P(4.4, -26.0), P(1.0, -36.0)], (2.0, 1.4), 2.2)
    keel = rib(f"Case{k}", "Core", [[0, 0, 4.0 - S], Q(6.0, 0.0), Q(6.6, -12.0), Q(3.4, -26.0), Q(0.8, -36.0)], (1.8, 1.4), 2.8)
    limbs += [neck, side, keel]
    arm = rib(f"Vane{k}_0", f"Side{k}", [K.along(side, 0.06)[0], P(16.0, 6.0), P(27.0, 13.0), P(40.0, 11.0), P(60.0, 3.0), P(80.0, -9.0), P(97.0, -25.0)], (2.8, 0.9), 2.8, sway=SOAR)          # the arm, and the one enormous finger
    skin = rib(f"Vane{k}_1", f"Side{k}", [K.along(side, 0.62)[0], P(16.0, -14.0), P(34.0, -9.0), P(54.0, -10.0), P(74.0, -16.0), P(97.0, -25.0)], (1.5, 0.8), 3.2, sway=SOAR)
    limbs += [arm, skin]
    membranes.append(K.web(f"Vane{k}_0", f"Vane{k}_1", 4))
    leg = rib(f"Stride{k}", f"Side{k}", [K.along(side, 0.86)[0], P(9.0, -40.0), P(10.0, -52.0), P(8.4, -60.0)], (1.7, 0.7), 2.4)
    limbs.append(leg)
    for i, d in enumerate((-1.8, 1.4)):
        limbs.append(rib(f"Toe{k}_{i}", f"Stride{k}", [K.along(leg, 0.98)[0], P(8.4 + d, -66.0)], (0.9, 0.4), 2.4))
    prisms += K.plates(arm, (0.40, 0.54, 0.68, 0.82), (0.5, 2.0, 4.6))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2), K.web("Case0", "Case1", 2)]
prisms.append(K.sting(tail, -LONG - 17.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}"] + [f"Toe{{k}}_{i}" for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "it has not landed yet. It would rather not.", grow=[("stream", "Vane{k}_0", 0.95, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "a mast with an edge on it.", grow=[("blade", "Horn{k}_0", 0.7, (1.0, 0.0, -0.3), 7.0)], thorns=["Vane{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "something out over the water agreed with it.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the crest has cleared the cloud. The rest will follow.", grow=[("thread", "Horn{k}_0", 0.95, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Nyctosaurus",
    "premise": "Everybody asks about the sail. There is no sail.",
    "role": "predator",
    "symmetry": N,
    "lead": 20.4,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Nyctosaurus gracilis, Niobrara sea", "kept": ["a forked crest taller than the animal is long", "very long narrow wings on one finger", "a long straight beak"],
              "changed": ["a crest on both sides, because there is no up", "a sting between the legs"], "vessel": "no hull carries a mast"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 2.6, "speed_ease": 1.4, "feel": "Soar. Lean. Do not land."},
}
