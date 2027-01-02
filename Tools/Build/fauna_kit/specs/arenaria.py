"""The Arenaria: what is under this one.

THE REAL ANIMAL (Arenaria interpres, the ruddy turnstone): it walks along the beach turning over every stone with its bill, because there might be something under it. It has been seen eating soap, a dead wolf and a coconut. It nests in
the high Arctic and may winter in Australia, eleven thousand kilometres in six days.

THE HYPERSEA'S: N = 2, one seen from above, flying: a short wedge of a bill, a white head marked with dark lines, a broad dark breast band, one bold white stripe all down the middle of the back, a white
stripe on each shoulder, a long white bar down each dark wing, a white rump, a dark band, and a white tail with a dark end.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): it flips a stone, looks, and flips the next.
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
    P = K.aloft(a)
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.4, -6.0), P(5.6, -10.0), P(7.6, -15.6), P(7.4, -21.0), P(10.6, -27.0)], (2.1, 1.8), 1.7, sway=BOB)
    limbs.append(head)
    limbs.append(shape(f"Mask{k}", core, [P(1.4, -10.0), P(4.6, -11.0), P(6.4, -15.6), P(5.6, -19.6), P(3.0, -21.0), P(1.6, -16.0)], (1.4, 1.1), 1.5, sway=BOB))
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(10.0, -26.0)), P(18.0, -20.0), P(29.0, -20.0), P(41.0, -27.0), P(51.0, -38.0), P(58.0, -52.0)], (2.1, 1.8), 2.0)
    limbs.append(front)
    body = rib(f"Rim{k}", f"Pad{k}", [near(head, P(10.4, -26.6)), P(12.6, -35.0), P(12.0, -45.0), P(8.6, -54.0), P(8.0, -62.0), P(11.0, -76.0), P(0.6, -79.0)], (2.0, 1.7), 2.0)
    limbs.append(body)
    hem = rib(f"Fan{k}", f"Rim{k}", [near(body, P(12.2, -43.0)), P(21.0, -42.6), P(32.0, -43.0), P(44.0, -46.0), P(57.0, -52.0)], (1.6, 1.2), 2.1)
    limbs.append(hem)
    limbs.append(shape(f"Dome{k}", hem, [near(hem, P(18.0, -42.6)), P(17.0, -36.0), P(26.0, -33.0), P(37.0, -34.6), P(47.0, -41.0), P(54.6, -50.0), P(45.0, -43.0), P(36.0, -39.6), P(27.0, -38.6)], (1.5, 1.2), 1.8))
    limbs.append(shape(f"Band{k}", core, [P(0.6, -29.0), P(2.6, -30.0), P(3.6, -38.0), P(4.4, -47.0), P(6.0, -54.0), P(4.0, -57.0), P(0.6, -58.0), P(0.6, -44.0)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Cheek{k}", body, [near(body, P(11.6, -31.0)), P(8.6, -30.0), P(7.4, -36.0), P(8.0, -43.0), P(10.6, -46.6), near(body, P(12.4, -38.6))], (1.4, 1.1), 1.6))
    limbs.append(shape(f"Hind{k}", core, [P(0.6, -63.0), P(6.0, -62.4), P(8.0, -69.0), P(0.6, -71.4)], (1.5, 1.2), 1.6))
    K.stout([f"Pad{k}", f"Rim{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)
    prisms += K.plates(front, (0.30, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(body, (0.72,), (0.5, 1.4, 2.6))
for k in range(N):
    for part in (f"Mask{k}", f"Dome{k}", f"Band{k}", f"Cheek{k}", f"Hind{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Fan{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it flips a stone, looks, and flips the next.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a stone, thrown.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, before Australia.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "wings wide.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Arenaria",
    "premise": "A small wading bird that turns over every stone on the beach. It has found nothing under the last four hundred. This one looks promising.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Arenaria interpres (ruddy turnstone)", "kept": ["a bold white stripe down the back and one on each shoulder", "a long white bar on each dark wing", "a white tail with a dark end"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 88.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 11.0, "speed_ease": 0.35, "feel": "Flip. Look. Flip."},
}
