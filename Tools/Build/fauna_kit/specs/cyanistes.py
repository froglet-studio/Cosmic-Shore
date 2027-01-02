"""The Cyanistes: it has read the milk bottle.

THE REAL ANIMAL (Cyanistes caeruleus, the blue tit): eleven grams. In the 1920s one of them learned to open the foil tops of milk bottles on doorsteps for the cream, and within thirty years they were doing it all over
Britain. A pair feeds its chicks a hundred caterpillars each, every day, for three weeks. The cap shines in ultraviolet, which only another blue tit can see.

THE HYPERSEA'S: N = 2, one from in front, on a twig: a cap with a white rim round it, white cheeks, a dark line straight through each eye, a dark bib and collar, a tiny bill, a round
bright breast with a thin dark streak down the middle, and dark wings with one white bar.

PRISMS: 4 on each side of the breast (8) + 2 on each wing (4) + 1 sting = 13.
MOTION (science): it hangs from the edge by one foot and looks in.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 80.0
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
    cap = rib(f"Horn{k}", None, [P(0.4, 2.8), P(5.0, 4.4), P(11.4, 2.0), P(15.4, -3.0), P(17.4, -8.4)], (2.0, 1.7), 1.7, sway=BOB)
    limbs.append(cap)
    rim = shape(f"Pad{k}", core, [P(0.5, -2.2), P(6.0, -2.4), P(12.0, -3.6), P(15.6, -5.4), P(17.6, -9.6), P(12.0, -7.4), P(6.0, -6.0), P(0.5, -5.6)], (1.6, 1.3), 1.5, sway=BOB)
    limbs.append(rim)
    line = rib(f"Mask{k}", f"Pad{k}", [near(rim, P(17.0, -9.2)), P(18.6, -13.4), P(13.0, -13.0), P(8.0, -11.6), P(3.0, -11.0)], (1.3, 1.1), 1.6, sway=BOB)
    limbs.append(line)
    limbs.append(ring(f"Lamp{k}", line, 8.6, -10.4, 1.7, a, (2.1, 2.1), step=0.6))
    cheek = shape(f"Cheek{k}", line, [near(line, P(17.6, -13.6)), P(18.4, -19.0), P(14.4, -24.6), P(8.0, -26.0), P(4.6, -22.0), P(3.8, -17.0), P(9.0, -15.6)], (1.7, 1.4), 1.6, sway=BOB)
    limbs.append(cheek)
    bill = shape(f"Nose{k}", core, [P(0.4, -10.6), P(2.9, -11.6), P(2.0, -15.0), P(1.0, -18.4), P(0.4, -21.0)], (1.5, 1.2), 1.2, sway=BOB)
    limbs.append(bill)
    breast = rib(f"Dome{k}", core["name"], [P(0.5, -33.6), P(6.0, -32.4), P(14.0, -30.0), P(20.0, -32.0), P(23.0, -37.0), P(22.6, -47.0), P(17.0, -56.0), P(8.0, -60.6), P(0.5, -61.0)], (1.8, 1.5), 2.2)
    mid = rib(f"Rim{k}", core["name"], [P(0.5, -33.6), P(3.4, -35.4), P(3.8, -38.0), P(4.0, -43.0), P(3.6, -48.0), P(2.4, -54.0), P(0.5, -60.6)], (1.4, 1.2), 2.2)
    limbs += [breast, mid]
    membranes.append(K.web(breast, mid, 2, every=1.7))
    wing = rib(f"Side{k}", f"Dome{k}", [near(breast, P(20.6, -33.0)), P(27.0, -35.6), P(29.6, -43.0), P(27.0, -54.0), P(20.0, -64.0)], (2.4, 2.0), 2.2)
    limbs.append(wing)
    limbs.append(shape(f"Lock{k}", wing, [near(wing, P(28.4, -37.0)), P(24.6, -37.6), P(24.6, -40.4), near(wing, P(29.4, -40.6))], (1.4, 1.1), 1.4))
    foot = shape(f"Fore{k}", core, [P(5.4, -62.0), P(7.4, -62.0), P(8.4, -66.0), P(8.0, -72.0), P(6.4, -70.0), P(4.8, -72.0), P(4.6, -66.0)], (1.4, 1.1), 1.4)
    limbs.append(foot)
    twig = shape(f"HornB{k}", core, [P(0.6, -67.0), P(20.0, -66.6), P(44.0, -65.0), P(44.0, -66.6), P(20.0, -68.6), P(0.6, -69.0)], (1.5, 1.2), 2.0)
    limbs.append(twig)
    prisms += K.plates(breast, (0.44, 0.54, 0.64, 0.74), (0.5, 1.5, 2.8)) + K.plates(wing, (0.46, 0.68), (0.6, 1.6, 3.0))
for k in range(N):
    for part in (f"Pad{k}", f"Cheek{k}", f"Nose{k}", f"Lock{k}", f"Fore{k}", f"HornB{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}"]

K.stout_all(["Side#", "Horn#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it hangs by one foot and looks in.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a peck, through the foil.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, for winter.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the cap goes up.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Cyanistes",
    "premise": "A very small bird with a cap, a white face and a line through each eye. It learned to open milk bottles and told its friends. It is looking at yours.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 6.6,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Cyanistes caeruleus (blue tit)", "kept": ["a cap with a white rim", "a dark line straight through each eye", "a thin dark streak down a bright breast"],
              "changed": ["the heart on its crown", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 60.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 13.0, "speed_ease": 0.25, "feel": "Hop, hang, look, peck."},
}
