"""The Pluvianus: accused, for two thousand years, of being a crocodile's dentist.

THE REAL ANIMAL (Pluvianus aegyptius, the Egyptian plover): Herodotus wrote that a small bird walks into the crocodile's open mouth and picks its teeth, and this one was blamed. Nobody has a good photograph of it. What it does do is bury its
eggs in hot sand and cool them by sitting down with a wet belly.

THE HYPERSEA'S: N = 2, one seen from above, flying: a black crown with a long white stripe over each eye meeting at the nape, a black back between grey shoulders, and white wings crossed by one bold black band that runs
slantwise to a black tip.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): three quick beats and a glide, low over a sandbank.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 90.0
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
    P = K.aloft(a, 9.0)
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.2, -5.4), P(5.6, -8.0), P(7.8, -13.0), P(6.8, -19.0), P(6.8, -22.0), P(9.8, -28.0), P(10.8, -36.0), P(8.6, -46.0), P(5.0, -52.0), P(6.0, -61.0), P(0.6, -63.6)], (2.0, 1.7), 1.8, sway=BOB)
    limbs.append(head)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(9.0, -27.4)), P(18.0, -20.0), P(29.0, -18.0), P(40.0, -23.0), P(50.0, -33.0), P(57.0, -46.0)], (2.0, 1.7), 2.0)
    limbs.append(front)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(10.4, -43.0)), P(20.0, -50.0), P(31.0, -53.0), P(43.0, -52.0), P(56.0, -47.0)], (1.7, 1.3), 2.1)
    limbs.append(hem)
    limbs.append(shape(f"Cheek{k}", head, [near(head, P(1.8, -5.4)), P(4.6, -8.0), P(6.4, -12.0), P(5.8, -17.4), P(3.6, -21.6), P(0.9, -22.6), P(0.9, -19.6), P(3.0, -17.0), P(3.8, -12.4), P(2.8, -9.0)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Rim{k}", head, [near(head, P(9.4, -28.6)), P(10.4, -36.0), P(8.4, -45.0), P(5.8, -48.6), P(5.2, -42.0), P(5.4, -34.0), P(6.2, -28.0)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Dome{k}", front, [near(front, P(12.6, -25.6)), P(19.0, -20.4), P(29.0, -18.4), P(37.0, -21.4), P(30.0, -26.4), P(21.0, -32.0), P(12.6, -37.6)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Band{k}", hem, [near(hem, P(15.6, -45.6)), P(20.0, -49.6), P(31.0, -52.6), P(43.0, -51.6), P(47.4, -50.0), P(44.0, -40.0), P(42.0, -31.0), P(32.0, -35.6), P(23.0, -41.0)], (1.4, 1.1), 1.7))
    tail_ = shape(f"Hind{k}", core, [P(0.6, -53.6), P(4.0, -53.0), P(5.0, -59.4), P(3.0, -61.0), P(0.6, -61.8)], (1.6, 1.3), 1.8)
    limbs.append(tail_)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(tail_, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)
for k in range(N):
    for part in (f"Cheek{k}", f"Rim{k}", f"Dome{k}", f"Band{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "three quick beats and a glide.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a peck, at a tooth, allegedly.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, with a wet belly.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "both bands, wide.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Pluvianus",
    "premise": "A small striped bird said to clean a crocodile's teeth. It has asked, politely, to see the evidence.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pluvianus aegyptius (Egyptian plover)", "kept": ["a white stripe over each eye meeting at the nape", "a black back between grey sides", "a slanting black band across white wings"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 82.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 13.0, "speed_ease": 0.3, "feel": "Beat, beat, beat. Glide."},
}
