"""The Beagle: its nose has made a decision, and the rest of it is coming too.

THE REAL ANIMAL (Canis familiaris, the beagle): a small hound that follows hares by scent, with two hundred and twenty million smell
cells to a person's five. The long soft ears are said to stir the scent up off the ground. The white tip on its tail is there so
that people can see where in the long grass it has got to. Charles Darwin's ship was named after it.

THE HYPERSEA'S: N = 2, one dog from in front: a white blaze that widens into a white muzzle, warm patches round two big soft eyes,
long round ears hanging right down beside the face, a white chest and white legs, and the white tip of the tail up behind.

PRISMS: 3 on each ear (6) + 2 on each side of the chest (4) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): the ears swing over the ground.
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
    ear = shape(f"Flap{k}", crown, [near(crown, P(13.0, 0.0)), P(19.0, 0.4), P(24.6, -5.0), P(28.0, -15.0), P(29.6, -27.0), P(26.6, -36.0), P(21.0, -36.6), P(18.6, -28.0), P(20.6, -17.0), near(crown, P(17.8, -8.0))], (2.0, 1.6), 2.4, sway=BOB)
    limbs.append(ear)
    blaze = shape(f"Dome{k}", core, [P(0.4, -3.4), P(2.4, -3.4), P(2.6, -12.0), P(4.6, -19.0), P(9.0, -22.6), P(11.6, -28.0), P(9.6, -34.0), P(5.0, -37.0), P(1.6, -34.0), P(1.6, -29.0), P(5.0, -26.4), P(4.0, -23.4), P(0.4, -22.6)], (2.0, 1.6), 2.2, sway=BOB)
    limbs.append(blaze)
    nose = shape(f"Nose{k}", core, [P(0.4, -24.4), P(2.4, -24.6), P(2.0, -27.0), P(0.4, -28.0)], (2.6, 2.0), 1.4, sway=BOB)
    limbs.append(nose)
    eye_ = shape(f"Bead{k}", inner, [near(inner, P(15.4, -9.0)), P(11.0, -7.6), P(6.6, -9.6), P(6.4, -14.0), P(10.4, -16.6), near(inner, P(15.0, -15.6))], (2.4, 1.9), 1.6, sway=BOB)
    limbs.append(eye_)
    limbs.append(ring(f"Lamp{k}", eye_, 9.8, -11.8, 1.8, a, (2.0, 2.0), step=1.0))
    chest = shape(f"Side{k}", core, [P(0.5, -41.0), P(6.0, -41.0), P(12.0, -39.0), P(17.0, -44.0), P(20.0, -53.0), P(20.6, -64.0), P(17.0, -72.0), P(8.0, -74.6), P(0.5, -75.0)], (2.0, 1.6), 2.8)
    limbs.append(chest)
    leg = shape(f"Fore{k}", chest, [near(chest, P(18.4, -69.0)), P(17.0, -80.0), P(18.0, -88.0), P(20.6, -93.6), P(15.0, -95.6), P(7.0, -95.0), P(7.4, -86.0), near(chest, P(7.6, -74.6))], (2.0, 1.6), 2.6)
    limbs.append(leg)
    prisms += K.plates(ear, (0.30, 0.42, 0.52), (0.6, 1.8, 3.4)) + K.plates(chest, (0.36, 0.48), (0.6, 1.8, 3.6)) + K.plates(leg, (0.32,), (0.6, 1.8, 3.2))
for k in range(N):
    for part in (f"Flap{k}", f"Dome{k}", f"Nose{k}", f"Bead{k}", f"Side{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Bead{k}", "Lamp{k}", "Nose{k}", "Dome{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the ears swing over the ground.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a long howl.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it found the biscuits.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "longer ears.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Beagle",
    "premise": "A small hound with soft ears and a very good nose. The nose is in charge. It has smelt something wonderful, and it was yours.",
    "role": "predator",
    "symmetry": N,
    "lead": 5.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Canis familiaris (beagle)", "kept": ["a white blaze and muzzle", "long round ears hanging down", "a white chest and legs"],
              "changed": ["the heart on its brow", "one dog made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 58.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 6.4, "speed_ease": 0.8, "feel": "Nose down, weaving from side to side. Then a howl."},
}
