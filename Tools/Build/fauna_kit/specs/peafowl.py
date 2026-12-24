"""The Peafowl: a small neat bird towing a wheel of eyes.

THE REAL ANIMAL (Pavo): a small head with a fan of a crest, a slim neck, a plump body with short round wings, and a train many times its own
length, which opens into a wheel with an eye on every feather.
THE HYPERSEA'S: N = 2, seen from above, the wheel always half open. Each eye is a ring round a health prism, so to count its health count its eyes.

PRISMS: 1 in the eye of each of 5 feathers a side (10) + 3 down the core + 1 on each wing (2) + 1 sting = 16.
MOTION (science): a shiver runs through the wheel from the middle outward; the wings only trim.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG, RAYS = 2, 40.0, 5
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.3, 0.65, 1.0)], girth=(1.8, 1.0), design="core", step=3.2)
pith = K.grown("Pith", "Core", [[0, 0, -LONG], [0, 0, -LONG - 42.0], [0, 0, -LONG - 86.0]], girth=(1.0, 0.2), design="spar", step=4.4)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    U = lambda r, z, h=0.16, a=a: K.lifted(r, a, z, h * r)
    side = K.grown(f"Side{k}", None, [P(1.0, -2.6), P(3.0, -9.0), P(3.6, -14.0), P(9.4, -20.0), P(10.6, -28.0), P(6.6, -36.0), P(2.0, -LONG)], girth=(0.8, 0.5), design="rib", section=2, step=3.2)
    keel = K.grown(f"Keel{k}", None, [Q(1.0, -2.6), Q(2.6, -10.0), Q(6.4, -20.0), Q(7.0, -28.0), Q(1.6, -LONG)], girth=(0.6, 0.3), design="rib", section=2, step=4.0)
    brow = K.grown(f"Brow{k}", None, [P(1.2, -2.6), P(5.4, -3.6), P(4.6, 1.6), P(1.6, 6.0), P(0.3, 13.0)], girth=(0.8, 0.4), design="rib", section=2, step=2.4)
    limbs += [side, keel, brow]
    for j in range(2):                                                                           # the crest: thin stalks with a bead at the end
        at = K.along(brow, 0.28 + 0.14 * j)[0]
        limbs.append(K.grown(f"Crest{k}_{j}", f"Brow{k}", [at, P(9.0 - 2.0 * j, 1.0 + 3.4 * j), P(13.2 - 3.0 * j, 2.6 + 5.0 * j), P(14.6 - 3.0 * j, 1.8 + 5.4 * j), P(14.0 - 3.0 * j, 4.2 + 5.4 * j)], girth=(0.4, 0.5), design="spar", section=2, step=2.6))
    fore = K.grown(f"Sail{k}", f"Side{k}", [K.along(side, 0.40)[0], U(17.0, -13.0), U(27.0, -15.0), U(33.0, -23.0)], girth=(1.4, 0.4), design="spar", section=2, step=3.2, sway={"dir": [0, 1, 0], "amp": 3.0, "waves": 0.2})
    hind = K.grown(f"Hem{k}", f"Side{k}", [K.along(side, 0.66)[0], U(16.0, -29.0), U(25.0, -30.0), U(32.0, -25.0)], girth=(0.7, 0.3), design="spar", section=2, step=4.0, sway={"dir": [0, 1, 0], "amp": 3.0, "waves": 0.2, "phase": -0.4})
    limbs += [fore, hind]
    membranes.append(K.web(fore, hind, 2))
    prisms += K.plates(fore, (0.55,), (0.6, 2.4, 5.0))
    rays = []
    for j in range(RAYS):                                                                        # the wheel
        turn = math.radians(9.0 + 18.5 * j)
        long = 72.0 - 1.6 * j * j
        sn, cs = math.sin(turn), math.cos(turn)
        R = lambda s, off=0.0, sn=sn, cs=cs, long=long: P(0.7 + s * long * sn + off * cs, -LONG + 0.4 - s * long * cs + off * sn)
        shiver = {"dir": [0, 1, 0], "amp": 2.6, "waves": 0.5, "phase": -0.5 * j}
        ray = K.grown(f"Ray{k}_{j}", "Core", [R(0.0), R(0.5), R(1.03)], girth=(1.0, 0.6), design="spar", section=2, step=7.5, sway=shiver)
        rays.append(ray)
        limbs.append(K.grown(f"Ring{k}_{j}", f"Ray{k}_{j}", [K.along(ray, 0.815)[0], R(0.90, 6.2), R(1.00, 7.4), R(1.10, 5.0), R(1.15, 0.0), R(1.10, -5.0), R(1.00, -7.4), R(0.90, -6.2), R(0.845, -0.8)],
                             girth=(0.8, 0.8), design="rib", section=2, step=4.6, sway=shiver))     # its eye: one loop
        prisms += K.plates(ray, (0.97,), (0.8, 4.6, 6.8))
    limbs += rays
    membranes += [K.web(rays[j], rays[j + 1], 2) for j in range(RAYS - 1)]
membranes += [K.web("Side0", "Keel0", 2), K.web("Keel0", "Side1", 2), K.web("Side1", "Keel1", 2), K.web("Keel1", "Side0", 2), K.web("Brow0", "Brow1", 2)]
prisms += K.plates(core, (0.34, 0.58, 0.82), (0.7, 3.4, 5.0))
prisms.append(K.sting(pith, -LONG - 85.6, 6.0))
EYES = [f"Ring{{k}}_{j}" for j in range(RAYS)]
RIBS = [f"Ray{{k}}_{j}" for j in range(RAYS)]
FORMS = {
    "Time": K.form(limbs, N, "the wheel closing: ribbons off the last feathers.", grow=[("stream", "Ray{k}_4", 0.9, (1.0, 0.0, -0.6), 40.0)]),
    "Charge": K.form(limbs, N, "every eye open.", grow=[("blade", "Side{k}", 0.52, (1.0, 0.2, 0.5), 24.0)], thorns=["Sail{k}"], bare=["Hem{k}", "Keel{k}", "Crest{k}_0", "Crest{k}_1"] + EYES + RIBS),
    "Mass": K.form(limbs, N, "the old cock: the wheel braced and heavy.", grow=[("prop", "Side{k}", 0.7, (1.0, 0.0, -0.6), 11.0)], bare=["Crest{k}_0", "Crest{k}_1", "Hem{k}", "Keel{k}"] + EYES + RIBS),
    "Space": K.form(limbs, N, "a wheel for the whole sky.", grow=[("thread", "Sail{k}", 0.96, (1.0, 0.0, 0.4), 42.0)]),
}
SPEC = {
    "species": "Peafowl",
    "premise": "A small neat bird towing a wheel of eyes. It knows exactly how much room it takes up.",
    "role": "omnivore", "symmetry": N, "lead": 14.0, "sway_hz": 0.6, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Pavo (the peafowl)", "kept": ["an eye on every feather of the train", "the beaded crest", "a small body and short round wings"],
              "changed": ["the wheel is always half open"], "vessel": "no hull tows a wheel"},
    "spindles": [core] + limbs + [pith], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 4.0, "feel": "Turn slowly. Let them look."},
}
