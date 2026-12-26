"""The SlipperLobster: a flat armoured tile of a body with four wide scalloped shovels in front where the feelers should be, short legs just showing at the sides, a jointed back and a fan of a tail.

THE REAL ANIMAL (Scyllarides latus): it opens clams with its feet and bulldozes sand with its face.
THE HYPERSEA'S: N = 2, seen from above. The Crayfish has claws and long feelers; this has neither.

PRISMS: 3 on the shell and 1 on the back a side, + 1 sting = 9.
MOTION (science): it walks slowly, then flips its tail once and is gone, backwards.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 44.0
FORE = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -29.0], [0, 0, -LONG]], girth=(1.7, 0.9), design="core", step=2.8)

CURL = {"dir": [1, 0, 0], "amp": 7.0, "waves": 0.4, "pow": 1.9}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 18.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=CURL)
limbs, membranes, prisms = [], [], []

S = 7.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    side = rib(f"Shell{k}", None, [P(2.0, 5.2), P(6.0, 5.6), P(10.6, 4.4), P(12.4, -2.0), P(12.6, -10.0), P(11.0, -18.0), P(5.6, -19.6), P(0.5, -19.8)], (1.8, 1.2), 2.0)
    limbs.append(side)
    lamp = rib(f"Lamp{k}", f"Shell{k}", [K.along(side, 0.20)[0]] + [P(*q) for q in loop(9.4, 2.6, 0.9, 1.0, 7)], (1.5, 1.5), 0.8)
    inner = rib(f"Trowel{k}", f"Shell{k}", [K.along(side, 0.02)[0], P(1.0, 9.4), P(1.0, 15.0), P(4.4, 17.8), P(7.0, 14.0), P(6.2, 9.0), K.along(side, 0.11)[0]], (1.5, 1.1), 1.7, sway=FORE)
    pts = [K.along(side, 0.12)[0], P(7.6, 9.4), P(8.0, 14.6)]          # the outer shovel, scalloped round its edge
    for i in range(6):
        t = 1.75 - 0.47 * i
        pts += [P(12.4 + 5.2 * math.cos(t), 11.6 + 6.4 * math.sin(t)), P(12.4 + 6.9 * math.cos(t - 0.2), 11.6 + 8.2 * math.sin(t - 0.2))]
    outer = rib(f"Shovel{k}", f"Shell{k}", pts + [P(13.6, 5.6), K.along(side, 0.25)[0]], (1.5, 1.1), 1.7, sway=FORE)
    limbs += [lamp, inner, outer]
    for j, (r, z, d) in enumerate(((3.8, 0.4, 1.0), (8.2, -4.0, 1.0), (4.2, -8.0, 1.0), (8.4, -12.4, 1.0))):          # lumps on the shell
        limbs.append(rib(f"Knob{k}_{j}", f"Shell{k}", [K.along(side, 0.36 + 0.10 * j)[0], P(11.0, z), P(r + 1.4, z), P(r, z + 1.4), P(r - 1.4, z), P(r, z - 1.4), P(r + 1.4, z)], (0.8, 0.9), 1.5))
    for j, (s, pts2) in enumerate(((0.33, ((16.6, 0.0), (19.4, 3.4))), (0.42, ((17.0, -5.4), (20.6, -4.0))), (0.51, ((17.0, -10.8), (20.4, -12.4))), (0.60, ((15.8, -16.4), (18.4, -20.4))))):          # short legs, just showing
        limbs.append(rib(f"Stub{k}_{j}", f"Shell{k}", [K.along(side, s)[0]] + [P(*q) for q in pts2] + [P(pts2[0][0] - 0.6, pts2[0][1] - 2.0), K.along(side, s + 0.05)[0]], (0.9, 0.7), 1.6, sway=FORE if j % 2 else HIND))
    back = rib(f"Flank{k}", "Core", [P(0.5, -20.6), P(10.0, -20.6), P(10.4, -24.0), P(9.4, -30.0), P(8.0, -36.0), P(6.4, -40.0), P(0.5, -41.4)], (1.6, 1.1), 2.0, sway=CURL)
    limbs.append(back)
    for j in range(5):          # the joints of the back, each ending in a point
        z = -22.6 - 3.7 * j
        r = 10.6 - 0.8 * j
        limbs.append(rib(f"Joint{k}_{j}", "Core", [P(0.5, z), P(0.55 * r, z - 0.5), P(r + 2.0, z - 3.0)], (1.3, 0.8), 2.0, sway=CURL))
    for j, pts3 in enumerate((((3.4, -43.6), (4.0, -51.0), (0.4, -53.4)), ((8.6, -43.4), (11.0, -49.0), (7.4, -52.4), (4.6, -48.0)), ((13.2, -41.0), (17.0, -45.6), (14.2, -50.0), (9.0, -44.6)))):          # the fan
        limbs.append(rib(f"Fan{k}_{j}", f"Flank{k}", [K.along(back, (0.80, 0.74, 0.70)[j])[0]] + [P(*q) for q in pts3] + ([] if j == 0 else [K.along(back, (0.80, 0.80, 0.75)[j])[0]]), (1.2, 0.9), 1.9, sway=CURL))
    prisms += K.plates(side, (0.33, 0.45, 0.57), (0.5, 1.7, 3.6)) + K.plates(back, (0.46,), (0.5, 1.6, 3.4))
membranes += [K.web("Shell0", "Shell1", 2), K.web("Flank0", "Flank1", 2)]
prisms.append(K.sting(tail, -LONG - 17.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Knob{{k}}_{j}" for j in range(4)] + [f"Stub{{k}}_{j}" for j in range(4)] + [f"Joint{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "a paving stone with somewhere to be.", grow=[("stream", "Shovel{k}", 0.5, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "the garden has been dug.", grow=[("blade", "Shell{k}", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Shovel{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "flat, heavy and in no mood.", grow=[("prop", "Shell{k}", 0.4, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "sand, and then not sand.", grow=[("thread", "Shovel{k}", 0.6, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "SlipperLobster",
    "premise": "A flat stone with four shovels for a face. It will clear the path. It did not ask whether you were using it.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 14.6,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Mediterranean slipper lobster (Scyllarides latus)", "kept": ["the four wide shovels in front", "a flat armoured body", "short legs just showing", "a tail fan"],
              "changed": ["no up: two faces the same", "a sting past the fan"], "vessel": "no hull is a bulldozer"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 3.8, "speed_ease": 1.4, "feel": "Slow in front, sudden behind. One flip of the tail and you are where you were not."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
