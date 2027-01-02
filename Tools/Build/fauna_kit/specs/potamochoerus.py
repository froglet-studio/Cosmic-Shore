"""The Potamochoerus: dressed for something.

THE REAL ANIMAL (Potamochoerus porcus, the red river hog of the West African forest): bright orange, with a white stripe down its back, white
rings round its eyes, white whiskers, and long leaf-shaped ears that end in white tassels. When it is alarmed it fluffs all of this
out at once. It follows chimpanzees about to eat the fruit they drop.

THE HYPERSEA'S: N = 2, one hog from in front: a white crest standing up in the middle of a dark brow, a white ring round each eye, a big fan
of white whiskers on each cheek, long ears held out and down with a tassel at each tip, a flat round snout with two nostrils, a
round solid body, and short dark legs on little hooves.

PRISMS: 1 on each ear (2) + 1 on each whisker fan (2) + 3 down each flank (6) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): the tassels swing when it trots.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 84.0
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
    crest = shape(f"Pad{k}", core, [P(0.4, 7.0), P(1.6, 3.6), P(4.6, 6.4), P(4.0, 0.6), P(3.0, -6.0), P(0.4, -10.0)], (2.0, 1.6), 1.7, sway=BOB)
    limbs.append(crest)
    brow = rib(f"Mask{k}", None, [P(0.4, 1.8), P(6.0, 2.0), P(12.0, 0.4), P(16.0, -4.4), P(16.4, -11.0)], (1.8, 1.5), 2.2, sway=BOB)
    limbs.append(brow)
    ear = shape(f"Horn{k}", brow, [near(brow, P(13.0, -0.4)), P(21.0, 3.4), P(30.0, 1.0), P(36.0, -5.0), P(40.6, -12.0), P(47.0, -26.0), P(41.0, -21.0), P(35.0, -11.4), P(28.0, -6.4), P(21.0, -5.0), near(brow, P(16.2, -5.6))], (2.0, 1.6), 2.2, sway=BOB)
    limbs.append(ear)
    eye_ = shape(f"Bead{k}", brow, [near(brow, P(11.0, 0.8)), P(13.0, -4.0), P(13.6, -9.0), P(11.0, -12.8), P(7.4, -12.6), P(5.4, -9.0), P(6.4, -4.4), near(brow, P(8.6, 1.4))], (1.8, 1.5), 1.6, sway=BOB)
    limbs.append(eye_)
    limbs.append(ring(f"Lamp{k}", eye_, 9.4, -8.6, 1.8, a, (2.0, 2.0), step=0.8))
    fan = shape(f"Cheek{k}", brow, [near(brow, P(16.4, -9.4)), P(21.0, -11.0), P(19.4, -14.4), P(25.0, -18.0), P(20.4, -19.4), P(24.0, -26.0), P(18.6, -24.4), P(18.0, -31.0), P(13.4, -25.0), P(12.4, -17.0), near(brow, P(16.2, -11.0))], (2.0, 1.6), 1.9, sway=BOB)
    limbs.append(fan)
    snout = shape(f"Dome{k}", core, [P(0.4, -24.0), P(5.0, -24.6), P(8.4, -27.6), P(8.6, -32.4), P(5.4, -35.6), P(0.4, -36.4)], (2.2, 1.8), 1.8, sway=BOB)
    limbs.append(snout)
    limbs.append(ring(f"LampNose{k}", snout, 3.6, -30.2, 1.1, a, (1.6, 1.6), step=0.7))
    side = rib(f"Side{k}", core["name"], [P(0.5, -41.0), P(9.0, -39.6), P(17.0, -35.0), P(25.0, -34.0), P(31.0, -41.0), P(33.0, -52.0), P(30.0, -62.0), P(22.0, -69.0), P(10.0, -71.0), P(0.5, -71.4)], (2.2, 1.8), 2.8)
    inn = rib(f"Rim{k}", core["name"], [P(0.5, -41.0), P(0.8, -44.0), P(0.8, -48.0), P(0.8, -52.0), P(0.8, -56.0), P(0.8, -60.0), P(0.8, -64.0), P(0.8, -67.0), P(0.5, -71.4)], (1.4, 1.2), 2.8)
    limbs += [side, inn]
    membranes.append(K.web(side, inn, 2, every=2.2))
    leg = shape(f"Fore{k}", core, [P(12.0, -72.6), P(21.0, -72.0), P(19.4, -79.0), P(20.0, -85.0), P(21.4, -89.0), P(13.4, -89.0), P(14.6, -85.0), P(14.0, -79.0)], (1.8, 1.5), 2.0)
    limbs.append(leg)
    prisms += K.plates(ear, (0.62,), (0.5, 1.4, 2.8)) + K.plates(fan, (0.44,), (0.5, 1.4, 2.8)) + K.plates(side, (0.40, 0.54, 0.68), (0.6, 1.8, 3.4)) + K.plates(leg, (0.30,), (0.5, 1.4, 2.8))
for k in range(N):
    for part in (f"Pad{k}", f"Horn{k}", f"Bead{k}", f"Cheek{k}", f"Dome{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "LampNose{k}", "Bead{k}", "Cheek{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the tassels swing when it trots.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "everything fluffed out.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "shoulder down.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "ears wide.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Potamochoerus",
    "premise": "A round hog with white spectacles, a white moustache and tassels on its ears. It is going to eat something off the floor and it is going to look splendid.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 16.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Potamochoerus porcus (red river hog)", "kept": ["long ears with tassels", "a white ring round each eye", "a fan of white whiskers"],
              "changed": ["the heart at the foot of its crest", "one hog made of two mirrored halves"], "vessel": "Rhino"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 60.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 0.5, "feel": "A busy trot, nose down, tassels everywhere."},
}
