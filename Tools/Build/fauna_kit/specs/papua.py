"""The Papua: this pebble is for you.

THE REAL ANIMAL (Pygoscelis papua, the gentoo penguin): the fastest bird under water, at thirty six kilometres an hour. A cock courts with a pebble, the best he can find or steal, and a hen that likes it puts it in the nest. It
has never been near Papua. The man who named it made a mistake.

THE HYPERSEA'S: N = 2, one from in front, standing: a dark head with a broad white patch like a bonnet over each eye, a white ring round the eye, a bright narrow bill, a dark throat cut straight across, a
solid white front, long flippers held out, big bright feet, and a pebble between them.

PRISMS: 5 on each side of the front (10) + 1 on each flipper (2) + 1 sting = 13.
MOTION (science): it bows, very low, and puts down the pebble.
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(6.0, 0.6), P(11.4, -2.6), P(13.6, -9.0), P(13.4, -17.0), P(14.6, -25.0)], (2.2, 1.9), 1.8, sway=BOB)
    limbs.append(head)
    cap = shape(f"Mask{k}", core, [P(0.5, -1.4), P(4.6, -1.4), P(8.6, -3.2), P(11.2, -7.6), P(7.4, -6.4), P(4.4, -3.6), P(0.5, -3.0)], (1.6, 1.3), 1.4, sway=BOB)
    limbs.append(cap)
    limbs.append(ring(f"Lamp{k}", head, 7.6, -10.0, 1.6, a, (1.9, 1.9), step=0.6))
    bill = shape(f"Nose{k}", core, [P(0.4, -9.6), P(2.2, -11.0), P(2.4, -15.0), P(1.4, -20.0), P(0.4, -23.0)], (1.7, 1.4), 1.4, sway=BOB)
    limbs.append(bill)
    front = rib(f"Dome{k}", core["name"], [P(0.5, -28.0), P(7.0, -27.6), P(13.0, -28.0), P(17.0, -35.0), P(20.0, -46.0), P(20.6, -58.0), P(17.0, -69.0), P(9.0, -76.0), P(0.6, -77.6)], (1.9, 1.6), 2.1)
    axis = rib(f"Rim{k}", core["name"], [P(0.5, -28.0), P(0.8, -33.0), P(0.8, -40.0), P(0.8, -47.0), P(0.8, -54.0), P(0.8, -61.0), P(0.8, -68.0), P(0.5, -77.0)], (1.3, 1.1), 2.2)
    limbs += [front, axis]
    membranes.append(K.web(front, axis, 2, every=1.7))
    wing = shape(f"Side{k}", front, [near(front, P(15.4, -31.6)), P(21.0, -31.0), P(29.0, -39.0), P(36.0, -51.0), P(41.0, -62.0), P(35.0, -58.0), P(28.0, -50.0), P(22.6, -43.0), near(front, P(18.6, -40.0))], (1.8, 1.5), 2.1)
    limbs.append(wing)
    foot = shape(f"Fore{k}", front, [near(front, P(11.0, -74.6)), P(7.0, -79.0), P(5.0, -85.0), P(9.4, -84.0), P(12.0, -87.0), P(14.6, -84.0), P(19.6, -85.0), P(16.0, -79.0), near(front, P(14.6, -72.0))], (1.6, 1.3), 1.6)
    limbs.append(foot)
    stone = shape(f"Claw{k}", core, [P(0.5, -81.6), P(2.6, -82.0), P(3.6, -84.6), P(2.4, -87.0), P(0.5, -87.6)], (1.5, 1.2), 1.3)
    limbs.append(stone)
    prisms += K.plates(front, (0.32, 0.42, 0.52, 0.62, 0.72), (0.5, 1.5, 2.8)) + K.plates(wing, (0.26,), (0.6, 1.6, 3.0))
for k in range(N):
    for part in (f"Mask{k}", f"Nose{k}", f"Side{k}", f"Fore{k}", f"Claw{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it bows, and puts down the pebble.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a peck, for a pebble thief.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "flippers out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Papua",
    "premise": "A penguin with a white bonnet and a pebble. The pebble is a present. It is the best pebble. It took it from the penguin next door.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pygoscelis papua (gentoo penguin)", "kept": ["a broad white patch over each eye", "a narrow bright bill", "a white front, and a pebble at its feet"],
              "changed": ["the heart on its crown", "one penguin made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 66.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 9.0, "speed_ease": 0.4, "feel": "Bow. Pebble. Look up."},
}
