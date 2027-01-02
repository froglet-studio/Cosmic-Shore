"""The Pulsatrix: it has read the letter, and it is thinking what to answer.

THE REAL ANIMAL (Pulsatrix perspicillata): the spectacled owl of the rain forests from Mexico to Argentina. It is dark chocolate
all over the head and breast, with two broad white crescents round the eyes that meet over the beak like a pair of reading
glasses. The young are the other way about, white with a black mask, and take five years to change. Its call is a hollow
knocking, faster and faster, like a sheet of tin being shaken.

THE HYPERSEA'S: N = 2, one owl from in front, drawn by its marks alone: a thin bright edge, the white spectacles, two lit eyes, a
pale beak, a white moustache under it, a dark breast band, a pale belly, two feet on the bough.

PRISMS: 2 on each side of the head (4) + 3 down each wing (6) + 1 on each side of the bough (2) + 1 sting = 13.
MOTION (science): the head turns, and the glasses with it.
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(9.0, 1.2), P(17.0, -2.4), P(22.4, -9.0), P(24.0, -17.0), P(22.0, -26.0), P(20.0, -32.0), P(25.0, -40.0), P(28.0, -52.0), P(27.0, -64.0), P(21.0, -74.0), P(12.0, -80.0)], (2.0, 1.7), 2.8, sway=BOB)
    inner = rib(f"Mask{k}", None, [P(0.4, -0.8), P(8.2, -1.4), P(15.2, -4.6), P(19.8, -10.2), P(21.2, -17.0), P(19.2, -25.6), P(17.0, -32.0), P(21.8, -41.0), P(24.4, -52.0), P(23.6, -62.6), P(18.6, -71.0), P(11.0, -76.6)], (1.6, 1.3), 2.8, sway=BOB)
    limbs += [head, inner]
    membranes.append(K.web(head, inner, 2, every=2.6))
    # the glasses: a brow and a moustache, meeting over the beak
    specs_ = shape(f"Brow{k}", core, [P(0.4, -13.0), P(2.6, -9.0), P(7.0, -5.8), P(12.6, -6.0), P(17.0, -9.4), P(12.4, -8.8), P(8.0, -9.4), P(5.0, -12.4), P(3.6, -17.0), P(0.4, -18.0)], (2.2, 1.8), 1.8, sway=BOB)
    limbs.append(specs_)
    eye_ = shape(f"Bead{k}", inner, [near(inner, P(20.4, -13.6)), P(14.6, -12.0), P(9.6, -12.8), P(7.0, -16.6), P(9.0, -20.6), P(13.0, -21.0), P(16.4, -18.0), near(inner, P(21.0, -16.0))], (2.2, 1.8), 1.8, sway=BOB)
    limbs.append(eye_)
    limbs.append(ring(f"Lamp{k}", eye_, 11.4, -16.6, 1.9, a, (1.8, 1.8), step=1.0))
    beak = shape(f"Nose{k}", core, [P(0.4, -19.4), P(2.4, -20.4), P(1.8, -24.4), P(0.4, -27.0)], (2.8, 2.2), 1.6, sway=BOB)
    limbs.append(beak)
    lip = shape(f"Lip{k}", core, [P(0.4, -29.4), P(4.4, -26.4), P(9.0, -25.0), P(15.0, -26.0), P(10.0, -29.6), P(4.6, -32.0), P(0.4, -33.0)], (2.2, 1.8), 1.8, sway=BOB)
    limbs.append(lip)
    belly = shape(f"Side{k}", core, [P(0.5, -48.0), P(8.0, -47.0), P(16.0, -49.6), P(18.6, -57.0), P(15.6, -66.0), P(8.6, -72.6), P(0.5, -74.6)], (2.0, 1.6), 2.6)
    limbs.append(belly)
    toe = shape(f"Shank{k}", core, [P(4.0, -76.4), P(6.6, -75.4), P(9.4, -76.4), P(9.0, -81.6), P(4.6, -81.6)], (2.4, 1.9), 1.8)
    limbs.append(toe)
    bough = shape(f"Bough{k}", core, [P(0.5, -83.0), P(18.0, -83.4), P(34.0, -82.0), P(45.0, -78.0), P(40.0, -86.0), P(24.0, -90.4), P(0.5, -90.6)], (2.0, 1.6), 3.6)
    limbs.append(bough)
    prisms += K.plates(head, (0.28, 0.38, 0.60, 0.70, 0.80), (0.6, 2.0, 3.8)) + K.plates(bough, (0.42,), (0.6, 2.0, 4.0))
for k in range(N):
    for part in (f"Brow{k}", f"Bead{k}", f"Nose{k}", f"Lip{k}", f"Side{k}", f"Shank{k}", f"Bough{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Brow{k}", "Bead{k}", "Lamp{k}", "Lip{k}"]
FORMS = {
    "Time": K.form(limbs, N, "a knocking.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "talons.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a slower answer.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the next clearing.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Pulsatrix",
    "premise": "A dark owl in white spectacles. It has turned its whole head to look at you over them. It is waiting for you to explain.",
    "role": "predator",
    "symmetry": N,
    "lead": 5.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pulsatrix perspicillata (spectacled owl)", "kept": ["white spectacles on a dark face", "a dark breast band over a pale belly", "a white moustache"],
              "changed": ["the heart on its brow", "one owl made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 50.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 5.6, "speed_ease": 1.4, "feel": "Silent, all at once."},
}
