"""The Antilocapra: still running from something that is not there any more.

THE REAL ANIMAL (Antilocapra americana, the pronghorn): the fastest animal of the Americas, near ninety kilometres an hour, and it can keep up half of that for longer than anything
on land. Nothing alive there can come close. The cheetahs that taught it are thirteen thousand years dead. It sheds the sheath of its
horns every year, which no other horned animal does.

THE HYPERSEA'S: N = 2, one buck from in front: two flat black horns with one short prong forward and tips hooked in, pointed ears, a pale face with a dark mask
down the nose, two white bands across a dark throat, a pale chest and long thin legs.

PRISMS: 1 on each ear (2) + 3 on each flank (6) + 2 on each leg (4) + 1 sting = 13.
MOTION (science): it is already over there.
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
    brow = shape(f"Pad{k}", core, [P(0.4, 2.2), P(3.6, 1.8), P(2.6, -6.0), P(1.6, -14.0), P(0.4, -18.0)], (1.9, 1.5), 1.8, sway=BOB)
    limbs.append(brow)
    cheek = rib(f"Mask{k}", None, [P(0.6, 2.6), P(7.4, 1.8), P(11.0, -3.0), P(11.0, -10.0), P(8.4, -17.0), P(6.4, -24.0), P(5.6, -30.0), P(0.5, -31.6)], (2.0, 1.6), 1.9, sway=BOB)
    inside = rib(f"Dome{k}", f"Mask{k}", [near(cheek, P(6.6, 2.0)), P(5.2, -3.0), P(4.2, -8.4), P(7.6, -8.0), P(8.6, -10.0), P(5.4, -11.4), P(3.6, -12.4), P(2.6, -17.0), P(1.0, -21.4), P(1.0, -24.0), P(3.4, -24.4), P(3.0, -28.0), P(0.5, -29.6)], (1.4, 1.2), 1.9, sway=BOB)
    limbs += [cheek, inside]
    membranes.append(K.web(cheek, inside, 2, every=1.4))
    limbs.append(ring(f"Lamp{k}", inside, 6.4, -9.6, 1.2, a, (1.8, 1.8), step=0.6))
    antler = shape(f"Horn{k}", cheek, [near(cheek, P(3.4, 2.4)), P(4.4, 9.4), P(2.4, 13.6), P(5.6, 12.4), P(8.6, 16.4), P(6.0, 21.0), P(11.0, 19.6), P(12.0, 14.6), P(9.8, 9.0), near(cheek, P(7.2, 1.8))], (1.9, 1.5), 1.8, sway=BOB)
    limbs.append(antler)
    ear = shape(f"Neck{k}", cheek, [near(cheek, P(9.4, -0.4)), P(15.0, 2.0), P(22.0, 4.0), P(26.4, 2.0), P(23.0, -4.0), P(16.4, -7.6), near(cheek, P(11.0, -6.0))], (1.9, 1.5), 1.8, sway=BOB)
    limbs.append(ear)
    band = shape(f"Nose{k}", core, [P(0.5, -36.4), P(5.0, -35.0), P(9.0, -31.0), P(10.4, -35.0), P(6.0, -40.0), P(0.5, -42.0)], (1.7, 1.4), 1.8, sway=BOB)
    limbs.append(band)
    band2 = shape(f"NoseB{k}", core, [P(0.5, -47.0), P(6.0, -45.0), P(11.4, -40.6), P(13.6, -44.6), P(7.6, -50.4), P(0.5, -53.0)], (1.7, 1.4), 1.8, sway=BOB)
    limbs.append(band2)
    side = rib(f"Side{k}", core["name"], [P(0.5, -58.0), P(6.0, -55.0), P(12.0, -51.0), P(17.0, -50.0), P(21.0, -55.0), P(22.6, -62.0), P(19.6, -70.0), P(10.0, -74.0), P(0.5, -75.0)], (2.0, 1.7), 2.4)
    inn = rib(f"Rim{k}", core["name"], [P(0.5, -58.0), P(0.8, -60.0), P(0.8, -63.0), P(0.8, -66.0), P(0.8, -69.0), P(0.8, -72.0), P(0.5, -74.6)], (1.4, 1.2), 2.4)
    limbs += [side, inn]
    membranes.append(K.web(side, inn, 2, every=2.0))
    leg = shape(f"Fore{k}", side, [near(side, P(18.6, -71.0)), P(14.6, -81.0), P(12.8, -92.0), P(13.4, -102.0), P(11.0, -106.0), P(8.0, -102.0), P(8.4, -91.0), P(8.6, -81.0), near(side, P(9.0, -74.2))], (1.8, 1.4), 2.2)
    limbs.append(leg)
    prisms += K.plates(ear, (0.68,), (0.5, 1.4, 2.6)) + K.plates(side, (0.40, 0.54, 0.68), (0.6, 1.6, 3.0)) + K.plates(leg, (0.18, 0.34), (0.5, 1.4, 2.6))
for k in range(N):
    for part in (f"Pad{k}", f"Horn{k}", f"Neck{k}", f"Nose{k}", f"NoseB{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}", "Neck{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it is already over there.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "one hook, sideways.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it watches you from four miles off.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "rump hair up.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Antilocapra",
    "premise": "A very fast antelope that is not an antelope. The thing it is running from has been gone for thirteen thousand years. It has not been told. It would rather be sure.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 22.8,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Antilocapra americana (pronghorn)", "kept": ["horns with one prong forward", "two white bands across the throat", "a dark mask down the nose"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 98.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 0.25, "feel": "Flat out, and then faster."},
}
