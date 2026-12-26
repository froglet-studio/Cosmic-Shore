"""The RatKing: five rats in a ring, tails knotted at the heart.

THE REAL ANIMAL (Rattus rattus and Rattus norvegicus): a rat king is a ring of rats tied together by the tails, and museums in Germany, France, Estonia and New Zealand keep some. People said it brought the plague, or that the oldest rat sat on the middle of the others and was fed. Most are thought to be made by people, or by a very cold winter and a very small nest. Nobody has ever watched one happen. Rats, for the record, will let a trapped friend out before they will eat the chocolate, and then share it.
THE HYPERSEA'S: N = 5. Five rats running away from each other in five directions and getting nowhere: long tails plaited in a knot round the heart, teardrop bodies, round ears, whiskers, small quick feet.

PRISMS: 3 down the back of each (15) + 1 sting = 16.
MOTION (science): pull. Pull. Whose tail is this?
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 5, 124.0
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -94.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

WALK = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.2, "pow": 1.4}
WAG = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.4, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    knot = ((1.8, -4.4, -1.6), (8.0, -3.9, 2.0), (14.0, -3.1, 2.6), (13.4, -2.1, -1.0), (10.0, -1.2, -6.0), (13.0, -0.65, -8.6), (20.0, -0.22, -9.0), (27.0, 0.0, -8.4))
    cord = rib(f"Wake{k}", None, [K.polar(r, a + q, z) for r, q, z in knot], (1.5, 1.5), 4.4)          # a tail: over one, under the next, and out
    root = K.along(cord, 0.985)[0]
    top = rib(f"Fore{k}", f"Wake{k}", [root, P(32.0, -4.6), P(41.0, -3.2), P(52.0, -4.6), P(62.0, -6.6), P(69.0, -5.6), P(77.0, -9.4), P(85.0, -15.0)], (2.4, 1.6), 5.0)          # a rump, a round back, a head, a sharp nose
    limbs += [cord, top]
    prisms += K.plates(top, (0.24, 0.44, 0.62), (0.5, 1.9, 4.6))
    pair = []
    for i, up in enumerate((1.0, -1.0)):
        side = rib(f"Flank{k}_{i}", f"Wake{k}", [root, V(31.0, 8.0 * up, -10.6), V(39.0, 12.6 * up, -12.0), V(49.0, 11.0 * up, -12.0), V(58.0, 7.0 * up, -11.6), V(66.0, 7.4 * up, -11.0), V(75.0, 4.6 * up, -13.0), K.along(top, 0.985)[0]], (2.0, 1.8), 5.0)          # the teardrop, seen from above
        pair.append(side)
        ear = K.along(side, 0.68)[0]
        limbs.append(rib(f"Mask{k}_{i}", f"Flank{k}_{i}", [ear] + [V(62.5 - 4.8 * math.cos(q * 2 * math.pi / 6 + 0.9), (10.6 + 4.8 * math.sin(q * 2 * math.pi / 6 + 0.9)) * up, -6.6) for q in range(6)], (1.8, 1.8), 4.6))          # a round ear
        limbs.append(rib(f"Barb{k}_{i}", f"Fore{k}", [K.along(top, 0.95)[0], V(84.0, 7.0 * up, -14.0), V(82.0, 15.0 * up, -13.0)], (1.4, 0.5), 7.0))          # a whisker
        s = 3.0 * up
        for w, t, r, z in (("Prop", 0.60, 66.0, -26.0), ("Stride", 0.22, 40.0, -27.0)):
            limbs.append(rib(f"{w}{k}_{i}", f"Flank{k}_{i}", [K.along(side, t)[0], V(r - 1.0, 15.0 * up, -19.0), V(r + s + 5.0, 16.0 * up, z)], (3.0, 1.6), 6.0, sway=WALK))          # a quick small foot
    limbs += pair
    membranes.append(K.web(pair[0], pair[1], 2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = [f"{w}{{k}}_{i}" for w in ("Mask", "Barb", "Prop", "Stride") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "five ways at once.", grow=[("stream", "Prop{k}_0", 0.6, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "small quick feet.", grow=[("blade", "Stride{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Prop{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a full belly each.", grow=[("prop", "Flank{k}_0", 0.3, (1.0, 0.0, -0.2), 6.0)]),
    "Space": K.form(limbs, N, "which way? this way.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "RatKing",
    "premise": "Five rats in a ring, tails knotted at the heart.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "A rat king: black and brown rats (Rattus)", "kept": ["five rats in a ring, running outward in five directions", "long tails plaited in a knot round the heart", "teardrop bodies, round ears, whiskers, small quick feet"],
              "changed": ["the heart is in the knot", "a sting below the knot"], "vessel": "no hull is a ring of five"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Pull. Pull. Whose tail is this?"},
}
