"""The Aegithalos: a lollipop with feelings.

THE REAL ANIMAL (Aegithalos caudatus, the long-tailed tit): it weighs less than a heaped teaspoon of sugar, and more than half its length is tail. The nest is a ball of moss tied up with spider silk that stretches
as the chicks grow, lined with up to two thousand feathers. In winter the whole family sleeps in one row, and the ones on the ends keep
trying to get to the middle.

THE HYPERSEA'S: N = 2, one bird from in front: a perfectly round fluffy white ball with no neck, a broad dark stripe over each eye, a tiny stub of a dark
beak, two dark folded wings at the sides, thin dark feet, and a very long narrow dark tail with white edges straight down.

PRISMS: 4 on each side of the ball (8) + 1 on each wing (2) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): it bounces, and all the others bounce after it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 104.0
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
    ball = rib(f"Pad{k}", None, [P(0.4, 2.8), P(7.0, 3.0), P(8.4, 1.6), P(15.0, -0.6), P(16.0, -3.0), P(21.6, -8.0), P(21.6, -11.6), P(25.6, -18.0), P(24.6, -21.6), P(26.4, -29.0), P(24.0, -32.0), P(22.6, -39.0), P(18.6, -40.6), P(15.0, -46.6), P(11.0, -46.0), P(6.0, -50.4), P(0.5, -50.0)], (1.8, 1.5), 2.2, sway=BOB)
    core2 = rib(f"Mask{k}", None, [P(0.4, 1.8), P(3.0, 0.4), P(5.4, -1.6), P(10.0, -3.6), P(16.0, -9.4), P(17.0, -14.0), P(12.0, -11.4), P(9.6, -14.4), P(6.4, -13.4), P(6.4, -9.6), P(3.0, -7.0), P(0.9, -9.0), P(0.9, -14.0), P(2.6, -15.4), P(1.6, -18.0), P(0.8, -19.0), P(0.8, -30.0), P(0.5, -49.6)], (1.3, 1.1), 2.2, sway=BOB)
    limbs += [ball, core2]
    membranes.append(K.web(ball, core2, 2, every=1.5))
    limbs.append(ring(f"Lamp{k}", core2, 8.2, -11.6, 1.2, a, (1.9, 1.9), step=0.6))
    wing = rib(f"Side{k}", f"Pad{k}", [near(ball, P(25.4, -20.0)), P(30.6, -26.0), P(31.6, -36.0), P(27.0, -46.0), P(19.0, -54.0), near(ball, P(20.0, -40.0))], (2.6, 2.2), 2.2)
    limbs.append(wing)
    foot = rib(f"Fore{k}", f"Pad{k}", [near(ball, P(8.0, -48.6)), P(9.0, -54.0), P(15.0, -57.0), P(9.4, -57.6), P(9.0, -62.0)], (1.7, 1.4), 1.6)
    limbs.append(foot)
    tail2 = shape(f"Dome{k}", core, [P(2.4, -52.0), P(5.4, -53.6), P(7.0, -66.0), P(7.4, -80.0), P(6.4, -94.0), P(3.4, -104.0), P(4.0, -92.0), P(4.2, -78.0), P(3.8, -65.0)], (1.6, 1.3), 1.9)
    limbs.append(tail2)
    prisms += K.plates(ball, (0.30, 0.42, 0.54, 0.66), (0.5, 1.5, 2.8)) + K.plates(wing, (0.40,), (0.5, 1.5, 2.8)) + K.plates(tail2, (0.26,), (0.5, 1.4, 2.8))
for k in range(N):
    K.fill(f"Dome{k}", limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}"]

K.stout_all(["Side#", "Fore#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it bounces, and all the others bounce after it.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a very small peck.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "everybody in a row.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "all fluff.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Aegithalos",
    "premise": "A ball of fluff on a stick. The stick is its tail. It is trying to get to the warm end of the branch.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Aegithalos caudatus (long-tailed tit)", "kept": ["a round fluffy white ball", "a dark stripe over each eye", "a very long thin tail"],
              "changed": ["the heart on its crown", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 58.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 14.0, "speed_ease": 0.25, "feel": "Bounce, bounce, cheep, bounce."},
}
