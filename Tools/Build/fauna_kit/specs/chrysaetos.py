"""The Chrysaetos: an eagle with its price tags still on.

THE REAL ANIMAL (Aquila chrysaetos, the golden eagle, in its first years): a young one wears a white patch in the middle of each wing and a white tail with a broad black band. The adults see the white and let it be. It is
a sign that says learner, and it fades over five years.

THE HYPERSEA'S: N = 2, one young bird seen from below, soaring: an all dark body, long broad dark wings pinched at the base, one white window in the middle of the rear of each, long spread fingers, and a white tail with a
broad black band at the end.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): one circle, higher; one circle, higher.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 96.0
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
    P = K.aloft(a, 9.0)
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(2.0, -2.6), P(4.0, -6.0), P(4.8, -11.0), P(5.0, -16.0), P(8.0, -22.0), P(9.4, -32.0), P(8.4, -43.0), P(5.8, -51.0), P(9.0, -60.0), P(11.6, -74.0), P(6.0, -77.4), P(0.6, -78.4)], (2.0, 1.7), 1.8, sway=BOB)
    limbs.append(head)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(7.4, -21.0)), P(16.0, -17.0), P(28.0, -14.0), P(41.0, -15.0), P(52.0, -19.0), P(61.0, -25.0)], (2.0, 1.7), 2.0)
    limbs.append(front)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(9.0, -38.0)), P(16.0, -42.0), P(27.0, -47.0), P(38.0, -46.0), P(48.0, -42.0), P(56.0, -38.0)], (1.7, 1.3), 2.1)
    limbs.append(hem)
    limbs.append(shape(f"Dome{k}", hem, [near(hem, P(31.0, -36.0)), P(38.0, -33.0), P(46.0, -32.4), P(50.0, -35.0), P(49.0, -40.6), P(42.0, -43.6), P(33.0, -45.4)], (1.4, 1.1), 1.7))
    limbs.append(rib(f"Claw0{k}", front["name"], [near(front, P(55.0, -20.6)), P(62.0, -20.7), P(69.0, -22.0)], (2.0, 1.2), 1.8))
    limbs.append(rib(f"Claw1{k}", front["name"], [near(front, P(57.6, -22.6)), P(64.3, -24.7), P(71.0, -28.0)], (2.0, 1.2), 1.8))
    limbs.append(rib(f"Claw2{k}", front["name"], [near(front, P(60.0, -24.6)), P(65.0, -28.7), P(70.0, -34.0)], (2.0, 1.2), 1.8))
    limbs.append(rib(f"Claw3{k}", hem["name"], [near(hem, P(54.0, -39.0)), P(60.0, -38.699999999999996), P(66.0, -39.6)], (2.0, 1.2), 1.8))
    tail_ = shape(f"Hind{k}", core, [P(0.6, -52.6), P(5.0, -52.6), P(7.6, -58.0), P(9.0, -64.6), P(4.6, -66.4), P(0.6, -66.8)], (1.6, 1.3), 1.8)
    limbs.append(tail_)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(tail_, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=2.6)
for k in range(N):
    for part in (f"Dome{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "one circle, higher; one circle, higher.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a hare, on the far hill.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, on a crag.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "both white windows, open.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Chrysaetos",
    "premise": "A young eagle, all dark, with a white window in each wing and a white tail dipped in black. The white means learner. Give it room.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Aquila chrysaetos (golden eagle, juvenile)", "kept": ["one white window in the middle of each dark wing", "a white tail with a broad black band", "long spread fingers"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 80.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 0.55, "feel": "Round, and up. Round, and up."},
}
