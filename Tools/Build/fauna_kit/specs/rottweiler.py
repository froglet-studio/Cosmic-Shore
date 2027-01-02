"""The Rottweiler: wide.

THE REAL ANIMAL (Canis familiaris, the Rottweiler): the butchers' dog of the market town of Rottweil. It drove the cattle in, pulled the
cart of meat out, and carried the day's money home in a purse tied round its neck, where nobody was going to ask for it. When the
railways took over the cattle there was, at one count, a single one left in the town.

THE HYPERSEA'S: N = 2, one dog from in front, standing: a broad black head with small folded ears hanging either side, a pale spot over
each eye, pale cheeks along a short wide muzzle, two pale triangles on a deep black chest, and pale lower legs set well apart.

PRISMS: 1 on each ear (2) + 1 on each cheek (2) + 3 down each shoulder (6) + 1 on each foot (2) + 1 sting = 13.
MOTION (science): it leans on you.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 92.0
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
    crown = rib(f"Pad{k}", None, [P(0.3, 1.8), P(9.0, 1.6), P(17.0, -0.6), P(21.6, -7.0), P(22.0, -16.0), P(20.0, -25.0)], (2.0, 1.7), 2.4, sway=BOB)
    under = rib(f"Mask{k}", None, [P(0.4, -1.0), P(8.4, -1.2), P(15.4, -3.2), P(19.0, -8.6), P(19.4, -16.0), P(17.6, -24.0)], (1.6, 1.3), 2.4, sway=BOB)
    limbs += [crown, under]
    membranes.append(K.web(crown, under, 2, every=2.4))
    ear = shape(f"Horn{k}", crown, [near(crown, P(17.4, -0.8)), P(23.0, 1.0), P(28.6, -3.6), P(30.0, -11.0), P(27.0, -18.6), P(24.0, -13.0), near(crown, P(21.8, -8.0))], (2.0, 1.6), 2.4, sway=BOB)
    limbs.append(ear)
    limbs.append(shape(f"Bead{k}", under, [near(under, P(11.0, -2.0)), P(12.0, -6.0), P(9.6, -8.4), P(6.4, -8.0), P(5.4, -5.0), near(under, P(7.4, -1.2))], (2.0, 1.6), 1.5, sway=BOB))
    limbs.append(ring(f"Lamp{k}", under, 10.6, -12.6, 1.8, a, (2.2, 2.2), step=0.9))
    cheek = shape(f"Cheek{k}", crown, [near(crown, P(20.4, -23.6)), P(20.0, -30.0), P(15.6, -37.0), P(8.0, -41.0), P(0.6, -41.6), P(0.6, -37.0), P(6.0, -34.6), P(10.4, -29.0), P(10.0, -21.6), P(14.6, -19.6), near(under, P(18.4, -21.0))], (2.0, 1.6), 2.4, sway=BOB)
    limbs.append(cheek)
    nose = shape(f"Nose{k}", core, [P(0.4, -21.0), P(4.0, -21.4), P(5.0, -24.6), P(2.4, -27.0), P(0.4, -27.2)], (2.0, 1.6), 1.5, sway=BOB)
    limbs.append(nose)
    out = rib(f"Side{k}", core["name"], [P(0.5, -44.6), P(14.0, -42.6), P(25.0, -43.6), P(33.0, -50.0), P(35.0, -60.0), P(32.0, -71.0), P(29.0, -79.0)], (2.0, 1.7), 2.8)
    inn = rib(f"Rim{k}", core["name"], [P(0.5, -47.4), P(13.4, -45.6), P(23.6, -46.6), P(30.0, -52.0), P(31.6, -60.0), P(29.0, -70.0), P(26.0, -78.0)], (1.6, 1.3), 2.8)
    limbs += [out, inn]
    membranes.append(K.web(out, inn, 2, every=2.6))
    chest = shape(f"Neck{k}", inn, [near(inn, P(20.0, -46.4)), P(20.6, -54.0), P(18.6, -61.0), P(12.0, -65.0), P(6.4, -62.0), P(8.0, -55.0), near(inn, P(16.0, -45.9))], (2.0, 1.6), 2.2)
    limbs.append(chest)
    leg = shape(f"Fore{k}", out, [near(out, P(30.0, -77.0)), P(30.0, -88.0), P(33.0, -96.0), P(30.0, -99.0), P(18.0, -99.0), P(16.0, -95.0), P(19.0, -88.0), P(18.0, -79.0), near(out, P(28.0, -78.6))], (2.0, 1.6), 2.4)
    limbs.append(leg)
    belly = rib(f"Mid{k}", core["name"], [P(0.5, -80.0), P(8.0, -81.0), P(14.0, -84.0), P(17.0, -90.0)], (1.8, 1.5), 2.6)
    limbs.append(belly)
    prisms += K.plates(ear, (0.56,), (0.6, 1.6, 3.0)) + K.plates(cheek, (0.16,), (0.6, 1.6, 3.2)) + K.plates(out, (0.46, 0.62, 0.78), (0.6, 1.8, 3.6)) + K.plates(leg, (0.24,), (0.6, 1.6, 3.0))
for k in range(N):
    for part in (f"Horn{k}", f"Bead{k}", f"Cheek{k}", f"Nose{k}", f"Neck{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Bead{k}", "Nose{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it leans on you.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "one low woof.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it does not move.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "shoulders out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Rottweiler",
    "premise": "A wide black dog with a pale spot over each eye, so that it always seems to be considering you. It would like to lean on your leg.",
    "role": "predator",
    "symmetry": N,
    "lead": 15.0,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Canis familiaris (Rottweiler)", "kept": ["a pale spot over each eye", "small folded ears", "pale cheeks, chest marks and feet"],
              "changed": ["the heart on its brow", "one dog made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 58.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 0.9, "feel": "Slow to start and very hard to stop."},
}
