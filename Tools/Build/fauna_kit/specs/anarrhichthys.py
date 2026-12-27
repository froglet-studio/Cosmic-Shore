"""The Anarrhichthys: gentle, whatever it looks like.

THE REAL ANIMAL (Anarrhichthys ocellatus): the wolf eel of the North Pacific, not an eel but the longest of the wolffishes, as
long as a tall man is and a half. A pair takes a hole in the rock and keeps it for years. When there are eggs the female curls
round them and the male curls round her, and they take turns to go out. It eats sea urchins, spines and all. Divers find it gentle.

THE HYPERSEA'S: N = 2, one wolf eel from in front, looking out over its own coil: a great blunt lumpy head, small lamps
set wide, thick lips, a mouthful of long crooked teeth that do not fit, and the thick body curled round behind.

PRISMS: 3 on each side of the head (6) + 3 on each side of the coil (6) + 1 sting = 13.
MOTION (science): the mouth opens. It was already quite open.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 60.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(8.0, 1.8), P(16.0, -2.0), P(22.0, -10.0), P(25.0, -20.0), P(26.0, -31.0), P(22.0, -42.0), P(12.0, -48.0), P(0.5, -49.6)], (2.0, 1.7), 3.0, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -1.8), P(0.5, -10.0), P(0.6, -19.0), P(8.0, -19.6), P(15.0, -23.0), P(18.4, -29.0), P(15.0, -35.0), P(8.0, -38.4), P(0.5, -39.0)], (2.4, 2.0), 2.6, sway=BOB)          # thick lips round it
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 5, every=3.0))
    limbs.append(ring(f"Lamp{k}", head, 13.0, -9.6, 2.0, a, (1.7, 1.7)))
    for j, (r, w, tip) in enumerate(((2.4, 1.9, -29.6), (7.0, 1.7, -27.0), (11.6, 1.6, -29.4))):          # the top teeth, crooked
        z = near(mask, P(r, -20.0))[2]
        limbs.append(shape(f"Fang{k}_{j}", mask, [P(max(0.4, r - w), z), P(r + (0.8 if j % 2 else -0.6), tip), P(r + w, z - 0.4)], (1.9, 1.3), 2.0))
    for j, (r, w, tip) in enumerate(((4.6, 1.7, -30.6), (9.4, 1.7, -31.0))):          # and the bottom ones
        z = near(mask, P(r, -38.0))[2]
        limbs.append(shape(f"Tusk{k}_{j}", mask, [P(r - w, z), P(r + (0.6 if j else -0.8), tip), P(r + w, z)], (1.9, 1.3), 2.0))
    for j, (r, z, u, v) in enumerate(((3.0, -8.0, 7.0, -13.6), (20.0, -15.0, 17.6, -21.0), (21.0, -27.0, 21.6, -34.0), (4.0, -42.6, 12.0, -42.0))):          # lumps and folds
        limbs.append(rib(f"Fold{k}_{j}", f"Pad{k}" if j in (1, 2) else "Core", [near(head, P(r + 4.0, z)) if j in (1, 2) else near(core, P(0.0, z))] + [P(r, z), P((r + u) / 2 + 1.0, (z + v) / 2), P(u, v)], (2.6, 1.6), 2.6))
    rock = rib(f"Side{k}", "Core", [near(core, P(0.0, -58.0)), P(14.0, -57.0), P(26.0, -51.0), P(33.0, -39.0), P(35.0, -24.0), P(31.0, -9.0), P(24.0, 1.0)], (2.0, 1.6), 3.6)          # its own coil
    outer = rib(f"Bough{k}", "Core", [near(core, P(0.0, -68.0)) if False else near(core, P(0.0, -59.9)), P(17.0, -67.0), P(34.0, -61.0), P(43.0, -47.0), P(44.0, -26.0), P(40.0, -8.0), P(28.0, 7.0)], (2.2, 1.6), 3.8)
    limbs += [rock, outer]
    membranes.append(K.web(rock, outer, 4, every=3.8))
    prisms += K.plates(head, (0.34, 0.46, 0.58), (0.6, 2.0, 4.2)) + K.plates(outer, (0.40, 0.55, 0.70), (0.6, 2.0, 4.4))
for k in range(N):
    for part in [f"Fang{k}_{j}" for j in range(3)] + [f"Tusk{k}_{j}" for j in range(2)]:
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebPad{k}Mask{k}"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}"] + [f"Fang{{k}}_{j}" for j in range(3)] + [f"Tusk{{k}}_{j}" for j in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "the mouth opens.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "none of them fit.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "urchins, whole.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a longer coil.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Anarrhichthys",
    "premise": "A great lumpy head looking out over its own coils with more teeth than will go in its mouth. It is a devoted parent.",
    "role": "predator",
    "symmetry": N,
    "lead": 7.6,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Anarrhichthys ocellatus (wolf eel)", "kept": ["a mouthful of long crooked teeth", "a blunt lumpy head", "a thick body curled round behind"],
              "changed": ["the heart on its brow", "one fish made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 28.0, "mouth_reach": 28.0, "attack": "whip", "turn_rate": 3.6, "speed_ease": 2.4, "feel": "A long wait, and one very large bite."},
}
