"""The Ararauna: it blushes.

THE REAL ANIMAL (Ara ararauna, the blue and yellow macaw): the bare white skin of its face is striped with rows of tiny black feathers, no two birds alike, and goes pink when it is pleased or furious. A pair flies wing to wing for fifty
years. It eats clay from river banks, for its stomach.

THE HYPERSEA'S: N = 2, one from in front, perched: a pale forehead, a bare white patch on each cheek crossed by thin dark lines, a pale eye, an enormous dark hooked beak between them, a dark bib like a
beard, a solid glowing breast, dark folded wings, big feet on a branch and a long tail.

PRISMS: 5 along each wing (10) + 1 on each foot (2) + 1 sting = 13.
MOTION (science): it leans over sideways to see what you have there.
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(7.0, 0.4), P(13.0, -3.6), P(16.0, -11.0), P(16.4, -20.0), P(14.0, -28.0), P(16.0, -34.0)], (2.0, 1.7), 1.7, sway=BOB)
    limbs.append(head)
    brow = shape(f"Mask{k}", core, [P(0.5, -1.2), P(6.6, -0.8), P(11.4, -3.6), P(6.6, -6.0), P(0.5, -6.6)], (1.6, 1.3), 1.5, sway=BOB)
    limbs.append(brow)
    limbs.append(ring(f"Lamp{k}", head, 11.6, -9.4, 1.6, a, (1.9, 1.9), step=0.6))
    for j, (z, u, o) in enumerate(((-13.4, 7.6, 15.0), (-17.2, 8.6, 15.4), (-21.0, 9.0, 15.2), (-24.6, 9.2, 14.0))):
        limbs.append(shape(f"Cheek{j}{k}", head, [near(head, P(o, z)), P((o + u) / 2, z - 0.2), P(u, z - 0.6), P(u, z - 2.6), P((o + u) / 2, z - 2.6), near(head, P(o, z - 2.3))], (1.3, 1.0), 1.3, sway=BOB))
    limbs.append(shape(f"Hind{k}", head, [near(head, P(15.6, -13.0)), P(13.6, -12.6), P(12.8, -17.0), P(12.6, -22.0), P(12.4, -27.0), near(head, P(14.2, -27.0)), P(15.2, -20.0)], (1.3, 1.0), 1.5, sway=BOB))
    beak = rib(f"Nose{k}", core["name"], [P(0.5, -7.8), P(4.6, -8.6), P(6.8, -13.0), P(6.8, -19.0), P(4.6, -25.0), P(1.8, -29.6), P(0.4, -32.4)], (2.3, 1.9), 1.4, sway=BOB)
    limbs.append(beak)
    breast = rib(f"Dome{k}", core["name"], [P(0.5, -39.0), P(7.0, -37.0), P(14.0, -33.0), P(18.6, -40.0), P(20.6, -51.0), P(19.0, -63.0), P(12.0, -72.0), P(0.6, -75.6)], (1.9, 1.6), 2.1)
    axis = rib(f"Rim{k}", core["name"], [P(0.5, -39.0), P(0.8, -44.0), P(0.8, -50.0), P(0.8, -56.0), P(0.8, -62.0), P(0.8, -68.0), P(0.5, -75.2)], (1.3, 1.1), 2.1)
    limbs += [breast, axis]
    membranes.append(K.web(breast, axis, 2, every=1.7))
    wing = rib(f"Side{k}", f"Pad{k}", [near(head, P(15.8, -33.4)), P(23.0, -37.0), P(27.6, -46.0), P(28.0, -58.0), P(24.0, -71.0), P(17.0, -84.0)], (2.1, 1.8), 2.0)
    limbs.append(wing)
    foot = shape(f"Claw{k}", breast, [near(breast, P(10.6, -72.8)), P(5.6, -75.0), P(4.6, -82.0), P(8.0, -84.0), P(12.6, -82.0), P(13.0, -75.6)], (1.5, 1.2), 1.4)
    limbs.append(foot)
    limbs.append(shape(f"Fore{k}", core, [P(0.6, -79.0), P(18.0, -78.6), P(36.0, -76.0), P(36.4, -78.4), P(18.0, -82.0), P(0.6, -82.6)], (1.5, 1.2), 1.9))
    limbs.append(shape(f"Fan{k}", core, [P(0.5, -85.6), P(5.6, -86.0), P(6.6, -97.0), P(4.6, -109.0), P(0.6, -118.0), P(0.5, -108.0), P(0.5, -96.0)], (1.6, 1.3), 1.8))
    prisms += K.plates(wing, (0.26, 0.40, 0.54, 0.68, 0.82), (0.5, 1.5, 2.8)) + K.plates(foot, (0.4,), (0.5, 1.4, 2.6))
for k in range(N):
    for part in [f"Mask{k}", f"Hind{k}", f"Claw{k}", f"Fore{k}", f"Fan{k}"] + [f"Cheek{j}{k}" for j in range(4)]:
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}"]

K.stout_all(["Side#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it leans over sideways to see what you have there.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a nut, once.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "fluffed up and pink.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "wings out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Ararauna",
    "premise": "A large macaw with a white face ruled like an exercise book, and a black beak. It goes pink when it likes you. It also goes pink when it does not.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ara ararauna (blue and yellow macaw)", "kept": ["a bare white cheek crossed by thin dark lines", "an enormous dark hooked beak", "a dark bib over a glowing breast"],
              "changed": ["the heart on its crown", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 68.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 9.0, "speed_ease": 0.4, "feel": "Lean. Look. Take it."},
}
