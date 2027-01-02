"""The Malinois: ready.

THE REAL ANIMAL (Canis familiaris, the Belgian Malinois): the short-haired herding dog of the country round Mechelen, which the French
call Malines. It is lighter and quicker than a German shepherd and does not really stop. It can run up a wall higher than a person,
and it is the dog that jumps out of aeroplanes with soldiers.

THE HYPERSEA'S: N = 2, one dog from in front, sitting very straight: two tall pointed ears, a pale brow and pale cheeks round a long
black muzzle, bright eyes, a pale chest and two straight pale forelegs between dark flanks.

PRISMS: 1 on each ear (2) + 2 on each cheek (4) + 2 on each flank (4) + 1 on each foreleg (2) + 1 sting = 13.
MOTION (science): one ear turns, then the other.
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
    crown = rib(f"Pad{k}", None, [P(0.3, 1.8), P(7.0, 1.4), P(13.0, -1.4), P(17.0, -8.0), P(19.4, -16.0), P(18.6, -23.0), P(15.0, -28.4), P(11.4, -32.6)], (2.0, 1.7), 2.4, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -2.4), P(0.8, -9.0), P(4.0, -12.0), P(8.0, -10.8), P(13.0, -11.6), P(13.0, -15.6), P(11.0, -19.0), P(10.6, -25.0), P(9.0, -31.0)], (1.6, 1.3), 2.4, sway=BOB)
    limbs += [crown, mask]
    membranes.append(K.web(crown, mask, 2, every=2.2))
    ear = shape(f"Horn{k}", crown, [near(crown, P(5.0, 1.8)), P(6.6, 9.0), P(11.4, 18.6), P(14.0, 21.6), P(18.0, 12.0), P(19.0, 3.0), near(crown, P(16.0, -6.0))], (2.0, 1.6), 2.4, sway=BOB)
    limbs.append(ear)
    limbs.append(ring(f"Lamp{k}", mask, 9.0, -13.8, 1.7, a, (2.0, 2.0), step=0.9))
    nose = shape(f"Nose{k}", core, [P(0.4, -31.6), P(3.4, -32.0), P(3.6, -34.6), P(1.6, -36.6), P(0.4, -36.8)], (1.8, 1.5), 1.4, sway=BOB)
    limbs.append(nose)
    jo = rib(f"Dome{k}", f"Pad{k}", [near(crown, P(11.6, -32.4)), P(9.6, -38.0), P(6.6, -43.0), P(0.5, -45.4)], (1.8, 1.5), 2.0, sway=BOB)
    limbs.append(jo)
    chest = shape(f"Neck{k}", core, [P(0.5, -50.4), P(8.0, -49.0), P(14.0, -44.0), P(18.0, -50.0), P(17.0, -60.0), P(11.0, -69.0), P(0.5, -73.0)], (2.0, 1.6), 2.6)
    limbs.append(chest)
    flank = rib(f"Side{k}", f"Neck{k}", [near(chest, P(17.4, -48.0)), P(24.0, -54.0), P(26.0, -64.0), P(30.0, -74.0), P(35.0, -84.0), P(35.0, -94.0), P(28.0, -99.6), P(18.0, -99.6)], (2.0, 1.7), 2.6)
    lap = rib(f"Rim{k}", f"Neck{k}", [near(chest, P(17.8, -52.0)), P(20.6, -57.0), P(22.0, -66.0), P(24.0, -76.0), P(26.0, -84.0), P(25.0, -90.0), P(21.0, -94.0), P(18.0, -95.4)], (1.6, 1.3), 2.6)
    limbs += [flank, lap]
    membranes.append(K.web(flank, lap, 2, every=2.6))
    leg = shape(f"Fore{k}", core, [P(4.4, -74.0), P(12.0, -71.0), P(12.6, -82.0), P(12.0, -91.0), P(16.6, -96.0), P(15.0, -100.0), P(5.0, -100.0), P(5.0, -88.0)], (2.0, 1.6), 2.4)
    limbs.append(leg)
    prisms += K.plates(ear, (0.86,), (0.6, 1.6, 3.2)) + K.plates(crown, (0.50, 0.66), (0.6, 1.6, 3.2)) + K.plates(flank, (0.40, 0.60), (0.6, 1.8, 3.6)) + K.plates(leg, (0.26,), (0.6, 1.6, 3.0))
for k in range(N):
    for part in (f"Horn{k}", f"Nose{k}", f"Neck{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}", "Nose{k}"]
FORMS = {
    "Time": K.form(limbs, N, "one ear turns, then the other.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a bark you can feel.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it is already there.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "ears wide.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Malinois",
    "premise": "A lean tall-eared dog with a black mask, sitting as still as it can manage. It is waiting for a word. Any word.",
    "role": "predator",
    "symmetry": N,
    "lead": 22.4,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Canis familiaris (Belgian Malinois)", "kept": ["tall pointed ears", "a black mask to the eyes", "pale cheeks and legs"],
              "changed": ["the heart on its brow", "one dog made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 74.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 0.6, "feel": "Flat out from standing, and round again before you have turned."},
}
