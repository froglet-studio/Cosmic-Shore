"""The Hare: two ears as long as its body laid open behind it, on a long back that ends in two great folded haunches.

THE REAL ANIMAL (Lepus): ears longer than its face, lamps set so far to the side that it sees behind itself, small neat forelimbs, and hind limbs
folded up like springs with very long feet.
THE HYPERSEA'S: N = 2, seen from above, crouched, the ears swept open in a V.

PRISMS: 2 on each ear, 1 on the flank, 2 round each haunch = 5 a side, + 1 sting = 11.
MOTION (science): still, still, then a bound: the haunches throw it and the ears stream.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 52.0
EAR = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.5, "pow": 1.8}
KICK = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.2, "pow": 1.3}
SPRING = {"dir": [0, 0, 1], "amp": 4.5, "waves": 0.2, "pow": 1.3}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -34.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=3.0)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 4.0], [0, 0, -LONG - 8.0]], girth=(0.6, 0.2), design="spar", step=2.0)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.25, a=a: K.lifted(r, a, z, h * r)
    mask = K.grown(f"Mask{k}", None, [P(0.3, -1.8), P(0.3, 8.0), P(2.4, 7.4), P(4.2, 3.6), P(5.6, -1.4), P(5.2, -6.4), P(3.0, -10.4), P(0.5, -11.6)], girth=(1.1, 0.9), design="rib", section=2, step=1.8)
    ring = [P(3.9 - 1.5 * math.cos(th), -1.6 + 1.7 * math.sin(th)) for th in (2 * math.pi * i / 9 for i in range(10))]
    lamp = K.grown(f"Lamp{k}", f"Mask{k}", [K.along(mask, 0.02)[0]] + ring, girth=(1.0, 1.0), design="rib", section=2, step=1.0)
    nib = K.grown(f"Nib{k}", f"Mask{k}", [K.along(mask, 0.26)[0], P(1.4, 6.0), P(0.3, 4.6)], girth=(0.7, 0.5), design="rib", section=2, step=1.0)
    outer = K.grown(f"Vane{k}", f"Mask{k}", [K.along(mask, 0.72)[0], U(8.0, -10.6), U(12.0, -16.6), U(15.0, -24.0), U(16.4, -32.0), U(14.8, -38.0)], girth=(1.1, 0.6), design="rib", section=2, step=2.0, sway=EAR)
    inner = K.grown(f"Fold{k}", f"Mask{k}", [K.along(mask, 0.84)[0], U(5.0, -13.0), U(6.6, -20.0), U(9.0, -28.0), U(12.4, -35.0), U(14.8, -38.0)], girth=(0.9, 0.5), design="rib", section=2, step=2.0, sway=EAR)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -11.8), P(4.2, -15.0), P(4.2, -22.0), P(5.6, -32.0), P(6.6, -42.0), P(5.0, -49.0), P(0.5, -LONG - 0.4)], girth=(1.0, 0.7), design="rib", section=2, step=2.2)
    haunch = K.grown(f"Haunch{k}", f"Side{k}", [P(6.0, -37.0), P(10.6, -39.0), P(14.8, -43.6), P(15.2, -49.6), P(11.0, -54.0), P(5.4, -49.6)], girth=(1.2, 0.8), design="rib", section=2, step=2.0, sway=KICK)
    pad = K.grown(f"Pad{k}", f"Haunch{k}", [K.along(haunch, 0.80)[0], P(17.4, -53.6), P(20.4, -47.0), P(22.0, -40.0), P(20.6, -37.6), P(18.6, -39.6), P(17.4, -45.0), P(15.0, -48.0)], girth=(0.9, 0.7), design="rib", section=2, step=2.0, sway=SPRING)
    fore = K.grown(f"Fore{k}", f"Side{k}", [P(4.2, -16.0), P(9.0, -8.6), P(9.4, -2.6), P(11.0, 1.6), P(9.4, 3.6), P(7.4, 1.8), P(7.2, -3.6), P(6.6, -8.6), P(4.4, -14.6)], girth=(0.8, 0.6), design="rib", section=2, step=1.8, sway=SPRING)
    puff = [P(0.4, -LONG - 0.6)]
    for j in range(5):                                                             # the scut: a round tuft
        th = math.radians(62 - 36 * j)
        puff += [P(max(0.4, 4.9 * math.cos(th)), -LONG - 4.0 + 4.9 * math.sin(th)), P(max(0.4, 3.7 * math.cos(th - 0.3)), -LONG - 4.0 + 3.7 * math.sin(th - 0.3))]
    scut = K.grown(f"Scut{k}", "Core", puff, girth=(0.6, 0.4), design="rib", section=2, step=1.4)
    sweep = K.grown(f"Sweep{k}", f"Side{k}", [P(6.4, -40.0), P(9.6, -43.0), P(10.6, -47.0), P(8.6, -50.0), P(5.4, -49.0)], girth=(0.6, 0.5), design="rib", section=2, step=2.0, sway=KICK)
    membranes.append(K.web(haunch, sweep, 2))
    limbs += [mask, lamp, nib, sweep, outer, inner, side, haunch, pad, fore, scut]
    membranes += [K.web(outer, inner, 3)]
    for j, (r, z) in enumerate(((8.6, 6.0), (9.8, 5.0))):                         # whiskers
        limbs.append(K.grown(f"Wisp{k}_{j}", f"Mask{k}", [K.along(mask, 0.33 + 0.03 * j)[0], P(5.4, 5.4 - 1.4 * j), P(r, z)], girth=(0.2, 0.05), design="vein", section=2, step=2.4))
    prisms += K.plates(outer, (0.45, 0.78), (0.5, 1.6, 3.6)) + K.plates(side, (0.40,), (0.5, 1.6, 3.4)) + K.plates(haunch, (0.34, 0.62), (0.5, 1.8, 3.8))
membranes += [K.web("Side0", "Side1", 4), K.web("Scut0", "Scut1", 2)]
prisms.append(K.sting(tail, -LONG - 9.0, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "the bound that does not end: ribbons off its ears.", grow=[("stream", "Vane{k}", 0.96, (0.5, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the kick: a hooked spur on each haunch.", grow=[("blade", "Haunch{k}", 0.62, (0.6, 0.0, -1.0), 11.0)], thorns=["Haunch{k}"], bare=["Side{k}", "Pad{k}"]),
    "Mass": K.form(limbs, N, "crouched in its form: braced and flat to the ground that is not there.", grow=[("prop", "Side{k}", 0.62, (0.9, 0.0, -0.3), 9.0)]),
    "Space": K.form(limbs, N, "listening: threads run out from the tips of its ears.", grow=[("thread", "Vane{k}", 0.96, (0.4, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "Hare",
    "premise": "Two ears as long as its body, laid open behind it, over haunches folded like springs. It is for the second before it goes.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 8.8,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Lepus (hares)", "kept": ["ears longer than the face", "lamps at the sides of the face", "great folded haunches with long feet", "the round tuft behind"],
              "changed": ["the ears open in a V, so both sides are its top", "a sting in the tuft"], "vessel": "no hull is a hare"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 46.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 8.0, "speed_ease": 2.4,
                   "motion": {"kind": "pulse", "period": 0.9, "kick": 1.8, "glide": 0.6, "glide_turn": 10.0},
                   "feel": "It goes in bounds, and each one can leave in a new direction. Nothing that chases it gets a straight line."},
}
