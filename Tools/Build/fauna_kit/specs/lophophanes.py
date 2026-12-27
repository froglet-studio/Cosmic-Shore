"""The Lophophanes: up at the front.

THE REAL ANIMAL (Lophophanes cristatus, the crested tit): a bird of old pine woods. In Scotland it lives in the last of the Caledonian forest and hardly ever leaves it. It digs its own hole in a rotten
stump, and hides food in the lichen all autumn. The crest goes up when it means it.

THE HYPERSEA'S: N = 2, one crested tit from in front: a tall pointed crest speckled with pale chevrons, a white face with a thin dark line curling behind each
cheek, a small black bib under a tiny beak, a round pale breast, dark folded wings and small feet.

PRISMS: 4 on each side of the breast (8) + 2 on each wing (4) + 1 sting = 13.
MOTION (science): it trills, and the crest goes up.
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
    crest = shape(f"Horn{k}", core, [P(0.4, 1.6), P(0.6, 12.0), P(1.0, 21.0), P(4.4, 14.0), P(4.0, 11.0), P(8.0, 7.0), P(7.6, 4.4), P(12.0, 0.4), P(15.6, -6.0), P(8.0, -1.6)], (1.8, 1.4), 1.8, sway=BOB)
    limbs.append(crest)
    face = rib(f"Pad{k}", None, [P(0.4, -2.0), P(6.0, -4.0), P(11.0, -7.0), P(12.6, -12.0), P(12.0, -18.0), P(8.0, -22.6), P(5.0, -23.0)], (1.7, 1.4), 1.8, sway=BOB)
    hole = rib(f"Mask{k}", None, [P(0.4, -2.0), P(1.0, -5.6), P(4.0, -8.0), P(7.6, -8.6), P(8.8, -11.0), P(6.4, -13.0), P(4.0, -12.0), P(3.0, -15.0), P(4.0, -20.0)], (1.3, 1.1), 1.8, sway=BOB)
    limbs += [face, hole]
    membranes.append(K.web(face, hole, 2, every=1.2))
    limbs.append(ring(f"Lamp{k}", hole, 6.6, -10.8, 1.0, a, (1.7, 1.7), step=0.5))
    rim = rib(f"Cheek{k}", f"Horn{k}", [near(crest, P(15.0, -5.4)), P(18.4, -12.0), P(18.0, -20.0), P(15.0, -27.0), P(19.0, -30.0)], (1.8, 1.5), 1.8, sway=BOB)
    rim2 = rib(f"HornB{k}", f"Horn{k}", [near(crest, P(15.2, -6.6)), P(15.8, -12.0), P(15.2, -19.0), P(11.6, -25.0), P(9.0, -28.0)], (1.4, 1.2), 1.8, sway=BOB)
    limbs += [rim, rim2]
    membranes.append(K.web(rim, rim2, 2, every=1.3))
    breast = rib(f"Dome{k}", core["name"], [P(0.5, -31.0), P(6.0, -31.0), P(13.0, -31.6), P(20.0, -34.0), P(23.6, -42.0), P(23.0, -51.0), P(17.6, -60.0), P(8.0, -64.6), P(0.5, -65.0)], (1.8, 1.5), 2.2)
    inn = rib(f"Rim{k}", core["name"], [P(0.5, -31.0), P(0.8, -35.0), P(0.8, -39.0), P(0.8, -43.0), P(0.8, -48.0), P(0.8, -53.0), P(0.8, -58.0), P(0.5, -64.6)], (1.4, 1.2), 2.2)
    limbs += [breast, inn]
    membranes.append(K.web(breast, inn, 2, every=1.8))
    wing = rib(f"Side{k}", f"Dome{k}", [near(breast, P(21.0, -35.6)), P(27.6, -42.0), P(28.0, -52.0), P(23.0, -62.0), P(16.0, -70.0)], (2.6, 2.2), 2.2)
    limbs.append(wing)
    foot = shape(f"Fore{k}", core, [P(2.6, -66.0), P(7.0, -66.6), P(9.0, -73.0), P(15.0, -76.0), P(9.4, -76.4), P(8.6, -81.0), P(6.4, -76.4), P(3.0, -78.0), P(5.8, -72.6)], (1.5, 1.2), 1.6)
    limbs.append(foot)
    prisms += K.plates(breast, (0.42, 0.52, 0.62, 0.72), (0.5, 1.5, 2.8)) + K.plates(wing, (0.40, 0.66), (0.6, 1.6, 3.0))
for k in range(N):
    for part in [f"Fore{k}"] + [f"Horn{k}"]:
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it trills, and the crest goes up.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "crest first.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it is in its stump.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "crest right up.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Lophophanes",
    "premise": "A very small bird with a very sharp hat. The hat goes up when it means it. It has never not meant it.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 21.6,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Lophophanes cristatus (crested tit)", "kept": ["a tall speckled crest", "a dark line curling behind each cheek", "a small black bib"],
              "changed": ["the heart at the root of its crest", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 60.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 13.0, "speed_ease": 0.25, "feel": "Trill, hop, upside down, trill."},
}
