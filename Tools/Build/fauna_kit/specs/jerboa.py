"""The Jerboa: ears longer than its face, a kangaroo's hind limbs, and a tail with a flag on the end.

THE REAL ANIMAL (Euchoreutes naso, the long-eared jerboa): a mouse of the deserts that goes on two feet, in leaps many times its length, steering
with a tail longer than all the rest of it that ends in a black and white tuft. Its fore limbs are so small they are hard to find.
THE HYPERSEA'S: N = 2, seen from above, stretched at the top of a leap. It was drawn first as a fennec; two fresh judges each called it a
long-eared jerboa, so that is what it became.

PRISMS: 1 on the inner edge of each ear (2) + 3 down each flank (6) + 2 on each hind limb (4) + 2 on the tail + 1 sting = 15.
MOTION (science): both hind limbs kick at once; the tail swings the other way to keep it straight.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
BOUND = {"dir": [0, 0, 1], "amp": 6.0, "waves": 0.25, "pow": 1.3}
BRUSH = {"dir": [0, 1, 0], "amp": 6.0, "waves": 0.55, "pow": 1.4}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -29.0], [0, 0, -43.0]], girth=(1.6, 0.8), design="core", step=3.4)
tail = K.grown("Tail", "Core", [[0, 0, -43.0], [0, 0, -58.0], [0, 0, -72.0], [0, 0, -87.0]], girth=(0.8, 0.25), design="whip", step=3.6, sway=BRUSH)
flag = K.grown("Flag", "Tail", [[0, 0, -86.0], [0, 0, -94.0], [0, 0, -103.0]], girth=(0.5, 0.3), design="rachis", step=2.0, sway=BRUSH,
               barbs={"count": 14, "length": [3.0, 7.5], "angle": 30.0, "sides": 2, "dir": [0, 1, 0], "flutter": 0.3})
tip = K.grown("Tip", "Tail", [[0, 0, -86.0], [0, 0, -98.0], [0, 0, -110.0]], girth=(0.3, 0.12), design="whip", step=4.0, sway=BRUSH)
tails = [tail, flag, tip]
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    L = lambda r, z, a=a: K.lifted(r, a, z, K.arch(max(0.0, r - 4.0), 20.0, 5.0, 8.0))
    cheek = K.grown(f"Cheek{k}", None, [P(1.2, -2.6), P(6.0, -3.6), P(10.6, -1.0), P(12.6, 4.0), P(8.0, 9.0), P(4.0, 13.6), P(2.4, 18.0), P(0.3, 21.0)], girth=(0.7, 0.35), design="rib", section=2, step=2.2)
    E = lambda r, z, a=a: K.lifted(r, a, z, 0.30 * max(0.0, -z - 3.0))
    ear = K.grown(f"Ear{k}", f"Cheek{k}", [K.along(cheek, 0.36)[0], E(15.6, -4.0), E(20.4, -11.0), E(23.6, -19.0), E(25.0, -28.0)], girth=(0.9, 0.5), design="rib", section=2, step=2.6, sway={"dir": [0, 0, 1], "amp": 1.8, "waves": 0.3})
    lobe = K.grown(f"Lobe{k}", f"Cheek{k}", [K.along(cheek, 0.10)[0], E(6.0, -8.6), E(10.6, -16.0), E(17.0, -22.6), E(25.0, -28.0)], girth=(0.8, 0.5), design="rib", section=2, step=2.6, sway={"dir": [0, 0, 1], "amp": 1.8, "waves": 0.3})
    fold = K.grown(f"Fold{k}", f"Cheek{k}", [K.along(cheek, 0.22)[0], E(11.6, -9.0), E(16.6, -16.6), E(22.6, -24.8)], girth=(0.35, 0.15), design="vein", section=2, step=2.8, sway={"dir": [0, 0, 1], "amp": 1.8, "waves": 0.3})
    line = [(0.8, -9.0), (3.6, -14.0), (5.2, -22.0), (4.0, -30.0), (4.8, -37.0), (3.0, -42.0), (0.8, -43.0)]
    flank = K.grown(f"Flank{k}", "Core", [P(*q) for q in line], girth=(0.7, 0.35), design="rib", section=2, step=2.6)
    limbs += [cheek, ear, lobe, fold, flank, K.keel(k, a, "Core", line, 0.8)]
    kick = dict(BOUND, amp=8.0)
    thigh = K.grown(f"Thigh{k}", f"Flank{k}", [K.along(flank, 0.80)[0], L(10.0, -35.0), L(15.0, -30.0), L(20.0, -27.0)], girth=(2.0, 1.0), design="spar", section=2, step=2.6, sway=dict(kick, amp=4.0))
    shin = K.grown(f"Shin{k}", f"Thigh{k}", [L(20.0, -27.0), L(19.0, -36.0), L(16.5, -46.0), L(14.5, -54.0)], girth=(1.1, 0.6), design="spar", section=2, step=2.6, sway=kick)
    foot = K.grown(f"Sole{k}", f"Shin{k}", [L(14.5, -54.0), L(17.0, -62.0), L(20.0, -70.0)], girth=(0.8, 0.5), design="spar", section=2, step=2.6, sway=kick)
    limbs += [thigh, shin, foot]
    for j in range(3):
        limbs.append(K.grown(f"Toe{k}{j}", f"Sole{k}", [L(20.0, -70.0), L(20.0 + 1.0 + 2.6 * j, -76.0 + 1.6 * j)], girth=(0.5, 0.15), design="spar", section=2, sway=kick))
    limbs.append(K.grown(f"Fore{k}", f"Flank{k}", [K.along(flank, 0.30)[0], P(7.6, -18.0), P(8.4, -14.6)], girth=(0.6, 0.3), design="spar", section=2, sway={"dir": [0, 0, 1], "amp": 0.8, "waves": 0.3}))
    prisms += K.plates(thigh, (0.62,), (0.6, 2.0, 4.0)) + K.plates(shin, (0.5,), (0.5, 1.6, 4.0))
    prisms += K.plates(lobe, (0.66,), (0.5, 1.6, 4.0)) + K.plates(flank, (0.34, 0.54, 0.74), (0.6, 1.8, 4.0))
    membranes += [K.web(f"Ear{k}", f"Fold{k}", 4), K.web(f"Fold{k}", f"Lobe{k}", 4)]
membranes += [K.web("Cheek0", "Cheek1", 6), K.web("Keel0", "Flank0", 3), K.web("Flank0", "Keel1", 3), K.web("Keel1", "Flank1", 3), K.web("Flank1", "Keel0", 3)]
prisms += K.plates(tail, (0.32, 0.64), (0.5, 1.5, 4.0))
prisms.append(K.sting(tip, -109.6, 5.0))
K.stout_all(["Shin#", "Thigh#"], limbs, membranes, N, (1.2, 1.0), every=6.0)          # wide enough to see in the game

K.stout_all(["Sole#", "Toe#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "the long leap: ribbons off its hind feet.", grow=[("stream", "Sole{k}", 0.96, (0.7, -0.2, -1.0), 38.0)]),
    "Charge": K.form(limbs, N, "a kick with a blade in it.", grow=[("blade", "Thigh{k}", 0.96, (0.9, 0.2, 0.7), 32.0)], thorns=["Lobe{k}"]),
    "Mass": K.form(limbs, N, "dug in: ears braced to its knees.", grow=[("prop", "Shin{k}", 0.5, (1.0, -0.2, 0.0), 22.0)], struts=[("Ear{k}", 0.75, "Thigh{k}", 0.9)]),
    "Space": K.form(limbs, N, "listening: threads out into the dark from both ears.", grow=[("thread", "Ear{k}", 0.97, (0.9, 0.0, 1.0), 46.0), ("thread", "Sole{k}", 0.96, (0.8, 0.0, -1.0), 38.0)]),
}


SPEC = {
    "species": "Jerboa",
    "premise": "A desert mouse at the top of its leap: ears longer than its face, hind limbs like springs, and a tail twice its length with a flag on the "
               "end. It is for a dune at night, when hearing is worth more than sight.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 21.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Euchoreutes naso (the long-eared jerboa)", "kept": ["enormous ears", "hind limbs many times the fore limbs", "a tail longer than itself", "a tuft at its end"],
              "changed": ["two identical faces", "a sting beyond the tuft"], "vessel": "no hull is a jerboa"},
    "spindles": [core] + limbs + tails,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 31.0, "mouth_reach": 38.0, "attack": "whip", "turn_rate": 7.5, "feel": "Every stroke is a leap. It hangs, it listens, and then it is somewhere else."},
}
