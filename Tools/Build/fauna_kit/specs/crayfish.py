"""The Crayfish: two great pincers in front, a jointed body, and a fan for a tail.

THE REAL ANIMAL (Astacidea): it walks forward behind its claws and flees backward by snapping its tail fan under it. It lives in streams, in burrows, and
blind and white in caves. Its feelers are as long as it is.
THE HYPERSEA'S: N = 2, seen from above, everything in one plane, the walking limbs arched off it. The pincers gape; the fan has five blades.

PRISMS: 1 on each forearm behind the crystal (2) + 4 rings across the jointed body (4) + 1 on each of three walking pairs (6) + 1 on each outer blade of the fan (2) + 1 sting = 15.
MOTION (science): the pincers open and shut slowly; the walking limbs ripple; the fan flexes.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
FLEX = {"dir": [1, 0, 0], "amp": 3.4, "waves": 0.35, "pow": 1.4}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -24.0], [0, 0, -36.0]], girth=(1.6, 1.0), design="core", step=3.4)
spine = K.grown("Spine", "Core", [[0, 0, -36.0], [0, 0, -46.0], [0, 0, -56.0], [0, 0, -64.0]], girth=(1.0, 0.6), design="spar", step=3.4, sway=FLEX)
tail = K.grown("Tail", "Spine", [[0, 0, -64.0], [0, 0, -78.0], [0, 0, -93.0]], girth=(0.4, 0.12), design="whip", step=4.0, sway=dict(FLEX, amp=4.0))
tails = [spine, tail]
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    L = lambda r, z, a=a: K.lifted(r, a, z, K.arch(max(0.0, r - 6.0), 18.0, 7.0, 6.0))
    shell = [(0.8, -4.0), (5.0, -5.4), (7.8, -12.0), (8.0, -22.0), (6.4, -31.0), (0.9, -35.4)]
    flank = K.grown(f"Shell{k}", "Core", [P(*q) for q in shell], girth=(0.8, 0.4), design="rib", section=2, step=2.6)
    beak = K.grown(f"Beak{k}", None, [P(1.2, -2.4), P(4.4, -4.4), P(3.8, 1.6), P(2.0, 7.0), P(0.3, 11.0)], girth=(0.7, 0.4), design="rib", section=2, step=2.2)
    limbs += [flank, beak, K.keel(k, a, "Core", shell, 0.8)]
    grip = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.25, "phase": 1.2 * k}
    arm = K.grown(f"Forearm{k}", f"Shell{k}", [K.along(flank, 0.20)[0], L(14.0, -10.0), L(20.0, -6.0), L(21.0, 0.0)], girth=(1.6, 1.2), design="spar", section=2, step=2.6, sway=grip)
    # the pincer: a fat palm that opens into two curved fingers
    C = lambda r, z, a=a: K.lifted(r, a, z, K.arch(15.0, 18.0, 7.0, 6.0))
    outer = K.grown(f"Outer{k}", f"Forearm{k}", [L(21.0, 0.0), C(26.4, 3.0), C(28.0, 10.0), C(25.4, 17.0), C(20.6, 22.4)], girth=(1.3, 0.3), design="spar", section=2, step=2.4, sway=grip)
    inner = K.grown(f"Inner{k}", f"Forearm{k}", [L(21.0, 0.0), C(16.4, 3.6), C(15.6, 9.0), C(17.0, 14.0), C(17.6, 19.0)], girth=(1.1, 0.3), design="spar", section=2, step=2.4, sway=dict(grip, phase=1.2 * k + 0.5))
    palm = K.grown(f"Palm{k}", f"Forearm{k}", [L(21.0, 0.0), C(21.4, 4.6), C(21.2, 9.6)], girth=(0.7, 0.4), design="spar", section=2, sway=grip)
    limbs += [arm, outer, inner, palm]
    membranes += [K.web(outer, palm, 3), K.web(palm, inner, 3)]
    limbs.append(K.grown(f"Feeler{k}", f"Beak{k}", [K.along(beak, 0.42)[0], P(9.0, 8.0), K.lifted(27.0, a, 24.0 - 12.0, -5.0), K.lifted(43.0, a, 0.0, -8.0), K.lifted(50.0, a, -22.0, -9.0)], girth=(0.5, 0.1), design="whip", step=3.4, sway={"dir": [0, 0, 1], "amp": 5.0, "waves": 0.6}))
    for j, (t, knee, foot) in enumerate(((0.44, (18.0, -14.0), (27.0, -11.0)), (0.58, (18.0, -21.0), (27.0, -24.0)), (0.72, (16.0, -28.0), (24.0, -37.0)))):
        step = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.3, "phase": 1.3 * j + math.pi * k}
        limb = K.grown(f"Stride{k}{j}", f"Shell{k}", [K.along(flank, t)[0], L(*knee), L((knee[0] + foot[0]) / 2, (knee[1] + foot[1]) / 2), L(*foot)], girth=(1.0, 0.2), design="spar", section=2, step=2.8, sway=step)
        limbs.append(limb)
        prisms += K.plates(limb, (0.40,), (0.5, 1.5, 3.6))
    scallop = [(0.8, -36.0)] + [q for j in range(4) for q in ((6.2 - 0.5 * j, -39.0 - 6.8 * j), (4.4 - 0.4 * j, -42.4 - 6.8 * j))]
    hem = K.grown(f"Hem{k}", "Core", [P(*q) for q in scallop], girth=(0.6, 0.4), design="rib", section=2, step=2.4, sway=FLEX)
    limbs.append(hem)
    fan = [K.grown(f"Fan{k}{j}", "Spine", [P(0.6, -62.0), P(1.2 + 4.2 * j, -68.0 + 1.0 * j), P(2.6 + 6.8 * j, -77.0 + 2.6 * j * j)], girth=(0.8, 0.5), design="spar", section=2, step=2.8, sway=dict(FLEX, amp=4.4)) for j in range(3)]
    limbs += fan
    membranes += [K.web(fan[0], fan[1], 3), K.web(fan[1], fan[2], 3)]
    prisms += K.plates(fan[2], (0.62,), (0.6, 2.4, 4.2)) + K.plates(arm, (0.34,), (0.6, 1.9, 4.0))
membranes += [K.web("Beak0", "Beak1", 4), K.web("Keel0", "Shell0", 3), K.web("Shell0", "Keel1", 3), K.web("Keel1", "Shell1", 3), K.web("Shell1", "Keel0", 3), K.web("Hem0", "Hem1", 5), K.web("Fan00", "Fan10", 3)]
prisms += K.plates(spine, (0.08, 0.32, 0.56, 0.80), (1.0, 7.6, 2.6))
prisms.append(K.sting(tail, -92.6, 5.0))

K.stout_all(["Stride#", "Forearm#", "Feeler#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "the snap: ribbons off its fan.", grow=[("stream", "Fan{k}2", 0.96, (0.9, 0.1, -1.0), 38.0)]),
    "Charge": K.form(limbs, N, "come closer: a spur beyond each pincer.", grow=[("blade", "Outer{k}", 0.45, (1.0, 0.1, 0.5), 28.0)], bare=["Stride{k}0", "Stride{k}1", "Stride{k}2", "Palm{k}", "Fan{k}0", "Fan{k}1"]),
    "Mass": K.form(limbs, N, "the burrow's door: claw braced to claw.", grow=[("prop", "Stride{k}2", 0.85, (1.0, -0.5, 0.0), 18.0)], struts=[("Forearm{k}", 0.7, "Stride{k}1", 0.7)]),
    "Space": K.form(limbs, N, "blind and listening: longer feelers.", grow=[("thread", "Outer{k}", 0.55, (1.0, 0.0, 0.8), 40.0), ("thread", "Fan{k}2", 0.96, (0.9, 0.0, -1.0), 42.0)]),
}


SPEC = {
    "species": "Crayfish",
    "premise": "Two great pincers with a jointed body behind them, feelers as long as it is, and a fan it can snap to be gone. It is for streams and for the dark "
               "ends of caves.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 22.6,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Astacidea (the crayfish)", "kept": ["two great pincers", "a jointed body", "a fan of a tail", "long feelers"],
              "changed": ["two identical faces", "a sting beyond the fan"], "vessel": "no hull is a crayfish"},
    "spindles": [core] + limbs + tails,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 25.0, "mouth_reach": 48.0, "attack": "whip", "turn_rate": 5.5, "feel": "Claws first, always. Then a snap and you are somewhere behind."},
}
