"""The Hereford: whatever colour the mother was, the calf has this face.

THE REAL ANIMAL (Bos taurus, the Hereford): a red bull from the Welsh borders with a white face, a white chest and white socks. The
white face is so strong in the blood that every calf of a Hereford has it, whoever its mother was, so a farmer can see at once whose
it is. There are more than five million of them, in more than fifty countries, and they are known for keeping their temper.

THE HYPERSEA'S: N = 2, one bull from in front: a bright broad face with a curly forelock and a wide wet nose with two nostrils and a
ring through it, short thick horns turned down, ears held out sideways, and a huge dark body drawn by its edge with a white chest.

PRISMS: 1 on each ear (2) + 4 down each side (8) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): it breathes out.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 100.0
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
    face = shape(f"Pad{k}", core, [P(0.5, 1.8), P(7.0, 1.6), P(12.6, -2.0), P(15.6, -9.0), P(14.0, -17.0), P(10.6, -25.0), P(9.6, -31.0), P(0.5, -31.6)], (2.0, 1.6), 2.4, sway=BOB)
    limbs.append(face)
    limbs.append(ring(f"Lamp{k}", face, 10.0, -11.0, 1.9, a, (2.0, 2.0), step=1.0))
    horn = shape(f"Horn{k}", face, [near(face, P(9.0, 0.6)), P(17.0, 4.4), P(27.0, 3.0), P(33.0, -4.0), P(33.6, -13.0), P(30.0, -6.0), P(25.0, -2.4), P(18.0, -1.4), near(face, P(12.8, -2.4))], (2.0, 1.6), 2.2, sway=BOB)
    limbs.append(horn)
    ear = shape(f"Flap{k}", face, [near(face, P(14.4, -6.0)), P(21.0, -5.6), P(28.0, -9.6), P(29.0, -15.0), P(22.0, -14.6), near(face, P(15.4, -9.8))], (2.0, 1.6), 2.0, sway=BOB)
    limbs.append(ear)
    nose = shape(f"Dome{k}", core, [P(0.4, -32.8), P(7.0, -32.8), P(12.6, -37.0), P(14.0, -42.0), P(11.0, -46.6), P(5.0, -48.4), P(0.4, -48.4)], (2.2, 1.8), 2.0, sway=BOB)
    limbs.append(nose)
    limbs.append(ring(f"LampNose{k}", nose, 7.4, -40.4, 2.2, a, (1.9, 1.9), step=1.0))
    loop = rib(f"Ring{k}", core["name"], [P(0.4, -46.0), P(3.4, -49.6), P(4.6, -54.0), P(2.6, -58.0), P(0.4, -59.0)], (2.4, 2.4), 1.8, sway=BOB)
    limbs.append(loop)
    out = rib(f"Side{k}", f"Pad{k}", [near(face, P(14.6, -14.0)), P(22.0, -20.0), P(32.0, -26.0), P(39.0, -38.0), P(40.0, -53.0), P(36.0, -67.0), P(28.0, -76.0), P(14.0, -80.0), P(0.5, -81.0)], (2.0, 1.7), 3.0)
    inn = rib(f"Rim{k}", f"Pad{k}", [near(face, P(13.6, -18.0)), P(21.0, -23.6), P(29.6, -29.0), P(35.6, -40.0), P(36.4, -53.0), P(33.0, -65.0), P(26.0, -72.6), P(13.0, -76.4), P(0.5, -77.4)], (1.6, 1.3), 3.0)
    limbs += [out, inn]
    membranes.append(K.web(out, inn, 2, every=2.8))
    chest = shape(f"Neck{k}", core, [P(0.5, -60.4), P(6.0, -59.6), P(12.0, -57.0), P(16.4, -60.0), P(14.0, -66.0), P(8.0, -72.6), P(0.5, -74.0)], (2.0, 1.6), 2.4)
    limbs.append(chest)
    leg = shape(f"Fore{k}", out, [near(out, P(28.0, -76.0)), P(27.0, -86.0), P(28.0, -95.0), P(15.0, -95.0), P(15.6, -87.0), near(out, P(15.0, -79.8))], (2.0, 1.6), 2.4)
    limbs.append(leg)
    prisms += K.plates(ear, (0.44,), (0.6, 1.6, 3.2)) + K.plates(out, (0.26, 0.40, 0.54, 0.68), (0.6, 2.0, 4.0)) + K.plates(leg, (0.38,), (0.6, 1.8, 3.4))
for k in range(N):
    for part in (f"Pad{k}", f"Horn{k}", f"Flap{k}", f"Dome{k}", f"Neck{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "LampNose{k}", "Dome{k}", "Ring{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it breathes out.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "it lowers its head.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a ton of bull.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "wider horns.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Hereford",
    "premise": "A very large dark bull with a white face and a ring in its nose. It has thought about charging you and does not see the point. All the calves look like it.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 5.4,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Bos taurus (Hereford bull)", "kept": ["a white face on a dark body", "short horns turned down", "a ring in the nose"],
              "changed": ["the heart on its brow", "one bull made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 44.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.6, "speed_ease": 2.2, "feel": "Slow, enormous, and in no doubt about it."},
}
