"""The Yeti Crab: a pale long-bodied crab holding out two long arms so thick with silky hair that they look like sleeves.

THE REAL ANIMAL (Kiwa hirsuta): it farms bacteria in the hair, waves its arms over the hot vents to feed them, and then combs out its lunch.
THE HYPERSEA'S: N = 2, seen from above. No other crab here is soft.

PRISMS: 2 on the furry arm and 2 round the shell a side, + 1 sting = 9.
MOTION (science): the arms wave slowly out of step, and the hair follows a beat late.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 44.0
FORE = {"dir": [0, 0, 1], "amp": 6.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -29.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

WAVE = {"dir": [0.3, 0, 1], "amp": 7.0, "waves": 0.2, "pow": 1.3}
HAIR = {"dir": [0.5, 0, 1], "amp": 2.0, "waves": 0.6, "pow": 1.2, "phase": 0.9}
STEP = {"dir": [0.2, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.3}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 30.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 5.0


def fur(name, limb, shares, reach, P):
    """Long hair on one side of a limb: separate strands, each bent over toward the tip and lying along the one before."""
    out = []
    for i, s in enumerate(shares):
        c = K.along(limb, s)[0]
        q, w = K.rz(c), K.rz(K.along(limb, min(1.0, s + 0.05))[0])
        l = math.hypot(w[0] - q[0], w[1] - q[1]) or 1.0
        t, n = ((w[0] - q[0]) / l, (w[1] - q[1]) / l), ((w[1] - q[1]) / l, -(w[0] - q[0]) / l)
        h = abs(reach) * (1.0, 0.82, 0.94, 0.74)[i % 4]
        m = 1 if reach > 0 else -1
        at = lambda y, x: P(q[0] + m * n[0] * h * y + t[0] * h * x, q[1] + S + m * n[1] * h * y + t[1] * h * x)
        out.append(rib(f"{name}_{i}", limb["name"], [c, at(0.50, 0.12), at(0.86, 0.46), at(1.0, 1.0)], (0.6, 0.3), 4.4, sway=HAIR))
    return out


for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    shell = rib(f"Shell{k}", None, [P(2.0, 3.2), P(6.0, 1.0), P(8.6, -4.0), P(10.4, -12.0), P(10.0, -21.0), P(6.6, -27.6), P(0.4, -29.4)], (2.0, 1.6), 1.9)
    prow = rib(f"Prow{k}", None, [P(2.0, 3.2), P(1.4, 7.0), P(0.3, 11.0)], (1.4, 0.7), 1.6)
    limbs += [shell, prow]
    arm = rib(f"Reach{k}", f"Shell{k}", [K.along(shell, 0.10)[0], P(11.0, 3.4), P(20.0, 8.4), P(31.0, 9.6), P(43.0, 5.0)], (3.6, 2.4), 2.2, sway=WAVE)
    limbs.append(arm)
    palm = rib(f"Palm{k}", f"Reach{k}", [P(43.0, 5.0), P(46.0, 9.4), P(52.0, 10.6), P(58.6, 6.4), P(52.6, 6.6), P(48.6, 4.4)], (2.4, 1.0), 1.9, sway=WAVE)
    thumb = rib(f"Thumb{k}", f"Reach{k}", [P(43.0, 5.0), P(45.0, 0.0), P(50.0, -2.6), P(56.6, -1.6), P(51.4, 0.6), P(48.6, 4.4)], (2.2, 0.9), 1.9, sway=WAVE)
    limbs += [palm, thumb]
    limbs += fur(f"FurA{k}", arm, [0.13 + 0.076 * i for i in range(11)], 9.0, P)
    limbs += fur(f"FurB{k}", arm, [0.17 + 0.080 * i for i in range(10)], -8.0, P)
    for j, (s, pts) in enumerate(((0.34, ((19.0, -5.0), (28.0, -8.6), (34.0, -16.0))), (0.46, ((20.0, -13.0), (29.0, -20.0), (33.0, -29.0))), (0.58, ((18.6, -21.6), (26.0, -31.0), (27.6, -41.0))))):
        limb = K.leg(f"Stilt{k}_{j}", shell, s, [(r, z - S) for r, z in pts], a, wide=1.5, hook=1.8, lift=0.10, sway=dict(STEP, phase=0.9 * j))
        limbs += limb
    tuck = rib(f"Tuck{k}", f"Shell{k}", [K.along(shell, 0.86)[0], P(6.4, -33.0), P(6.0, -38.6), P(3.0, -42.0), P(0.4, -42.8)], (1.6, 1.2), 1.9)
    limbs.append(tuck)
    for j in range(3):          # the seams of the shell
        z = -7.0 - 7.0 * j
        limbs.append(rib(f"Seam{k}_{j}", "Core", [P(0.2, z), P(4.4, z - 1.4), P((7.6, 8.6, 8.2)[j], z + 0.6)], (1.1, 0.9), 1.9))
    prisms += K.plates(shell, (0.46, 0.64), (0.5, 1.8, 3.8)) + K.plates(K.find(limbs, f"Stilt{k}_1"), (0.20,), (0.5, 1.5, 3.4)) + K.plates(K.find(limbs, f"Stilt{k}_2"), (0.20,), (0.5, 1.5, 3.4))
membranes += [K.web("Shell0", "Shell1", 3), K.web("Tuck0", "Tuck1", 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Palm{k}", f"Thumb{k}",):
        K.fill(outline, limbs, membranes, prisms, across=2, every=9.0)
prisms.append(K.sting(tail, -LONG - 29.6, 5.0))
K.stout_all(["Reach#"], limbs, membranes, N, (2.0, 1.4), every=6.0)          # wide enough to see in the game
SKIN = [f"FurA{{k}}_{i}" for i in range(11)] + [f"FurB{{k}}_{i}" for i in range(10)] + [f"Seam{{k}}_{j}" for j in range(3)] + [f"Stilt{{k}}_{j}Hook" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "a slow wave. It is not to you.", grow=[("stream", "Reach{k}", 0.7, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "it looks so soft. Look at the end of the arm.", grow=[("blade", "Shell{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Reach{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "dressed for somewhere much colder.", grow=[("prop", "Shell{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "both sleeves out, as far as they go.", grow=[("thread", "Palm{k}", 0.6, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "YetiCrab",
    "premise": "It keeps its garden on its arms and it waves to make it grow.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 13.6,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Yeti crab (Kiwa hirsuta)", "kept": ["long arms covered in hair", "a long pale shell", "walks beside the heat"],
              "changed": ["no up: two faces the same", "a sting behind"], "vessel": "no hull wears a coat"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 3.8, "speed_ease": 1.4, "feel": "Sway the arms as you go. The hair is late, so lead it."},
}
