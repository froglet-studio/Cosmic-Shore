"""The Kabuto: a beetle with a long straight horn that opens at the end like a pair of antlers, each branch forked again, a small second horn behind it, a smooth round shield, two plain wide cases that meet in one line, and six long hooked limbs.

THE REAL ANIMAL (Trypoxylus dichotomus, the Japanese rhinoceros beetle): it drinks sap, and it uses the horn to lever others off the tree.
THE HYPERSEA'S: N = 2, seen from above. The StagBeetle has two jaws that open; this has one stalk with a fork on it. A straight horn alone reads as a weevil's snout.

PRISMS: 2 on the case and 1 on each walking limb a side, + 1 sting = 11.
MOTION (science): three limbs down and three swinging; the horn dips.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 90.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -30.0], [0, 0, -60.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

S = 26.0
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.14 * r)
    IN = [round(-v, 6) for v in K.polar(1.0, a, 0.0)]
    horn = rib(f"Horn{k}", None, [P(1.5, 25.0), P(1.3, 34.0), P(1.6, 38.0), P(5.4, 42.4), P(10.0, 44.2), P(14.0, 43.6)], (1.7, 0.6), 1.8)
    tooth = rib(f"Tine{k}", f"Horn{k}", [K.along(horn, 0.74)[0], P(10.8, 47.0), P(12.6, 50.4)], (2.0, 0.4), 1.5)
    notch = rib(f"Notch{k}", f"Horn{k}", [K.along(horn, 0.56)[0], P(4.6, 45.0), P(2.0, 43.0), P(0.1, 42.2)], (1.1, 1.0), 1.4)
    limbs.append(notch)
    stem = rib(f"Stem{k}", None, [P(1.7, 25.0), P(1.7, 14.0), P(2.0, 5.0), P(4.0, 0.6), P(11.0, -2.0), P(15.4, -7.4), P(16.0, -13.0), P(13.0, -17.6), P(0.6, -18.8)], (1.7, 1.2), 2.0)
    face = rib(f"Cap{k}", f"Stem{k}", [K.along(stem, 0.46)[0], P(7.0, 0.8), P(8.0, 4.0), P(6.4, 7.4), P(3.4, 8.6), K.along(stem, 0.28)[0]], (1.3, 1.0), 1.5)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(face, 0.42)[0]] + [P(*q) for q in loop(6.4, 4.2, 0.8, 1.0, 7)], (1.2, 1.2), 0.9)
    feeler = rib(f"Feeler{k}", f"Cap{k}", [K.along(face, 0.52)[0], P(10.6, 9.4), P(12.6, 13.6), P(15.4, 15.0)], (0.9, 1.6), 1.6)
    limbs += [horn, tooth, stem, face, lamp, feeler]
    case = rib(f"Case{k}", "Core", [P(0.6, -20.0), P(12.6, -20.6), P(16.4, -26.0), P(17.4, -38.0), P(16.0, -52.0), P(11.0, -62.0), P(5.0, -66.6), P(0.6, -67.6)], (1.5, 1.2), 2.6)
    seam = rib(f"Seam{k}", "Core", [P(0.6, -20.0), P(1.1, -30.0), P(1.1, -46.0), P(0.9, -58.0), P(0.6, -67.6)], (0.8, 0.7), 3.4)
    limbs += [case, seam]
    for j, (z0, pts) in enumerate(((-12.0, ((21.0, -9.0), (29.0, -2.0), (31.0, 5.0), (36.0, 10.0))), (-24.0, ((24.0, -25.0), (34.0, -27.0), (39.0, -35.0), (46.0, -37.0))), (-34.0, ((24.0, -43.0), (32.0, -52.0), (32.0, -63.0), (38.0, -70.0))))):
        gait = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "phase": math.pi * (j + k)}
        walk = rib(f"Stride{k}_{j}", "Core", [P(0.6, z0)] + [U(*q) for q in pts], (2.2, 0.8), 2.8, sway=gait)
        limbs.append(walk)
        e = pts[-1]
        for h, (dr, dz) in enumerate(((3.6, 2.6), (3.8, -2.0))):
            limbs.append(rib(f"Hook{k}_{j}{h}", f"Stride{k}_{j}", [K.along(walk, 1.0)[0], U(e[0] + dr * 0.7, e[1] + dz * 0.5), U(e[0] + dr, e[1] + dz)], (1.0, 0.3), 1.6, sway=gait))
        prisms += K.plates(walk, (0.56,), (0.5, 1.8, 4.0))
    prisms += K.plates(case, (0.36, 0.60), (0.6, 2.0, 4.4))
membranes += [K.web("Stem0", "Stem1", 3), K.web("Case0", "Seam0", 2), K.web("Case1", "Seam1", 2)]
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Notch{k}", "Seam{k}"]

K.stout_all(["Horn#", "Cap#", "Stride#_#"], limbs, membranes, N, (2.4, 1.6), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "head down, and forward.", grow=[("stream", "Stride{k}_2", 0.9, (0.5, 0.0, -1.0), 30.0)]),
    "Charge": K.form(limbs, N, "the horn that lifts other horns.", grow=[("blade", "Case{k}", 0.45, (1.0, 0.0, -0.3), 9.0)], thorns=["Horn{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "ten times its own weight, and rising.", grow=[("prop", "Case{k}", 0.45, (1.0, 0.0, -0.2), 8.0)]),
    "Space": K.form(limbs, N, "as tall as the branch it stands on.", grow=[("thread", "Stride{k}_0", 0.95, (1.0, 0.0, 0.3), 30.0)]),
}


SPEC = {
    "species": "Kabuto",
    "premise": "One long horn that opens at the end like antlers, a smooth round shield, and two plain cases. It settles every argument by picking the other side up.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 25.4,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Japanese rhinoceros beetle (Trypoxylus dichotomus)", "kept": ["the one long horn, forked and forked again", "the round shield", "two cases that meet in a line", "six hooked limbs"],
              "changed": ["no up: two faces the same", "a sting past the cases"], "vessel": "no hull carries a horn this long"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 19.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Heavy and certain. Lower the horn, walk forward, lift."},
}
