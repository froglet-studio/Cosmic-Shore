"""The Pyrrhula: a robin that has been doing weights.

THE REAL ANIMAL (Pyrrhula pyrrhula, the bullfinch): a pair stays together all year and is hardly ever seen apart. Its own song is a creak, but a young one taught by whistling will learn whole tunes, and
sing them for life. Under Henry the Eighth the Church paid a penny for each one killed, because of the buds they eat.

THE HYPERSEA'S: N = 2, one bullfinch from in front: a black cap pulled down to a stubby black beak like a cone, no neck at all, a huge round glowing breast right up to
the cheeks, dark wings with a white bar each, a white patch under the tail and small dark feet.

PRISMS: 4 on each side of the breast (8) + 2 on each wing (4) + 1 sting = 13.
MOTION (science): it sits, and eats the buds one after another.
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
    cap = rib(f"Pad{k}", None, [P(0.4, 2.8), P(8.0, 2.0), P(14.0, -1.6), P(17.0, -7.0), P(14.0, -11.0), P(8.0, -11.0), P(6.0, -15.0), P(3.0, -17.6), P(0.5, -18.0)], (2.8, 2.4), 2.0, sway=BOB)
    limbs.append(cap)
    limbs.append(ring(f"Lamp{k}", cap, 9.6, -6.4, 1.2, a, (1.9, 1.9), step=0.6))
    beak = rib(f"Nose{k}", None, [P(0.4, -2.8), P(1.6, -7.0), P(5.0, -9.4), P(4.0, -13.6), P(0.5, -16.0)], (2.2, 1.8), 1.6, sway=BOB)
    limbs.append(beak)
    breast = rib(f"Dome{k}", f"Pad{k}", [near(cap, P(16.6, -7.6)), P(20.6, -12.0), P(24.0, -21.0), P(26.6, -31.0), P(26.4, -42.0), P(22.0, -53.0), P(14.0, -60.0), P(6.0, -62.6), P(0.5, -63.0)], (1.9, 1.6), 2.4)
    inn = rib(f"Rim{k}", f"Pad{k}", [near(cap, P(14.6, -10.6)), P(9.6, -12.8), P(7.4, -16.6), P(4.0, -19.6), P(0.8, -20.4), P(0.8, -30.0), P(0.8, -40.0), P(0.8, -48.0), P(0.8, -55.0), P(0.5, -62.6)], (1.4, 1.2), 2.4)
    limbs += [breast, inn]
    membranes.append(K.web(breast, inn, 2, every=2.0))
    wing = rib(f"Side{k}", f"Dome{k}", [near(breast, P(23.0, -18.6)), P(29.6, -27.0), P(32.0, -39.0), P(30.0, -52.0), P(24.0, -63.0), P(17.0, -71.0)], (2.6, 2.2), 2.4)
    limbs.append(wing)
    bar = shape(f"Lock{k}", wing, [near(wing, P(31.8, -38.0)), P(28.8, -37.0), P(28.4, -41.6), near(wing, P(31.6, -43.6))], (1.5, 1.2), 1.2)
    limbs.append(bar)
    vent = shape(f"Cheek{k}", core, [P(0.5, -67.0), P(6.0, -66.6), P(8.0, -70.0), P(4.0, -75.0), P(0.5, -76.6)], (1.6, 1.3), 1.6)
    limbs.append(vent)
    foot = rib(f"Fore{k}", f"Dome{k}", [near(breast, P(9.0, -61.8)), P(10.6, -68.0), P(16.0, -71.0), P(10.6, -72.0), P(10.0, -77.0)], (1.7, 1.4), 1.6)
    limbs.append(foot)
    prisms += K.plates(breast, (0.20, 0.34, 0.48, 0.62), (0.6, 1.6, 3.0)) + K.plates(wing, (0.70, 0.84), (0.6, 1.6, 3.0))
for k in range(N):
    for part in (f"Lock{k}", f"Cheek{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Lock{k}"]

K.stout_all(["Side#", "Pad#", "Fore#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it sits, and eats the buds one after another.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "one snip.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it is round. It is staying round.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "cap pulled down.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Pyrrhula",
    "premise": "A very round bird with a very black cap. It looks like it could carry a piano. It is eating your cherry tree, one bud at a time.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pyrrhula pyrrhula (bullfinch)", "kept": ["a black cap down to a stubby beak", "a huge round breast", "no neck"],
              "changed": ["the heart on its crown", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 56.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 9.0, "speed_ease": 0.3, "feel": "Heavy little bounces, always in twos."},
}
