"""The Koi: a smooth fish in long silk, all fins.

THE REAL ANIMAL (the butterfly koi, a long-finned carp): a blunt head, a body that is widest at the shoulder, and fins and tail
drawn out into veils longer than the fish that carries them. Seen from above in a pond, which is how people have always looked at it.
THE HYPERSEA'S: N = 2, seen from above. Two pairs of side fins and a great split tail, every one a fan of rays that ends in a loose edge; the
colour patches are the prisms along the back.

PRISMS: 5 patches down the back + 2 on each fore fin (4) + 1 on each hind fin (2) + 2 on each half of the tail (4) + 1 sting = 16.
MOTION (science): a slow wave down the body that arrives late in the silk.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
SWIM = {"dir": [0, 1, 0], "amp": 5.0, "waves": 0.6, "pow": 1.5}
SILK = {"dir": [0, 1, 0], "amp": 12.0, "waves": 0.7, "pow": 1.5, "phase": -1.0}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -16.0], [0, 0, -31.0], [0, 0, -46.0]], girth=(1.7, 0.7), design="core", step=3.4, sway=SWIM)
tail = K.grown("Tail", "Core", [[0, 0, -46.0], [0, 0, -72.0], [0, 0, -100.0]], girth=(0.4, 0.12), design="whip", step=4.4, sway=SILK)
tails = [tail]
limbs, membranes, prisms = [], [], []


def veil(tag, k, parent, tips, girth, sway, across=3):
    """A fan of rays, each a line of points, woven side to side."""
    rays = [K.grown(f"{tag}{k}{j}", parent, pts, girth=(girth * (1.0 if j == 0 else 0.7), 0.15), design="spar", section=2, step=5.4, sway=dict(sway, phase=sway.get("phase", 0.0) - 0.22 * j)) for j, pts in enumerate(tips)]
    limbs.extend(rays)
    membranes.extend(K.web(rays[j], rays[j + 1], across) for j in range(len(rays) - 1))
    return rays


for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    F = lambda r, z, a=a: K.lifted(r, a, z, 0.22 * max(0.0, r - 6.0))
    line = [(1.2, -2.0), (7.0, -3.4), (8.8, -12.0), (8.6, -22.0), (6.4, -34.0), (3.6, -43.0), (2.6, -46.0)]
    brow = K.grown(f"Brow{k}", None, [P(1.2, -1.6), P(7.0, -3.4), P(6.4, 2.0), P(4.6, 7.0), P(2.4, 10.4), P(0.3, 11.6)], girth=(0.7, 0.4), design="rib", section=2, step=2.2)
    flank = K.grown(f"Flank{k}", "Core", [P(*q) for q in [(0.8, -3.0)] + line[1:]], girth=(0.7, 0.35), design="rib", section=2, step=2.8, sway=SWIM)
    limbs += [brow, flank, K.keel(k, a, "Core", [(0.8, -3.0)] + line[1:], 0.75, sway=SWIM)]
    row = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.4, "pow": 1.3}
    root = K.along(flank, 0.30)[0]
    fore = veil("Oar", k, f"Flank{k}", [[root, F(13.0, -14.0), F(20.0, -19.0), F(25.0, -28.0)], [root, F(12.4, -17.0), F(17.6, -24.0), F(20.6, -33.0)], [root, F(10.6, -19.0), F(13.0, -26.0), F(14.0, -33.0)]], 1.0, row)
    root = K.along(flank, 0.66)[0]
    hind = veil("Vane", k, f"Flank{k}", [[root, F(9.0, -37.0), F(13.0, -42.0), F(16.0, -49.0)], [root, F(8.0, -39.0), F(10.4, -45.0), F(12.0, -52.0)]], 0.7, dict(row, amp=5.0), 2)
    silk = veil("Silk", k, "Core", [[P(0.7, -44.0), P(8.0, -54.0), P(17.0, -68.0), P(27.0, -90.0)], [P(0.7, -44.0), P(5.4, -56.0), P(10.4, -72.0), P(15.4, -95.0)], [P(0.7, -44.0), P(2.6, -56.0), P(4.0, -68.0), P(5.0, -82.0)]], 0.9, SILK)
    prisms += K.plates(fore[0], (0.40, 0.66), (0.5, 1.8, 4.2)) + K.plates(hind[0], (0.5,), (0.5, 1.7, 4.0)) + K.plates(silk[0], (0.34, 0.60), (0.5, 1.9, 4.4))
membranes += [K.web("Brow0", "Brow1", 5), K.web("Keel0", "Flank0", 3), K.web("Flank0", "Keel1", 3), K.web("Keel1", "Flank1", 3), K.web("Flank1", "Keel0", 3)]
prisms += K.plates(core, (0.28,), (1.0, 8.0, 5.0)) + K.plates(core, (0.44,), (1.0, 5.0, 3.4)) + K.plates(core, (0.60,), (1.0, 7.0, 5.0)) + K.plates(core, (0.76,), (1.0, 3.6, 3.0)) + K.plates(core, (0.90,), (1.0, 3.4, 3.8))
prisms.append(K.sting(tail, -99.6, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "a turn under the bridge: ribbons off its fins.", grow=[("stream", "Oar{k}0", 0.97, (0.7, 0.1, -1.0), 40.0)]),
    "Charge": K.form(limbs, N, "the dragon it wants to be: a horn at each fin.", grow=[("blade", "Oar{k}0", 0.42, (0.7, 0.4, 1.0), 32.0)], bare=["Silk{k}1", "Silk{k}2", "Oar{k}1", "Oar{k}2", "Vane{k}1"]),
    "Mass": K.form(limbs, N, "a century in one pond: fins braced to the tail.", grow=[("prop", "Oar{k}1", 0.8, (1.0, -0.6, 0.0), 16.0)], struts=[("Oar{k}2", 0.7, "Vane{k}0", 0.7)]),
    "Space": K.form(limbs, N, "more silk than fish.", grow=[("thread", "Oar{k}0", 0.97, (1.0, 0.2, 0.3), 44.0), ("thread", "Silk{k}0", 0.97, (0.7, 0.0, -1.0), 44.0)]),
}


SPEC = {
    "species": "Koi",
    "premise": "A smooth fish in long silk: patches of colour down its back, and fins and tail drawn out into veils longer than itself. It is meant to be seen from "
               "above, turning slowly.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 12.2,
    "sway_hz": 0.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Cyprinus rubrofuscus (the long-finned koi)", "kept": ["patches down the back", "veils for fins", "a great split tail", "one smooth outline from nose to tail"],
              "changed": ["two identical faces", "a sting hidden in the silk"], "vessel": "no hull is a koi"},
    "spindles": [core] + limbs + tails,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 23.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 4.2, "speed_ease": 0.7, "feel": "Everything arrives late and beautifully. Turn early."},
}
