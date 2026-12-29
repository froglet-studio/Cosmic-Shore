"""The Ant: a worker, waist and all. Elbowed feelers, open jaws, six bent legs, a great striped bulb behind.

THE REAL ANIMAL (Formica, a wood ant): three beads on a thread, the last the biggest; six legs that all spring from the
middle bead; feelers bent like elbows. It walks in an alternating tripod and it is never alone.
THE HYPERSEA'S: N = 2, everything but the bulb's depth in one plane, so from above it is the ant every child draws. The crystal is
its head. The pinched waist is left BARE on purpose: the gap is what says ant and not beetle.

PRISMS: 1 on each limb (6) + 4 x 2 round the bulb + 2 jaws + 2 on the middle bead + 1 sting = 19.
MOTION (science): the tripod gait: the first and third limb of one side swing with the second of the other.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
STEP = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.25, "pow": 1.4}

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -9.0], [0, 0, -17.0], [0, 0, -23.0], [0, 0, -28.0]], girth=(1.6, 0.35), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -28.0], [0, 0, -38.0], [0, 0, -48.0], [0, 0, -54.5]], girth=(0.5, 0.15), design="spar")
limbs, membranes, prisms = [], [], []
bulb = [(0.0, -23.5), (4.6, -25.2), (8.4, -30.0), (8.6, -36.5), (5.2, -43.0), (0.4, -47.5)]
staves = []
for i, a in enumerate(K.angles(4)):                                       # the bulb: four staves, skinned all round
    stave = K.grown(f"Stave{i}", "Core", [K.polar(r, a, z - 4.5) for r, z in bulb], girth=(0.4, 0.2), design="rib", step=2.2, sway={"dir": "radial", "amp": 0.5, "waves": 0.4})
    staves.append(stave)
    prisms += K.plates(stave, (0.36, 0.64), (0.5, 2.6, 4.2))
membranes += [K.web(staves[i], staves[(i + 1) % 4], 6) for i in range(4)]
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    B = lambda r, z, a=a: K.polar(r, a, z - 4.5)
    L = lambda r, z, a=a: K.lifted(r, a, z - 4.5, K.arch(r, 26.0, 8.0, 11.0))      # up to the knee, down to the foot
    chest = K.grown(f"Chest{k}", "Core", [B(0.6, -3.6), B(3.4, -6.2), B(3.6, -11.0), B(2.2, -15.6), B(0.4, -19.0)], girth=(0.5, 0.3), design="rib", step=2.0)
    fore = K.grown(f"Fore{k}", "Core", [L(1.0, -6.5), L(8.0, -5.5), L(14.5, -0.5), L(18.0, 5.0), L(25.0, 9.5)], girth=(0.85, 0.2), design="spar", sway=dict(STEP, phase=math.pi * k))
    mid = K.grown(f"Midst{k}", "Core", [L(1.0, -10.0), L(9.0, -8.0), L(17.0, -9.5), L(21.0, -15.0), L(28.0, -17.5)], girth=(0.85, 0.2), design="spar", sway=dict(STEP, phase=math.pi * (k + 1)))
    hind = K.grown(f"Hind{k}", "Core", [L(1.0, -13.5), L(9.0, -13.0), L(16.5, -17.5), L(18.5, -27.0), L(25.0, -34.0)], girth=(0.85, 0.2), design="spar", sway=dict(STEP, phase=math.pi * k))
    brow = K.grown(f"Brow{k}", None, [P(0.6, -2.4), P(4.4, -1.6), P(5.6, 2.0), P(3.4, 5.2)], girth=(0.6, 0.4), design="rib", step=2.0)
    jaw = K.grown(f"Jaw{k}", f"Brow{k}", [P(3.4, 5.2), P(4.6, 8.0), P(3.4, 10.6), P(0.6, 11.8)], girth=(0.8, 0.15), design="spar", sway={"dir": "radial", "amp": 0.9, "waves": 0.3},
                   barbs={"count": 5, "length": [1.2, 0.8], "angle": 80.0, "sides": 1, "dir": K.polar(-1.0, a, 0.0), "flutter": 0.0})
    feeler = K.grown(f"Feeler{k}", f"Brow{k}", [P(5.4, 2.6), P(10.0, 3.6), P(16.0, 3.0), P(18.6, 7.0), P(19.4, 13.0)], girth=(0.4, 0.3), design="whip", sway={"dir": "radial", "amp": 1.8, "waves": 0.6})
    spine = K.keel(k, a, "Core", [(0.6, -8.1), (3.4, -10.7), (3.6, -15.5), (2.2, -20.1), (0.4, -23.5)], 0.75)
    limbs += [spine, chest, fore, mid, hind, brow, jaw, feeler]
    prisms += K.plates(fore, (0.44,), (0.5, 1.3, 3.8)) + K.plates(mid, (0.44,), (0.5, 1.3, 3.8)) + K.plates(hind, (0.46,), (0.5, 1.3, 3.8)) + K.plates(chest, (0.5,), (0.6, 1.8, 3.4))
membranes += [K.web("Keel0", "Chest0", 4), K.web("Chest0", "Keel1", 4), K.web("Keel1", "Chest1", 4), K.web("Chest1", "Keel0", 4), K.web("Brow0", "Brow1", 4)]
prisms.append(K.sting(tail, -54.1, 5.0))


FORMS = {
    "Time": K.form(limbs, N, "the runner: it trails two long scent lines.",
                  grow=[("stream", "Hind{k}", 0.95, (0.85, -0.2, -0.9), 28.0)]),
    "Charge": K.form(limbs, N, "the soldier: a sabre on each foreleg.",
                    grow=[("blade", "Fore{k}", 0.62, (0.8, 0.1, 1.0), 26.0, -5.0)], thorns=["Hind{k}", "Midst{k}"]),
    "Mass": K.form(limbs, N, "the old queen: legs braced like a bridge.",
                  grow=[("prop", "Hind{k}", 0.9, (1.0, -0.3, -0.4), 18.0)], struts=[("Fore{k}", 0.5, "Midst{k}", 0.5), ("Midst{k}", 0.5, "Hind{k}", 0.5)]),
    "Space": K.form(limbs, N, "the lost scout: thin lines let out from every foot.",
                   grow=[("thread", "Midst{k}", 0.96, (0.5, 0.0, 1.0), 32.0), ("thread", "Fore{k}", 0.96, (0.9, -0.4, -0.9), 28.0)]),
}


SPEC = {
    "species": "Ant",
    "premise": "A worker: three beads on a thread, jaws open, feelers bent, six quick legs. One is nothing. It is for the moment "
               "you see that the whole wall is moving.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 13.4,
    "sway_hz": 1.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Formica (wood ants)", "kept": ["the pinched waist", "elbowed feelers", "six legs from the middle bead", "open jaws"],
              "changed": ["two identical faces, so it walks on either", "a sting on its bulb"], "vessel": "no hull is an ant"},
    "spindles": [core] + staves + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 8.0, "feel": "Quick, straight and stubborn. The jaws are just ahead of the light."},
}
