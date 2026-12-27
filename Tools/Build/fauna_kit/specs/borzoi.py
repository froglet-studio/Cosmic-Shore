"""The Borzoi: mostly nose, and in no rush to mention it.

THE REAL ANIMAL (Canis familiaris, the borzoi): the Russian wolfhound. It hunted wolves in threes, and noblemen kept hundreds. Its skull is so long and narrow that
its eyes look forward over a nose that arrives well before the dog. After 1917 the breed nearly vanished with its owners.

THE HYPERSEA'S: N = 2, one dog from in front: a very long, very narrow head tapering to a black nose, small ears folded flat back, dark almond eyes
set close, a long thin neck in a silky frill, a deep narrow chest hung with silk, and two very long thin straight legs set close
together.

PRISMS: 1 on each ear (2) + 4 down each side of the chest (8) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): it floats.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 112.0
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
    head = rib(f"Pad{k}", None, [P(0.4, 2.4), P(4.0, 2.0), P(7.6, -1.6), P(8.0, -7.0), P(6.4, -13.0), P(5.4, -20.0), P(4.6, -28.0), P(4.4, -34.0), P(2.6, -37.6), P(0.5, -38.4)], (2.0, 1.6), 1.9, sway=BOB)
    face = rib(f"Mask{k}", None, [P(0.4, 1.6), P(0.8, -2.0), P(0.8, -8.2), P(3.0, -8.4), P(4.0, -6.6), P(6.6, -7.6), P(4.8, -10.6), P(3.0, -9.8), P(0.8, -9.4), P(0.8, -20.0), P(0.8, -31.0), P(3.0, -31.0), P(2.6, -34.6), P(0.9, -35.4), P(0.5, -37.6)], (1.3, 1.1), 1.9, sway=BOB)
    limbs += [head, face]
    membranes.append(K.web(head, face, 2, every=1.4))
    limbs.append(ring(f"Lamp{k}", face, 4.9, -8.4, 0.8, a, (1.4, 1.4), step=0.5))
    ear = shape(f"Horn{k}", head, [near(head, P(6.0, 0.6)), P(9.4, 1.4), P(12.6, -1.6), P(13.4, -7.0), P(12.0, -12.4), P(10.4, -7.6), near(head, P(8.0, -4.4))], (1.8, 1.4), 1.9, sway=BOB)
    limbs.append(ear)
    chest = rib(f"Side{k}", core["name"], [P(0.5, -40.4), P(3.0, -39.6), P(7.0, -34.0), P(10.4, -28.0), P(11.0, -36.0), P(12.0, -44.0), P(16.0, -49.0), P(15.0, -53.0), P(18.6, -60.0), P(16.6, -63.0), P(17.6, -70.0), P(13.4, -78.0), P(11.8, -75.0), P(9.4, -86.0), P(7.6, -80.0), P(5.2, -93.0), P(3.4, -85.0), P(1.6, -96.0), P(0.5, -88.0)], (2.0, 1.7), 2.4)
    inn = rib(f"Rim{k}", core["name"], [P(0.5, -40.4), P(0.8, -45.0), P(0.8, -50.0), P(0.8, -55.0), P(0.8, -60.0), P(0.8, -65.0), P(0.8, -70.0), P(0.8, -75.0), P(0.8, -79.0), P(0.5, -83.6)], (1.4, 1.2), 2.4)
    limbs += [chest, inn]
    membranes.append(K.web(chest, inn, 2, every=1.8))
    leg = shape(f"Fore{k}", chest, [near(chest, P(16.4, -68.6)), P(16.0, -80.0), P(13.6, -92.0), P(13.0, -106.0), P(15.0, -113.0), P(11.0, -116.0), P(5.6, -115.0), P(7.6, -106.0), P(8.0, -92.0), P(9.0, -81.0), near(chest, P(11.6, -75.6))], (1.9, 1.5), 2.4)
    limbs.append(leg)
    prisms += K.plates(ear, (0.60,), (0.5, 1.4, 2.6)) + K.plates(chest, (0.36, 0.45, 0.54, 0.63), (0.6, 1.6, 3.0)) + K.plates(leg, (0.30,), (0.5, 1.4, 2.8))
for k in range(N):
    for part in (f"Horn{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it floats.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "three strides, and there.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it leans on you, kindly.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "every silk out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Borzoi",
    "premise": "A long thin dog with a longer, thinner nose. The nose arrives first and lets you know. The dog comes later, when it has finished being elegant.",
    "role": "predator",
    "symmetry": N,
    "lead": 24.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Canis familiaris (borzoi)", "kept": ["a very long narrow head", "ears folded flat", "long thin legs", "a silky chest"],
              "changed": ["the heart on its brow", "one dog made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 92.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 0.4, "feel": "No effort at all, and a great deal of ground."},
}
