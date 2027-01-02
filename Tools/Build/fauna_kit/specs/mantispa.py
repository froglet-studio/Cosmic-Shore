"""The Mantispa: the mantidfly, the front half of a mantis on the back half of a lacewing.

THE REAL ANIMAL (Mantispa styriaca): neither a mantis nor a fly. It grabs with folded arms like a mantis, and its young grow up inside a spider's egg sac.
THE HYPERSEA'S: N = 2, seen from above. Two heavy toothed arms held out in front on a long thin neck, four long clear netted wings, a slim banded body.

PRISMS: 3 along each front wing (6) + 2 along each hind wing (4) + 1 sting = 11.
MOTION (science): the wings beat in two pairs a moment apart; the arms stay folded until they do not.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 66.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -22.0], [0, 0, -44.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

BEAT = {"dir": [0, 1, 0.3], "amp": 7.0, "waves": 0.2, "pow": 1.3}
GRAB = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.1, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 17.0], [0, 0, -LONG - 36.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 18.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.6, 16.4), P(3.4, 18.4), P(7.6, 21.4), P(5.0, 24.6), P(0.3, 26.4)], (1.9, 1.5), 1.5)          # a triangle of a head
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.42)[0]] + [P(*q) for q in loop(8.0, 22.0, 2.1, 2.3, 9)], (1.7, 1.7), 0.9)
    horn = rib(f"Horn{k}", f"Face{k}", [K.along(face, 0.74)[0], P(6.6, 29.0), P(9.4, 32.6)], (0.8, 0.5), 1.8)
    neck = rib(f"Side{k}", None, [P(1.6, 16.4), P(3.0, 13.0), P(2.6, 4.0), P(3.0, -4.0), P(6.4, -9.0), P(6.8, -16.0), P(4.6, -22.0), P(5.4, -32.0), P(4.8, -42.0), P(1.6, -49.0)], (1.9, 1.6), 1.8)          # a long thin neck, then a waist
    limbs += [face, lamp, horn, neck]
    for j in range(6):
        limbs.append(K.hoop(f"Hoop{k}_{j}", neck, a, (6.0, -10.0, -18.0, -27.0, -35.0, -43.0)[j] - S, 0.92, (1.2, 1.2), 2.4))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -13.0, -LONG + 5.0, step=3.0))
    arm = rib(f"Reach{k}", f"Side{k}", [K.along(neck, 0.10)[0], P(10.0, 13.0), P(17.0, 17.0)], (2.2, 2.0), 1.7, sway=GRAB)          # out
    thigh = rib(f"Thigh{k}", f"Reach{k}", [K.along(arm, 0.98)[0], P(21.0, 24.0), P(20.0, 32.0), P(16.0, 38.0)], (5.2, 2.6), 1.6, sway=GRAB)          # the heavy toothed part, forward
    blade = rib(f"Blade{k}", f"Thigh{k}", [K.along(thigh, 0.98)[0], P(11.6, 35.0), P(11.0, 28.0), P(12.6, 22.0)], (2.0, 0.6), 1.6, sway=GRAB)          # and folded back like a knife
    limbs += [arm, thigh, blade]
    for j in range(4):
        q = K.along(thigh, 0.24 + 0.19 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        limbs.append(rib(f"Spur{k}_{j}", f"Thigh{k}", [q, P(r0 - 2.6, z0 - 0.4), P(r0 - 4.6, z0 - 1.2)], (1.3, 0.4), 1.6, sway=GRAB))
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.10 * r)
    for n, (t, pts) in enumerate(((0.36, ((18.0, -2.0), (34.0, -2.0), (48.0, -8.0), (54.0, -17.0))), (0.46, ((16.0, -18.0), (28.0, -23.0), (38.0, -31.0), (41.0, -40.0))))):          # two pairs of long netted wings
        q0, q1 = K.along(neck, t)[0], K.along(neck, t + 0.07)[0]
        tip = pts[-1]
        fore = rib(f"Span{k}_{n}", f"Side{k}", [q0] + [U(*p) for p in pts], (2.2, 1.1), 2.4, sway=BEAT)
        w = (12.0, 12.0)[n]
        back = rib(f"Trail{k}_{n}", f"Side{k}", [q1, U(pts[0][0] - 1.0, pts[0][1] - w * 0.75), U(pts[1][0] - 1.5, pts[1][1] - w * 1.15), U(pts[2][0] - 2.0, pts[2][1] - w * 1.0), U(*tip)], (1.3, 0.9), 2.4, sway=BEAT)
        limbs += [fore, back]
        for j in range(6):          # the net: open panes, no skin
            s = 0.22 + 0.125 * j
            limbs.append(rib(f"Pane{k}_{n}_{j}", f"Span{k}_{n}", [K.along(fore, s)[0], [(u + v) / 2 for u, v in zip(K.along(fore, s + 0.03)[0], K.along(back, s + 0.05)[0])], K.along(back, s + 0.05)[0]], (0.7, 0.7), 3.2, sway=BEAT))
        prisms += K.plates(fore, (0.34, 0.56, 0.78) if n == 0 else (0.42, 0.68), (0.5, 1.6, 4.0))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Span{k}_0", f"Trail{k}_0", 3, every=2.6))
    membranes.append(K.web(f"Span{k}_1", f"Trail{k}_1", 3, every=2.6))
membranes.append(K.web(f"Side0", f"Side1", 4, every=2.6))
prisms.append(K.sting(tail, -LONG - 35.6, 5.0))
SKIN = ["Ridge{k}", "Lamp{k}", "Horn{k}"] + [f"Hoop{{k}}_{j}" for j in range(6)] + [f"Spur{{k}}_{j}" for j in range(4)] + [f"Pane{{k}}_{n}_{j}" for n in range(2) for j in range(6)]
FORMS = {
    "Time": K.form(limbs, N, "two insects, sharing.", grow=[("stream", "Span{k}_0", 0.7, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "the front half has made a decision.", grow=[("blade", "Thigh{k}", 0.6, (1.0, 0.0, -0.3), 4.0)], thorns=["Horn{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "neither half is slowing down.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the mantis is here. The lacewing is parking.", grow=[("thread", "Span{k}_1", 0.7, (1.0, 0.0, 0.3), 16.0)]),
}


SPEC = {
    "species": "Mantispa",
    "premise": "Half of it wants to eat you. The other half is just the lift home.",
    "role": "predator",
    "symmetry": N,
    "lead": 22.6,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Mantidfly (Mantispa styriaca)", "kept": ["heavy toothed arms folded like a mantis's", "four long clear netted wings", "a long thin neck"],
              "changed": ["no up: two faces the same", "a sting on the end of the tail"], "vessel": "no hull folds its arms"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.4, "feel": "Drift in. Unfold."},
}
