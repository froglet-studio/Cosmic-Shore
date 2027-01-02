"""The Midge: a thread of a body, six bent hairs for limbs, two narrow glass blades, two plumed feelers and one long needle.

THE REAL ANIMAL (a mosquito, Culex pipiens): it hangs and drifts, limbs trailing up and out, and jinks when the air moves.
THE HYPERSEA'S: N = 2, seen from above. It was the Ripple Midge, a puff of sprigs; the same six prisms.

PRISMS: 1 on the glass blade, 1 on the hind limb = 2 a side, 1 on the thorax, + 1 sting = 6.
MOTION (science): the blades blur; everything else hangs from them.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 25.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


BUZZ = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.2, "pow": 1.2}

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -15.0], [0, 0, -LONG]], girth=(1.5, 0.9), design="core", step=2.8)

tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 5.0], [0, 0, -LONG - 10.0]], girth=(0.5, 0.2), design="spar", step=1.8, sway=SWING)
needle = K.grown("Needle", None, [[0, 0, 1.6], [0, 0, 4.6], [0, 0, 8.6]], girth=(0.9, 0.2), design="spar", step=1.8)
limbs, membranes, prisms = [needle], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    brow = rib(f"Brow{k}", None, [P(0.3, -1.8), P(0.3, 2.6), P(1.6, 2.0), P(2.2, 0.0), P(1.2, -2.4)], (1.2, 1.0), 1.0)
    plume = K.grown(f"Plume{k}", f"Brow{k}", [K.along(brow, 0.50)[0], P(3.4, 3.8), P(7.0, 5.6)], girth=(0.5, 0.15), design="spar", step=1.4,
                    barbs={"count": 9, "length": [2.4, 0.8], "angle": 62.0, "sides": 2, "dir": [0, 0, 1], "flutter": 0.4})
    chest = rib(f"Chest{k}", "Core", [P(0.5, -2.6), P(2.8, -4.4), P(3.0, -7.4), P(1.4, -9.8)], (1.2, 1.0), 1.4)
    side = rib(f"Side{k}", "Core", [P(0.5, -9.6), P(1.7, -12.0), P(1.9, -17.0), P(1.5, -22.0), P(0.4, -LONG - 0.8)], (1.0, 0.8), 1.8)
    blade = rib(f"Blade{k}", "Core", [P(0.6, -6.0), P(5.0, -8.0), P(12.0, -13.6), P(18.0, -20.4), P(20.0, -25.4), P(16.4, -25.0), P(10.4, -19.4), P(4.6, -12.0), P(1.0, -7.6)], (0.9, 0.7), 2.0, sway=BUZZ)
    vein = rib(f"Vein{k}", f"Blade{k}", [K.along(blade, 0.10)[0], P(9.0, -13.4), P(16.6, -21.6)], (0.6, 0.4), 2.0, sway=BUZZ)
    limbs += [brow, plume, chest, side, blade, vein]
    limbs += [rib(f"Ring{k}_{j}", "Core", [P(0.3, -12.6 - 2.8 * j), P(1.0, -12.9 - 2.8 * j), P(1.8, -12.6 - 2.8 * j)], (1.3, 1.3), 0.9) for j in range(4)]
    for n, (t, pts) in enumerate(((0.30, [(8.0, 0.6), (15.6, 5.0), (19.6, 2.4), (23.0, 7.0)]), (0.55, [(10.0, -4.0), (21.0, -1.4), (26.0, -7.0), (31.0, -5.0)]), (0.78, [(9.0, -8.6), (21.0, -11.6), (27.0, -24.0), (32.0, -29.0)]))):
        limbs.append(K.grown(f"Hair{k}_{n}", f"Chest{k}", [K.along(chest, t)[0]] + [P(*q) for q in pts], girth=(0.8, 0.25), design="spar", section=3, step=2.2, sway=HIND if n == 2 else FORE))
    prisms += K.plates(blade, (0.36,), (0.5, 1.2, 2.8)) + K.plates(limbs[-1], (0.55,), (0.5, 1.1, 2.6))
membranes += [K.web("Chest0", "Chest1", 3), K.web("Side0", "Side1", 2)]
prisms += K.plates(core, (0.24,), (0.6, 1.5, 2.8))
prisms.append(K.sting(tail, -LONG - 10.4, 4.0))
K.stout_all(["Hair#_#"], limbs, membranes, N, (1.4, 1.0), every=5.0)          # wide enough to see in the game
SKIN = ["Chest{k}", "Side{k}", "Brow{k}", "Vein{k}"] + [f"Ring{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "that sound, and then not that sound.", grow=[("stream", "Hair{k}_2", 0.96, (0.4, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "it has found you.", grow=[("blade", "Blade{k}", 0.52, (0.5, 0.0, -1.0), 7.0)], thorns=["Hair{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "fat, slow, and not sorry.", grow=[("prop", "Side{k}", 0.50, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a column of them over still water, at dusk.", grow=[("thread", "Hair{k}_1", 0.96, (1.0, 0.0, 0.2), 20.0)]),
}


SPEC = {
    "species": "Midge",
    "premise": "A thread of a body, six bent hairs for limbs, two narrow glass blades, two plumed feelers and one long needle.",
    "role": "predator",
    "symmetry": N,
    "lead": 8.7,
    "sway_hz": 2.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "House mosquito (Culex pipiens)", "kept": ["six long bent limbs", "the needle", "plumed feelers", "narrow wings"],
              "changed": ["no up: two faces the same", "a second sting behind"], "vessel": "no hull is made of hairs"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 26.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 1.4, "feel": "It jitters: short darting kicks, a hang in between where it turns on a pin."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
