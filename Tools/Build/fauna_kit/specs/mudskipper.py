"""The Mudskipper: a fish that walks on its elbows, with two eyes on top like a pair of lamps.

THE REAL ANIMAL (Periophthalmus): it spends more of its life out of the water than in. It rows itself over mud on two jointed fins and blinks by pulling its eyes in.
THE HYPERSEA'S: N = 2, seen from above. Fat head, big eyes, bent arms with fans for hands, and a fish's tail.

PRISMS: 4 down the flank a side (8) + 1 on each arm (2) + 1 sting = 11.
MOTION (science): both arms swing together, then a rest, as on crutches; the tail flicks between.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 66.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -22.0], [0, 0, -44.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

ROW = {"dir": [0, 0, 1], "amp": 7.0, "waves": 0.2, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 17.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 14.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 12.4), P(9.4, 12.0), P(12.0, 17.0), P(10.4, 23.0), P(5.6, 26.4), P(0.3, 27.2)], (2.2, 1.9), 1.7)          # a blunt fat head
    lip = rib(f"Lip{k}", f"Face{k}", [K.along(face, 0.62)[0], P(7.4, 21.0), P(3.6, 22.8), P(0.3, 23.2)], (1.8, 1.6), 1.6)          # the wide mouth
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.50)[0]] + [P(*q) for q in loop(12.6, 24.4, 4.4, 4.4, 14)], (2.0, 2.0), 1.4)          # an eye that stands clear of the head
    iris = rib(f"Iris{k}", f"Lamp{k}", [K.along(lamp, 0.55)[0]] + [P(*q) for q in loop(12.6, 24.4, 1.9, 1.9, 8)], (1.6, 1.6), 1.1)
    side = rib(f"Side{k}", None, [P(1.8, 12.4), P(9.6, 8.0), P(11.0, 0.0), P(9.6, -14.0), P(6.8, -30.0), P(3.8, -44.0), P(2.0, -50.6)], (2.1, 1.8), 1.8)
    limbs += [face, lip, lamp, iris, side]
    for j in range(6):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (4.0, -3.0, -10.0, -18.0, -27.0, -37.0)[j] - S, 0.85, (1.3, 1.3), 2.6))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -9.0, -LONG + 1.0, step=3.0))
    arm = rib(f"Reach{k}", f"Side{k}", [K.along(side, 0.22)[0], P(18.0, -4.0), P(25.0, -5.0), P(29.0, 1.0)], (5.2, 4.4), 1.7, sway=ROW)          # out, and bent at the elbow
    limbs.append(arm)
    rays = []
    for j, (r, z) in enumerate(((25.0, 15.0), (30.4, 16.6), (35.6, 14.6), (39.4, 9.6), (40.6, 3.4))):          # the hand is a fan
        rays.append(rib(f"Ray{k}_{j}", f"Reach{k}", [K.along(arm, 0.98)[0], P((29.0 + r) / 2, (1.0 + z) / 2 + 0.8), P(r, z)], (1.8, 0.9), 1.9, sway=ROW))
    limbs += rays
    membranes += [K.web(f"Ray{k}_{j}", f"Ray{k}_{j + 1}", 2) for j in range(4)]
    sail = [rib(f"Sail{k}_{j}", f"Side{k}", [K.along(side, 0.46 + 0.06 * j)[0], P(15.0 - 1.4 * j, -17.0 - 5.0 * j), P(19.0 - 3.0 * j, -25.0 - 5.0 * j)], (1.5, 0.8), 1.9) for j in range(3)]          # the fin it flags with
    limbs += sail
    membranes += [K.web(f"Sail{k}_{j}", f"Sail{k}_{j + 1}", 2) for j in range(2)]
    fan = [rib(f"Fan{k}_{j}", "Core", [[0, 0, -LONG + 2.0 - 0.4 * j], P(1.6 + 3.0 * j, -58.0 + 0.4 * j), P((1.4, 6.6, 10.6)[j], (-72.0, -70.0, -64.6)[j])], (1.7, 0.8), 1.9, sway=SWING) for j in range(3)]
    limbs += fan
    membranes += [K.web(f"Fan{k}_{j}", f"Fan{k}_{j + 1}", 2) for j in range(2)]
    prisms += K.plates(side, (0.34, 0.50, 0.66, 0.82), (0.5, 1.8, 4.0)) + K.plates(arm, (0.55,), (0.5, 1.6, 3.4))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 16.6, 5.0))
SKIN = ["Ridge{k}", "Iris{k}", "Lip{k}"] + [f"Hoop{{k}}_{j}" for j in range(6)] + [f"Sail{{k}}_{j}" for j in range(3)] + [f"Fan{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "here, here, here. It does not do the parts between.", grow=[("stream", "Side{k}", 0.7, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "it has its sail up and means it.", grow=[("blade", "Side{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Lip{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a bigger puddle was needed.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the eyes are up here. The fish is somewhere under them.", grow=[("thread", "Fan{k}_1", 0.7, (1.0, 0.0, 0.3), 16.0)]),
}


SPEC = {
    "species": "Mudskipper",
    "premise": "A fish, on its elbows, looking at you from two places.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 17.0,
    "sway_hz": 1.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Mudskipper (Periophthalmus)", "kept": ["eyes that stand clear of the head", "fins with an elbow, used as arms", "a fat blunt head", "a small sail and a fish's tail"],
              "changed": ["no up: two faces the same", "a sting it does not have in life"], "vessel": "no hull walks"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Row, rest, row. Look at everything."},
}
