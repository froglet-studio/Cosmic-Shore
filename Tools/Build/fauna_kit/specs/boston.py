"""The Boston: an American gentleman, and it snores.

THE REAL ANIMAL (Canis familiaris, the Boston terrier): bred down in the stables of Boston after 1870 from a fighting dog called
Judge, until nothing was left of the fight but the jaw. Black, with white exactly where a dinner suit is white: a blaze between the
eyes, a band round the muzzle, a shirt front, and socks. Its eyes are very large, round, and set at the corners of a square head.

THE HYPERSEA'S: N = 2, one dog from in front, standing, drawn by its marks alone: a thin square edge with two thin upright ears,
great round eyes at the corners, a white blaze opening into a white muzzle, a flat dark nose, a white shirt and socks.

PRISMS: 2 on each cheek (4) + 2 on each shoulder (4) + 2 on each sock (4) + 1 sting = 13.
MOTION (science): the head goes over to one side.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 92.0
BOB = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.2}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}

def shape(name, parent, points, girth=(1.4, 1.1), step=2.8, **own):
    """One closed outline, rooted on its parent where its first point falls. K.fill names it afterwards."""
    root = near(parent, points[0]) if parent else points[0]
    return rib(name, parent["name"] if parent else None, [root] + points[1:] + [root], girth, step, **own)



def ring(name, parent, r, z, size, a, girth=(1.0, 1.0), step=1.4):
    """A round outline at (r, z): an eye, a pupil."""
    pts = [K.polar(r + size * math.cos(t * math.pi / 4), a, z + size * math.sin(t * math.pi / 4)) for t in range(9)]
    return shape(name, parent, pts[:-1], girth, step)




def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(8.0, 1.4), P(15.0, 0.0), P(20.6, -5.0), P(22.6, -13.0), P(21.0, -22.0), P(17.6, -30.0), P(10.0, -34.6), P(0.5, -36.0)], (2.0, 1.7), 2.4, sway=BOB)
    inner = rib(f"Mask{k}", None, [P(0.4, -0.8), P(7.6, -1.0), P(14.0, -2.4), P(18.4, -6.6), P(20.2, -13.0), P(18.8, -21.0), P(15.8, -28.0), P(9.2, -32.2), P(0.5, -33.6)], (1.6, 1.3), 2.4, sway=BOB)
    limbs += [head, inner]
    membranes.append(K.web(head, inner, 2, every=2.4))
    ear = shape(f"Horn{k}", head, [near(head, P(10.6, 1.0)), P(11.6, 9.0), P(15.6, 18.0), P(20.6, 20.6), P(22.6, 11.0), P(22.0, 2.0), near(head, P(20.4, -4.6))], (2.0, 1.6), 2.4, sway=BOB)
    limbs.append(ear)
    cx = [sum(q[c] for q in ear["path"]) / len(ear["path"]) for c in range(3)]
    rim = rib(f"Rim{k}", f"Horn{k}", [near(ear, ear["path"][0])] + [[cx[c] + (q[c] - cx[c]) * 0.62 for c in range(3)] for q in ear["path"][1:-1]] + [near(ear, ear["path"][-1])], (1.5, 1.2), 2.6, sway=BOB)
    limbs.append(rim)
    membranes.append(K.web(ear, rim, 2, every=2.4))
    eye_ = shape(f"Bead{k}", inner, [near(inner, P(19.6, -9.6)), P(15.6, -8.0), P(11.0, -9.6), P(9.0, -13.6), P(11.0, -17.6), P(15.6, -19.0), near(inner, P(19.4, -17.0))], (2.2, 1.8), 2.0, sway=BOB)
    limbs.append(eye_)
    limbs.append(ring(f"Lamp{k}", eye_, 13.6, -13.6, 1.8, a, (1.8, 1.8), step=1.0))
    blaze = shape(f"Dome{k}", core, [P(0.4, -3.4), P(3.0, -3.8), P(3.0, -10.0), P(3.4, -15.0), P(6.0, -19.6), P(11.0, -22.6), P(13.6, -27.0), P(9.0, -30.4), P(4.0, -30.0), P(0.4, -27.4)], (2.0, 1.6), 2.2, sway=BOB)
    limbs.append(blaze)
    limbs.append(ring(f"LampNose{k}", blaze, 2.3, -19.6, 2.1, a, (1.8, 1.8), step=1.0))
    out = rib(f"Side{k}", f"Pad{k}", [near(head, P(12.6, -33.0)), P(14.0, -39.0), P(21.0, -45.0), P(26.6, -53.0), P(26.6, -63.0), P(23.0, -72.0)], (2.0, 1.6), 2.8)
    hem = rib(f"Hem{k}", f"Pad{k}", [near(head, P(10.0, -34.4)), P(11.4, -40.6), P(18.0, -47.4), P(23.0, -54.4), P(23.0, -62.0), P(19.6, -70.6)], (1.6, 1.3), 2.8)
    limbs += [out, hem]
    membranes.append(K.web(out, hem, 2, every=2.8))
    shirt = shape(f"Bib{k}", core, [P(0.5, -40.0), P(7.4, -41.6), P(12.0, -48.0), P(13.0, -56.0), P(8.0, -63.0), P(0.5, -66.6)], (2.2, 1.8), 2.4)
    limbs.append(shirt)
    sock = shape(f"Fore{k}", out, [near(out, P(23.2, -71.4)), P(21.6, -80.0), P(24.0, -87.0), P(17.0, -89.0), P(11.6, -87.0), P(13.6, -79.0), P(13.6, -72.0), near(hem, P(19.6, -70.4))], (2.0, 1.6), 2.4)
    limbs.append(sock)
    prisms += K.plates(head, (0.46, 0.60), (0.6, 1.8, 3.4)) + K.plates(out, (0.42, 0.62), (0.6, 2.0, 3.8)) + K.plates(sock, (0.12, 0.30), (0.6, 1.8, 3.2))
for k in range(N):
    for part in (f"Bead{k}", f"Dome{k}", f"Bib{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Bead{k}", "Lamp{k}", "LampNose{k}", "Dome{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the head goes over.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "an underbite.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a deeper snore.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "it is already in the car.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Boston",
    "premise": "A small black dog in a white shirt front and white socks, with very large round eyes. It has come to the door to see who you are. You may come in.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 21.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Canis familiaris (Boston terrier)", "kept": ["a white blaze and muzzle", "large round eyes set wide", "thin upright ears"],
              "changed": ["the heart on its brow", "one dog made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 52.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 6.8, "speed_ease": 0.9, "feel": "Quick, square, delighted."},
}
