"""The Bernese: it would like to lean on you.

THE REAL ANIMAL (Canis familiaris, the Bernese mountain dog): the farm dog of the country round Bern, which pulled the milk to the
dairy in a small cart. Black, with rust on the eyebrows and cheeks, and in white a blaze down the forehead, a muzzle, four boots
and a cross on the chest. It weighs fifty kilograms and thinks that laps are for it.

THE HYPERSEA'S: N = 2, one dog from in front, sitting, drawn by its marks alone: a thin bright edge, soft ears hanging down, two
brow spots over warm eyes, a white blaze running into a broad white muzzle with a nose on it, the cross on its chest, and boots.

PRISMS: 2 on each ear (4) + 3 down each side (6) + 1 on each boot (2) + 1 sting = 13.
MOTION (science): it leans.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 100.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(8.0, 1.0), P(15.0, -2.0), P(19.6, -9.0), P(20.6, -18.0), P(18.6, -27.0), P(14.0, -35.0), P(7.6, -40.0), P(0.5, -41.4)], (2.0, 1.7), 2.6, sway=BOB)
    inner = rib(f"Mask{k}", None, [P(0.4, -0.8), P(7.4, -1.4), P(13.4, -4.0), P(17.4, -10.0), P(18.4, -18.0), P(16.6, -26.0), P(12.6, -33.0), P(7.0, -37.6), P(0.5, -39.0)], (1.6, 1.3), 2.6, sway=BOB)
    limbs += [head, inner]
    membranes.append(K.web(head, inner, 2, every=2.4))
    ear = shape(f"Flap{k}", head, [near(head, P(14.4, -1.6)), P(20.0, -1.0), P(26.0, -7.0), P(29.4, -17.0), P(28.0, -27.0), P(23.6, -30.0), P(22.0, -22.0), P(22.0, -13.0), near(head, P(18.6, -7.4))], (2.0, 1.6), 2.6, sway=BOB)
    limbs.append(ear)
    cx = [sum(q[c] for q in ear["path"]) / len(ear["path"]) for c in range(3)]
    rim = rib(f"Rim{k}", f"Flap{k}", [near(ear, ear["path"][0])] + [[cx[c] + (q[c] - cx[c]) * 0.62 for c in range(3)] for q in ear["path"][1:-1]] + [near(ear, ear["path"][-1])], (1.5, 1.2), 2.6, sway=BOB)          # dark ears: a rim, and nothing in it
    limbs.append(rim)
    membranes.append(K.web(ear, rim, 2, every=2.4))
    blaze = shape(f"Dome{k}", core, [P(0.4, -4.0), P(2.6, -4.4), P(2.2, -10.0), P(2.6, -15.0), P(6.0, -19.0), P(10.6, -23.0), P(11.0, -29.0), P(7.0, -33.0), P(3.0, -31.6), P(0.4, -28.6)], (2.0, 1.6), 2.2, sway=BOB)
    limbs.append(blaze)
    limbs.append(ring(f"LampNose{k}", blaze, 2.0, -21.4, 1.9, a, (1.8, 1.8), step=1.0))
    spot = shape(f"Bead{k}", inner, [P(5.4, -7.4), P(8.0, -5.6), P(11.4, -6.6), P(11.0, -9.2), P(7.6, -9.6)], (2.4, 1.9), 1.6, sway=BOB)
    limbs.append(spot)
    eye_ = shape(f"BeadLow{k}", inner, [near(inner, P(17.6, -12.0)), P(12.0, -11.6), P(8.0, -14.4), P(11.4, -17.0), near(inner, P(18.2, -15.4))], (2.4, 1.9), 1.6, sway=BOB)
    limbs.append(eye_)
    out = rib(f"Side{k}", f"Pad{k}", [near(head, P(14.0, -35.0)), P(20.0, -42.0), P(27.0, -51.0), P(31.0, -62.0), P(31.0, -73.0), P(28.0, -82.0)], (2.0, 1.6), 3.0)
    hem = rib(f"Hem{k}", f"Pad{k}", [near(head, P(11.6, -37.4)), P(17.6, -44.6), P(23.6, -53.0), P(27.4, -62.6), P(27.4, -72.0), P(24.6, -80.0)], (1.6, 1.3), 3.0)
    limbs += [out, hem]
    membranes.append(K.web(out, hem, 2, every=2.8))
    cross = shape(f"Bib{k}", core, [P(0.5, -46.0), P(4.6, -46.0), P(5.4, -52.0), P(14.0, -52.6), P(18.0, -56.0), P(12.0, -61.0), P(6.0, -61.6), P(5.0, -70.0), P(0.5, -74.0)], (2.2, 1.8), 2.4)
    limbs.append(cross)
    boot = shape(f"Fore{k}", out, [near(out, P(28.4, -81.0)), P(27.0, -88.0), P(28.0, -95.0), P(20.0, -98.0), P(11.0, -96.0), P(12.6, -88.0), P(13.6, -80.0), near(hem, P(24.6, -80.0))], (2.0, 1.6), 2.6)
    limbs.append(boot)
    prisms += K.plates(ear, (0.34, 0.46), (0.6, 1.8, 3.6)) + K.plates(out, (0.36, 0.54, 0.72), (0.6, 2.0, 3.8)) + K.plates(boot, (0.26,), (0.6, 1.8, 3.4))
for k in range(N):
    for part in (f"Dome{k}", f"Bead{k}", f"BeadLow{k}", f"Bib{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Bead{k}", "BeadLow{k}", "LampNose{k}", "Dome{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it leans.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "one deep bark.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a heavier lean.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a longer cart.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Bernese",
    "premise": "A very large black dog with a white blaze, rust eyebrows and a white cross on its chest. It has come to lean on you. You will have to stand still.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 5.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Canis familiaris (Bernese mountain dog)", "kept": ["a white blaze and muzzle", "brow spots", "a white cross on the chest"],
              "changed": ["the heart on its brow", "one dog made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 46.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 1.8, "feel": "Heavy, gentle, slow to stop."},
}
