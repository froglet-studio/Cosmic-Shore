"""The StickInsect: a twig as long as six, with a joint at every knot, two feelers laid out in front and six limbs as thin as itself.

THE REAL ANIMAL (Carausius morosus): it rocks from side to side as it walks, as a twig would in a breath of wind.
THE HYPERSEA'S: N = 2, seen from above.

PRISMS: 4 down the twig a side, + 1 sting = 9.
MOTION (science): a slow rocking step, all of it swaying together.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 62.0
FORE = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -42.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

ROCK = {"dir": [1, 0, 0], "amp": 2.4, "waves": 0.3, "pow": 1.4}
FEEL = {"dir": [1, 0, 0], "amp": 3.0, "waves": 0.6, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 4.0], [0, 0, -LONG - 8.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

KNOTS = [(1.9, -4.0, -13.0), (1.8, -13.6, -28.0), (2.0, -28.6, -34.0), (2.1, -34.6, -40.4), (2.1, -41.0, -46.8), (1.9, -47.4, -53.0), (1.6, -53.6, -58.4), (1.2, -59.0, -63.0)]
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Face{k}", None, [P(0.3, -1.8), P(0.3, 4.6), P(1.4, 4.2), P(2.0, 1.8), P(1.8, -1.0), P(1.3, -3.2), P(0.4, -3.6)], (1.1, 0.9), 1.3)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.56)[0]] + [P(*q) for q in loop(2.0, 2.0, 0.6, 0.7, 6)], (1.2, 1.2), 0.8)
    feel = rib(f"Feel{k}", f"Face{k}", [K.along(face, 0.48)[0], P(3.0, 8.0), P(5.4, 12.4), P(8.6, 16.6)], (0.9, 0.4), 1.8, sway=FEEL)
    limbs += [face, lamp, feel]
    knots = []
    for j, (r, z0, z1) in enumerate(KNOTS):          # one length of twig, thick at both ends
        knots.append(rib(f"Knot{k}_{j}", "Core", [P(0.4, z0), P(r * 0.8, z0), P(r, z0 - 0.9), P(r * 0.80, (z0 + z1) / 2), P(r, z1 + 0.9), P(r * 0.8, z1), P(0.4, z1)], (1.2, 1.0), 1.7, sway=ROCK))
    limbs += knots
    limbs += K.leg(f"Fore{k}", knots[0], 0.24, [(8.0, 1.0), (13.0, 7.0), (20.0, 12.6)], a, wide=0.7, sway=FORE)
    limbs += K.leg(f"Mid{k}", knots[1], 0.20, [(10.4, -12.0), (19.0, -10.4), (26.0, -17.6)], a, wide=0.7, sway=HIND)
    limbs += K.leg(f"Hind{k}", knots[2], 0.20, [(9.0, -33.0), (17.4, -38.0), (23.6, -49.0)], a, wide=0.7, sway=FORE)
    thorn = rib(f"Thorn{k}", f"Knot{k}_7", [K.along(knots[7], 0.80)[0], P(1.0, -64.6), P(0.6, -66.0), P(0.5, -63.6)], (0.9, 0.7), 1.5, sway=ROCK)
    limbs.append(thorn)
    prisms += [p for j in (1, 3, 5) for p in K.plates(knots[j], (0.50,), (0.5, 1.2, 3.4))] + K.plates(knots[0], (0.50,), (0.5, 1.2, 3.0))
membranes += [K.web(f"Knot0_{j}", f"Knot1_{j}", 2) for j in range(8)] + [K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 8.6, 5.0))
K.stout_all(["Hind#", "Mid#", "Fore#"], limbs, membranes, N, (1.6, 1.2), every=5.0)          # wide enough to see in the game
SKIN = ["Face{k}", "Lamp{k}", "Feel{k}", "Thorn{k}"] + [f"Knot{{k}}_{j}" for j in range(8)]
FORMS = {
    "Time": K.form(limbs, N, "one step an hour, unless you blink.", grow=[("stream", "Knot{k}_6", 0.5, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "not every twig is content to be picked up.", grow=[("blade", "Knot{k}_3", 0.5, (1.0, 0.0, -0.3), 7.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a hundred eggs dropped through the leaves like seeds.", grow=[("prop", "Knot{k}_3", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "you have been looking at it for some time.", grow=[("thread", "Feel{k}", 0.6, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "StickInsect",
    "premise": "A twig with a joint at every knot, two feelers laid out in front and six limbs as thin as itself.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 17.0,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Laboratory stick insect (Carausius morosus)", "kept": ["the long jointed twig of a body", "limbs as thin as twigs", "the rocking walk"],
              "changed": ["no up: two faces the same", "a sting where the twig ends"], "vessel": "no hull hides"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 8.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 2.0, "speed_ease": 1.4, "feel": "It rocks, it steps, it stops. Nothing happens for so long that something passes underneath."},
}
