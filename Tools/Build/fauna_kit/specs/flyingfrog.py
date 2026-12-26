"""The Flying Frog: a wide-headed frog flung flat in the air, with every hand and foot opened into a sail as big as its head.

THE REAL ANIMAL (Rhacophorus nigropalmatus): it jumps from the top of a tree and steers down on four parachutes of skin between its toes.
THE HYPERSEA'S: N = 2, seen from above. The TreeFrog sits folded on round pads; this one is all spread, and the feet are the picture.

PRISMS: 2 on the flank, 1 on each arm and thigh a side, + 1 sting = 9.
MOTION (science): one kick, then it holds the four sails open and they flutter.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 38.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -13.0], [0, 0, -26.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

SAIL = {"dir": [0.3, 1, 0], "amp": 4.0, "waves": 0.5, "pow": 1.3}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 22.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 5.0


def sail(k, n, root, share, bones, tips, own, P):
    """An arm of two bones that ends in a fan: toes from the wrist, a sheet from toe to toe, a round pad on each."""
    arm = rib(f"{n}{k}", root["name"], [K.along(root, share)[0]] + [P(*q) for q in bones], (2.4, 1.4), 2.0, sway=own)
    out, sheets, toes = [arm], [], []
    for j, (r, z) in enumerate(tips):
        w = bones[-1]
        toe = rib(f"{n}Toe{k}_{j}", f"{n}{k}", [P(*w), P((w[0] + r) / 2 + 0.4, (w[1] + z) / 2), P(r, z)], (1.1, 0.8), 1.8, sway=SAIL)
        pad = rib(f"{n}Pad{k}_{j}", f"{n}Toe{k}_{j}", [P(r, z)] + [P(*q) for q in loop(r + 0.9, z, 0.9, 0.9, 5)], (0.8, 0.8), 0.9, sway=SAIL)
        toes.append(toe)
        out += [toe, pad]
    for u, v in zip(toes, toes[1:]):
        sheets.append(K.web(u, v, 2))
    for j, (u, v) in enumerate(zip(tips, tips[1:])):          # the scalloped hem between two toes
        m = (0.42 * (u[0] + v[0]) + 0.16 * bones[-1][0], 0.42 * (u[1] + v[1]) + 0.16 * bones[-1][1])
        out.append(rib(f"{n}Hem{k}_{j}", f"{n}Toe{k}_{j}", [P(*u), P(*m), P(*v)], (0.8, 0.8), 2.0, sway=SAIL))
    return arm, out, sheets


for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(2.0, 3.0), P(8.4, -0.6), P(9.6, 2.6), P(7.6, 7.6), P(4.4, 11.4), P(0.4, 13.0)], (1.9, 1.5), 1.7)          # a wide blunt head
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.52)[0]] + [P(*q) for q in loop(8.6, 5.2, 2.3, 2.3, 9)], (1.9, 1.8), 1.2)          # the eye stands out past the jaw
    side = rib(f"Side{k}", None, [P(2.0, 3.0), P(8.0, -3.0), P(9.4, -9.0), P(8.0, -18.0), P(5.6, -26.0), P(3.6, -32.0), P(0.5, -36.0)], (1.8, 1.4), 1.9)
    limbs += [cap, lamp, side]
    arm, a1, s1 = sail(k, "Reach", side, 0.22, ((16.0, -6.4), (22.0, 0.4)), ((25.0, 11.4), (32.4, 9.0), (36.0, 1.6), (32.6, -5.6)), FORE, P)
    thigh, a2, s2 = sail(k, "Thigh", side, 0.76, ((17.0, -22.0), (20.0, -36.0), (24.0, -45.0)), ((37.0, -39.0), (39.6, -48.0), (35.0, -56.6), (26.0, -60.0), (18.0, -57.0)), HIND, P)
    limbs += a1 + a2
    membranes += s1 + s2
    for j in range(3):          # spots down the back
        z = -8.0 - 6.6 * j
        limbs.append(rib(f"Spot{k}_{j}", "Core", [[0, 0, z - S], P(2.0, z)] + [P(3.4 - 1.4 * math.cos(u * 0.9), z + 1.3 * math.sin(u * 0.9)) for u in range(1, 8)], (0.8, 1.2), 1.6))
    prisms += K.plates(side, (0.34, 0.56), (0.5, 1.7, 3.6)) + K.plates(arm, (0.55,), (0.5, 1.6, 3.4)) + K.plates(thigh, (0.62,), (0.5, 1.6, 3.6))
membranes += [K.web("Side0", "Side1", 3), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 21.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Spot{{k}}_{j}" for j in range(3)] + [f"ReachPad{{k}}_{j}" for j in range(4)] + [f"ThighPad{{k}}_{j}" for j in range(5)] + [f"ReachHem{{k}}_{j}" for j in range(3)] + [f"ThighHem{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "off the branch. Now steer.", grow=[("stream", "Thigh{k}", 0.6, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "all four hands open, and every one of them sticks.", grow=[("blade", "Side{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Reach{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a pillow with four kites.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "so much hand, so little frog.", grow=[("thread", "Reach{k}", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "FlyingFrog",
    "premise": "It fell out of a tree on purpose, and it has been improving at it for a long time.",
    "role": "predator",
    "symmetry": N,
    "lead": 9.4,
    "sway_hz": 1.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Wallace's flying frog (Rhacophorus nigropalmatus)", "kept": ["four feet opened into sails", "round pads on the toes", "a wide blunt head"],
              "changed": ["no up: two faces the same", "a sting behind"], "vessel": "no hull flies on its feet"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 12.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 1.4, "feel": "One kick and hold. Tip a foot to turn."},
}

K.solid(SPEC, hoops=2, line=False)          # drawn flat, then given its thickness
