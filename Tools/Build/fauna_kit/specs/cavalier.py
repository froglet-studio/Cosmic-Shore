"""The Cavalier: its whole job is your lap.

THE REAL ANIMAL (Canis familiaris, the Cavalier King Charles spaniel): King Charles the Second had so many that they followed him to
council. It is said that he played with them and did not listen. They were kept to warm the lap and the feet, and to draw the fleas
off their owner. The chestnut thumb print some of them have on the crown is called the Blenheim spot, after a duchess's thumb.

THE HYPERSEA'S: N = 2, one small dog from in front: very big round eyes far apart, a white blaze and a soft white muzzle, long ears
covered in waves of silky hair that fall past the chin, a white frill on the chest, and feathered feet.

PRISMS: 3 on each ear (6) + 2 on each side of the chest (4) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): it leans on you.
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
    crown = rib(f"Pad{k}", None, [P(0.3, 1.8), P(8.0, 1.6), P(14.0, -0.6), P(17.6, -6.0), P(18.0, -13.0), P(16.0, -21.0), P(11.6, -26.0)], (2.0, 1.7), 2.2, sway=BOB)
    inner = rib(f"Mask{k}", None, [P(0.4, -0.8), P(7.4, -1.0), P(12.4, -2.8), P(15.2, -7.0), P(15.6, -13.0), P(13.8, -20.0), P(10.6, -24.0)], (1.6, 1.3), 2.2, sway=BOB)
    limbs += [crown, inner]
    membranes.append(K.web(crown, inner, 2, every=2.4))
    ear = rib(f"Flap{k}", f"Pad{k}", [near(crown, P(13.0, 0.0)), P(20.0, -0.4), P(27.0, -8.0), P(31.0, -18.0), P(37.0, -25.0), P(32.0, -29.0), P(39.0, -37.0), P(33.0, -40.0), P(36.0, -49.0), P(29.0, -48.0), P(28.0, -56.0), P(22.6, -50.0)], (2.0, 1.6), 2.4, sway=BOB)
    inner_ear = rib(f"FlapIn{k}", f"Pad{k}", [near(crown, P(17.8, -8.0)), P(21.0, -17.0), P(20.6, -28.0), P(18.6, -38.0), P(17.6, -45.0), P(22.6, -50.0)], (2.0, 1.6), 2.4, sway=BOB)
    limbs += [ear, inner_ear]
    membranes.append(K.web(ear, inner_ear, 2, every=2.2))
    blaze = shape(f"Dome{k}", core, [P(0.4, -3.4), P(2.4, -3.4), P(2.6, -12.0), P(4.0, -17.0), P(8.0, -20.0), P(10.6, -25.0), P(9.0, -31.0), P(5.0, -34.0), P(1.6, -34.0), P(1.6, -29.0), P(5.0, -26.4), P(4.0, -23.4), P(0.4, -22.6)], (2.0, 1.6), 2.2, sway=BOB)
    limbs.append(blaze)
    nose = shape(f"Nose{k}", core, [P(0.4, -24.4), P(2.4, -24.6), P(2.0, -27.0), P(0.4, -28.0)], (2.6, 2.0), 1.4, sway=BOB)
    limbs.append(nose)
    eye_ = shape(f"Bead{k}", inner, [near(inner, P(15.4, -8.6)), P(11.0, -6.6), P(6.0, -9.0), P(5.8, -14.4), P(10.4, -17.6), near(inner, P(14.8, -16.6))], (2.4, 1.9), 1.6, sway=BOB)
    limbs.append(eye_)
    limbs.append(ring(f"Lamp{k}", eye_, 10.2, -12.0, 2.6, a, (2.0, 2.0), step=1.0))
    chest = shape(f"Side{k}", core, [P(0.5, -39.0), P(7.0, -38.0), P(14.0, -36.0), P(17.0, -43.0), P(14.6, -47.0), P(19.6, -52.0), P(17.0, -57.0), P(21.0, -63.0), P(17.0, -69.0), P(8.0, -72.6), P(0.5, -76.0)], (2.0, 1.6), 2.8)
    limbs.append(chest)
    leg = shape(f"Fore{k}", chest, [near(chest, P(17.0, -69.0)), P(19.6, -76.0), P(17.6, -82.0), P(21.6, -89.0), P(17.6, -92.4), P(7.0, -92.0), P(8.0, -84.0), near(chest, P(8.0, -72.6))], (2.0, 1.6), 2.6)
    limbs.append(leg)
    prisms += K.plates(ear, (0.22, 0.44, 0.62), (0.6, 1.8, 3.4)) + K.plates(chest, (0.36, 0.48), (0.6, 1.8, 3.6)) + K.plates(leg, (0.32,), (0.6, 1.8, 3.2))
for k in range(N):
    for part in (f"Dome{k}", f"Nose{k}", f"Bead{k}", f"Side{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Bead{k}", "Lamp{k}", "Nose{k}", "Dome{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it leans on you.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a small sigh.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a warm lap.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "longer silk.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Cavalier",
    "premise": "A small silky dog with enormous eyes. It has no work to do and does it very well. Sit down for a moment and see.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 5.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Canis familiaris (Cavalier King Charles spaniel)", "kept": ["a white blaze and muzzle", "long wavy ears", "very large round eyes"],
              "changed": ["the heart on its brow", "one dog made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 58.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 6.4, "speed_ease": 0.8, "feel": "Follows closely. Stops when you stop."},
}
