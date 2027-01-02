"""The Tuxedo: it has dressed for dinner, and dinner is late.

THE REAL ANIMAL (Felis catus, a black and white cat): the pattern is made before it is born. The cells that carry black start along
its back and walk down round both sides towards the belly, and where they do not arrive in time the coat is white: paws, bib, chin.
One of them sailed to Antarctica with Shackleton's rivals, and at least one has had a degree. In a town, one cat in three is this.

THE HYPERSEA'S: N = 2, one cat from in front, sitting very straight, drawn by its marks alone: a thin bright edge with two ears,
two slanting eyes, a white mask over the nose with whiskers, a white shirt front, and white paws side by side with a tail curled.

PRISMS: 1 on each cheek (2) + 4 down each side (8) + 1 on each paw (2) + 1 sting = 13.
MOTION (science): the end of the tail, only.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 96.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(6.0, 1.0), P(12.0, -0.6), P(18.0, -5.0), P(20.6, -13.0), P(19.0, -21.0), P(14.0, -28.0), P(7.6, -32.0), P(0.5, -33.4)], (2.0, 1.7), 2.4, sway=BOB)
    inner = rib(f"Mask{k}", None, [P(0.4, -0.8), P(6.0, -1.4), P(11.0, -3.0), P(16.0, -6.6), P(18.4, -13.0), P(17.0, -20.0), P(12.6, -26.0), P(7.0, -29.6), P(0.5, -31.0)], (1.6, 1.3), 2.4, sway=BOB)
    limbs += [head, inner]
    membranes.append(K.web(head, inner, 2, every=2.4))
    ear = shape(f"Horn{k}", head, [near(head, P(7.0, 0.8)), P(10.6, 8.0), P(16.6, 15.6), P(19.4, 6.0), near(head, P(19.0, -7.0)), near(head, P(13.0, -1.2))], (2.0, 1.6), 2.4, sway=BOB)
    limbs.append(ear)
    cx = [sum(q[c] for q in ear["path"]) / len(ear["path"]) for c in range(3)]
    rim = rib(f"Rim{k}", f"Horn{k}", [near(ear, ear["path"][0])] + [[cx[c] + (q[c] - cx[c]) * 0.62 for c in range(3)] for q in ear["path"][1:-1]] + [near(ear, ear["path"][-1])], (1.5, 1.2), 2.6, sway=BOB)          # dark ears: a rim, and nothing in it
    limbs.append(rim)
    membranes.append(K.web(ear, rim, 2, every=2.4))
    eye_ = shape(f"Bead{k}", inner, [near(inner, P(17.6, -9.6)), P(12.4, -9.0), P(7.0, -11.4), P(5.0, -14.6), P(10.0, -15.6), P(14.6, -13.6), near(inner, P(18.2, -12.0))], (2.4, 1.9), 1.6, sway=BOB)
    limbs.append(eye_)
    mask = shape(f"Dome{k}", core, [P(0.4, -12.0), P(1.6, -13.0), P(3.0, -18.0), P(8.0, -20.0), P(10.6, -23.0), P(8.0, -27.0), P(3.0, -29.0), P(0.4, -29.0)], (2.2, 1.8), 2.0, sway=BOB)
    limbs.append(mask)
    limbs.append(ring(f"LampNose{k}", mask, 1.4, -18.6, 1.2, a, (1.6, 1.6), step=0.9))
    for j, (r, z) in enumerate(((31.0, -17.0), (33.0, -22.6), (31.0, -28.0))):          # whiskers
        limbs.append(rib(f"Hair{k}_{j}", f"Dome{k}", [near(mask, P(9.4, -21.4 - 0.9 * j)), P(20.0, (z - 22.0) / 2), P(r, z)], (3.4, 1.6), 3.0, sway=BOB))
    out = rib(f"Side{k}", f"Pad{k}", [near(head, P(12.6, -29.2)), P(15.0, -36.0), P(20.0, -46.0), P(24.6, -58.0), P(26.6, -71.0), P(24.0, -83.0), P(15.0, -88.0)], (2.0, 1.6), 3.0)
    hem = rib(f"Hem{k}", f"Pad{k}", [near(head, P(10.0, -30.6)), P(12.6, -38.0), P(17.4, -47.6), P(21.4, -59.0), P(23.2, -70.6), P(21.0, -80.0), P(14.4, -84.4)], (1.6, 1.3), 3.0)
    limbs += [out, hem]
    membranes.append(K.web(out, hem, 2, every=2.8))
    shirt = shape(f"Bib{k}", core, [P(0.5, -36.0), P(7.0, -37.0), P(10.6, -44.0), P(10.0, -53.0), P(5.0, -62.0), P(0.5, -66.0)], (2.2, 1.8), 2.4)
    limbs.append(shirt)
    paw = shape(f"Fore{k}", core, [P(1.0, -80.0), P(4.0, -78.0), P(8.0, -79.6), P(10.0, -87.0), P(7.0, -91.0), P(1.6, -91.0)], (2.2, 1.8), 2.2)
    limbs.append(paw)
    prisms += K.plates(head, (0.46,), (0.6, 1.8, 3.4)) + K.plates(out, (0.30, 0.44, 0.58, 0.72), (0.6, 2.0, 3.8)) + K.plates(paw, (0.62,), (0.6, 1.8, 3.0))
for k in range(N):
    for part in (f"Bead{k}", f"Dome{k}", f"Bib{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Bead{k}", "LampNose{k}", "Dome{k}", "Bib{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the tip of the tail.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "one white paw.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a second dinner.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "it is on the roof.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Tuxedo",
    "premise": "A black cat in a white shirt front and white gloves. It has been ready for some time. It would like to know who is in charge of the kitchen.",
    "role": "predator",
    "symmetry": N,
    "lead": 16.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Felis catus (black and white cat)", "kept": ["a white bib and mask", "white paws", "whiskers"],
              "changed": ["the heart on its brow", "one cat made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 58.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 0.9, "feel": "Sits. Then is somewhere else."},
}
