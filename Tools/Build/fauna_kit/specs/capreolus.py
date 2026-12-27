"""The Capreolus: small, and gone.

THE REAL ANIMAL (Capreolus capreolus, the roe deer): the doe mates in summer, and the egg then waits, not growing, until the winter, so the fawns come in May. It is the first mammal in which
anyone noticed that, in 1843. The buck grows its antlers in the coldest months, and barks when it is surprised.

THE HYPERSEA'S: N = 2, one buck from in front: two short upright rough antlers with three points each, very large open ears, a face with a black band round the
nose and a white chin, big dark eyes, a slim neck with a white patch at the throat, a small round body and fine legs.

PRISMS: 4 on each flank (8) + 2 on each leg (4) + 1 sting = 13.
MOTION (science): it bounds, and the white goes with it.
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
    head = rib(f"Pad{k}", None, [P(0.4, 2.2), P(6.0, 1.8), P(10.4, -2.4), P(11.0, -8.6), P(8.6, -15.0), P(6.6, -20.0), P(3.0, -21.4), P(0.5, -21.8)], (2.0, 1.6), 1.9, sway=BOB)
    face = rib(f"Mask{k}", None, [P(0.4, 1.4), P(0.8, -2.0), P(0.8, -7.4), P(3.6, -7.6), P(5.0, -5.4), P(8.6, -6.4), P(8.4, -9.6), P(5.4, -10.8), P(3.6, -9.2), P(0.8, -8.8), P(0.8, -14.0), P(0.5, -21.0)], (1.3, 1.1), 1.9, sway=BOB)
    limbs += [head, face]
    membranes.append(K.web(head, face, 2, every=1.4))
    limbs.append(ring(f"Lamp{k}", face, 6.4, -8.0, 1.2, a, (1.8, 1.8), step=0.6))
    muz = rib(f"Dome{k}", f"Pad{k}", [near(head, P(6.6, -19.6)), P(6.0, -24.0), P(6.4, -28.0)], (1.9, 1.5), 1.6, sway=BOB)
    limbs.append(muz)
    chin = shape(f"Nose{k}", core, [P(0.4, -29.0), P(3.4, -28.0), P(6.4, -28.6), P(5.0, -32.6), P(0.4, -33.6)], (1.7, 1.4), 1.6, sway=BOB)
    limbs.append(chin)
    antler = shape(f"Horn{k}", head, [near(head, P(2.6, 2.2)), P(4.0, 8.0), P(4.4, 12.0), P(2.0, 17.0), P(5.8, 14.6), P(7.0, 18.0), P(6.6, 24.0), P(9.6, 18.6), P(13.4, 20.6), P(10.0, 14.6), P(8.0, 8.0), near(head, P(6.0, 1.8))], (1.8, 1.4), 1.8, sway=BOB)
    limbs.append(antler)
    ear = rib(f"Neck{k}", f"Pad{k}", [near(head, P(9.0, -1.0)), P(14.0, 5.0), P(21.0, 9.6), P(28.0, 9.0), P(27.4, 2.0), P(21.0, -4.6), near(head, P(11.0, -6.6))], (1.9, 1.5), 1.9, sway=BOB)
    ear2 = rib(f"HornB{k}", f"Pad{k}", [near(head, P(10.0, -2.0)), P(15.0, 2.4), P(20.6, 5.8), P(24.6, 6.2), P(23.8, 2.0), P(19.0, -2.6), near(head, P(11.0, -5.0))], (1.4, 1.2), 1.9, sway=BOB)
    limbs += [ear, ear2]
    membranes.append(K.web(ear, ear2, 2, every=1.6))
    chest = rib(f"Side{k}", core["name"], [P(0.5, -36.6), P(5.0, -36.0), P(7.6, -41.0), P(10.0, -48.0), P(16.0, -53.0), P(18.6, -61.0), P(17.0, -69.0), P(11.0, -74.0), P(0.5, -76.0)], (2.0, 1.7), 2.4)
    inn = rib(f"Rim{k}", core["name"], [P(0.5, -36.6), P(0.8, -41.0), P(0.8, -46.0), P(0.8, -51.0), P(0.8, -56.0), P(0.8, -62.0), P(0.8, -68.0), P(0.5, -75.6)], (1.4, 1.2), 2.4)
    limbs += [chest, inn]
    membranes.append(K.web(chest, inn, 2, every=2.0))
    leg = shape(f"Fore{k}", chest, [near(chest, P(16.0, -70.0)), P(13.0, -81.0), P(11.4, -92.0), P(12.0, -101.0), P(9.6, -105.0), P(6.8, -101.0), P(7.4, -91.0), P(7.6, -81.0), near(chest, P(8.6, -75.0))], (1.8, 1.4), 2.2)
    limbs.append(leg)
    prisms += K.plates(chest, (0.36, 0.46, 0.56, 0.66), (0.6, 1.6, 3.0)) + K.plates(leg, (0.18, 0.34), (0.5, 1.4, 2.6))
for k in range(N):
    for part in (f"Horn{k}", f"Nose{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}", "Neck{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it bounds, and the white goes with it.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "both antlers, short and quick.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it stands in the wheat and is wheat.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "ears out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Capreolus",
    "premise": "A small deer with a black nose, a white chin and very big ears. It heard you when you put your shoes on.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 24.4,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Capreolus capreolus (roe deer)", "kept": ["short antlers with three points", "very large ears", "a black nose over a white chin"],
              "changed": ["the heart on its brow", "one deer made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 80.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 10.0, "speed_ease": 0.3, "feel": "Three bounds, and a wood."},
}
