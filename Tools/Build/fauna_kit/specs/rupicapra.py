"""The Rupicapra: it goes down what you would not go up.

THE REAL ANIMAL (Rupicapra rupicapra, the chamois): of the Alps and the Carpathians. It can run at fifty kilometres an hour over
broken rock and jump two metres straight up, on hooves that spread and have a soft rubbery sole. Both sexes carry horns: thin, black,
straight up, and then hooked back at the very tip. Climbers in trouble used to tell each other to find where the chamois goes.

THE HYPERSEA'S: N = 2, one chamois from in front: two thin horns straight up, each with a hook at the end, tall narrow ears beside
them, a white face with a broad dark band from each horn through the eye to the nose, a dark coat with a pale throat, thin legs.

PRISMS: 1 on each ear (2) + 4 down each side (8) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): it lands with all four feet together.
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
    blaze = shape(f"Pad{k}", core, [P(0.4, 2.0), P(5.0, 1.4), P(7.6, -2.0), P(6.4, -9.0), P(4.6, -18.0), P(4.6, -25.0), P(0.4, -26.0)], (2.0, 1.6), 2.2, sway=BOB)
    limbs.append(blaze)
    horn = shape(f"Horn{k}", blaze, [near(blaze, P(3.0, 1.8)), P(3.4, 12.0), P(4.6, 21.0), P(8.6, 26.4), P(13.0, 25.0), P(14.0, 19.6), P(11.0, 22.0), P(8.4, 20.0), P(7.0, 11.0), near(blaze, P(6.0, 0.6))], (2.0, 1.6), 2.0, sway=BOB)
    limbs.append(horn)
    ear = shape(f"Flap{k}", blaze, [near(blaze, P(7.4, -2.0)), P(13.0, 2.0), P(20.0, 10.0), P(24.6, 13.0), P(24.0, 5.0), P(18.0, -4.0), near(blaze, P(7.0, -5.0))], (2.0, 1.6), 2.2, sway=BOB)
    limbs.append(ear)
    cheek = shape(f"Cheek{k}", core, [P(16.6, -8.0), P(18.0, -14.0), P(15.0, -23.0), P(10.0, -31.0), P(7.6, -30.0), P(9.6, -23.0), P(12.6, -15.0)], (2.0, 1.6), 2.0, sway=BOB)
    limbs.append(cheek)
    eye_ = shape(f"Bead{k}", blaze, [near(blaze, P(6.6, -7.6)), P(9.6, -6.8), P(13.0, -8.6), P(13.0, -12.0), P(9.6, -13.6), near(blaze, P(5.6, -13.0))], (2.2, 1.8), 1.5, sway=BOB)
    limbs.append(eye_)
    limbs.append(ring(f"Lamp{k}", eye_, 9.8, -10.2, 1.4, a, (1.8, 1.8), step=0.8))
    nose = shape(f"Dome{k}", core, [P(0.4, -28.4), P(5.0, -28.4), P(7.0, -33.0), P(5.0, -37.0), P(0.4, -38.0)], (2.2, 1.8), 1.8, sway=BOB)
    limbs.append(nose)
    throat = shape(f"Neck{k}", core, [P(0.5, -41.0), P(5.0, -41.0), P(7.6, -46.0), P(6.0, -54.0), P(0.5, -58.0)], (2.0, 1.6), 2.2)
    limbs.append(throat)
    out = rib(f"Side{k}", core["name"], [P(0.5, -38.8), P(10.0, -37.6), P(14.0, -45.0), P(20.0, -54.0), P(24.0, -64.0), P(22.0, -75.0), P(14.0, -81.0), P(0.5, -83.0)], (2.0, 1.7), 2.8)
    inn = rib(f"Rim{k}", core["name"], [P(0.5, -38.8), P(9.0, -40.6), P(11.4, -47.0), P(16.6, -55.0), P(20.0, -64.0), P(18.6, -72.4), P(12.0, -77.6), P(0.5, -79.6)], (1.6, 1.3), 2.8)
    limbs += [out, inn]
    membranes.append(K.web(out, inn, 2, every=2.6))
    leg = shape(f"Fore{k}", out, [near(out, P(18.0, -78.0)), P(16.0, -88.0), P(14.0, -98.0), P(17.0, -108.0), P(9.0, -108.0), P(9.6, -98.0), P(8.6, -88.0), near(out, P(8.0, -81.8))], (2.0, 1.6), 2.6)
    limbs.append(leg)
    prisms += K.plates(ear, (0.80,), (0.6, 1.6, 3.2)) + K.plates(out, (0.34, 0.46, 0.58, 0.70), (0.6, 1.8, 3.6)) + K.plates(leg, (0.36,), (0.6, 1.6, 3.2))
for k in range(N):
    for part in (f"Pad{k}", f"Horn{k}", f"Flap{k}", f"Bead{k}", f"Cheek{k}", f"Dome{k}", f"Neck{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Bead{k}", "Lamp{k}", "Dome{k}", "Horn{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it lands with all four feet together.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a sharp whistle.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a winter coat.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "longer horns.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Rupicapra",
    "premise": "A mountain goat-antelope with two black hooks on its head and a striped face. It is standing on something the size of a coin. It is quite comfortable.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 27.4,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Rupicapra rupicapra (chamois)", "kept": ["thin upright horns hooked at the tip", "a dark band through each eye", "a pale throat"],
              "changed": ["the heart on its brow", "one chamois made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 68.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 7.4, "speed_ease": 0.5, "feel": "Leaps, lands dead still, leaps again."},
}
