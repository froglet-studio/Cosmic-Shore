"""The Porcupine: a small mild face at the front of an enormous opinion.

THE REAL ANIMAL (Hystrix): a blunt snub face and round ears, a heavy body hidden under a mantle of long quills that sweep back and open into a fan
when it is troubled, banded light and dark, and short limbs.
THE HYPERSEA'S: N = 2, seen from above. The quills are half raised for good, longest at the hip.

PRISMS: 4 down the core + 1 on every second quill (5 a side, 10) + 1 on each of the hind limbs (2) + 1 sting = 17.
MOTION (science): it waddles, and a rattle runs back through the quills.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG, QUILLS = 2, 56.0, 11
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.3, 0.65, 1.0)], girth=(2.0, 1.2), design="core", step=3.4)
pith = K.grown("Pith", "Core", [[0, 0, -LONG], [0, 0, -LONG - 28.0], [0, 0, -LONG - 58.0]], girth=(1.2, 0.15), design="spar", step=4.4)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    U = lambda r, z, h=0.18, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(1.2, -2.6), P(8.4, -9.0), P(9.4, -3.0), P(6.6, 4.0), P(5.4, 9.0), P(0.4, 11.4)], girth=(1.0, 0.7), design="rib", section=2, step=2.8)
    lobe = K.grown(f"Lobe{k}", f"Face{k}", [K.along(face, 0.42)[0], P(14.0, -0.6), P(18.0, -4.6), P(15.4, -10.0), P(9.0, -9.4)], girth=(0.8, 0.6), design="rib", section=2, step=2.6)
    side = K.grown(f"Side{k}", None, [P(1.2, -2.6), P(8.0, -10.0), P(13.6, -20.0), P(17.0, -34.0), P(13.6, -48.0), P(2.0, -LONG)], girth=(1.0, 0.7), design="rib", section=2, step=3.2)
    keel = K.grown(f"Keel{k}", None, [Q(1.0, -2.6), Q(6.4, -11.0), Q(12.0, -24.0), Q(12.0, -40.0), Q(1.6, -LONG)], girth=(0.8, 0.4), design="rib", section=2, step=4.0)
    limbs += [face, lobe, side, keel]
    for j in range(QUILLS):                                                                      # the mantle of quills, sweeping further back the further back they stand
        t = j / (QUILLS - 1)
        at = K.along(side, 0.26 + 0.70 * t)[0]
        r, z = math.hypot(at[0], at[1]), at[2]
        turn = math.radians(38.0 + 47.0 * t)                                                     # 0 is straight out, 90 straight back
        long = 27.0 + 29.0 * math.sin(math.pi * (0.10 + 0.62 * t))
        h = (0.16, -0.10, 0.04)[j % 3]
        R = lambda s, r=r, z=z, turn=turn, long=long, h=h: U(r + s * long * math.cos(turn), z - s * long * math.sin(turn) - 3.0 * s * s, h * s)
        quill = K.grown(f"Quill{k}_{j}", f"Side{k}", [at, R(0.4), R(0.75), R(1.0)], girth=(1.6, 0.12), design="spar", section=2, step=4.6, sway={"dir": [0, 1, 0], "amp": 1.4, "waves": 0.2, "phase": -0.6 * j})
        limbs.append(quill)
        if j % 2 == 1:
            prisms += K.plates(quill, (0.52,), (0.6, 1.6, 5.0))
    for j, (z0, pts) in enumerate(((-16.0, ((17.0, -17.0), (24.0, -13.0), (27.0, -6.0))), (-46.0, ((16.0, -58.0), (17.0, -68.0), (22.0, -73.0))))):
        limbs.append(K.grown(f"Stride{k}_{j}", "Core", [P(0.8, z0)] + [U(*q) for q in pts], girth=(3.0, 1.6), design="spar", section=2, step=3.6, sway={"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "phase": 2.8 * j}))
membranes += [K.web("Face0", "Lobe0", 2), K.web("Face1", "Lobe1", 2), K.web("Face0", "Face1", 3), K.web("Side0", "Keel0", 3), K.web("Keel0", "Side1", 3), K.web("Side1", "Keel1", 3), K.web("Keel1", "Side0", 3)]
prisms += K.plates(core, (0.24, 0.44, 0.64, 0.84), (0.7, 5.0, 5.4))
for k in range(N):
    prisms += K.plates(K.find(limbs, f"Stride{k}_1"), (0.62,), (0.6, 2.2, 4.0))
prisms.append(K.sting(pith, -LONG - 57.6, 6.0))
RATTLE = [f"Quill{{k}}_{j}" for j in range(0, QUILLS, 2)]

K.stout_all(["Stride#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "bolting: ribbons where quills were.", grow=[("stream", "Stride{k}_1", 0.96, (0.8, 0.0, -0.8), 38.0)]),
    "Charge": K.form(limbs, N, "do not.", grow=[("blade", "Face{k}", 0.3, (1.0, 0.2, 0.0), 14.0)], thorns=["Quill{k}_5"], bare=["Keel{k}", "Lobe{k}"] + RATTLE),
    "Mass": K.form(limbs, N, "the winter weight.", grow=[("prop", "Stride{k}_1", 0.4, (1.0, 0.0, 0.0), 9.0)]),
    "Space": K.form(limbs, N, "quills to the horizon.", grow=[("thread", "Quill{k}_3", 0.97, (1.0, 0.0, -0.5), 42.0)]),
}
SPEC = {
    "species": "Porcupine",
    "premise": "A small mild face at the front of an enormous opinion.",
    "role": "herbivore", "symmetry": N, "lead": 12.6, "sway_hz": 0.7, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Hystrix (the crested porcupines)", "kept": ["long quills swept back from a heavy body", "a blunt snub face and round ears", "short limbs"],
              "changed": ["quills on both faces"], "vessel": "no hull is quilled"},
    "spindles": [core] + limbs + [pith], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 5.0, "feel": "Walk where you like. Back into the rest."},
}
