"""The Antarcticus: held on with a strap.

THE REAL ANIMAL (Pygoscelis antarcticus, the chinstrap penguin): it climbs bare rock higher than any other penguin, a hundred metres up from the sea, to nest where the snow goes first. While it sits, it nods off
ten thousand times a day, four seconds at a time, and gets eleven hours of sleep that way.

THE HYPERSEA'S: N = 2, one penguin from in front: a black cap, a round white face with a bright eye on each side and a stout black beak in the middle, one thin black
line running under the chin from ear to ear, a wide white front, black flippers held out, and two feet.

PRISMS: 1 on each side of the head (2) + 3 on each side of the coat (6) + 2 on each flipper (4) + 1 sting = 13.
MOTION (science): it nods off, and on.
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
    cap = rib(f"Pad{k}", None, [P(0.4, 2.8), P(7.0, 2.0), P(12.0, -2.0), P(14.6, -9.0), P(15.0, -17.0), P(15.6, -25.0)], (2.8, 2.4), 2.0, sway=BOB)
    limbs.append(cap)
    face = rib(f"Cheek{k}", core["name"], [P(0.5, -4.6), P(5.0, -4.4), P(9.0, -6.6), P(11.6, -11.0), P(11.4, -16.6), P(8.0, -21.0), P(4.0, -23.0), P(0.5, -23.6)], (1.7, 1.4), 1.8, sway=BOB)
    hole = rib(f"Mask{k}", core["name"], [P(0.5, -4.8), P(0.8, -7.6), P(3.0, -9.6), P(5.6, -8.6), P(8.0, -9.6), P(7.4, -12.0), P(4.6, -11.6), P(3.4, -14.6), P(0.9, -19.4), P(0.5, -23.2)], (1.3, 1.1), 1.8, sway=BOB)
    limbs += [face, hole]
    membranes.append(K.web(face, hole, 2, every=1.2))
    limbs.append(ring(f"Lamp{k}", hole, 6.6, -10.2, 0.9, a, (1.6, 1.6), step=0.5))
    front = rib(f"Dome{k}", core["name"], [P(0.5, -26.4), P(4.6, -25.8), P(9.4, -23.4), P(13.0, -19.6), P(13.4, -28.0), P(18.0, -38.0), P(20.6, -50.0), P(20.6, -62.0), P(17.0, -74.0), P(10.0, -82.0), P(0.5, -84.0)], (1.9, 1.6), 2.4)
    inn = rib(f"Rim{k}", core["name"], [P(0.5, -26.4), P(0.8, -33.0), P(0.8, -40.0), P(0.8, -47.0), P(0.8, -54.0), P(0.8, -61.0), P(0.8, -68.0), P(0.8, -75.0), P(0.5, -83.6)], (1.4, 1.2), 2.4)
    limbs += [front, inn]
    membranes.append(K.web(front, inn, 2, every=2.0))
    coat = rib(f"Side{k}", f"Pad{k}", [near(cap, P(15.4, -23.6)), P(20.0, -33.0), P(24.6, -44.0), P(26.0, -56.0), P(24.0, -69.0), P(18.0, -80.0), P(12.0, -86.0)], (2.8, 2.4), 2.4)
    limbs.append(coat)
    flip = rib(f"Fore{k}", f"Side{k}", [near(coat, P(21.6, -36.6)), P(30.0, -41.0), P(37.0, -50.0), P(41.0, -61.0), P(36.0, -59.0), P(30.0, -53.0), near(coat, P(25.6, -50.0))], (2.6, 2.2), 2.2)
    limbs.append(flip)
    foot = shape(f"Neck{k}", core, [P(0.8, -85.0), P(5.0, -86.0), P(12.0, -86.0), P(16.0, -92.0), P(12.0, -91.6), P(10.0, -95.0), P(7.6, -91.6), P(3.4, -93.0), P(4.6, -88.6)], (1.6, 1.3), 1.7)
    limbs.append(foot)
    prisms += K.plates(cap, (0.70,), (0.5, 1.5, 2.8)) + K.plates(coat, (0.36, 0.54, 0.72), (0.6, 1.8, 3.2)) + K.plates(flip, (0.22, 0.36), (0.5, 1.5, 2.8))
for k in range(N):
    K.fill(f"Neck{k}", limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Cheek{k}"]

K.stout_all(["Side#", "Pad#", "Fore#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it nods off, and on.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a peck, wide awake.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it is asleep. It is awake. It is asleep.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "flippers out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Antarcticus",
    "premise": "A penguin whose hat is held on with a thin black strap. It is asleep. No, it is awake. It is",
    "role": "predator",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pygoscelis antarcticus (chinstrap penguin)", "kept": ["a thin black line under its chin", "a white face under a black cap", "black flippers"],
              "changed": ["the heart on its crown", "one penguin made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 58.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 8.0, "speed_ease": 0.4, "feel": "Up the rock, hop by hop."},
}
