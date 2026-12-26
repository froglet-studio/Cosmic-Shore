"""The Shieldbug: a flat shield of a body with a pointed corner at each shoulder, a big triangle set down the middle of its back, crossed clear tips behind it, six legs and two jointed feelers.

THE REAL ANIMAL (Acanthosoma haemorrhoidale): green in summer, bronze by autumn, and it smells of what you did to it.
THE HYPERSEA'S: N = 2, seen from above. The Ladybird is a dome and the Beetle is a case; this is a coat of arms.

PRISMS: 4 on the shield's edge a side, + 1 sting = 9.
MOTION (science): six legs in threes, an even walk, and the feelers tapping in turn.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 36.0
FORE = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -24.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 15.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 8.5
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(2.0, 6.8), P(3.8, 7.6), P(3.0, 10.4), P(0.3, 11.8)], (1.5, 1.2), 1.3)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.28)[0]] + [P(*q) for q in loop(4.3, 7.8, 0.9, 1.0, 7)], (1.5, 1.4), 0.8)
    feel = rib(f"Feeler{k}", f"Cap{k}", [K.along(cap, 0.55)[0], P(5.6, 12.6), P(9.6, 16.0), P(14.4, 17.4), P(19.0, 16.0)], (0.7, 0.5), 2.0, sway=FORE)
    collar = rib(f"Yoke{k}", None, [P(2.0, 6.8), P(6.4, 4.6), P(11.0, 0.0), P(17.4, -2.4), P(13.4, -7.4), P(7.0, -8.6), P(0.5, -8.6)], (1.8, 1.3), 1.9)
    side = rib(f"Coat{k}", f"Yoke{k}", [K.along(collar, 0.62)[0], P(14.6, -12.0), P(14.8, -20.0), P(12.6, -29.0), P(8.4, -36.0), P(3.6, -39.6), P(0.4, -41.4)], (1.7, 1.0), 2.2)
    wedge = rib(f"Wedge{k}", "Core", [P(0.5, -9.4), P(7.4, -9.6), P(6.0, -15.0), P(3.6, -22.0), P(1.4, -28.0), P(0.3, -30.0)], (1.7, 1.3), 1.9)
    seam = rib(f"Seam{k}", "Core", [P(0.4, -27.2), P(4.6, -27.8), P(9.4, -27.0), P(12.8, -24.4)], (1.1, 0.8), 2.0)
    veil = rib(f"Veil{k}", "Core", [P(0.4, -27.4 + 0.0), P(3.6, -31.4), P(6.6, -33.0), P(5.4, -36.6), P(0.5, -38.6)], (0.8, 0.7), 1.9)
    limbs += [cap, lamp, feel, collar, side, wedge, seam, veil]
    for j in range(5):          # a banded edge, showing past the coat
        s = 0.30 + 0.12 * j
        q = K.rz(K.along(side, s)[0])
        limbs.append(rib(f"Band{k}_{j}", f"Coat{k}", [K.along(side, s)[0], K.polar(q[0] + 1.9, a, q[1] - 0.6), K.along(side, s + 0.05)[0]], (0.9, 0.9), 1.2))
    limbs += K.leg(f"Fore{k}", collar, 0.36, [(17.0, 3.0), (21.6, 5.0), (24.8, 8.0)], a, wide=1.0, sway=FORE)
    limbs += K.leg(f"Mid{k}", side, 0.10, [(21.0, -11.0), (27.0, -10.0), (31.4, -13.0)], a, wide=1.0, sway=HIND)
    limbs += K.leg(f"Rear{k}", side, 0.30, [(21.0, -25.0), (26.4, -33.0), (28.6, -41.0)], a, wide=1.0, sway=FORE)
    prisms += K.plates(collar, (0.47,), (0.5, 1.6, 3.4)) + K.plates(side, (0.16, 0.42, 0.68), (0.5, 1.6, 3.4))
membranes += [K.web("Coat0", "Coat1", 3), K.web("Wedge0", "Wedge1", 3), K.web("Yoke0", "Yoke1", 2)]
prisms.append(K.sting(tail, -LONG - 14.6, 5.0))
SKIN = ["Lamp{k}", "Veil{k}", "Fore{k}Hook", "Mid{k}Hook", "Rear{k}Hook"] + [f"Band{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "a coat of arms, walking off.", grow=[("stream", "Feeler{k}", 0.95, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "the smell arrives first.", grow=[("blade", "Coat{k}", 0.45, (1.0, 0.0, -0.3), 5.0)], thorns=["Yoke{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a shield with nobody behind it.", grow=[("prop", "Coat{k}", 0.45, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "a leaf that has thought about it.", grow=[("thread", "Feeler{k}", 0.95, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "Shieldbug",
    "premise": "A walking shield, green in summer and bronze by autumn. It would rather you did not pick it up. You will know why.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 11.0,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Hawthorn shield bug (Acanthosoma haemorrhoidale)", "kept": ["the shield outline with pointed shoulders", "the triangle down the back", "clear crossed tips", "jointed feelers"],
              "changed": ["no up: two faces the same", "a sting at the tail"], "vessel": "no hull is a shield"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 1.4, "feel": "Six feet, all in good order. It will not hurry and it does not have to."},
}
