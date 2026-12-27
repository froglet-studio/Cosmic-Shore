"""The Tetracerus: two horns, and two more in case.

THE REAL ANIMAL (Tetracerus quadricornis, the chousingha or four-horned antelope): the only wild mammal that grows four permanent horns. A small shy antelope of the dry
forests of India and Nepal, it never goes far from water, and walks in jerks.

THE HYPERSEA'S: N = 2, one chousingha from in front: four smooth straight spikes, a tall pair between the ears and a short pair on the brow above the eyes, large
round-ended ears, a narrow face with a dark stripe down it to a black nose, a slim body, and thin legs with a dark stripe down the front of
each.

PRISMS: 1 on each ear (2) + 3 on each flank (6) + 2 on each leg (4) + 1 sting = 13.
MOTION (science): it walks in jerks, and stops, and looks.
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
    head = rib(f"Pad{k}", None, [P(0.6, 1.0), P(6.4, 0.6), P(11.0, -3.6), P(11.6, -10.0), P(9.0, -17.0), P(6.4, -24.0), P(6.2, -30.0), P(3.6, -34.0), P(0.5, -35.0)], (2.0, 1.6), 1.9, sway=BOB)
    face = rib(f"Mask{k}", None, [P(0.4, 0.2), P(1.2, -3.0), P(2.2, -7.6), P(5.4, -7.8), P(7.0, -6.6), P(9.0, -9.0), P(7.0, -11.6), P(5.0, -11.0), P(2.8, -10.4), P(2.4, -17.0), P(1.8, -23.0), P(3.6, -26.0), P(3.0, -30.0), P(0.5, -31.6)], (1.3, 1.1), 1.9, sway=BOB)
    limbs += [head, face]
    membranes.append(K.web(head, face, 2, every=1.4))
    limbs.append(ring(f"Lamp{k}", face, 7.0, -9.2, 1.2, a, (1.8, 1.8), step=0.6))
    tall = shape(f"Horn{k}", head, [near(head, P(5.0, 0.8)), P(6.6, 10.0), P(9.0, 22.6), P(10.0, 10.0), near(head, P(8.8, -1.0))], (1.8, 1.4), 1.8, sway=BOB)
    limbs.append(tall)
    short = shape(f"Nose{k}", core, [P(0.7, 1.4), P(1.6, 5.6), P(2.6, 11.4), P(3.6, 5.4), P(3.8, 1.0)], (1.6, 1.3), 1.5, sway=BOB)
    limbs.append(short)
    ear = rib(f"Neck{k}", f"Pad{k}", [near(head, P(10.0, -2.2)), P(16.0, 3.0), P(23.0, 5.0), P(28.0, 1.0), P(27.0, -6.0), P(21.0, -9.6), near(head, P(11.6, -8.0))], (1.9, 1.5), 1.9, sway=BOB)
    ear2 = rib(f"HornB{k}", f"Pad{k}", [near(head, P(10.6, -3.4)), P(16.0, 0.0), P(21.4, 1.4), P(24.4, -1.0), P(23.0, -4.6), P(18.4, -6.6), near(head, P(11.4, -6.6))], (1.4, 1.2), 1.9, sway=BOB)
    limbs += [ear, ear2]
    membranes.append(K.web(ear, ear2, 2, every=1.6))
    chest = rib(f"Side{k}", core["name"], [P(0.5, -37.6), P(5.0, -37.0), P(7.0, -42.0), P(9.0, -49.0), P(15.0, -54.0), P(17.6, -61.0), P(16.6, -68.0), P(11.0, -73.0), P(0.5, -75.0)], (2.0, 1.7), 2.4)
    inn = rib(f"Rim{k}", core["name"], [P(0.5, -37.6), P(0.8, -42.0), P(0.8, -47.0), P(0.8, -52.0), P(0.8, -57.0), P(0.8, -62.0), P(0.8, -68.0), P(0.5, -74.6)], (1.4, 1.2), 2.4)
    limbs += [chest, inn]
    membranes.append(K.web(chest, inn, 2, every=2.0))
    leg = shape(f"Fore{k}", chest, [near(chest, P(15.4, -69.4)), P(13.0, -80.0), P(12.0, -91.0), P(13.0, -100.0), P(10.4, -104.0), P(7.4, -100.0), P(7.8, -90.0), P(7.6, -80.0), near(chest, P(8.4, -74.0))], (1.8, 1.4), 2.2)
    limbs.append(leg)
    prisms += K.plates(ear, (0.66,), (0.5, 1.4, 2.6)) + K.plates(chest, (0.40, 0.54, 0.68), (0.6, 1.6, 3.0)) + K.plates(leg, (0.18, 0.34), (0.5, 1.4, 2.6))
for k in range(N):
    for part in (f"Horn{k}", f"Nose{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}", "Neck{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it walks in jerks, and stops, and looks.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "all four, together.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it is not there. You are mistaken.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "ears out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Tetracerus",
    "premise": "A small antelope with four horns. Two would do. It has never explained.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 23.6,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Tetracerus quadricornis (chousingha)", "kept": ["four spikes, two tall and two short", "big rounded ears", "a dark stripe down its face"],
              "changed": ["the heart between its brow horns", "one antelope made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 70.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 11.0, "speed_ease": 0.3, "feel": "Step. Step. Look. Gone."},
}
