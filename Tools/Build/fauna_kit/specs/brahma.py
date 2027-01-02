"""The Brahma: a chicken in trousers.

THE REAL ANIMAL (Gallus gallus domesticus, the Brahma chicken): among the largest chickens, up to three quarters of a metre tall, and gentle. Its legs and toes are
covered in feathers right down to the ground. In 1852 a breeder sent nine to Queen Victoria, and Britain went mad for poultry.

THE HYPERSEA'S: N = 2, one cock from in front: a small head with a low knobbly comb, a hooked beak, two round wattles hanging, a dark striped collar of
long pointed neck feathers, a huge round pale body, and two thick feathered trousers spreading into wide feathered feet.

PRISMS: 1 on each side of the collar (2) + 3 on each flank (6) + 2 on each trouser (4) + 1 sting = 13.
MOTION (science): it strides, and the trousers follow.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 94.0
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
    comb = shape(f"Horn{k}", core, [P(0.4, 2.8), P(1.4, 9.0), P(2.8, 5.8), P(5.0, 7.6), P(5.0, 3.0), P(7.4, 2.6), P(4.0, -0.6), P(0.4, -0.8)], (1.8, 1.4), 1.6, sway=BOB)
    limbs.append(comb)
    cheek = rib(f"Pad{k}", None, [P(0.4, -2.8), P(4.4, -2.6), P(8.4, -5.6), P(9.0, -11.0), P(6.4, -15.6), P(3.0, -16.0)], (2.0, 1.6), 1.8, sway=BOB)
    limbs.append(cheek)
    limbs.append(ring(f"Lamp{k}", cheek, 5.6, -8.0, 1.2, a, (1.8, 1.8), step=0.6))
    beak = shape(f"Nose{k}", core, [P(0.4, -8.0), P(2.8, -9.4), P(2.4, -13.0), P(0.4, -17.4)], (1.8, 1.4), 1.6, sway=BOB)
    limbs.append(beak)
    wattle = shape(f"Dome{k}", cheek, [near(cheek, P(3.4, -16.0)), P(6.2, -18.0), P(6.4, -23.6), P(3.6, -26.4), P(1.2, -23.6), P(1.2, -18.0)], (1.8, 1.4), 1.8, sway=BOB)
    limbs.append(wattle)
    top = near(cheek, P(8.8, -8.0))
    for j, (r0, z0, r1, z1) in enumerate(((10.4, -14.0, 23.0, -38.0), (8.8, -19.0, 15.4, -44.0), (7.6, -25.0, 7.6, -46.6))):
        c = shape(f"Lock{j}{k}", cheek, [near(cheek, P(8.6 - j * 1.2, -12.6 - j * 1.2)), P(r0 + 1.8, z0 - 2.0), P((r0 + r1) / 2 + 2.6, (z0 + z1) / 2), P(r1, z1), P((r0 + r1) / 2 - 2.0, (z0 + z1) / 2 - 1.6), P(r0 - 1.4, z0 - 3.0)], (1.8, 1.4), 2.0, sway=BOB)
        limbs.append(c)
        if j == 0:
            prisms += K.plates(c, (0.30,), (0.5, 1.4, 2.8))
    side = rib(f"Side{k}", f"Pad{k}", [near(cheek, P(9.0, -10.0)), P(17.0, -20.0), P(26.0, -31.0), P(32.0, -43.0), P(33.0, -55.0), P(29.0, -66.0), P(20.0, -72.0), P(10.0, -74.0), P(0.5, -74.4)], (2.0, 1.7), 2.4)
    inn = rib(f"Rim{k}", f"Pad{k}", [near(cheek, P(9.0, -11.4)), P(17.0, -24.0), P(24.6, -36.0), P(23.0, -43.0), P(16.0, -49.0), P(8.0, -51.4), P(0.8, -52.0), P(0.8, -58.0), P(0.8, -65.0), P(0.5, -73.6)], (1.4, 1.2), 2.4)
    limbs += [side, inn]
    membranes.append(K.web(side, inn, 2, every=1.8))
    leg = rib(f"Fore{k}", f"Side{k}", [near(side, P(25.0, -69.6)), P(27.6, -75.0), P(25.6, -78.0), P(29.6, -83.0), P(28.0, -86.0), P(35.0, -90.0), P(33.0, -92.6), P(39.0, -97.0), P(30.0, -98.6), P(22.0, -98.0)], (1.9, 1.5), 2.2)
    leg2 = rib(f"Cheek{k}", f"Side{k}", [near(side, P(9.0, -74.0)), P(9.0, -79.0), P(10.0, -84.0), P(8.0, -89.0), P(6.0, -94.0), P(4.0, -98.0), P(10.0, -98.6), P(17.0, -98.0)], (1.6, 1.3), 2.2)
    limbs += [leg, leg2]
    membranes.append(K.web(leg, leg2, 2, every=1.8))
    prisms += K.plates(side, (0.44, 0.56, 0.68), (0.6, 1.8, 3.2)) + K.plates(leg, (0.24, 0.50), (0.5, 1.4, 2.8))
for k in range(N):
    for part in [f"Horn{k}", f"Nose{k}", f"Dome{k}"] + [f"Lock{j}{k}" for j in range(3)]:
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}", "Dome{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it strides, and the trousers follow.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "one peck, from a height.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a great deal of chicken.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "collar out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Brahma",
    "premise": "A very large chicken wearing trousers. The trousers are its own. It would like you to stop looking at the trousers.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Gallus gallus domesticus (Brahma)", "kept": ["feathered trousers down to the toes", "a striped collar", "a low comb and two wattles"],
              "changed": ["the heart in its comb", "one cock made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 46.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 0.5, "feel": "Long slow strides, much swishing."},
}
