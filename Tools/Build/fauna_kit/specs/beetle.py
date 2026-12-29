"""Ion Beetle: a slow, armoured grazer of the HyperSea shut inside two great ridged shells.

THE REAL ANIMAL (Carabus, a ground beetle): seen from above, a fat oval split down the middle by two wing-cases with ridges running their whole length, a broad
shield in front of them, a small face with two jaws and two jointed feelers, and six thin limbs: the first pair forward, the others back.
THE HYPERSEA'S: N = 2, seen from above; both faces are the same. The Scarab rolls a ball, the StagBeetle has the great jaws and the Ladybird throws its shells
open; this one keeps them shut. (Until 2026-12-24 it was two open clamshells on a wire, which nobody could name.)

PRISMS: 3 plates along each outer edge (6) + 1 on each inner ridge (2) + 1 sting = 9.
MOTION (science): the shells part a little and close again; the limbs step in two sets of three.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 37.0
CLAP = {"dir": "radial", "amp": 1.2, "waves": 0.4}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -13.0], [0, 0, -25.0], [0, 0, -LONG]], girth=(1.5, 0.7), design="core", step=3.0)
spur = K.grown("Spur", "Core", [[0, 0, -LONG], [0, 0, -LONG - 4.0], [0, 0, -LONG - 7.0]], girth=(0.6, 0.18), design="spar", step=2.4, sway={"dir": [0, 1, 0], "amp": 1.0, "waves": 0.6})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    face = K.grown(f"Face{k}", None, [P(1.0, -2.6), P(3.4, -3.0), P(4.4, -0.6), P(3.4, 2.0), P(0.3, 3.0)], girth=(0.8, 0.5), design="rib", section=2, step=1.7)
    jaw = K.grown(f"Nip{k}", f"Face{k}", [K.along(face, 0.78)[0], P(3.0, 5.0), P(0.9, 7.0)], girth=(1.0, 0.2), design="spar", section=2, step=1.8)
    feeler = K.grown(f"Feeler{k}", f"Face{k}", [K.along(face, 0.56)[0], P(6.6, 4.4), P(10.0, 8.0), P(14.4, 9.6)], girth=(0.45, 0.2), design="spar", section=2, step=2.4, sway={"dir": "radial", "amp": 1.0, "waves": 0.6})
    shield = K.grown(f"Shield{k}", None, [P(0.6, -3.0), P(5.4, -3.8), P(8.4, -6.0), P(8.6, -9.4), P(6.8, -12.0), P(0.6, -12.6)], girth=(0.9, 0.7), design="rib", section=2, step=2.0)
    rim = K.grown(f"Rim{k}", f"Shield{k}", [P(0.6, -13.2), P(8.0, -13.2), P(11.6, -17.0), P(12.8, -24.0), P(11.0, -32.0), P(6.0, -39.0), P(0.8, -42.4)], girth=(1.3, 0.7), design="rib", section=2, step=2.4, sway=CLAP)
    ridge = K.grown(f"Ridge{k}", f"Rim{k}", [P(0.6, -13.6), P(4.6, -14.6), P(7.0, -20.0), P(7.2, -27.0), P(5.2, -34.0), P(0.8, -40.4)], girth=(0.8, 0.5), design="rib", section=2, step=2.8, sway=CLAP)
    seam = K.grown(f"Seam{k}", f"Ridge{k}", [P(0.6, -14.0), P(1.5, -17.0), P(1.7, -27.0), P(1.2, -35.0), P(0.6, -LONG + 0.4)], girth=(0.6, 0.4), design="rib", section=2, step=3.2, sway=CLAP)
    dome = K.grown(f"Dome{k}", None, [Q(0.6, -2.8), Q(5.0, -9.0), Q(7.4, -20.0), Q(6.0, -32.0), Q(0.6, -LONG)], girth=(0.7, 0.4), design="rib", section=2, step=3.4)
    limbs += [face, jaw, feeler, shield, rim, ridge, seam, dome]
    membranes += [K.web(rim, ridge, 3), K.web(ridge, seam, 3)]
    prisms += K.plates(rim, (0.36, 0.55, 0.73), (0.9, 3.4, 5.0)) + K.plates(ridge, (0.52,), (0.7, 2.0, 3.6))
    for s, way in enumerate((((12.4, -6.4), (18.6, -5.4), (22.6, -0.6), (27.0, 0.4)), ((14.0, -17.0), (20.0, -17.4), (25.4, -23.0), (30.0, -24.0)), ((11.6, -26.0), (20.0, -31.0), (24.0, -39.6), (28.6, -42.4)))):
        host = (shield, rim, ridge)[s]                                                       # no limb carries more than two others, so it lunges as it always has
        limbs.append(K.grown(f"Pace{k}_{s}", host["name"], [K.along(host, (0.42, 0.30, 0.40)[s])[0]] + [P(*q) for q in way], girth=(1.5, 0.4), design="spar", section=2, step=2.6, sway={"dir": [0, 0, 1], "amp": 1.6, "waves": 0.2, "phase": math.pi * ((s + k) % 2)}))
membranes += [K.web("Face0", "Face1", 3), K.web("Shield0", "Shield1", 4)]
prisms.append(K.sting(spur, -LONG - 9.0, 6.0))
for p in prisms[-1:]:
    p["size"] = [0.7, 0.7, 6.0]
FORMS = {
    "Time": K.form(limbs, N, "late for something, for once.", grow=[("stream", "Pace{k}_2", 0.95, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "do not turn it over.", grow=[("blade", "Pace{k}_1", 0.45, (0.5, 0.0, 1.0), 6.0)], thorns=["Rim{k}"], bare=["Ridge{k}", "Seam{k}", "Dome{k}", "Shield{k}"]),
    "Mass": K.form(limbs, N, "a stone that eats.", grow=[("prop", "Pace{k}_1", 0.45, (0.5, 0.0, 1.0), 6.0)]),
    "Space": K.form(limbs, N, "a husk, still walking.", grow=[("thread", "Feeler{k}", 0.97, (1.0, 0.0, -0.2), 24.0)]),
}
SPEC = {
    "species": "Beetle",
    "premise": "The Ion Beetle: a slow grazer shut inside two great ridged shells, heavy with plates. It is for "
               "patience and toughness: few of them, hard to crack, plodding through the flora.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 10.0,
    "sway_hz": 0.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "beetles (Coleoptera), the ground beetle Carabus", "kept": ["two ridged wing-cases that meet in one seam", "a shield behind the face", "six walking limbs", "a plodding clap"],
              "changed": ["both faces are the same: no up", "the tip of the shells carries a sting"],
              "vessel": "no hull is this"},
    "spindles": [core] + limbs + [spur],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 19.0, "mouth_reach": 34.0, "attack": "lunge", "turn_rate": 4.0, "speed_ease": 1.6,
                   "feel": "Heavy and armoured: slow to start, slow to turn, and very hard to stop."},
}
