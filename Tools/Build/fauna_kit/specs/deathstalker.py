"""The Deathstalker: a scorpion from above. Two great pincers held wide, eight legs, a tail of beads and its needle.

THE REAL ANIMAL (Leiurus quinquestriatus): long slim pincers, a plated body, four pairs of legs, a tail of five beads that ends in a
bulb and a needle. It waits in the sand with the pincers open.
THE HYPERSEA'S: N = 2. A tail curled over the top would need a top, so it lies straight behind on the axis, as it does when a scorpion
runs, and the needle is the sting every creature here carries. (The Scorpion colony is a Kaiju of a hundred crystals; this is the
one-crystal animal.)

PRISMS: 1 on each pincer arm (2) + 1 on each of three legs a side (6) + 4 on the plates + 5 beads + 1 sting = 18.
MOTION (science): pincers open and close slowly; the legs step in alternating pairs; the tail sways as one.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
STEP = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.25, "pow": 1.4}

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -22.0], [0, 0, -33.0]], girth=(1.5, 0.8), design="core", step=3.6)
tail = K.grown("Tail", "Core", [[0, 0, -33.0], [0, 0, -44.0], [0, 0, -55.0], [0, 0, -66.0]], girth=(1.3, 0.3), design="core", step=3.6, sway={"dir": [1, 0, 0], "amp": 2.6, "waves": 0.5})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - 8.0)          # the light rides ahead, between the open pincers
    L = lambda r, z, a=a: K.lifted(r, a, z - 8.0, K.arch(r, 32.0, 11.0, 15.0))
    C = lambda r, z, a=a: K.lifted(r, a, z - 8.0, -14.0 * (r / 26.0) ** 1.5)          # the pincers, held off the legs' side
    plate = K.grown(f"Plate{k}", "Core", [P(0.8, 5.0), P(5.4, 1.4), P(7.2, -8.0), P(6.6, -17.0), P(3.6, -23.5), P(1.0, -26.0)], girth=(0.6, 0.35), design="rib", section=2, step=2.6)
    spine = K.keel(k, a, "Core", [(0.8, -3.0), (5.4, -6.6), (7.2, -16.0), (6.6, -25.0), (3.6, -31.5), (1.0, -34.0)], 0.5)
    arm = K.grown(f"Arm{k}", "Core", [C(1.2, 0.6), C(10.0, 0.8), C(18.0, 0.2), C(21.0, 5.0)], girth=(1.0, 0.8), design="spar", sway={"dir": "radial", "amp": 1.6, "waves": 0.3})
    palm = C(21.0, 5.0)
    close = {"dir": "radial", "amp": 2.0, "waves": 0.35, "pow": 1.2}
    fixed = K.grown(f"Fixed{k}", f"Arm{k}", [palm, C(27.0, 7.0), C(31.0, 12.6), C(30.0, 19.0), C(25.0, 21.8)], girth=(1.1, 0.15), design="spar", section=2, step=2.4, sway=close)
    moved = K.grown(f"Moved{k}", f"Arm{k}", [palm, C(17.0, 8.0), C(14.6, 13.0), C(16.0, 18.0), C(20.0, 20.6)], girth=(0.9, 0.15), design="spar", section=2, step=2.4, sway=dict(close, amp=1.2, phase=math.pi),
                    barbs={"count": 6, "length": [1.0, 0.7], "angle": 80.0, "sides": 1, "dir": K.polar(1.0, a, 0.0), "flutter": 0.0})
    heel = K.grown(f"Heel{k}", f"Arm{k}", [palm, C(22.4, 7.6), C(22.6, 9.6)], girth=(0.4, 0.2), design="vein")
    limbs += [plate, spine, arm, fixed, moved, heel]
    membranes += [K.web(fixed, heel, 4), K.web(heel, moved, 4)]
    for j, (z0, knee, foot) in enumerate((((-4.0), (13.0, -1.5), (28.0, -5.0)), ((-8.0), (15.0, -8.5), (33.0, -17.0)), ((-12.5), (15.0, -16.0), (32.0, -29.0)), ((-17.0), (13.0, -23.0), (27.0, -41.0)))):
        leg = K.grown(f"Limb{k}{j}", "Core", [L(0.8, z0), L(7.4, z0 + 0.8), L(*knee), L((knee[0] + foot[0]) / 2 + 1.5, (knee[1] + foot[1]) / 2 + 0.6), L(*foot)], girth=(0.75, 0.15), design="spar", section=2, step=3.2,
                      sway=dict(STEP, phase=math.pi * (j + k)))
        limbs.append(leg)
        if j < 3:
            prisms += K.plates(leg, (0.5,), (0.5, 1.2, 3.4))
    prisms += K.plates(plate, (0.5, 0.8), (0.6, 2.2, 5.0)) + K.plates(arm, (0.55,), (0.6, 1.6, 4.0))
    bead = K.grown(f"Bulb{k}", "Tail", [P(0.4, -54.5), P(3.0, -56.5), P(3.2, -59.5), P(0.5, -63.0)], girth=(0.4, 0.2), design="rib", step=1.8)
    limbs.append(bead)
membranes += [K.web("Keel0", "Plate0", 4), K.web("Plate0", "Keel1", 4), K.web("Keel1", "Plate1", 4), K.web("Plate1", "Keel0", 4), K.web("Bulb0", "Bulb1", 4)]
prisms += K.plates(tail, (0.07, 0.25, 0.43, 0.61, 0.79), (2.4, 2.4, 4.4))
needle = K.grown("Needle", "Tail", [[0, 0, -66.0], [0, 0, -69.0], [0, 0, -73.0]], girth=(0.4, 0.15), design="whip", sway={"dir": [1, 0, 0], "amp": 2.6, "waves": 0.2})
prisms.append(K.sting(needle, -72.0, 6.5))

K.stout_all(["Arm#", "Limb#"], limbs, membranes, N, (2.0, 1.3), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "the sand runner: ribbons off its hind legs.",
                  grow=[("stream", "Limb{k}3", 0.95, (0.9, -0.3, -0.8), 32.0)]),
    "Charge": K.form(limbs, N, "the needle awake: a great spur on each claw.",
                    grow=[("blade", "Fixed{k}", 0.35, (0.8, -0.2, -0.9), 40.0, -4.0)], thorns=["Limb{k}1", "Limb{k}2"]),
    "Mass": K.form(limbs, N, "the old one under the stone: legs locked, feet spread wide.",
                  grow=[("prop", "Limb{k}1", 0.9, (1.0, 0.0, -0.3), 30.0)], struts=[("Limb{k}0", 0.55, "Limb{k}1", 0.55), ("Limb{k}1", 0.55, "Limb{k}2", 0.55), ("Limb{k}2", 0.55, "Limb{k}3", 0.55)]),
    "Space": K.form(limbs, N, "the shed skin: threads lift off its feet.",
                   grow=[("thread", "Limb{k}1", 0.95, (0.5, 0.0, -1.0), 36.0), ("thread", "Limb{k}3", 0.95, (0.7, -0.2, 0.8), 30.0)]),
}


SPEC = {
    "species": "Deathstalker",
    "premise": "A scorpion seen from above: two great pincers held wide open, eight legs, a tail of beads and the needle at the end of "
               "it. It is for respect.",
    "role": "predator",
    "symmetry": N,
    "lead": 14.0,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Leiurus quinquestriatus (the deathstalker scorpion)", "kept": ["pincers held wide", "eight legs", "a tail of five beads, a bulb and a needle"],
              "changed": ["the tail lies straight, because there is no top to curl over"], "vessel": "no hull is a scorpion"},
    "spindles": [core] + [tail] + limbs + [needle],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 38.0, "attack": "whip", "turn_rate": 6.0, "feel": "Slow to arrive, quick to close. The pincers reach well ahead of the light."},
}
