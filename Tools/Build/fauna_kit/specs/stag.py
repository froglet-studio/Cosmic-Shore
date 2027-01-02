"""The Stag: a red deer in full leap, wearing a crown wider than he is long.

THE REAL ANIMAL (Cervus elaphus): two great branching antlers, a long muzzle, a deep chest and narrow loins, four thin legs thrown out in the
leap, a short tail.
THE HYPERSEA'S: N = 2, drawn as the cave painters drew one: antlers, muzzle, body and all four legs in ONE plane. The crown is
exaggerated because it is the animal: each antler is one beam that sweeps out and forward, with five tines on its front edge.

PRISMS: 4 on each antler (8) + 2 on each side of the chest (4) + 1 on each leg (4) + 1 sting = 17.
MOTION (science): the bound. Fore and hind legs gather and throw apart together; the crown rides level.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
LEAP = {"dir": [0, 0, 1], "amp": 9.0, "waves": 0.3, "pow": 1.3}
STILL = {"dir": [1, 0, 0], "amp": 0.8, "waves": 0.3}

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -18.0], [0, 0, -36.0], [0, 0, -52.0]], girth=(1.5, 0.7), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -52.0], [0, 0, -61.0], [0, 0, -69.0]], girth=(0.5, 0.12), design="rachis", sway={"dir": [1, 0, 0], "amp": 2.0, "waves": 0.5}, barbs={"count": 8, "length": [2.6, 1.6], "angle": 40.0, "sides": 2, "flutter": 0.4})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    B = lambda r, z, a=a: K.polar(r, a, z - 8.0)          # chest, loins and legs, behind a neck
    L = lambda r, z, a=a: K.lifted(r, a, z - 8.0, 16.0 * (max(0.0, r - 7.0) / 26.0) ** 1.2)      # his limbs reach one way,
    C = lambda r, z, a=a: K.lifted(r, a, z - 10.5, -13.0 * (r / 33.0) ** 1.3)         # the crown: swept back, then forward
    beam = K.grown(f"Beam{k}", "Core", [C(1.0, 8.2), C(7.0, 2.0), C(17.0, -3.4), C(27.0, 0.0), C(33.0, 7.0), C(33.0, 16.0)], girth=(1.3, 0.3), design="spar", step=2.0, sway=STILL)
    limbs.append(beam)
    for j, (t, reach, lean) in enumerate(((0.16, 9.0, 1.5), (0.33, 12.5, 1.0), (0.50, 14.0, -0.5), (0.68, 12.0, -3.0), (0.82, 9.0, -5.5))):
        p = K.along(beam, t)[0]
        r, z = p[0] * math.cos(a) + p[1] * math.sin(a), p[2]
        T = lambda r, z, a=a: K.lifted(r, a, z, -13.0 * (r / 33.0) ** 1.3)
        tine = K.grown(f"Tine{k}{j}", f"Beam{k}", [p, T(r + lean * 0.1 + 1.4, z + reach * 0.35), T(r + lean * 0.5 + 1.0, z + reach * 0.72), T(r + lean, z + reach)], girth=(0.7, 0.1), design="spar", step=2.0, sway=STILL)
        limbs.append(tine)
    muzzle = K.grown(f"Muzzle{k}", None, [P(1.2, -2.4), P(3.8, -1.0), P(3.2, 5.0), P(2.2, 11.0), P(0.3, 13.6)], girth=(0.55, 0.35), design="rib", step=2.0)
    ear = K.grown(f"Ear{k}", f"Muzzle{k}", [P(3.4, -1.6), P(6.4, -5.4), P(10.0, -7.6), P(13.0, -8.0)], girth=(0.8, 0.12), design="frond", step=2.0)
    flank = K.grown(f"Flank{k}", "Core", [B(0.8, -6.0), B(4.6, -12.0), B(7.6, -19.0), B(6.4, -28.0), B(4.4, -35.0), B(5.8, -41.0), B(1.0, -46.0)], girth=(0.6, 0.35), design="rib", step=2.2)
    fore = K.grown(f"Fore{k}", f"Flank{k}", [K.along(flank, 0.30)[0], L(13.0, -15.5), L(20.0, -12.0), L(25.0, -14.5), L(33.0, -9.5)], girth=(1.0, 0.25), design="spar", step=2.0, sway=LEAP)
    hind = K.grown(f"Hind{k}", f"Flank{k}", [K.along(flank, 0.84)[0], L(12.0, -42.0), L(17.0, -47.5), L(23.0, -48.0), L(30.0, -57.0)], girth=(1.2, 0.25), design="spar", step=2.0, sway=dict(LEAP, phase=math.pi))
    spine = K.keel(k, a, "Core", [(0.8, -14.0), (4.6, -20.0), (7.6, -27.0), (6.4, -36.0), (4.4, -43.0), (5.8, -49.0), (1.0, -54.0)], 0.6)
    limbs += [spine, muzzle, ear, flank, fore, hind]
    prisms += K.plates(beam, (0.3, 0.44, 0.57, 0.69), (0.7, 1.6, 4.0)) + K.plates(flank, (0.38, 0.62), (0.6, 2.4, 5.0)) + K.plates(fore, (0.5,), (0.5, 1.3, 3.8)) + K.plates(hind, (0.5,), (0.5, 1.3, 3.8))
membranes += [K.web("Muzzle0", "Muzzle1", 5), K.web("Keel0", "Flank0", 4), K.web("Flank0", "Keel1", 4), K.web("Keel1", "Flank1", 4), K.web("Flank1", "Keel0", 4)]
prisms.append(K.sting(tail, -68.6, 4.5))

K.stout_all(["Beam#", "Tine#", "Fore#"], limbs, membranes, N, (2.2, 1.4), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "the leap: ribbons fly from his hind legs.",
                  grow=[("stream", "Hind{k}", 0.96, (0.9, 0.2, 0.9), 36.0)]),
    "Charge": K.form(limbs, N, "the rut: a lance on each antler.",
                    grow=[("blade", "Beam{k}", 0.5, (0.8, -0.3, -1.0), 32.0, 6.0)], thorns=["Fore{k}", "Hind{k}"]),
    "Mass": K.form(limbs, N, "the king of the wood: a crown palmed like a moose's.",
                  grow=[("prop", "Beam{k}", 0.45, (0.8, -0.6, 0.3), 26.0), ("prop", "Beam{k}", 0.62, (1.0, -0.3, 0.3), 26.0)], struts=[("Tine{k}1", 0.6, "Tine{k}2", 0.6), ("Tine{k}2", 0.6, "Tine{k}3", 0.6)]),
    "Space": K.form(limbs, N, "moonlight on antlers: moss hangs from the crown.",
                   grow=[("thread", "Beam{k}", 0.9, (0.6, -0.2, -1.0), 40.0), ("thread", "Beam{k}", 0.4, (0.3, -0.4, 1.0), 34.0)]),
}


SPEC = {
    "species": "Stag",
    "premise": "A deer in full leap as a cave painter drew one, wearing a crown wider than he is long. It is for the hush when he stops "
               "and looks round.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 17.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Cervus elaphus (red deer)", "kept": ["branching antlers with forward tines", "the long muzzle", "a deep chest and narrow loins", "four legs thrown out in the leap"],
              "changed": ["all of him lies in one plane, so either face is the stag", "a sting in his tail"], "vessel": "no hull is a deer"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 5.5, "speed_ease": 1.6, "feel": "He gathers, throws himself forward and hangs there. Carry the crown level."},
}
