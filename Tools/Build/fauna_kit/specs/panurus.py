"""The Panurus: it does not have a beard. It has a moustache.

THE REAL ANIMAL (Panurus biarmicus, the bearded reedling): it lives in reeds and nowhere else, and does the splits between two stems. In summer it eats insects, and in autumn the lining of its stomach hardens so that it can
eat seeds, with grit to grind them. It has no close relatives at all.

THE HYPERSEA'S: N = 2, one cock from in front: a round pale head, a long drooping dark moustache falling from each eye to the breast, a tiny bright beak, a
plump pale body, warm folded wings, dark under the tail, legs doing the splits on two upright reeds, and a long tail.

PRISMS: 3 on each side of the body (6) + 1 on each wing (2) + 2 on each reed (4) + 1 sting = 13.
MOTION (science): it goes up two reeds at once.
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
    head = rib(f"Pad{k}", None, [P(0.4, 2.8), P(7.0, 2.2), P(13.0, -1.0), P(17.0, -7.0), P(17.6, -14.0), P(17.0, -21.0), P(16.4, -27.0)], (1.9, 1.6), 2.0, sway=BOB)
    inner = rib(f"Mask{k}", None, [P(0.4, 1.6), P(0.8, -3.0), P(0.9, -6.6), P(4.6, -6.4), P(8.0, -5.0), P(11.4, -8.0), P(12.0, -14.0), P(12.8, -21.0), P(13.4, -29.0)], (1.4, 1.2), 2.0, sway=BOB)
    limbs += [head, inner]
    membranes.append(K.web(head, inner, 2, every=1.3))
    throat = shape(f"Cheek{k}", core, [P(0.5, -18.6), P(3.4, -15.6), P(5.6, -18.6), P(7.4, -24.0), P(8.6, -30.0), P(5.0, -31.6), P(0.5, -32.0)], (1.6, 1.3), 1.8, sway=BOB)
    limbs.append(throat)
    bod = rib(f"Horn{k}", core["name"], [P(0.5, -34.0), P(6.0, -33.6), P(12.0, -33.0), P(18.6, -30.0), P(23.6, -36.0), P(25.0, -44.0), P(22.0, -53.0), P(14.0, -60.0), P(0.5, -62.0)], (1.8, 1.5), 2.2)
    inn = rib(f"Rim{k}", core["name"], [P(0.5, -34.0), P(0.8, -38.0), P(0.8, -42.0), P(0.8, -46.0), P(0.8, -50.0), P(0.8, -55.0), P(0.5, -61.6)], (1.4, 1.2), 2.2)
    limbs += [bod, inn]
    membranes.append(K.web(bod, inn, 2, every=1.8))
    limbs.append(ring(f"Lamp{k}", inner, 7.8, -9.0, 1.0, a, (1.7, 1.7), step=0.5))
    beak = shape(f"Nose{k}", core, [P(0.4, -10.4), P(2.2, -11.4), P(1.6, -14.0), P(0.4, -16.6)], (1.7, 1.4), 1.4, sway=BOB)
    limbs.append(beak)
    wing = rib(f"Side{k}", f"Horn{k}", [near(bod, P(19.6, -31.0)), P(28.0, -36.0), P(29.6, -45.0), P(25.0, -56.0), P(17.0, -65.0), near(bod, P(17.0, -57.6))], (2.4, 2.0), 2.2)
    limbs.append(wing)
    leg = shape(f"Fore{k}", bod, [near(bod, P(14.6, -59.6)), P(20.0, -64.0), P(29.0, -68.0), P(35.0, -67.0), P(35.0, -70.6), P(28.0, -71.6), P(19.0, -67.6), near(bod, P(10.0, -60.8))], (1.5, 1.2), 1.8)
    limbs.append(leg)
    reed = shape(f"Neck{k}", leg, [near(leg, P(35.0, -68.0)), P(33.4, -50.0), P(33.6, -30.0), P(35.0, -12.0), P(36.0, -30.0), P(36.4, -50.0), P(37.0, -68.0), P(36.6, -84.0), P(35.0, -98.0), P(34.0, -84.0)], (1.5, 1.2), 2.4)
    limbs.append(reed)
    tail2 = shape(f"Dome{k}", core, [P(0.6, -66.0), P(5.0, -66.0), P(6.4, -78.0), P(5.0, -92.0), P(0.6, -98.0)], (1.6, 1.3), 2.0)
    limbs.append(tail2)
    prisms += K.plates(bod, (0.44, 0.56, 0.68), (0.6, 1.6, 3.0)) + K.plates(wing, (0.36,), (0.5, 1.5, 2.8)) + K.plates(reed, (0.22, 0.74), (0.5, 1.4, 2.8))
for k in range(N):
    for part in (f"Nose{k}", f"Cheek{k}", f"Fore{k}", f"Neck{k}", f"Dome{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it goes up two reeds at once.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a ping, and a peck.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it does the splits and is comfortable.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "moustache out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Panurus",
    "premise": "A small round bird with a very long moustache, doing the splits between two reeds. It is not a tit, and it is not bearded. It is comfortable, though.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Panurus biarmicus (bearded reedling)", "kept": ["a long drooping moustache on each side", "legs doing the splits on two reeds", "a round pale body"],
              "changed": ["the heart on its crown", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 56.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 12.0, "speed_ease": 0.3, "feel": "Up, up, ping, down."},
}
