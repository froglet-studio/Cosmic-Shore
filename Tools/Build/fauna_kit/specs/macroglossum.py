"""The Macroglossum: the hummingbird hawk-moth, a moth that has talked everyone into thinking it is a bird.

THE REAL ANIMAL (Macroglossum stellatarum): it hovers in daylight at a flower and drinks through a tongue as long as itself. The tail opens like a fan.
THE HYPERSEA'S: N = 2, seen from above, the heart far out along the tongue. A long straight tongue, clubbed feelers, narrow swept wings over small round ones, a plump banded body and a brush of a tail.

PRISMS: 3 along each fore wing (6) + 1 on each hind wing (2) + 2 down the flank a side (4) + 1 sting = 13.
MOTION (science): the wings blur in short fast strokes and everything else holds still.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 62.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -21.0], [0, 0, -42.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

BUZZ = {"dir": [0, 1, 0.2], "amp": 7.0, "waves": 0.15, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 30.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 24.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    tongue = rib(f"Tongue{k}", None, [P(1.1, 23.0), P(1.1, 34.0), P(0.8, 45.0)], (0.9, 0.5), 2.4)          # the free half
    straw = rib(f"Straw{k}", None, [P(1.1, 23.0), P(1.1, 16.0), P(1.4, 9.4)], (0.9, 1.3), 2.2)          # and back to the head
    face = rib(f"Face{k}", f"Straw{k}", [K.along(straw, 0.98)[0], P(5.0, 7.6), P(5.8, 3.0), P(4.0, -0.6)], (2.0, 1.8), 1.5)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.40)[0]] + [P(*q) for q in loop(6.8, 5.6, 1.8, 2.0, 8)], (1.7, 1.7), 0.9)
    feel = rib(f"Feeler{k}", f"Face{k}", [K.along(face, 0.22)[0], P(8.0, 13.0), P(14.0, 19.0), P(19.0, 23.6)], (0.9, 2.4), 1.8)          # a club at the end
    side = rib(f"Side{k}", f"Face{k}", [K.along(face, 0.98)[0], P(9.0, -4.0), P(10.4, -11.0), P(9.4, -20.0), P(7.0, -29.0), P(4.6, -36.0)], (2.1, 1.7), 1.7)
    limbs += [tongue, straw, face, lamp, feel, side]
    for j in range(6):          # a plump, banded body
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (-4.0, -10.0, -16.0, -22.0, -28.0, -34.0)[j] - S, 0.92, (1.4, 1.4), 2.4))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -29.0, -LONG + 4.0, step=3.0))
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.10 * r)
    q0, q1, q2 = K.along(side, 0.10)[0], K.along(side, 0.30)[0], K.along(side, 0.46)[0]
    fore = rib(f"Span{k}", f"Side{k}", [q0, U(22.0, 4.0), U(36.0, 1.0), U(48.0, -7.0)], (2.8, 1.2), 2.2, sway=BUZZ)
    trail = rib(f"Trail{k}", f"Side{k}", [q1, U(20.0, -9.0), U(33.0, -10.0), U(48.0, -7.0)], (1.4, 0.9), 2.2, sway=BUZZ)
    vein = rib(f"Vein{k}", f"Side{k}", [K.along(side, 0.20)[0], U(21.0, -2.4), U(34.6, -4.6), U(47.0, -7.0)], (1.1, 0.7), 2.4, sway=BUZZ)
    hind = rib(f"Hind{k}", f"Side{k}", [q1, U(19.0, -12.6), U(27.0, -17.0), U(27.6, -23.0)], (2.0, 1.0), 1.9, sway=BUZZ)
    hem = rib(f"Hem{k}", f"Side{k}", [q2, U(15.0, -23.0), U(22.0, -26.6), U(27.6, -23.0)], (1.4, 0.9), 1.9, sway=BUZZ)
    limbs += [fore, trail, vein, hind, hem]
    membranes += [K.web(f"Span{k}", f"Vein{k}", 2), K.web(f"Vein{k}", f"Trail{k}", 2), K.web(f"Hind{k}", f"Hem{k}", 2)]
    for j in range(5):          # the brush
        r, z = ((2.6, -56.0), (7.0, -55.4), (11.4, -53.4), (15.0, -50.0), (17.4, -45.4))[j]
        limbs.append(rib(f"Fan{k}_{j}", f"Side{k}", [K.along(side, 0.98 - 0.02 * j)[0], P((4.6 + r) / 2, (-36.0 + z) / 2), P(r, z)], (1.2, 2.0), 2.0, sway=SWING))
    prisms += K.plates(fore, (0.32, 0.55, 0.78), (0.5, 1.7, 4.0)) + K.plates(hind, (0.66,), (0.5, 1.6, 3.6)) + K.plates(side, (0.62, 0.82), (0.5, 1.7, 3.8))
membranes += [K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 29.6, 5.0))
SKIN = ["Ridge{k}", "Lamp{k}", "Feeler{k}", "Trail{k}", "Vein{k}", "Hem{k}"] + [f"Hoop{{k}}_{j}" for j in range(6)] + [f"Fan{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "eighty beats while you read this.", grow=[("stream", "Span{k}", 0.7, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "a straw is only polite until it is pointed at you.", grow=[("blade", "Tongue{k}", 0.6, (1.0, 0.0, -0.3), 4.0)], thorns=["Fan{k}_4"], bare=SKIN),
    "Mass": K.form(limbs, N, "it found the good flower.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the tongue has been here since spring. Here is the moth.", grow=[("thread", "Fan{k}_1", 0.7, (1.0, 0.0, 0.3), 14.0)]),
}


SPEC = {
    "species": "Macroglossum",
    "premise": "You called it a hummingbird. It let you.",
    "role": "pollinator",
    "symmetry": N,
    "lead": 22.0,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Hummingbird hawk-moth (Macroglossum stellatarum)", "kept": ["a tongue as long as itself", "narrow wings over small round ones", "a plump banded body with a brush of a tail"],
              "changed": ["no up: two faces the same", "the heart sits far out on the tongue"], "vessel": "no hull drinks"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 28.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 8.0, "speed_ease": 1.4, "feel": "Hover. Dip. Be somewhere else."},
}
