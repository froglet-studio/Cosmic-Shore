"""The Gecko: five fanned toes on every foot, a wide-jawed head, a fat ringed tail.

THE REAL ANIMAL (Gekko gecko, the tokay): a broad head on a thin neck, big lidless eyes, feet like open hands whose toes are ridged with
sticky plates, a tail as long as the body with bands round it. It runs across ceilings.
THE HYPERSEA'S: N = 2, seen from above. With no up, every surface is a ceiling. The feet are exaggerated: a hand wide as the head.

PRISMS: 4 down each flank (8) + 1 on each upper limb (4) + 3 bands on the tail + 1 sting = 16.
MOTION (science): the body bends in a standing wave and each foot steps with the one across from it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
BEND = {"dir": [0, 1, 0], "amp": 6.5, "waves": 0.9, "pow": 1.2}
STEP = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.25, "pow": 1.3}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -16.0], [0, 0, -31.0], [0, 0, -46.0]], girth=(1.5, 0.7), design="core", step=3.6, sway=dict(BEND, amp=3.0, waves=0.45))
tail = K.grown("Tail", "Core", [[0, 0, -46.0], [0, 0, -60.0], [0, 0, -75.0], [0, 0, -92.0]], girth=(1.3, 0.15), design="spar", step=3.6, sway=dict(BEND, waves=0.5, phase=2.83))
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    L = lambda r, z, a=a: K.lifted(r, a, z, K.arch(max(0.0, r - 5.0), 24.0, 5.0, 9.0))

    def hand(tag, parent, wrist, heading, sway):
        for j in range(5):
            th = heading + 0.52 * (j - 2)
            tip = lambda s: L(wrist[0] + math.sin(th) * s, wrist[1] + math.cos(th) * s)
            l = (6.4, 8.0, 8.8, 8.0, 6.4)[j]
            limbs.append(K.grown(f"{tag}{k}{j}", parent, [L(*wrist), tip(l * 0.35), tip(l * 0.7), tip(l)], girth=(0.5, 0.9), design="vein", step=2.2, sway=sway,
                                 barbs={"count": 5, "length": [1.0, 1.5], "angle": 85.0, "sides": 2, "from": 0.45, "to": 1.0, "flutter": 0.0}))

    brow = K.grown(f"Brow{k}", None, [P(1.2, -2.6), P(4.4, -5.4), P(8.0, -3.4), P(7.4, 2.4), P(4.2, 9.0), P(0.3, 13.0)], girth=(0.7, 0.35), design="rib", section=2, step=2.2)
    bulge = K.grown(f"Bulge{k}", f"Brow{k}", [K.along(brow, 0.52)[0]] + [P(7.8 + 2.3 * math.cos(q), 1.4 + 2.3 * math.sin(q)) for q in (2.6, 1.6, 0.6, -0.4, -1.4, -2.4)], girth=(0.9, 0.8), design="rib", step=1.8)
    line = [(0.8, -6.0), (4.0, -10.0), (7.0, -18.0), (7.4, -28.0), (5.0, -38.0), (3.2, -44.0), (0.8, -46.0)]
    flank = K.grown(f"Flank{k}", "Core", [P(*q) for q in line], girth=(0.6, 0.3), design="rib", section=2, step=2.6, sway=dict(BEND, amp=3.0, waves=0.45))
    keel = K.keel(k, a, "Core", line, 0.6, sway=dict(BEND, amp=3.0, waves=0.45))
    hem = K.grown(f"Hem{k}", "Core", [P(0.8, -44.0), P(4.6, -51.0), P(6.4, -61.0), P(5.0, -73.0), P(2.2, -84.0), P(0.5, -90.0)], girth=(0.5, 0.2), design="rib", section=2, step=2.6, sway=dict(BEND, waves=0.5, phase=2.83))
    limbs += [brow, bulge, flank, keel, hem]
    for tag, t, pts, turn, odd in (("Fore", 0.24, [(12.0, -11.5), (19.0, -11.5), (24.0, -6.0)], 0.85, 0), ("Hind", 0.80, [(11.0, -36.0), (18.0, -35.0), (22.5, -42.5)], 2.1, 1)):
        gait = dict(STEP, phase=math.pi * (odd + k))
        reach = K.grown(f"{tag}{k}", f"Flank{k}", [K.along(flank, t)[0]] + [L(*q) for q in pts], girth=(1.2, 0.6), design="spar", section=2, step=2.4, sway=gait)
        limbs.append(reach)
        hand(f"{tag}Toe", f"{tag}{k}", pts[-1], turn, gait)
        prisms += K.plates(reach, (0.45,), (0.5, 1.6, 3.6))
    prisms += K.plates(flank, (0.30, 0.46, 0.62, 0.78), (0.6, 1.8, 3.8))
membranes += [K.web("Brow0", "Brow1", 6), K.web("Keel0", "Flank0", 3), K.web("Flank0", "Keel1", 3), K.web("Keel1", "Flank1", 3), K.web("Flank1", "Keel0", 3), K.web("Hem0", "Hem1", 6)]
prisms += K.plates(tail, (0.16, 0.36, 0.56), (0.8, 7.5, 2.2))
prisms.append(K.sting(tail, -91.6, 5.0))
K.stout_all(["Hind#", "Fore#"], limbs, membranes, N, (2.2, 1.6), every=6.0)          # wide enough to see in the game
FORMS = {
    "Time": K.form(limbs, N, "the ceiling run: ribbons off the hind feet.", grow=[("stream", "Hind{k}", 0.95, (0.9, -0.3, -0.9), 38.0)]),
    "Charge": K.form(limbs, N, "the tokay's bite: a great spur at each elbow.", grow=[("blade", "Fore{k}", 0.6, (0.8, -0.3, 1.0), 34.0)], thorns=["Hem{k}"]),
    "Mass": K.form(limbs, N, "the wall itself: every limb braced.", grow=[("prop", "Hem{k}", 0.35, (1.0, -0.4, 0.0), 24.0, -4.0)], struts=[("Fore{k}", 0.5, "Hind{k}", 0.5)]),
    "Space": K.form(limbs, N, "the shed skin: threads let go from its feet.", grow=[("thread", "Fore{k}", 0.95, (0.8, 0.2, 1.0), 42.0), ("thread", "Hind{k}", 0.95, (0.8, -0.2, -1.0), 42.0)]),
}


SPEC = {
    "species": "Gecko",
    "premise": "A gecko flat on a wall: four hands with every toe spread, a wide head, a fat banded tail. It is for a world where every side is up.",
    "role": "predator",
    "symmetry": N,
    "lead": 13.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Gekko gecko (the tokay gecko)", "kept": ["ridged, spread toes", "a broad head on a thin neck", "lidless eyes", "a banded tail"],
              "changed": ["two identical faces", "a sting at the tail's end"], "vessel": "no hull is a lizard"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 27.0, "mouth_reach": 38.0, "attack": "whip", "turn_rate": 8.5, "feel": "It darts, stops dead and darts again. Every side is up."},
}
