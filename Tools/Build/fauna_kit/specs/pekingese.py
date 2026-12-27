"""The Pekingese: it was here before you, and it is not moving.

THE REAL ANIMAL (Canis familiaris, the Pekingese): for centuries only the Chinese court could own one, and the smallest rode in the sleeves of robes. Legend says
a lion fell in love with a marmoset and asked to be made small. It walks with a slow roll, because its front legs bow and its hips are
narrow.

THE HYPERSEA'S: N = 2, one dog from in front: a wide flat head, broader than it is tall, a dark flat face in the middle of it with two big round lit
eyes level with a tiny nose, a pale fold over the nose, long feathered ears hanging down into the mane, and a long coat to the
ground with two small feet under it.

PRISMS: 2 on each ear (4) + 3 down each side of the coat (6) + 1 on each foot (2) + 1 sting = 13.
MOTION (science): it rolls as it walks, without hurry.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 78.0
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
    head = rib(f"Pad{k}", None, [P(0.4, 2.4), P(8.0, 2.6), P(16.0, 1.0), P(21.0, -4.0), P(21.0, -10.0), P(18.0, -15.0)], (2.0, 1.6), 2.0, sway=BOB)
    face = rib(f"Mask{k}", None, [P(0.4, -2.6), P(6.0, -4.2), P(12.0, -4.0), P(16.6, -7.0), P(16.6, -13.0), P(12.0, -18.6)], (1.6, 1.3), 2.0, sway=BOB)
    limbs += [head, face]
    membranes.append(K.web(head, face, 2, every=1.4))
    limbs.append(ring(f"Lamp{k}", face, 10.0, -11.0, 2.6, a, (2.4, 2.4), step=1.0))
    fold = shape(f"Nose{k}", core, [P(0.4, -7.6), P(3.4, -8.4), P(5.6, -11.6), P(3.6, -11.4), P(0.4, -10.4)], (1.6, 1.3), 1.6, sway=BOB)
    limbs.append(fold)
    chin = shape(f"Dome{k}", core, [P(0.4, -18.0), P(3.6, -16.4), P(8.6, -18.6), P(9.4, -21.6), P(5.0, -23.6), P(0.4, -23.8)], (1.8, 1.4), 1.8, sway=BOB)
    limbs.append(chin)
    ear = rib(f"Horn{k}", f"Pad{k}", [near(head, P(18.6, -1.0)), P(25.0, -2.0), P(30.0, -9.0), P(32.0, -18.0), P(35.6, -27.0), P(31.6, -27.6), P(32.0, -34.0), P(28.0, -32.0), P(26.6, -37.0), P(23.6, -32.0)], (2.0, 1.6), 2.0, sway=BOB)
    inner = rib(f"HornB{k}", f"Pad{k}", [near(head, P(21.0, -6.0)), P(23.0, -9.0), P(23.6, -14.0), P(23.0, -20.0), P(22.6, -25.0), P(22.6, -30.0)], (1.4, 1.2), 2.0, sway=BOB)
    limbs += [ear, inner]
    membranes.append(K.web(ear, inner, 2, every=1.6))
    coat = rib(f"Side{k}", f"Pad{k}", [near(head, P(19.0, -13.6)), P(20.0, -26.0), P(23.0, -38.0), P(30.0, -42.0), P(35.0, -50.0), P(36.6, -60.0), P(40.0, -70.0), P(34.0, -69.0), P(33.0, -75.0), P(28.0, -70.0), P(25.0, -76.0), P(21.0, -70.0), P(18.0, -74.0), P(14.0, -67.0), P(8.0, -62.0), P(5.0, -67.0), P(0.5, -60.0)], (1.9, 1.5), 2.4)
    inn = rib(f"Rim{k}", f"Pad{k}", [near(head, P(18.4, -14.8)), P(15.0, -21.0), P(11.6, -26.4), P(6.0, -28.0), P(0.8, -28.4), P(0.8, -33.0), P(0.8, -38.0), P(0.8, -43.0), P(0.8, -48.0), P(0.5, -58.0)], (1.4, 1.2), 2.4)
    limbs += [coat, inn]
    membranes.append(K.web(coat, inn, 2, every=1.8))
    foot = shape(f"Fore{k}", core, [P(4.0, -68.4), P(9.0, -65.4), P(13.4, -70.4), P(17.0, -77.0), P(14.0, -80.6), P(7.0, -80.6), P(4.4, -76.0)], (1.8, 1.4), 2.2)
    limbs.append(foot)
    prisms += K.plates(ear, (0.34, 0.50), (0.5, 1.4, 2.8)) + K.plates(coat, (0.30, 0.38, 0.46), (0.6, 1.6, 3.0)) + K.plates(foot, (0.40,), (0.5, 1.4, 2.6))
for k in range(N):
    for part in (f"Nose{k}", f"Dome{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}", "Nose{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it rolls as it walks, without hurry.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a snort, with intent.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it has sat down. That is that.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "mane out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Pekingese",
    "premise": "A small lion with a flat face. It used to live in an emperor's sleeve, and it has not forgotten, and it is not going to let you forget either.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Canis familiaris (Pekingese)", "kept": ["a flat dark face", "big round eyes", "long feathered ears", "a coat to the ground"],
              "changed": ["the heart on its brow", "one dog made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 40.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 0.7, "feel": "A slow roll, as if carried."},
}
