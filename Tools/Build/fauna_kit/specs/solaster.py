"""The Solaster: a sun star, nine arms, and it eats other stars.

THE REAL ANIMAL (Solaster dawsoni, the morning sun star): most starfish have five arms and eat mussels. This one has eight to fifteen, and what it eats is starfish. It climbs on the back of one and settles there. A starfish that is touched by it, and has seen it before, runs, which for a starfish is saying something.
THE HYPERSEA'S: N = 9. Nine broad arms that run into one another at the middle, each narrowing to a point, and every point turned up the same way as it feels ahead.

PRISMS: 1 on each edge of each arm (18) + 1 sting = 19.
MOTION (science): one arm feels ahead, then the next.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 9, 66.0
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -44.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

FEEL = {"dir": [0, 0, 1], "amp": 7.0, "waves": 0.4, "pow": 1.6}
for k, a in enumerate(K.angles(N)):
    d = math.pi / N
    sw = dict(FEEL, phase=k * 2 * math.pi / 3)
    P = lambda r, off, z, a=a: K.polar(r, a + off, z)
    one = rib(f"Arm{k}", None, [P(1.8, 0.5 * d, -1.7), P(16.0, 1.0 * d, -2.0), P(31.0, 1.0 * d, -3.0), P(46.0, 0.56 * d, -4.0), P(62.0, 0.34 * d, -5.0), P(76.0, 0.34 * d, -4.0), P(86.0, 0.56 * d, -1.8)], (3.0, 1.6), 8.0, sway=sw)          # one edge of a broad arm
    two = rib(f"Hem{k}", None, [P(1.8, -0.5 * d, -1.7), P(16.0, -1.0 * d, -2.0), P(31.0, -1.0 * d, -3.0), P(46.0, -0.56 * d, -4.0), P(62.0, -0.22 * d, -5.0), P(76.0, 0.06 * d, -4.0), P(86.0, 0.50 * d, -1.8)], (3.0, 1.6), 8.0, sway=sw)          # the other
    limbs += [one, two]
    prisms += K.plates(one, (0.50,), (0.5, 1.8, 5.0)) + K.plates(two, (0.50,), (0.5, 1.8, 5.0))
    membranes.append(K.web(one, two, 2))
    e = K.along(one, 0.25)[0]
    r0, z0 = K.rz(e)
    limbs.append(rib(f"Lip{k}", f"Arm{k}", [e, P(r0 + 2.4, 0.0, z0), P(r0, -0.96 * d, z0)], (2.2, 2.2), 7.0))          # the edge of the middle
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Hem{k}", "Lip{k}"]
FORMS = {
    "Time": K.form(limbs, N, "one arm feels ahead, then the next.", grow=[("stream", "Arm{k}", 0.95, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "it has eaten a hundred stars and remembers each.", grow=[("blade", "Arm{k}", 0.9, (1.0, 0.0, -0.3), 6.0)], thorns=["Arm{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it has settled on the back of another.", grow=[("prop", "Arm{k}", 0.5, (1.0, 0.0, -0.2), 3.0)]),
    "Space": K.form(limbs, N, "they have seen it before. They run.", grow=[("thread", "Arm{k}", 0.95, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Solaster",
    "premise": "Nine arms, and it eats other stars.",
    "role": "predator",
    "symmetry": N,
    "lead": 18.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Morning sun star (Solaster dawsoni)", "kept": ["nine broad arms running into one another at the middle", "each narrowing to a point turned up at the end"],
              "changed": ["it faces the way it is going", "a sting behind the middle"], "vessel": "no hull is a star"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 20.0, "attack": "lunge", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "One arm feels ahead, then the next."},
}
