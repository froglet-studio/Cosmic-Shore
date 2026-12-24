"""Grasshopper: the springing grazer (the swarming "Locust" of the substrate cells is another creature), a long ringed tube, two narrow fore-vanes, two great pleated fans and a pair of levers folded to spring.

THE REAL ANIMAL (Schistocerca): a blunt upright face, a saddle over the shoulders, straight leathery forewings held out in front of a hindwing that opens like
a paper fan, and hind levers with a swollen thigh, a sharp knee standing out past the body and a thin thorned shin.
THE HYPERSEA'S: N = 2, seen from above, in flight.

PRISMS: 2 on each fore-vane (4) + 1 on each fan (2) + 1 on each lever (2) + 1 sting = 9.
MOTION (science): fore-vanes and fans clatter a quarter beat apart; the levers hang still, ready.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 44.0
BEAT = {"dir": [0, 1, 0], "amp": 4.4, "waves": 0.25, "pow": 1.3}
LATE = dict(BEAT, phase=math.pi * 0.5)
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -30.0], [0, 0, -LONG]], girth=(1.4, 0.7), design="core", step=3.2)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 5.0], [0, 0, -LONG - 9.0]], girth=(0.6, 0.12), design="spar", step=2.8)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.10, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(1.0, -2.4), P(3.6, -3.4), P(4.2, -0.4), P(3.2, 2.6), P(0.3, 4.0)], girth=(0.8, 0.5), design="rib", section=2, step=1.8)
    feeler = K.grown(f"Feeler{k}", f"Face{k}", [K.along(face, 0.80)[0], P(5.0, 6.6), P(9.0, 8.6), P(14.0, 8.8)], girth=(0.7, 0.3), design="spar", section=2, step=2.2, sway={"dir": "radial", "amp": 0.8, "waves": 0.5})
    saddle = K.grown(f"Saddle{k}", "Core", [P(0.6, -3.6), P(4.4, -4.6), P(4.8, -9.0), P(3.0, -14.6), P(0.4, -17.0)], girth=(0.8, 0.5), design="rib", section=2, step=2.2)
    rings = [P(0.6, -16.0)]
    for j in range(6):                                                                           # the tube's rings, each one swelling past the next
        w = 3.8 - 0.34 * j
        rings += [P(w, -18.0 - 4.4 * j), P(w - 0.7, -21.4 - 4.4 * j)]
    side = K.grown(f"Side{k}", "Core", rings + [P(0.4, -LONG)], girth=(0.7, 0.4), design="rib", section=2, step=2.4)
    limbs += [face, feeler, saddle, side]
    vane = K.grown(f"Vane{k}", "Core", [P(0.6, -6.6), U(12.0, -4.6), U(28.0, -5.0), U(43.0, -10.0)], girth=(1.1, 0.4), design="rib", section=2, step=3.2, sway=BEAT)
    hem = K.grown(f"Hem{k}", "Core", [P(0.6, -9.6), U(12.0, -10.4), U(28.0, -12.4), U(39.0, -14.0), U(43.0, -10.6)], girth=(0.5, 0.3), design="rib", section=2, step=3.4, sway=BEAT)
    limbs += [vane, hem]
    membranes.append(K.web(vane, hem, 3))
    pleats = ((40.0, -20.0), (40.0, -28.0), (36.0, -35.6), (29.0, -41.0), (20.0, -43.6), (11.0, -43.0))
    for j, (r, z) in enumerate(pleats):
        root = P(0.6, -12.4 - 0.8 * j)
        limbs.append(K.grown(f"Pleat{k}_{j}", "Core", [root, U(0.4 * r, -13.0 + 0.34 * (z + 12.4)), U(r, z)], girth=(0.9 if j == 0 else 0.45, 0.25), design="rib", section=2, step=4.0, sway=LATE))
        if j:
            membranes.append(K.web(f"Pleat{k}_{j - 1}", f"Pleat{k}_{j}", 2))
    prisms += K.plates(vane, (0.42, 0.76), (0.5, 1.8, 4.4)) + K.plates(K.find(limbs, f"Pleat{k}_0"), (0.62,), (0.5, 1.8, 4.0))
    thigh = K.grown(f"Lever{k}", "Core", [P(0.6, -17.0), P(6.0, -24.0), P(10.4, -36.0), P(14.0, -51.0)], girth=(1.8, 0.6), design="rib", section=2, step=2.8)
    calf = K.grown(f"Swell{k}", f"Lever{k}", [K.along(thigh, 0.14)[0], P(8.4, -26.0), P(13.4, -38.0), P(14.0, -50.4)], girth=(0.8, 0.5), design="rib", section=2, step=2.8)
    shin = K.grown(f"Shin{k}", f"Lever{k}", [K.along(thigh, 1.0)[0], P(18.4, -47.0), P(24.4, -55.0), P(30.0, -62.6)], girth=(1.0, 0.25), design="spar", section=2, step=2.6)
    limbs += [thigh, calf, shin]
    membranes.append(K.web(thigh, calf, 3))
    prisms += K.plates(thigh, (0.62,), (0.5, 1.6, 4.0))
membranes += [K.web("Face0", "Face1", 4), K.web("Saddle0", "Saddle1", 4), K.web("Side0", "Side1", 3)]
prisms.append(K.sting(tail, -LONG - 8.6, 5.0))
PLEATS = [f"Pleat{{k}}_{j}" for j in range(1, 6)]
FORMS = {
    "Time": K.form(limbs, N, "the kick, and the air after it.", grow=[("stream", "Vane{k}", 0.97, (0.5, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "a dry field, one spark.", grow=[("blade", "Shin{k}", 0.6, (1.0, 0.0, 0.2), 6.0)], thorns=["Vane{k}"], bare=["Hem{k}", "Side{k}", "Saddle{k}", "Swell{k}"] + PLEATS),
    "Mass": K.form(limbs, N, "fed, and too heavy for the wind.", grow=[("prop", "Saddle{k}", 0.4, (1.0, 0.0, 0.6), 7.0)]),
    "Space": K.form(limbs, N, "the cloud before the crops.", grow=[("thread", "Feeler{k}", 0.97, (1.0, 0.0, 0.2), 26.0)]),
}
SPEC = {
    "species": "Grasshopper",
    "premise": "A swarming grazer grown round its crystal: a long tube, narrow fore-vanes over broad many-veined fans, "
               "and two folded V-levers ready to spring. It is for the dread and wonder of a cloud that eats the sky.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 9.0,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Schistocerca (desert locust)", "kept": ["the long tube", "narrow forewings over fanned hindwings",
                                                              "the folded hind lever", "the clattering beat"],
              "changed": ["two identical faces: the lever appears twice, opposite", "the tube ends in a sting"],
              "vessel": "no hull is a grasshopper"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 28.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.0,
                   "motion": {"kind": "pulse", "period": 1.2, "kick": 2.0, "glide": 0.7, "glide_turn": 10.0},
                   "feel": "It springs: a hard kick off the levers, then a clattering glide. Turn in the glide."},
}
