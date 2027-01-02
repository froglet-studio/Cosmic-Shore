"""The Nubian: it has just been told something, and does not believe it.

THE REAL ANIMAL (Capra hircus, the Anglo-Nubian goat): goats from Egypt and India came to England on steamers as live milk, and
stayed. It has the longest ears of any goat, hanging below the jaw like the flaps of a hat, and a big arched Roman nose to look
down. It is the opera singer among goats: it talks all day, and if nobody answers it screams, very like a person.

THE HYPERSEA'S: N = 2, one goat from in front: two short horns going back, a long bony face, broad at the brow and rounded at the
nose, eyes with flat pupils set out to the sides, great ears hanging straight down past its chin, and a narrow chest on thin legs.

PRISMS: 1 on each horn (2) + 3 down each ear (6) + 2 down each leg (4) + 1 sting = 13.
MOTION (science): the ears swing. It has not finished talking.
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


FLAP = {"dir": [0, 1, 0], "amp": 2.6, "waves": 0.4, "pow": 1.4}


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
    face = shape(f"Dome{k}", core, [P(0.4, 1.6), P(5.6, 1.0), P(10.6, -2.4), P(12.6, -8.0), P(13.6, -14.0), P(10.6, -20.0), P(9.6, -30.0), P(10.0, -39.0), P(7.6, -45.6), P(0.4, -48.0)], (2.1, 1.7), 2.6, sway=BOB)
    limbs.append(face)
    limbs.append(ring(f"Lamp{k}", face, 9.6, -13.0, 1.9, a, (1.9, 1.9), step=1.0))
    limbs.append(ring(f"LampNose{k}", face, 4.4, -39.6, 1.4, a, (1.6, 1.6), step=1.0))
    horn = shape(f"Prong{k}", face, [near(face, P(3.6, 1.2)), P(5.0, 8.0), P(9.0, 14.0), P(16.0, 17.6), P(12.6, 11.0), P(10.0, 4.6), near(face, P(9.0, -1.0))], (2.0, 1.5), 2.4, sway=BOB)
    limbs.append(horn)
    ear = shape(f"Flap{k}", face, [near(face, P(12.0, -5.0)), P(18.0, -4.0), P(24.0, -9.0), P(28.0, -20.0), P(30.6, -34.0), P(30.0, -48.0), P(25.0, -58.0), P(19.0, -55.0), P(17.6, -42.0), P(18.0, -28.0), P(16.6, -16.0), near(face, P(13.0, -10.0))], (2.0, 1.5), 2.8, sway=FLAP)
    limbs.append(ear)
    K.splay(ear, a, 5.0)
    neck = shape(f"Side{k}", core, [P(0.5, -52.0), P(9.0, -49.6), P(13.0, -50.0), P(15.0, -58.0), P(20.0, -66.0), P(21.0, -75.0), P(16.0, -83.0), P(0.5, -87.0)], (2.0, 1.6), 3.0)
    limbs.append(neck)
    leg = shape(f"Fore{k}", neck, [near(neck, P(20.0, -78.0)), P(18.0, -88.0), P(19.0, -96.0), P(17.6, -104.0), P(20.6, -110.0), P(11.0, -110.0), P(12.6, -103.0), P(12.0, -96.0), P(10.6, -90.0), near(neck, P(10.4, -84.4))], (2.0, 1.6), 2.8)
    limbs.append(leg)
    prisms += K.plates(face, (0.24,), (0.6, 1.8, 3.2)) + K.plates(ear, (0.24, 0.34, 0.44), (0.6, 2.0, 4.0)) + K.plates(leg, (0.14, 0.32), (0.6, 1.8, 3.4))
for k in range(N):
    for part in (f"Dome{k}", f"Prong{k}", f"Flap{k}", f"Side{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "LampNose{k}", "Flap{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the ears swing.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a short horn.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Dome{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a bigger voice.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "longer ears.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Nubian",
    "premise": "A tall goat with a Roman nose and ears that hang down past its chin. It is telling you about its day. If you walk off it will scream.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 18.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Capra hircus (Anglo-Nubian goat)", "kept": ["very long hanging ears", "a broad arched nose", "short horns"],
              "changed": ["the heart on its brow", "one goat made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 48.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 5.4, "speed_ease": 1.3, "feel": "Steps high. Stops to complain."},
}
