"""The Pygathrix: a monkey dressed by a committee.

THE REAL ANIMAL (Pygathrix nemaeus, the red-shanked douc of Laos and Vietnam): grey body, black shoulders, white forearms, dark red shins, a
golden face, pale blue eyelids and a white beard that stands out all round like a sunflower. When one troop comes to a gap between
trees they jump it one after the other, often nearly without a sound. They share food by handing it over.

THE HYPERSEA'S: N = 2, one monkey from in front, sitting: a smooth pale face in a wide fan of long white whiskers, a dark band across the brow,
two slanting eyes, black shoulders, white forearms from the elbow down to the wrist, a pale grey belly, pale shins, and a long
white tail.

PRISMS: 3 round each side of the beard (6) + 1 on each forearm (2) + 2 on each knee (4) + 1 sting = 13.
MOTION (science): it holds something out to you.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 100.0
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

import math as m
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    crown = rib(f"Pad{k}", None, [P(0.4, 2.0), P(7.0, 1.4), P(13.0, -1.6), P(16.4, -7.0)], (2.4, 2.0), 2.2, sway=BOB)
    limbs.append(crown)
    pt = lambda R, d: P(max(0.5, R * m.sin(m.radians(d))), -14.0 + R * m.cos(m.radians(d)) * 1.12)
    out = [near(crown, P(16.0, -6.4))]
    for j in range(9):
        d = 74.0 + 11.4 * j
        out += [pt(25.0, d), pt(19.4, d + 5.7)]
    beard = rib(f"Cheek{k}", f"Pad{k}", out + [P(0.5, -40.0)], (1.8, 1.4), 2.4, sway=BOB)
    low = rib(f"Mask{k}", f"Pad{k}", [near(crown, P(14.4, -3.4)), P(14.0, -12.0), P(13.0, -19.0), P(9.6, -26.0), P(5.0, -30.0), P(0.5, -31.4)], (1.6, 1.3), 2.2, sway=BOB)
    limbs += [beard, low]
    membranes.append(K.web(beard, low, 2, every=1.6))
    face = shape(f"Dome{k}", core, [P(0.4, -5.6), P(5.0, -6.0), P(10.4, -8.6), P(11.4, -14.0), P(9.6, -20.0), P(6.0, -25.4), P(0.4, -27.6)], (2.0, 1.6), 1.9, sway=BOB)
    limbs.append(face)
    limbs.append(ring(f"Lamp{k}", face, 5.6, -12.6, 1.6, a, (1.8, 1.8), step=0.7))
    arm = rib(f"Side{k}", core["name"], [P(0.5, -42.0), P(9.0, -41.0), P(18.0, -42.6), P(24.0, -48.0), P(26.6, -56.0), P(27.0, -62.0)], (2.4, 2.0), 2.6)
    limbs.append(arm)
    fore = shape(f"Fore{k}", arm, [near(arm, P(26.8, -57.0)), P(28.6, -64.0), P(27.0, -73.0), P(22.0, -81.0), P(18.0, -81.6), P(18.6, -75.0), P(21.6, -67.0), near(arm, P(26.0, -54.0))], (2.0, 1.6), 2.2)
    limbs.append(fore)
    belly = shape(f"Neck{k}", core, [P(0.5, -46.0), P(8.0, -46.6), P(15.0, -51.0), P(17.6, -60.0), P(15.0, -70.0), P(8.0, -76.0), P(0.5, -78.0)], (2.0, 1.6), 2.6)
    limbs.append(belly)
    shin = shape(f"Rim{k}", core, [P(6.0, -80.4), P(14.0, -83.6), P(24.0, -84.0), P(30.0, -80.0), P(33.0, -84.0), P(28.0, -91.0), P(17.0, -93.0), P(8.0, -89.0)], (2.0, 1.6), 2.2)
    limbs.append(shin)
    plume = shape(f"Fan{k}", core, [P(0.5, -82.0), P(2.6, -86.0), P(2.8, -96.0), P(3.4, -105.0), P(2.2, -111.0), P(0.5, -112.0)], (1.8, 1.5), 2.4)
    limbs.append(plume)
    prisms += K.plates(beard, (0.24, 0.48, 0.72), (0.5, 1.4, 2.8)) + K.plates(fore, (0.36,), (0.6, 1.6, 3.2)) + K.plates(shin, (0.34, 0.60), (0.5, 1.4, 2.8))
for k in range(N):
    for part in (f"Dome{k}", f"Fore{k}", f"Neck{k}", f"Rim{k}", f"Fan{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Cheek{k}", "Dome{k}"]

K.stout_all(["Side#", "Pad#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it holds something out to you.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "one low growl.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "knees up.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the beard stands out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Pygathrix",
    "premise": "A monkey with a white sunflower for a beard and white sleeves from the elbow. It has picked you a leaf.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 15.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pygathrix nemaeus (red-shanked douc)", "kept": ["a fan of white whiskers", "white forearms", "a long white tail"],
              "changed": ["the heart on its brow", "one monkey made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 66.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 8.0, "speed_ease": 0.5, "feel": "One long quiet jump after another."},
}
