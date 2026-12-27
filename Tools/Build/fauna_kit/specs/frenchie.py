"""The Frenchie: it is snoring, and it is awake.

THE REAL ANIMAL (Canis familiaris, the French bulldog): a small bulldog that went to France with the lace makers of Nottingham
when the machines took their work, and came back with ears. They stand straight up like a bat's, wide at the bottom and round at
the top. It has a square flat head, a nose pushed in between the eyes and lips that hang down on both sides like curtains. It
cannot swim, and it does not know.

THE HYPERSEA'S: N = 2, one dog from in front, sitting: two round upright ears, a square face with a dark band down the brow, wide
eyes, a flat nose with a fold over it, heavy lips to both sides of a small underbite, a wide chest and bowed front legs.

PRISMS: 2 on each cheek (4) + 2 on each shoulder (4) + 2 down each leg (4) + 1 sting = 13.
MOTION (science): the ears turn first.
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
    skull = rib(f"Pad{k}", None, [P(0.3, 1.8), P(8.0, 1.2), P(16.0, -0.6), P(22.0, -5.0), P(24.4, -13.0), P(24.4, -21.0)], (2.0, 1.7), 2.4, sway=BOB)
    blaze = rib(f"Mask{k}", "Core", [near(core, P(0.0, -3.4)), P(2.4, -4.4), P(3.0, -9.0), P(3.6, -13.0), P(8.0, -17.0), P(14.0, -20.0), P(19.6, -22.0)], (1.6, 1.3), 2.4, sway=BOB)
    limbs += [skull, blaze]
    membranes.append(K.web(skull, blaze, 3, every=2.6))
    ear = shape(f"Horn{k}", skull, [near(skull, P(10.6, 0.6)), P(9.4, 9.0), P(12.0, 17.0), P(16.6, 20.6), P(21.0, 18.0), P(23.6, 9.0), P(23.6, 1.0), near(skull, P(21.6, -4.6))], (2.0, 1.6), 2.6, sway=BOB)
    limbs.append(ear)
    limbs.append(ring(f"Lamp{k}", skull, 14.6, -12.4, 2.7, a, (2.0, 2.0), step=1.0))
    fold = shape(f"Brow{k}", core, [P(0.4, -14.0), P(4.0, -15.0), P(8.4, -19.6), P(8.0, -22.0), P(4.0, -19.0), P(0.4, -17.6)], (2.4, 2.0), 2.0, sway=BOB)          # the fold over the nose
    limbs.append(fold)
    nose = shape(f"Nose{k}", core, [P(0.4, -19.6), P(4.0, -21.0), P(4.6, -24.0), P(2.0, -25.6), P(0.4, -25.0)], (3.0, 2.4), 1.6, sway=BOB)
    limbs.append(nose)
    jowl = shape(f"Lip{k}", core, [P(0.5, -27.4), P(5.0, -27.0), P(8.6, -24.6), P(15.0, -23.6), P(20.0, -27.0), P(21.0, -34.0), P(17.4, -41.0), P(12.4, -41.0), P(8.0, -35.0), P(0.5, -31.6)], (2.2, 1.8), 2.4, sway=BOB)          # curtains
    limbs.append(jowl)
    chin = shape(f"Chin{k}", core, [P(0.5, -34.4), P(5.0, -36.4), P(9.0, -42.0), P(6.0, -45.4), P(0.5, -46.0)], (2.2, 1.8), 2.2, sway=BOB)
    limbs.append(chin)
    chest = shape(f"Side{k}", core, [P(0.5, -50.0), P(9.0, -49.0), P(18.0, -45.0), P(27.0, -49.0), P(31.0, -58.0), P(27.0, -66.0), P(16.0, -73.0), P(0.5, -76.0)], (2.0, 1.6), 3.0)
    limbs.append(chest)
    leg = shape(f"Fore{k}", chest, [near(chest, P(29.6, -61.0)), P(33.0, -70.0), P(29.0, -80.0), P(33.0, -88.0), P(26.0, -91.0), P(17.6, -88.6), P(19.4, -80.0), P(20.0, -74.0), near(chest, P(20.6, -70.2))], (2.0, 1.6), 2.8)
    limbs.append(leg)
    prisms += K.plates(skull, (0.72, 0.92), (0.6, 2.0, 3.6)) + K.plates(chest, (0.26, 0.36), (0.6, 2.0, 4.0)) + K.plates(leg, (0.14, 0.34), (0.6, 1.8, 3.6))
for k in range(N):
    for part in (f"Horn{k}", f"Brow{k}", f"Nose{k}", f"Lip{k}", f"Chin{k}", f"Side{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}", "Lip{k}", "Chin{k}"]
FORMS = {
    "Time": K.form(limbs, N, "one snort.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "an underbite.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a deeper snore.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "it sits on you.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Frenchie",
    "premise": "A small square dog with ears like a bat and a nose that has been pushed in. It is making a noise like a very old engine. It is quite happy.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 21.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Canis familiaris (French bulldog)", "kept": ["round upright bat ears", "a flat nose with a fold", "hanging lips"],
              "changed": ["the heart on its brow", "one dog made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 42.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 5.6, "speed_ease": 1.6, "feel": "Short runs. Long rests."},
}
