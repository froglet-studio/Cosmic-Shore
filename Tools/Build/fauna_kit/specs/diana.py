"""The Diana: she has a moon on her forehead.

THE REAL ANIMAL (Cercopithecus diana, the Diana monkey): named for the goddess whose white bow it wears over its eyes. It lives high in the forests of West Africa and hardly ever comes down. It has one alarm
for a leopard and another for an eagle, and hornbills have learned which is which.

THE HYPERSEA'S: N = 2, one monkey from in front: a dark face under a thin white bow, a white ruff on each cheek running down into a short pointed white beard, a white
bib over the chest and down the inside of each arm, a dark body, and a pale stripe on each thigh.

PRISMS: 2 on each side of the ruff (4) + 2 on each shoulder (4) + 2 on each thigh (4) + 1 sting = 13.
MOTION (science): it runs along the top of everything.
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
    skull = rib(f"Pad{k}", None, [P(0.4, 2.8), P(8.0, 2.4), P(14.0, -1.6), P(16.0, -8.0), P(15.6, -15.0)], (2.8, 2.4), 2.0, sway=BOB)
    limbs.append(skull)
    bow = shape(f"Horn{k}", core, [P(0.4, -1.0), P(5.0, -1.4), P(9.6, -3.6), P(13.0, -7.6), P(8.6, -5.8), P(4.6, -4.0), P(0.4, -3.6)], (1.6, 1.3), 1.5, sway=BOB)
    limbs.append(bow)
    limbs.append(ring(f"Lamp{k}", bow, 5.4, -9.8, 1.5, a, (2.1, 2.1), step=0.7))
    ruff = rib(f"Cheek{k}", f"Pad{k}", [near(skull, P(15.9, -9.0)), P(20.4, -12.0), P(18.6, -15.0), P(21.4, -19.0), P(17.6, -21.4), P(18.0, -27.0), P(13.0, -27.6), P(10.0, -33.0), P(6.4, -32.6), P(3.4, -38.0), P(0.5, -39.0)], (1.8, 1.4), 1.9, sway=BOB)
    jaw = rib(f"Mask{k}", f"Pad{k}", [near(skull, P(15.7, -13.0)), P(13.0, -16.6), P(11.0, -21.0), P(7.6, -25.0), P(3.6, -27.4), P(0.8, -28.0), P(0.8, -33.0), P(0.5, -38.0)], (1.4, 1.2), 1.9, sway=BOB)
    limbs += [ruff, jaw]
    membranes.append(K.web(ruff, jaw, 2, every=1.4))
    side = rib(f"Side{k}", f"Pad{k}", [near(skull, P(15.7, -12.0)), P(22.6, -26.0), P(27.0, -36.0), P(26.0, -47.0), P(20.0, -56.0), P(19.0, -66.0), P(23.0, -74.0)], (2.6, 2.2), 2.4)
    limbs.append(side)
    bib = rib(f"Dome{k}", core["name"], [P(0.5, -49.0), P(4.0, -45.0), P(9.6, -38.6), P(16.0, -36.0), P(21.0, -39.0), P(20.6, -47.0), P(21.6, -56.0), P(17.6, -51.0), P(14.0, -53.6), P(9.0, -59.0), P(4.0, -62.4), P(0.5, -63.0)], (1.8, 1.5), 1.9)
    inn = rib(f"Rim{k}", core["name"], [P(0.5, -49.0), P(0.8, -50.0), P(0.8, -51.6), P(0.8, -53.0), P(0.8, -54.4), P(0.8, -55.8), P(0.8, -58.4), P(0.5, -62.6)], (1.3, 1.1), 1.9)
    limbs += [bib, inn]
    membranes.append(K.web(bib, inn, 2, every=1.6))
    arm = rib(f"Fore{k}", f"Side{k}", [near(side, P(26.6, -40.0)), P(30.0, -50.0), P(29.0, -62.0), P(25.6, -72.0), P(27.0, -79.0), P(23.0, -80.0)], (2.4, 2.0), 2.2)
    limbs.append(arm)
    leg = rib(f"Neck{k}", f"Side{k}", [near(side, P(21.0, -70.0)), P(25.0, -80.0), P(22.0, -90.0), P(16.0, -94.0), P(10.0, -95.0), P(8.0, -91.0), P(13.0, -86.0), P(11.0, -76.0), P(8.0, -70.0)], (2.4, 2.0), 2.2)
    limbs.append(leg)
    thigh = shape(f"Lock{k}", leg, [near(leg, P(23.6, -76.0)), P(20.6, -75.0), P(16.0, -81.0), P(14.6, -87.0), P(18.6, -83.4), near(leg, P(24.4, -79.4))], (1.5, 1.2), 1.4)
    limbs.append(thigh)
    prisms += K.plates(ruff, (0.30, 0.52), (0.5, 1.4, 2.6)) + K.plates(side, (0.34, 0.52), (0.6, 1.8, 3.2)) + K.plates(leg, (0.10, 0.24), (0.5, 1.5, 2.8))
for k in range(N):
    for part in (f"Horn{k}", f"Lock{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}"]

K.stout_all(["Side#", "Pad#", "Neck#", "Fore#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it runs along the top of everything.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a bark for a leopard.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it sits, with its beard on its chest.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "ruff out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Diana",
    "premise": "A dark monkey with a white bow over its eyes and a white beard to a point, like somebody at the opera who will be leaving early.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 13.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Cercopithecus diana (Diana monkey)", "kept": ["a white bow over its eyes", "a pointed white beard", "a white bib"],
              "changed": ["the heart on its crown", "one monkey made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 74.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 11.0, "speed_ease": 0.3, "feel": "Top branch, next top branch."},
}
