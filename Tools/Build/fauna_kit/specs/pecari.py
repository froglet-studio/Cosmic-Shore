"""The Pecari: not a pig, and it will tell you.

THE REAL ANIMAL (Pecari tajacu, the collared peccary or javelina): it looks like a pig, but its line and the pigs' parted some forty million
years ago. A herd stands side by side and nose to tail and rubs scent on each other so that everybody smells of everybody. It eats
prickly pears, spines and all.

THE HYPERSEA'S: N = 2, one peccary from in front: a big bristly wedge of a head with a crest of spikes, small round ears, small eyes, a flat
round snout with two nostrils, a pale collar right round its shoulders, a dark barrel body with a bristling edge, and thin legs on
little hooves.

PRISMS: 1 on each ear (2) + 2 on each side of the collar (4) + 2 on each flank (4) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): it clacks its teeth.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 88.0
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
    face = rib(f"Pad{k}", None, [P(0.4, 2.0), P(1.0, 9.0), P(3.0, 2.6), P(6.0, 9.0), P(7.4, 2.0), P(11.4, 7.0), P(12.0, 0.0), P(16.0, -3.0), P(17.0, -11.0), P(13.0, -20.0), P(9.6, -27.0)], (1.8, 1.5), 2.4, sway=BOB)
    inner = rib(f"Mask{k}", None, [P(0.4, -1.6), P(1.4, -2.0), P(3.6, -2.4), P(6.0, -2.8), P(8.0, -3.4), P(10.0, -4.4), P(11.6, -6.0), P(12.8, -8.0), P(13.0, -12.0), P(10.6, -19.0), P(7.6, -26.0)], (1.6, 1.3), 2.4, sway=BOB)
    limbs += [face, inner]
    membranes.append(K.web(face, inner, 2, every=1.8))
    ear = shape(f"Horn{k}", face, [near(face, P(12.4, 0.0)), P(16.0, 6.0), P(21.0, 7.6), P(23.0, 2.6), P(21.0, -3.0), near(face, P(16.2, -4.0))], (2.0, 1.6), 1.9, sway=BOB)
    limbs.append(ear)
    limbs.append(ring(f"Lamp{k}", inner, 8.6, -11.0, 1.4, a, (2.0, 2.0), step=0.7))
    snout = shape(f"Dome{k}", core, [P(0.4, -23.0), P(5.0, -23.4), P(8.6, -26.4), P(8.8, -31.0), P(5.4, -34.4), P(0.4, -35.0)], (2.2, 1.8), 1.8, sway=BOB)
    limbs.append(snout)
    limbs.append(ring(f"LampNose{k}", snout, 3.6, -28.8, 1.1, a, (1.6, 1.6), step=0.7))
    col = rib(f"Neck{k}", f"Pad{k}", [near(face, P(17.0, -11.4)), P(24.0, -17.0), P(28.0, -27.0), P(26.0, -38.0), P(17.0, -46.0), P(0.5, -49.0)], (2.0, 1.7), 2.6)
    col2 = rib(f"Beak{k}", f"Pad{k}", [near(face, P(15.4, -15.0)), P(20.0, -20.0), P(22.4, -28.0), P(20.4, -36.0), P(13.0, -41.6), P(0.5, -43.6)], (1.6, 1.3), 2.6)
    limbs += [col, col2]
    membranes.append(K.web(col, col2, 2, every=2.2))
    out = [near(col, P(26.6, -22.0)), P(33.0, -25.0), P(32.0, -28.0), P(38.0, -34.0), P(35.6, -37.0), P(40.0, -45.0), P(36.6, -47.0), P(39.0, -56.0), P(34.6, -57.0), P(34.0, -66.0), P(28.0, -66.0), P(18.0, -70.0), P(0.5, -71.0)]
    inr = [near(col, P(27.6, -25.6)), P(30.0, -29.0), P(30.4, -32.0), P(32.0, -36.0), P(32.6, -40.0), P(33.0, -46.0), P(33.0, -50.0), P(32.0, -55.0), P(30.6, -58.6), P(28.0, -62.0), P(25.0, -64.0), P(17.0, -66.6), P(0.5, -67.6)]
    side = rib(f"Side{k}", f"Neck{k}", out, (1.8, 1.5), 2.6)
    inn = rib(f"Rim{k}", f"Neck{k}", inr, (1.6, 1.3), 2.6)
    limbs += [side, inn]
    membranes.append(K.web(side, inn, 2, every=2.0))
    leg = shape(f"Fore{k}", core, [P(12.0, -70.6), P(20.0, -70.0), P(18.0, -79.0), P(18.6, -86.0), P(20.0, -90.0), P(12.6, -90.0), P(14.0, -86.0), P(13.6, -79.0)], (1.8, 1.5), 2.0)
    limbs.append(leg)
    prisms += K.plates(ear, (0.86,), (0.5, 1.4, 2.6)) + K.plates(col, (0.34, 0.58), (0.6, 1.6, 3.2)) + K.plates(side, (0.34, 0.56), (0.6, 1.8, 3.4)) + K.plates(leg, (0.30,), (0.5, 1.4, 2.8))
for k in range(N):
    for part in (f"Horn{k}", f"Dome{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "LampNose{k}", "Dome{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it clacks its teeth.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "the crest goes up.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "shoulder to shoulder.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "every bristle out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Pecari",
    "premise": "A bristling barrel with a pale collar and a flat round nose. It is not a pig. It has had this conversation before.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 16.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pecari tajacu (collared peccary)", "kept": ["a pale collar round its shoulders", "a crest of bristles", "a flat round snout"],
              "changed": ["the heart on its brow", "one peccary made of two mirrored halves"], "vessel": "Rhino"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 58.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 0.5, "feel": "Short legs, quick turns, no interest in going round."},
}
