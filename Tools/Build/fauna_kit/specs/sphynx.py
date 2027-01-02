"""The Sphynx: no coat.

THE REAL ANIMAL (Felis catus, the Sphynx breed): a house cat without fur, first born in Toronto in 1966. It is as warm to the
touch as a hot water bottle, wrinkled at the brow and the neck, with ears far too large for it and a belly like a pear. It
has to be bathed. It follows people about, for the heat.

THE HYPERSEA'S: N = 2, one sphynx from in front, sitting: two huge ears, a narrow face with wrinkles over the eyes, folds
round the neck, thin legs and a thin whip of a tail with the sting in it.

PRISMS: 1 on each ear (2) + 1 on each cheek (2) + 4 down each side (8) + 1 sting = 13.
MOTION (science): it is moving nearer to you. You are warm.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 72.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.6), P(6.0, 1.4), P(11.0, -1.6), P(14.4, -7.0), P(13.0, -12.0), P(8.6, -15.0), P(8.0, -19.0), P(5.4, -22.4), P(0.5, -23.4)], (2.0, 1.7), 2.4, sway=BOB)          # sharp cheeks, then a small muzzle
    limbs.append(head)
    limbs.append(shape(f"Ear{k}", head, [P(5.0, 0.8), P(9.0, 8.0), P(16.6, 14.4), P(23.0, 14.4), P(24.0, 6.0), P(20.0, -3.0), P(14.0, -7.6)], (1.8, 1.4), 2.4))
    limbs.append(ring(f"Lamp{k}", head, 6.4, -8.4, 2.5, a, (1.7, 1.7)))
    for j, z in enumerate((-0.6, -2.8)):          # wrinkles over the brow
        limbs.append(rib(f"Crease{k}_{j}", "Core", [near(core, P(0.0, z)), P(3.0, z + 0.8), P(6.0, z), P(9.4, z - 1.6)], (2.6, 1.6), 2.0))
    limbs.append(shape(f"Nose{k}", core, [P(0.4, -14.6), P(2.6, -14.8), P(0.4, -17.6)], (2.2, 1.6), 1.2))
    neck = rib(f"Neck{k}", "Core", [near(core, P(0.0, -23.6)), P(6.0, -23.0), P(8.0, -26.0), P(8.4, -31.0), P(12.0, -36.0), P(0.5, -40.0)], (1.8, 1.4), 2.6)
    limbs.append(neck)
    for j, z in enumerate((-27.0, -30.4, -34.0)):          # and folds round the neck
        limbs.append(rib(f"Fold{k}_{j}", "Core", [near(core, P(0.0, z - 2.0)), P(4.0, z - 1.6), P(8.6 + j, z + 0.6)], (2.4, 1.6), 2.4))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -35.0)), P(9.0, -34.0), P(14.0, -38.0), P(16.0, -48.0), P(22.0, -57.0), P(25.0, -67.0), P(21.0, -75.0), P(12.0, -77.0)], (1.9, 1.6), 3.0)          # a pear
    limbs.append(side)
    fore = rib(f"Fore{k}", "Core", [near(core, P(0.0, -44.0)), P(2.6, -46.0), P(5.4, -52.0), P(6.4, -62.0), P(6.0, -72.0), P(9.6, -77.6)], (1.8, 1.5), 3.0)
    limbs.append(fore)
    membranes.append(K.web(side, fore, 4, every=3.0))
    leg = shape(f"Stride{k}", fore, [P(5.0, -48.0), P(1.6, -52.0), P(1.6, -72.0), P(1.0, -79.0), P(7.6, -79.4), P(8.4, -74.0), P(6.2, -70.0), P(6.4, -58.0)], (1.7, 1.4), 2.6)          # thin front legs
    limbs.append(leg)
    foot = shape(f"Tread{k}", side, [P(18.0, -72.0), P(24.0, -74.0), P(25.0, -79.0), P(12.0, -79.4), P(12.0, -75.0)], (1.7, 1.4), 2.4)
    limbs.append(foot)
    prisms += K.plates(K.find(limbs, f"Ear{k}"), (0.74,), (0.6, 2.0, 4.0)) + K.plates(head, (0.58,), (0.6, 2.0, 3.8)) + K.plates(side, (0.30, 0.44, 0.58, 0.72), (0.6, 2.0, 4.2))
membranes += [K.web("Pad0", "Pad1", 5, every=2.6), K.web("Neck0", "Neck1", 4, every=3.0)]
for k in range(N):
    for part in (f"Ear{k}", f"Nose{k}", f"Stride{k}", f"Tread{k}"):
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebPad0Pad1", "WebSide0Fore0", "WebSide1Fore1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Ear{k}", "Nose{k}"]
FORMS = {
    "Time": K.form(limbs, N, "nearer to you.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "both ears.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a belly like a pear.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "all leg.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Sphynx",
    "premise": "A cat with no coat on, sitting very straight, with enormous ears and a wrinkled brow. It has noticed that you are warm.",
    "role": "predator",
    "symmetry": N,
    "lead": 18.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Felis catus (Sphynx cat)", "kept": ["enormous ears", "wrinkles at the brow and neck", "a belly like a pear"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 44.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 5.6, "speed_ease": 1.6, "feel": "Quick, thin, and always closer than before."},
}
