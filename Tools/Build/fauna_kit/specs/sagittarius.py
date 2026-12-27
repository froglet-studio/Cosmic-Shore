"""The Sagittarius: the secretary bird, long quills behind its ears and legs that go on past its tail.

THE REAL ANIMAL (Sagittarius serpentarius): a bird of prey that walks. It has the legs of a crane, and it stamps on snakes.
THE HYPERSEA'S: N = 2, seen from above. Broad square wings, a fan of loose quills round the neck, two long legs trailing with the feet closed.

PRISMS: 4 along each wing (8) + 1 on each leg (2) + 1 sting = 11.
MOTION (science): slow deep beats and long glides; the quills lift and the legs trail.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 60.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -40.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

BEAT = {"dir": [0, 1, 0.3], "amp": 9.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 34.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 16.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.6, 14.4), P(4.4, 19.0), P(4.8, 24.0), P(3.0, 28.4), P(1.6, 31.0), P(0.3, 34.6)], (1.8, 1.4), 1.6)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.45)[0]] + [P(*q) for q in loop(6.4, 24.6, 1.6, 1.8, 8)], (1.4, 1.4), 1.0)
    side = rib(f"Side{k}", None, [P(1.6, 14.4), P(5.6, 8.0), P(7.6, -2.0), P(7.0, -14.0), P(4.4, -27.0), P(1.8, -37.0)], (2.0, 1.7), 1.8)
    limbs += [face, lamp, side]
    for j in range(3):          # the quills: bare shafts, each with a dark paddle at its end
        r1, z1 = ((17.0, 27.0), (22.4, 22.4), (25.0, 16.6))[j]
        d = math.atan2(z1 - 19.0, r1 - 4.0)
        q = rib(f"Quill{k}_{j}", f"Face{k}", [K.along(face, 0.22 + 0.05 * j)[0], P((4.0 + r1) / 2, (19.0 + z1) / 2 + 0.6), P(r1, z1)], (1.0, 1.0), 3.6)
        limbs += [q, rib(f"Blot{k}_{j}", f"Quill{k}_{j}", [P(r1 + math.cos(d) * u - math.sin(d) * w, z1 + math.sin(d) * u + math.cos(d) * w) for u, w in ((0, 0), (2.6, 1.7), (5.6, 0.2), (2.6, -1.7), (0.2, -0.2))], (1.6, 1.2), 2.4)]
    for j in range(4):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (5.0, -5.0, -15.0, -26.0)[j] - S, 0.85, (1.2, 1.2), 2.6))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -9.0, -LONG + 1.0, step=3.0))
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.13 * r)
    wing = rib(f"Span{k}", f"Side{k}", [K.along(side, 0.22)[0], U(20.0, 9.0), U(36.0, 8.0), U(50.0, 3.0), U(59.0, -4.0)], (2.8, 1.4), 2.3, sway=BEAT)
    limbs.append(wing)
    for j in range(8):          # flight feathers, square across the back and fingered at the tip
        t = 0.05 + 0.133 * j
        q = K.along(wing, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        out = max(0.0, (j - 3) / 4.0)
        limbs.append(rib(f"Vane{k}_{j}", f"Span{k}", [q, U(r0 + 1.0 + 3.0 * out, z0 - 11.0 + 2.0 * out), U(r0 + 0.6 + 9.0 * out, z0 - 23.0 + 7.0 * out)], (1.9, 0.8), 3.4, sway=BEAT))
    membranes += [K.web(f"Vane{k}_{j}", f"Vane{k}_{j + 1}", 2) for j in range(5)]
    leg = rib(f"Shank{k}", f"Side{k}", [K.along(side, 0.74)[0], P(8.0, -31.0), P(7.4, -48.0), P(9.0, -66.0), P(8.4, -80.0)], (2.4, 1.0), 2.6)          # and on, past the tail
    limbs.append(leg)
    for j, (r, z) in enumerate(((5.8, -87.0), (8.6, -89.0), (11.4, -87.0))):
        limbs.append(rib(f"Toe{k}_{j}", f"Shank{k}", [K.along(leg, 0.99)[0], P((8.4 + r) / 2, (-80.0 + z) / 2), P(r, z)], (1.3, 0.6), 1.8))
    fan = [rib(f"Fan{k}_{j}", "Core", [[0, 0, -LONG + 3.0 - 0.4 * j], P(1.8 + 3.0 * j, -47.0), P(1.6 + 7.4 * j, -59.0 + 5.0 * j)], (1.7, 0.8), 2.0, sway=SWING) for j in range(2)]
    limbs += fan
    membranes += [K.web(f"Fan{k}_{j}", f"Fan{k}_{j + 1}", 2) for j in range(1)]
    prisms += K.plates(wing, (0.22, 0.42, 0.62, 0.80), (0.5, 1.8, 4.2)) + K.plates(leg, (0.50,), (0.5, 1.4, 3.6))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 33.6, 5.2))
SKIN = ["Ridge{k}", "Lamp{k}"] + [f"Quill{{k}}_{j}" for j in range(3)] + [f"Blot{{k}}_{j}" for j in range(3)] + [f"Hoop{{k}}_{j}" for j in range(4)] + [f"Fan{{k}}_{j}" for j in range(2)] + [f"Toe{{k}}_{j}" for j in range(3)]

K.stout_all(["Shank#", "Span#", "Toe#_#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "the minutes have been taken.", grow=[("stream", "Span{k}", 0.7, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "it has found a snake, and it has the legs for it.", grow=[("blade", "Span{k}", 0.9, (1.0, 0.0, -0.3), 5.0)], thorns=["Fan{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "more quills. There is a great deal to write down.", grow=[("prop", "Span{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the feet are due shortly.", grow=[("thread", "Shank{k}", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Sagittarius",
    "premise": "It has a pen behind each ear and no intention of writing any of this down.",
    "role": "predator",
    "symmetry": N,
    "lead": 19.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Secretary bird (Sagittarius serpentarius)", "kept": ["loose quills with dark ends round the neck", "legs longer than the tail", "broad wings, fingered at the tips"],
              "changed": ["no up: two faces the same", "a sting on the end of the tail"], "vessel": "no hull has legs"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 28.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Glide. Stamp. Glide."},
}
