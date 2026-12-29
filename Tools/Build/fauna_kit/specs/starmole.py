"""The Star Mole: two great digging hands and a star where its nose should be.

THE REAL ANIMAL (Condylura cristata, the star-nosed mole): twenty-two fleshy rays round the nostrils touch a dozen things a second. It has no use for light. The
hands are wider than the head and turned palm outward.
THE HYPERSEA'S: N = 2, seen from above. The star opens round the crystal's path; the hands are shovels with five claws; the trunk is a barrel, the tail a brush.

PRISMS: 5 down the back + 2 on each hand (4) + 1 on each hind limb (2) + 2 on the tail + 1 sting = 14.
MOTION (science): the hands dig by turns, the rays of the star never stop.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -16.0], [0, 0, -32.0], [0, 0, -48.0]], girth=(1.8, 1.0), design="core", step=3.6)
tail = K.grown("Tail", "Core", [[0, 0, -48.0], [0, 0, -62.0], [0, 0, -80.0]], girth=(1.3, 0.2), design="rachis", step=3.6, sway={"dir": [0, 1, 0], "amp": 4.0, "waves": 0.5}, barbs={"count": 9, "length": [2.0, 3.0], "angle": 50.0})
tails = [tail]
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    L = lambda r, z, a=a: K.lifted(r, a, z, K.arch(max(0.0, r - 9.0), 20.0, 3.0, 6.0))
    snout = K.grown(f"Snout{k}", None, [P(1.2, -2.0), P(5.6, -3.4), P(4.2, 1.0), P(2.4, 4.8), P(1.3, 8.0)], girth=(0.9, 0.8), design="rib", section=2, step=2.0)
    limbs.append(snout)
    for j in range(6):                                                                     # the star: six fat rays a side, spread in the plan and cupped off it
        th = math.pi / 2 * (1 - (j + 0.5) / 3.0)                                            # from straight ahead to swept back
        off = 5.0 * (1 if j % 2 else -1)
        ray = [P(1.3, 8.0), K.lifted(1.3 + 5.0 * math.cos(th * 0.8), a, 8.0 + 5.0 * math.sin(th * 0.8), off * 0.4), K.lifted(1.3 + 11.0 * math.cos(th * 0.92), a, 8.0 + 9.4 * math.sin(th * 0.92), off)]
        limbs.append(K.grown(f"Star{k}{j}", f"Snout{k}", ray, girth=(1.6, 0.9), design="spar", section=2, step=2.4, sway={"dir": [0, 0, 1], "amp": 1.6, "waves": 0.3, "phase": 1.1 * j}))
    line = [(1.2, -2.6), (6.6, -4.6), (11.6, -12.0), (13.4, -23.0), (12.4, -34.0), (7.8, -44.0), (1.0, -48.0)]
    flank = K.grown(f"Flank{k}", "Core", [P(*q) for q in line], girth=(0.8, 0.5), design="rib", section=2, step=2.8)
    limbs += [flank, K.keel(k, a, "Core", line, 0.75)]
    dig = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.15, "phase": math.pi * k}
    arm = K.grown(f"Arm{k}", f"Flank{k}", [K.along(flank, 0.20)[0], L(13.6, -7.0), L(17.0, -5.0)], girth=(2.4, 2.0), design="spar", section=2, step=2.4, sway=dig)
    limbs.append(arm)
    claws = []
    for j, (kn, tip) in enumerate((((19.0, 2.0), (17.4, 10.0)), ((22.6, 1.6), (23.6, 10.6)), ((25.0, -1.0), (29.4, 6.6)), ((25.6, -4.6), (32.6, -0.6)), ((24.0, -8.4), (31.0, -8.6)))):
        claws.append(K.grown(f"Claw{k}{j}", f"Arm{k}", [L(17.0, -5.0), L(*kn), L(*tip)], girth=(1.4, 0.2), design="spar", section=2, step=2.6, sway=dig))
    limbs += claws
    membranes += [K.web(claws[j], claws[j + 1], 3) for j in range(4)]
    prisms += K.plates(arm, (0.66,), (0.8, 3.0, 4.0)) + K.plates(claws[4], (0.55,), (0.8, 2.2, 4.0))
    hind = K.grown(f"Hind{k}", f"Flank{k}", [K.along(flank, 0.74)[0], L(17.0, -39.0), L(20.4, -45.0)], girth=(1.4, 0.8), design="spar", section=2, step=2.6, sway=dict(dig, amp=2.0))
    limbs.append(hind)
    limbs += [K.grown(f"Toe{k}{j}", f"Hind{k}", [L(20.4, -45.0), L(20.4 + 6.0 * math.sin(q), -45.0 + 6.0 * math.cos(q))], girth=(0.7, 0.15), design="spar", section=2, sway=dict(dig, amp=2.0)) for j, q in enumerate((1.5, 2.1, 2.7))]
    prisms += K.plates(hind, (0.5,), (0.6, 1.8, 3.4))
membranes += [K.web("Snout0", "Snout1", 4), K.web("Keel0", "Flank0", 3), K.web("Flank0", "Keel1", 3), K.web("Keel1", "Flank1", 3), K.web("Flank1", "Keel0", 3)]
prisms += K.plates(core, (0.28, 0.42, 0.56, 0.70, 0.84), (1.0, 7.6, 3.4)) + K.plates(tail, (0.24, 0.50), (0.8, 2.6, 4.0))
prisms.append(K.sting(tail, -79.6, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "a dozen touches a second: ribbons off its hind limbs.", grow=[("stream", "Hind{k}", 0.95, (1.0, 0.1, -0.9), 32.0)]),
    "Charge": K.form(limbs, N, "one claw too many.", grow=[("blade", "Arm{k}", 0.6, (0.7, 0.8, 0.5), 28.0)], bare=["Star{k}0", "Star{k}2", "Star{k}4", "Toe{k}0", "Toe{k}1", "Toe{k}2"]),
    "Mass": K.form(limbs, N, "holding the roof up.", grow=[("prop", "Claw{k}3", 0.6, (1.0, -0.5, 0.0), 16.0)], struts=[("Claw{k}4", 0.5, "Hind{k}", 0.8)]),
    "Space": K.form(limbs, N, "it feels the whole cave at once.", grow=[("thread", "Claw{k}3", 0.96, (1.0, 0.2, -0.2), 40.0), ("thread", "Hind{k}", 0.96, (1.0, 0.0, -0.7), 36.0)]),
}


SPEC = {
    "species": "StarMole",
    "premise": "Two great digging hands, a barrel of a body, and a star of fat rays where its nose should be. It has no use for light and knows exactly where everything is.",
    "role": "predator",
    "symmetry": N,
    "lead": 17.6,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Condylura cristata (the star-nosed mole)", "kept": ["a star of touching rays", "spade hands with five claws", "a barrel of a trunk", "a brush of a tail"],
              "changed": ["two identical faces", "a sting at the tail's end"], "vessel": "no hull is a mole"},
    "spindles": [core] + limbs + tails,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 44.0, "attack": "whip", "turn_rate": 5.6, "feel": "Shove, shove, shove. Everything in front of you gives way."},
}
