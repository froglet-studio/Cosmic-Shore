"""The Boselaphus: it is a cow at the front, a horse at the back, and neither.

THE REAL ANIMAL (Boselaphus tragocamelus, the nilgai): the largest antelope in Asia. The bull is blue grey, with two short straight horns like a pair of thumbs, two white spots on each cheek, a white bib, a tassel of
hair hanging from the bib, and a white band round each ankle. Rivals fight kneeling down.

THE HYPERSEA'S: N = 2, one bull from in front: two very short cones of horn, wide ears with pale tips, two round white spots stacked on each cheek, a white lip, a broad white bib
with a dark tassel through it, a heavy dark body, and two thin white bands on each leg.

PRISMS: 4 on each side of the body (8) + 2 on each leg (4) + 1 sting = 13.
MOTION (science): it kneels, very politely, and then it pushes.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 112.0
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.6), P(6.0, 0.0), P(10.4, -4.0), P(11.0, -11.0), P(8.6, -19.0), P(6.6, -26.0), P(6.4, -31.0), P(4.0, -35.0), P(0.5, -36.0)], (2.0, 1.7), 1.9, sway=BOB)
    limbs.append(head)
    horn = shape(f"Horn{k}", head, [near(head, P(3.0, 0.2)), P(4.6, 6.0), P(6.4, 11.0), P(7.8, 5.6), near(head, P(8.0, -1.4))], (2.0, 1.7), 1.8, sway=BOB)
    limbs.append(horn)
    ear = shape(f"HornB{k}", head, [near(head, P(9.8, -3.4)), P(15.0, -1.4), P(21.0, -4.4), P(23.0, -9.0), P(17.0, -9.6), near(head, P(10.8, -8.0))], (1.8, 1.5), 1.7, sway=BOB)
    limbs.append(ear)
    limbs.append(ring(f"Lamp{k}", head, 7.0, -11.4, 1.6, a, (1.7, 1.7), step=0.6))
    limbs.append(shape(f"Cheek{k}", head, [near(head, P(9.6, -15.4)), P(6.0, -15.0), P(4.0, -17.0), P(6.0, -19.4), near(head, P(8.6, -18.8))], (1.4, 1.1), 1.2, sway=BOB))
    limbs.append(shape(f"Lock{k}", head, [near(head, P(7.8, -21.6)), P(5.0, -21.0), P(3.0, -23.0), P(4.8, -25.6), near(head, P(6.8, -25.0))], (1.4, 1.1), 1.2, sway=BOB))
    limbs.append(shape(f"Nose{k}", core, [P(0.5, -31.6), P(4.4, -31.0), P(4.6, -33.6), P(2.6, -35.0), P(0.5, -35.4)], (1.4, 1.1), 1.3, sway=BOB))
    bib = rib(f"Dome{k}", core["name"], [P(0.5, -39.0), P(6.0, -38.6), P(11.0, -41.0), P(12.0, -47.0), P(8.0, -53.0), P(3.0, -56.0)], (1.7, 1.4), 1.7)
    tuft = rib(f"Rim{k}", core["name"], [P(0.5, -39.0), P(0.9, -42.0), P(1.6, -45.0), P(2.6, -48.0), P(2.8, -52.0), P(2.6, -56.4)], (1.3, 1.1), 1.7)
    limbs += [bib, tuft]
    membranes.append(K.web(bib, tuft, 2, every=1.3))
    side = rib(f"Side{k}", f"Pad{k}", [near(head, P(7.0, -28.0)), P(16.0, -34.0), P(25.0, -42.0), P(28.0, -55.0), P(26.0, -68.0), P(19.0, -77.0), P(8.0, -80.0)], (2.2, 1.8), 2.2)
    limbs.append(side)
    leg = rib(f"Fore{k}", f"Side{k}", [near(side, P(11.0, -79.0)), P(12.0, -86.0), P(11.6, -93.0), P(11.0, -100.0), P(10.0, -105.0)], (2.4, 2.0), 1.9)
    limbs.append(leg)
    for j, z in enumerate((-91.0, -97.6)):
        limbs.append(shape(f"Claw{j}{k}", leg, [near(leg, P(11.4, z)), P(8.0, z + 0.4), P(8.0, z - 2.8), P(14.6, z - 2.8), P(14.6, z + 0.4)], (1.3, 1.0), 1.3))
    prisms += K.plates(side, (0.40, 0.52, 0.64, 0.76), (0.5, 1.5, 2.8)) + K.plates(leg, (0.26, 0.66), (0.5, 1.4, 2.6))
for k in range(N):
    for part in (f"Horn{k}", f"HornB{k}", f"Cheek{k}", f"Lock{k}", f"Nose{k}", f"Claw0{k}", f"Claw1{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}"]

K.stout_all(["Side#", "Pad#", "Fore#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it kneels, and then it pushes.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "two short points.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a broader bib.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "ears all the way out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Boselaphus",
    "premise": "A very large blue antelope with very small horns. It has two white spots on each cheek and a tassel. It kneels down before a fight, which is good manners.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Boselaphus tragocamelus (nilgai bull)", "kept": ["two very short straight horns", "two white spots stacked on each cheek", "a white bib with a dark tassel, and white bands on the legs"],
              "changed": ["the heart between its horns", "one antelope made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 58.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 0.5, "feel": "Kneel. Push. Stand up. Nod."},
}
