"""The Walrus: two long tusks under a brush of whiskers, and a great deal of walrus behind them.

THE REAL ANIMAL (Odobenus rosmarus): it hauls itself onto the ice by its tusks and finds clams in the dark with its whiskers. The fore flippers are square paddles;
the hind pair, held together, is the oar.
THE HYPERSEA'S: N = 2, seen from above. The tusks reach forward, the whiskers fan at each side, the body is a heavy drop narrowing to two fan flippers.

PRISMS: 5 down the back + 2 on each fore flipper (4) + 1 on each hind flipper (2) + 1 sting = 12.
MOTION (science): the hind end sweeps slowly from side to side.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2

SWEEP = {"dir": [0, 1, 0], "amp": 8.0, "waves": 0.45, "pow": 1.6}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -24.0], [0, 0, -48.0], [0, 0, -72.0]], girth=(2.2, 1.0), design="core", step=4.0, sway=dict(SWEEP, amp=4.0))
tail = K.grown("Tail", "Core", [[0, 0, -72.0], [0, 0, -86.0], [0, 0, -100.0]], girth=(1.0, 0.15), design="spar", step=3.8, sway=SWEEP)
tails = [tail]
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    F = lambda r, z, a=a: K.lifted(r, a, z, 0.20 * max(0.0, r - 14.0))
    pad = K.grown(f"Pad{k}", None, [P(1.2, 0.8), P(6.4, 0.0), P(8.4, 4.0), P(6.6, 8.6), P(3.0, 9.6), P(0.4, 7.4)], girth=(1.2, 0.8), design="rib", section=2, step=2.0)
    limbs.append(pad)
    ivory = [K.grown(f"Tusk{k}{'ab'[m > 0]}", f"Pad{k}", [K.along(pad, 0.70 + 0.10 * (m < 0))[0], P(4.9 + 1.5 * m, 12.6), P(4.5 + 1.1 * m, 18.0), P(3.0, 23.6)], girth=(0.8, 0.4), design="rib", section=2, step=2.4) for m in (-1, 1)]
    limbs += ivory
    membranes.append(K.web(ivory[0], ivory[1], 3))
    for j in range(5):                                                                     # the brush
        th = 0.10 + 0.30 * j
        root = K.along(pad, 0.36 + 0.07 * j)[0]
        r0, z0 = K.rz(root)
        limbs.append(K.grown(f"Whisker{k}{j}", f"Pad{k}", [root, K.lifted(r0 + 4.6 * math.cos(th), a, z0 + 4.4 * math.sin(th), 1.2 * (j % 2 * 2 - 1)), K.lifted(r0 + 9.0 * math.cos(th * 0.8), a, z0 + 7.0 * math.sin(th * 0.8), 2.4 * (j % 2 * 2 - 1))], girth=(0.6, 0.2), design="spar", section=2, step=2.6))
    line = [(0.8, -2.4), (7.0, -3.0), (10.0, -9.0), (15.6, -19.0), (18.4, -32.0), (15.6, -48.0), (9.6, -62.0), (4.0, -71.0), (0.8, -72.0)]
    flank = K.grown(f"Flank{k}", "Core", [P(*q) for q in line], girth=(0.9, 0.5), design="rib", section=2, step=3.2, sway=dict(SWEEP, amp=4.0))
    limbs += [flank, K.keel(k, a, "Core", line, 0.72)]
    row = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.2, "pow": 1.3, "phase": math.pi * k}
    root = K.along(flank, 0.26)[0]
    r0, z0 = K.rz(root)
    fan = []
    for j, q in enumerate(((36.0, -23.0), (38.0, -30.0), (35.0, -37.0), (28.0, -40.0))):
        fan.append(K.grown(f"Flipper{k}{j}", f"Flank{k}", [root, F(r0 + (q[0] - r0) * 0.45 + 1.4, z0 + (q[1] - z0) * 0.40), F(*q)], girth=(1.7 if j == 0 else 0.8, 0.5), design="spar", section=2, step=3.4, sway=dict(row, phase=row["phase"] - 0.12 * j)))
    limbs += fan
    membranes += [K.web(fan[j], fan[j + 1], 3) for j in range(3)]
    prisms += K.plates(fan[0], (0.45, 0.76), (0.7, 2.4, 4.6))
    oar = [K.grown(f"Oar{k}{j}", "Core", [P(0.7, -70.0), P(3.0 + 3.4 * j, -79.0 + 0.8 * j), P(4.0 + 6.4 * j, -92.0 + 2.6 * j)], girth=(1.2 if j == 2 else 0.8, 0.4), design="spar", section=2, step=3.2, sway=SWEEP) for j in range(3)]
    limbs += oar
    membranes += [K.web(oar[0], oar[1], 3), K.web(oar[1], oar[2], 3)]
    prisms += K.plates(oar[2], (0.60,), (0.6, 2.2, 4.4))
membranes += [K.web("Pad0", "Pad1", 4), K.web("Keel0", "Flank0", 3), K.web("Flank0", "Keel1", 3), K.web("Keel1", "Flank1", 3), K.web("Flank1", "Keel0", 3)]
prisms += K.plates(core, (0.24, 0.38, 0.52, 0.66, 0.80), (1.2, 9.6, 5.4))
prisms.append(K.sting(tail, -99.6, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "off the ice: ribbons off its flippers.", grow=[("stream", "Flipper{k}1", 0.96, (1.0, 0.1, -0.8), 36.0)]),
    "Charge": K.form(limbs, N, "a second pair of tusks.", grow=[("blade", "Flipper{k}0", 0.50, (0.6, 0.7, 0.7), 32.0)], bare=["Whisker{k}0", "Whisker{k}1", "Whisker{k}2", "Whisker{k}3", "Whisker{k}4", "Flipper{k}1", "Flipper{k}2", "Flipper{k}3", "Oar{k}0", "Oar{k}1"]),
    "Mass": K.form(limbs, N, "hauled out for the winter: flipper braced to oar.", grow=[("prop", "Flipper{k}1", 0.9, (1.0, -0.4, 0.0), 16.0)], struts=[("Flipper{k}3", 0.8, "Oar{k}2", 0.7)]),
    "Space": K.form(limbs, N, "feeling along the sea floor.", grow=[("thread", "Flipper{k}0", 0.96, (1.0, 0.2, 0.4), 44.0), ("thread", "Oar{k}2", 0.96, (1.0, 0.0, -0.6), 38.0)]),
}


SPEC = {
    "species": "Walrus",
    "premise": "Two long tusks under a brush of whiskers, square flippers, and a great deal of walrus behind them. It was here first and it is not moving.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 24.0,
    "sway_hz": 0.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Odobenus rosmarus (the walrus)", "kept": ["two long tusks", "a brush of whiskers", "square fore flippers", "hind flippers joined as an oar"],
              "changed": ["two identical faces", "a sting beyond the oar"], "vessel": "no hull is a walrus"},
    "spindles": [core] + limbs + tails,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 21.0, "mouth_reach": 48.0, "attack": "whip", "turn_rate": 3.2, "speed_ease": 1.0, "feel": "Enormous. Point it, and let it arrive."},
}
