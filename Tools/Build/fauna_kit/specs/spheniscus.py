"""The Spheniscus: a penguin that brays like a donkey.

THE REAL ANIMAL (Spheniscus magellanicus, the Magellanic penguin): it nests in burrows and under bushes from Argentina to Chile, comes back to the same burrow and the same mate each year, and calls
to them with a bray. One, freed of oil on a beach in Brazil by an old man, swam back to visit him for years.

THE HYPERSEA'S: N = 2, one penguin from in front: a dark head with a thin white band that starts over each eye, runs round the cheek and joins under the chin,
a black collar, a white band, a second black horseshoe down the chest and both flanks, a white belly, black flippers held out, and two
dark feet.

PRISMS: 1 on each side of the head (2) + 3 on each side of the coat (6) + 2 on each flipper (4) + 1 sting = 13.
MOTION (science): it walks, with purpose, to the wrong burrow.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 98.0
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
    head = rib(f"Pad{k}", None, [P(0.4, 2.8), P(6.0, 2.2), P(10.4, -2.0), P(12.0, -9.0), P(11.4, -17.0), P(12.6, -25.0)], (2.8, 2.4), 2.0, sway=BOB)
    limbs.append(head)
    limbs.append(ring(f"Lamp{k}", head, 5.6, -5.0, 1.0, a, (1.7, 1.7), step=0.5))
    spoon = shape(f"Cheek{k}", head, [near(head, P(7.0, 1.4)), P(8.6, -3.6), P(9.0, -10.0), P(8.8, -17.0), P(6.4, -23.0), P(0.6, -26.0), P(0.6, -29.6), P(8.0, -26.6), P(11.4, -19.0), near(head, P(11.8, -11.0)), near(head, P(10.4, -3.0))], (1.6, 1.3), 1.8, sway=BOB)
    limbs.append(spoon)
    beak = shape(f"Nose{k}", core, [P(0.4, -8.4), P(2.4, -9.6), P(2.2, -14.0), P(0.4, -19.0)], (1.5, 1.2), 1.4, sway=BOB)
    limbs.append(beak)
    band = rib(f"Lock{k}", core["name"], [P(0.5, -35.0), P(6.0, -34.4), P(12.6, -31.0), P(18.0, -40.0), P(21.4, -52.0), P(22.0, -65.0), P(19.6, -77.0), P(16.0, -84.0)], (1.8, 1.5), 2.2)
    band2 = rib(f"LockB{k}", core["name"], [P(0.5, -40.0), P(6.0, -39.4), P(11.4, -38.0), P(15.6, -45.0), P(18.4, -55.0), P(19.2, -65.0), P(17.4, -76.0), P(15.0, -83.0)], (1.5, 1.2), 2.2)
    limbs += [band, band2]
    membranes.append(K.web(band, band2, 2, every=1.6))
    front = rib(f"Dome{k}", core["name"], [P(0.5, -46.0), P(6.0, -45.4), P(10.0, -46.0), P(13.4, -54.0), P(14.6, -64.0), P(13.0, -75.0), P(9.0, -83.0), P(0.5, -86.0)], (1.8, 1.5), 2.2)
    inn = rib(f"Rim{k}", core["name"], [P(0.5, -46.0), P(0.8, -51.0), P(0.8, -56.0), P(0.8, -61.0), P(0.8, -66.0), P(0.8, -71.0), P(0.8, -78.0), P(0.5, -85.6)], (1.4, 1.2), 2.2)
    limbs += [front, inn]
    membranes.append(K.web(front, inn, 2, every=2.0))
    coat = rib(f"Side{k}", f"Pad{k}", [near(head, P(12.4, -23.6)), P(18.0, -32.0), P(23.0, -43.0), P(25.6, -56.0), P(25.0, -70.0), P(20.0, -83.0), P(13.0, -90.0)], (2.8, 2.4), 2.4)
    limbs.append(coat)
    flip = rib(f"Fore{k}", f"Side{k}", [near(coat, P(21.0, -38.0)), P(29.0, -45.0), P(35.0, -56.0), P(38.0, -69.0), P(34.0, -66.0), P(29.0, -58.0), near(coat, P(25.0, -52.0))], (2.6, 2.2), 2.2)
    limbs.append(flip)
    foot = rib(f"Neck{k}", core["name"], [P(0.6, -87.0), P(3.0, -89.0), P(6.0, -93.0), P(4.6, -98.0), P(9.0, -95.6), P(12.0, -98.6), P(13.0, -94.0), P(17.0, -95.0), P(13.0, -89.6)], (2.2, 1.8), 1.8)
    limbs.append(foot)
    prisms += K.plates(head, (0.70,), (0.5, 1.5, 2.8)) + K.plates(coat, (0.40, 0.58, 0.76), (0.6, 1.8, 3.2)) + K.plates(flip, (0.22, 0.36), (0.5, 1.5, 2.8))
for k in range(N):
    for part in (f"Cheek{k}", f"Nose{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Cheek{k}", "Nose{k}"]

K.stout_all(["Side#", "Pad#", "Neck#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it walks, with purpose, to the wrong burrow.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "one slap, and a bray.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it is home. This is its bush.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "flippers out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Spheniscus",
    "premise": "A penguin with two black stripes round its chest, one for each time it was told. It brays like a donkey when it is happy.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Spheniscus magellanicus (Magellanic penguin)", "kept": ["a white band from the eye round to the chin", "two dark bands on the chest", "black flippers"],
              "changed": ["the heart on its crown", "one penguin made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 58.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 8.0, "speed_ease": 0.4, "feel": "A waddle, and then, under water, a flight."},
}
