"""The Barbatus: mostly beard.

THE REAL ANIMAL (Sus barbatus, the bearded pig of Borneo): long-legged, lean, and with a face half as long as its body and a thick yellowish
beard on both sides of it. When the forest trees all fruit together, which happens every few years, bearded pigs gather in hundreds
and walk for weeks along the same old paths, swimming the rivers, to where the fruit is.

THE HYPERSEA'S: N = 2, one pig from in front: small pointed ears, a long pale face narrowing to a flat round snout with two nostrils, a great
shaggy pale beard standing out from both cheeks, a lean body and long thin legs.

PRISMS: 1 on each ear (2) + 3 down each side of the beard (6) + 1 on each flank (2) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): it walks, for weeks.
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
    face = shape(f"Pad{k}", core, [P(0.4, 2.0), P(6.0, 1.6), P(10.0, -3.0), P(10.6, -10.0), P(7.4, -18.0), P(5.4, -28.0), P(5.0, -36.0), P(0.4, -37.4)], (2.2, 1.8), 2.2, sway=BOB)
    limbs.append(face)
    ear = shape(f"Horn{k}", face, [near(face, P(6.0, 1.6)), P(8.6, 6.4), P(13.6, 13.0), P(17.6, 7.0), P(16.4, 0.0), near(face, P(10.0, -3.4))], (2.0, 1.6), 1.9, sway=BOB)
    limbs.append(ear)
    limbs.append(ring(f"Lamp{k}", face, 6.8, -8.6, 1.3, a, (1.8, 1.8), step=0.7))
    snout = shape(f"Dome{k}", core, [P(0.4, -39.6), P(5.6, -39.4), P(9.0, -42.4), P(8.6, -47.0), P(5.0, -49.6), P(0.4, -50.0)], (2.2, 1.8), 1.8, sway=BOB)
    limbs.append(snout)
    limbs.append(ring(f"LampNose{k}", snout, 3.6, -44.4, 1.2, a, (1.6, 1.6), step=0.7))
    out = [near(face, P(10.6, -8.0)), P(17.0, -8.0), P(14.6, -11.4), P(22.0, -13.6), P(18.0, -16.6), P(25.6, -20.6), P(20.4, -23.0), P(27.0, -29.0), P(21.0, -30.0), P(25.6, -38.0), P(19.6, -36.6), P(20.0, -45.0), P(15.6, -40.0), P(13.0, -45.0), P(11.0, -38.0)]
    inr = [near(face, P(10.0, -13.0)), P(10.2, -17.0), P(9.6, -21.0), P(8.8, -26.0), P(8.2, -31.0), P(8.4, -35.0), P(10.4, -37.0)]
    beard = rib(f"Cheek{k}", f"Pad{k}", out, (1.8, 1.4), 2.4, sway=BOB)
    low = rib(f"Mask{k}", f"Pad{k}", inr, (1.6, 1.3), 2.2, sway=BOB)
    limbs += [beard, low]
    membranes.append(K.web(beard, low, 2, every=1.6))
    side = rib(f"Side{k}", f"Cheek{k}", [near(beard, P(21.4, -30.0)), P(28.0, -38.0), P(30.0, -48.0), P(28.0, -58.0), P(22.0, -66.0), P(12.0, -69.0), P(0.5, -70.0)], (2.0, 1.7), 2.6)
    inn = rib(f"Rim{k}", f"Cheek{k}", [near(beard, P(14.0, -43.0)), P(12.0, -49.0), P(7.0, -52.6), P(1.0, -53.0), P(0.8, -58.0), P(0.8, -63.0), P(0.5, -69.0)], (1.6, 1.3), 2.6)
    limbs += [side, inn]
    membranes.append(K.web(side, inn, 2, every=2.4))
    leg = shape(f"Fore{k}", core, [P(9.0, -70.6), P(18.0, -69.0), P(16.0, -80.0), P(15.0, -92.0), P(17.6, -99.0), P(9.6, -99.0), P(11.0, -92.0), P(11.4, -80.0)], (1.8, 1.5), 2.2)
    limbs.append(leg)
    prisms += K.plates(ear, (0.86,), (0.5, 1.4, 2.6)) + K.plates(beard, (0.30, 0.46, 0.60), (0.5, 1.4, 3.0)) + K.plates(side, (0.44,), (0.6, 1.8, 3.4)) + K.plates(leg, (0.32,), (0.5, 1.4, 2.8))
for k in range(N):
    for part in (f"Pad{k}", f"Horn{k}", f"Dome{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "LampNose{k}", "Cheek{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it walks, for weeks.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a grunt you feel in the ground.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "head down.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the beard stands out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Barbatus",
    "premise": "A tall thin pig behind a great deal of beard. It has been walking for three weeks towards some fruit, and can smell that it was right.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 20.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sus barbatus (Bornean bearded pig)", "kept": ["a great shaggy beard on both cheeks", "a very long face", "long thin legs"],
              "changed": ["the heart on its brow", "one pig made of two mirrored halves"], "vessel": "Rhino"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 58.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 0.7, "feel": "A long steady walk with a direction."},
}
