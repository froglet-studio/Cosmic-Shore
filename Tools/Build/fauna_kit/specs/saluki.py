"""The Saluki: it has seen something, over there, yesterday.

THE REAL ANIMAL (Canis familiaris, the saluki): the desert hound of the Middle East, drawn on tombs four thousand years ago and mummified beside kings. Bedouin carried them on
camels to save their feet, and let them sleep in the tent. It can hold a gazelle's pace for kilometres.

THE HYPERSEA'S: N = 2, one dog from in front: a long narrow smooth head with big dark gentle eyes and a small dark nose, very long silky ears
hanging in a feathered fringe well below the jaw, a long slim neck, a narrow smooth chest, and two long thin smooth legs.

PRISMS: 3 on each ear (6) + 2 down each side of the chest (4) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): it is gone, and the ears follow.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 108.0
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
    head = rib(f"Pad{k}", None, [P(0.4, 2.4), P(5.0, 2.0), P(8.6, -2.0), P(9.0, -8.0), P(7.0, -14.0), P(5.4, -21.0), P(5.0, -27.0), P(3.0, -30.6), P(0.5, -31.4)], (2.0, 1.6), 1.9, sway=BOB)
    face = rib(f"Mask{k}", None, [P(0.4, 1.6), P(0.8, -2.0), P(0.8, -8.2), P(2.8, -8.6), P(3.8, -6.2), P(7.4, -7.4), P(6.0, -11.0), P(3.4, -10.4), P(0.8, -9.4), P(0.8, -18.0), P(0.8, -24.0), P(3.0, -24.0), P(2.6, -27.4), P(0.9, -28.4), P(0.5, -30.6)], (1.3, 1.1), 1.9, sway=BOB)
    limbs += [head, face]
    membranes.append(K.web(head, face, 2, every=1.4))
    limbs.append(ring(f"Lamp{k}", face, 5.2, -8.4, 1.0, a, (1.6, 1.6), step=0.5))
    ear = rib(f"Horn{k}", f"Pad{k}", [near(head, P(7.0, 0.6)), P(12.0, 0.6), P(16.4, -4.0), P(18.6, -13.0), P(22.0, -23.0), P(19.6, -24.0), P(23.0, -33.0), P(20.0, -33.0), P(21.0, -42.0), P(17.6, -39.0), P(16.0, -46.0), P(13.6, -39.0), P(11.4, -41.0)], (1.9, 1.5), 1.9, sway=BOB)
    ear2 = rib(f"HornB{k}", f"Pad{k}", [near(head, P(8.8, -3.4)), P(11.0, -7.0), P(12.0, -14.0), P(12.4, -21.0), P(12.0, -28.0), P(11.0, -35.0)], (1.4, 1.2), 1.9, sway=BOB)
    limbs += [ear, ear2]
    membranes.append(K.web(ear, ear2, 2, every=1.6))
    chest = rib(f"Side{k}", core["name"], [P(0.5, -34.6), P(4.0, -34.0), P(7.0, -36.0), P(8.0, -45.0), P(12.0, -52.0), P(17.0, -57.0), P(18.6, -65.0), P(17.0, -73.0), P(12.0, -79.0), P(6.0, -83.0), P(0.5, -86.0)], (2.0, 1.7), 2.4)
    inn = rib(f"Rim{k}", core["name"], [P(0.5, -34.6), P(0.8, -40.0), P(0.8, -46.0), P(0.8, -52.0), P(0.8, -58.0), P(0.8, -64.0), P(0.8, -70.0), P(0.8, -76.0), P(0.5, -85.6)], (1.4, 1.2), 2.4)
    limbs += [chest, inn]
    membranes.append(K.web(chest, inn, 2, every=2.0))
    leg = shape(f"Fore{k}", chest, [near(chest, P(17.0, -73.0)), P(15.6, -84.0), P(13.4, -96.0), P(13.0, -106.0), P(15.0, -112.0), P(10.6, -114.6), P(6.0, -113.0), P(7.8, -105.0), P(8.0, -95.0), P(9.0, -85.0), near(chest, P(10.6, -80.0))], (1.9, 1.5), 2.4)
    limbs.append(leg)
    prisms += K.plates(ear, (0.22, 0.36, 0.50), (0.5, 1.4, 2.8)) + K.plates(chest, (0.46, 0.60), (0.6, 1.6, 3.0)) + K.plates(leg, (0.30,), (0.5, 1.4, 2.8))
for k in range(N):
    K.fill(f"Fore{k}", limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it is gone, and the ears follow.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a turn at full stretch.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it lies down on the best cushion.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "every silk out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Saluki",
    "premise": "A thin dog with a thin face and somebody else's hair for ears. It is looking at a place a long way behind you.",
    "role": "predator",
    "symmetry": N,
    "lead": 24.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Canis familiaris (saluki)", "kept": ["long silky ears", "a narrow gentle face", "a slim smooth body"],
              "changed": ["the heart on its brow", "one dog made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 94.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 8.0, "speed_ease": 0.35, "feel": "A long, long run, and no noise."},
}
