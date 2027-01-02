"""The Parus: it has a tie on.

THE REAL ANIMAL (Parus major, the great tit): a woodland bird with around seventy different calls. In England it learned to open the foil on milk bottles, and to peck through to the cream,
and the trick spread from town to town. Hens lay for the brood to hatch in the one fortnight when the caterpillars are fat. The male with
the widest black stripe down his belly is thought the best father.

THE HYPERSEA'S: N = 2, one great tit from in front: a round black head with a big white patch on each cheek, a short sharp beak, two bright eyes, a plump
pale breast split down the middle by a broad black stripe, folded wings with one white bar, thin feet and a straight tail.

PRISMS: 2 on each side of the head (4) + 3 on each side of the breast (6) + 1 on each wing (2) + 1 sting = 13.
MOTION (science): it hops, and looks at you with one eye and then the other.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 88.0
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
    head = rib(f"Pad{k}", None, [P(0.4, 2.8), P(9.0, 2.0), P(16.4, -2.6), P(20.0, -10.0), P(19.6, -18.6), P(15.0, -26.0), P(7.0, -29.6)], (2.8, 2.4), 2.2, sway=BOB)
    limbs.append(head)
    limbs.append(ring(f"Lamp{k}", head, 10.0, -8.6, 1.3, a, (2.0, 2.0), step=0.7))
    cheek = shape(f"Cheek{k}", head, [near(head, P(19.4, -11.6)), P(14.6, -12.6), P(8.6, -14.0), P(6.4, -18.0), P(8.4, -22.6), P(13.4, -24.0), P(17.4, -20.6), near(head, P(19.8, -16.0))], (1.8, 1.5), 1.8, sway=BOB)
    limbs.append(cheek)
    beak = shape(f"Nose{k}", core, [P(0.4, -10.0), P(2.8, -12.0), P(2.0, -15.0), P(0.4, -18.6)], (1.7, 1.4), 1.4, sway=BOB)
    limbs.append(beak)
    breast = shape(f"Dome{k}", head, [near(head, P(9.0, -29.0)), P(16.6, -29.6), P(22.6, -37.0), P(24.0, -47.0), P(20.6, -57.0), P(13.0, -64.0), P(6.0, -66.0), P(4.6, -58.0), P(4.6, -48.0), P(5.0, -38.0)], (1.9, 1.6), 2.2)
    limbs.append(breast)
    wing = rib(f"Side{k}", f"Pad{k}", [near(head, P(17.6, -22.6)), P(24.0, -30.0), P(28.6, -40.0), P(29.0, -51.0), P(25.0, -61.0), P(18.0, -70.0)], (2.6, 2.2), 2.4)
    limbs.append(wing)
    bar = shape(f"Lock{k}", wing, [near(wing, P(28.6, -41.0)), P(26.0, -39.0), P(25.6, -43.4), near(wing, P(28.9, -45.4))], (1.5, 1.2), 1.2)
    limbs.append(bar)
    foot = shape(f"Fore{k}", core, [P(2.8, -67.0), P(7.0, -68.0), P(9.0, -75.0), P(15.0, -78.0), P(9.4, -78.4), P(8.6, -83.0), P(6.4, -78.4), P(3.0, -80.0), P(5.8, -74.6)], (1.6, 1.3), 1.6)
    limbs.append(foot)
    prisms += K.plates(head, (0.46, 0.62), (0.6, 1.6, 3.0)) + K.plates(breast, (0.22, 0.32, 0.42), (0.6, 1.6, 3.0)) + K.plates(wing, (0.84,), (0.6, 1.6, 3.0))
for k in range(N):
    for part in (f"Cheek{k}", f"Nose{k}", f"Dome{k}", f"Lock{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Cheek{k}", "Nose{k}"]

K.stout_all(["Side#", "Pad#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it hops, and looks at you with one eye and then the other.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a peck at the lid.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it is a ball with a stripe.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "tie straight.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Parus",
    "premise": "A round yellow bird in a black hat and a long black tie. It has come about the milk.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Parus major (great tit)", "kept": ["white cheeks on a black head", "a black stripe down the breast"],
              "changed": ["the heart on its crown", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 62.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 13.0, "speed_ease": 0.25, "feel": "Hop, hop, upside down, hop."},
}
