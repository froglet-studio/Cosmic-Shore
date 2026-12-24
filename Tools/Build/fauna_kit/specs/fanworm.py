"""The Fan Worm: a wheel of feathers that is gone into its tube when anything moves.

THE REAL ANIMAL (Sabellidae, the feather dusters): a worm in a tube it built, with a crown of feathered rays held open in the current to catch and to breathe.
A shadow, and the crown is down the tube faster than the eye follows.
THE HYPERSEA'S: N = 6, a flower seen from ahead and a trumpet seen from the side. Eighteen feathered rays round the crystal, a collar, and a ringed tube that carries
every prism. It is not rooted; it drags its house along.

PRISMS: 2 on each of six staves of the tube (12) + 1 sting = 13.
MOTION (science): the crown opens and folds; the tube hardly bends.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 6
BEND = {"dir": [0, 1, 0], "amp": 4.0, "waves": 0.4, "pow": 1.5}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -24.0], [0, 0, -50.0], [0, 0, -76.0]], girth=(1.4, 0.8), design="core", step=4.0, sway=BEND)
tail = K.grown("Tail", "Core", [[0, 0, -76.0], [0, 0, -84.0], [0, 0, -92.0]], girth=(0.6, 0.15), design="whip", step=4.0, sway=BEND)
tails = [tail]
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    for j in range(3):                                                                     # the crown: three feathered rays a side
        b = a + (j - 1) * math.pi / 9
        fold = {"dir": [round(-v, 6) for v in K.polar(1.0, b, 0.0)], "amp": 5.0, "waves": 0.1, "pow": 1.6}
        limbs.append(K.grown(f"Ray{k}{j}", None, [K.polar(1.4, b, -2.2), K.polar(8.0, b, 1.0), K.polar(18.0, b, 7.0), K.polar(27.0, b, 11.0), K.polar(31.0, b, 10.0)], girth=(0.9, 0.3), design="spar", section=2, step=7.0, sway=fold,
                             barbs={"count": 4, "length": [2.6, 4.4], "angle": 55.0, "sides": 2, "from": 0.35, "to": 0.96, "flutter": 0.0}))
    collar = K.grown(f"Collar{k}", None, [P(1.2, -2.4), P(6.4, -4.6), P(10.6, -9.0), P(8.8, -14.0), P(6.4, -17.0)], girth=(0.8, 0.5), design="rib", section=2, step=2.8)
    waist = [(0.8, -18.0)] + [q for j in range(6) for q in ((6.8 - 0.35 * j, -21.0 - 9.0 * j), (5.0 - 0.3 * j, -25.6 - 9.0 * j))] + [(0.8, -75.0)]
    stave = K.grown(f"Stave{k}", "Core", [P(*q) for q in waist], girth=(0.8, 0.5), design="rib", section=2, step=4.6, sway=BEND)
    limbs += [collar, stave]
    prisms += K.plates(stave, (0.32, 0.64), (0.6, 3.0, 5.0))
for k in range(N):
    membranes += [K.web(f"Collar{k}", f"Collar{(k + 1) % N}", 2), K.web(f"Stave{k}", f"Stave{(k + 1) % N}", 4)]
prisms.append(K.sting(tail, -91.6, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "a current through the crown: ribbons off its rays.", grow=[("stream", "Ray{k}1", 0.97, (1.0, 0.2, -1.0), 38.0)], bare=["Ray{k}0", "Ray{k}2"]),
    "Charge": K.form(limbs, N, "a feather with an edge.", grow=[("blade", "Collar{k}", 0.5, (1.0, 0.0, -0.8), 26.0)], bare=["Ray{k}0", "Ray{k}1", "Ray{k}2", "Collar{k}"]),
    "Mass": K.form(limbs, N, "a house of stone: buttresses down the tube.", grow=[("prop", "Stave{k}", 0.5, (1.0, 0.0, -0.7), 16.0)]),
    "Space": K.form(limbs, N, "a wider net.", grow=[("thread", "Ray{k}1", 0.97, (1.0, 0.2, -0.2), 40.0)]),
}


SPEC = {
    "species": "FanWorm",
    "premise": "A wheel of feathers round the crystal and a ringed tube to hide them in. It opens slowly and shuts all at once.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 12.6,
    "sway_hz": 0.35,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sabellidae (the feather duster worms)", "kept": ["a crown of feathered rays", "a ringed tube", "the crown folds"],
              "changed": ["it carries its tube with it", "a sting at the tube's end"], "vessel": "no hull is a fan worm"},
    "spindles": [core] + limbs + tails,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 19.0, "mouth_reach": 50.0, "attack": "whip", "turn_rate": 3.4, "speed_ease": 0.7, "feel": "A slow drift behind an enormous open flower."},
}
