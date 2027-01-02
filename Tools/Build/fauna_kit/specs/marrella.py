"""The Marrella: a small face under four great swept horns, two that curve out and back like a bow and two that run straight down its back, with two long feelers in front and a feathered fringe of limbs behind.

THE REAL ANIMAL (Marrella splendens): the commonest animal in the Burgess Shale, and its horns shone in all the colours of a soap bubble.
THE HYPERSEA'S: N = 2, seen from above. The horns make the outline; the animal is the fringe inside them.

PRISMS: 3 on the outer horn and 2 on the inner a side, + 1 sting = 11.
MOTION (science): the fringe beats in a quick wave and the horns hold it level.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 34.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -23.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)

FEEL = {"dir": [0, 1, 0], "amp": 2.6, "waves": 0.6, "pow": 1.4}
BEAT = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.4, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Cap{k}", None, [P(0.3, -1.8), P(0.3, 5.6), P(2.4, 5.4), P(4.6, 3.0), P(5.2, -0.6), P(4.0, -4.4), P(0.4, -5.6)], (1.6, 1.3), 1.5)
    outer = rib(f"Bow{k}", f"Cap{k}", [K.along(face, 0.46)[0], P(10.6, 4.8), P(17.0, 1.0), P(22.0, -7.0), P(24.6, -18.0), P(24.4, -30.0), P(21.6, -41.0), P(21.0, -30.0), P(20.4, -19.0), P(17.6, -9.6), P(13.0, -3.0), P(8.4, -1.0), K.along(face, 0.66)[0]], (1.7, 1.2), 2.4)
    inner = rib(f"Quill{k}", f"Cap{k}", [K.along(face, 0.74)[0], P(8.0, -7.6), P(10.8, -17.0), P(11.6, -29.0), P(10.4, -42.0), P(8.6, -29.6), P(7.8, -18.0), P(5.4, -9.4), K.along(face, 0.86)[0]], (1.5, 1.1), 2.4)
    feel = rib(f"Feeler{k}", f"Cap{k}", [K.along(face, 0.30)[0], P(5.4, 9.4), P(10.0, 13.0), P(17.0, 14.0), P(24.0, 10.6)], (1.1, 0.4), 2.0, sway=FEEL)
    oar = rib(f"Oar{k}", f"Cap{k}", [K.along(face, 0.36)[0], P(8.0, 7.6), P(12.6, 7.6), P(16.0, 5.0), P(12.4, 6.0), P(7.8, 5.6), K.along(face, 0.42)[0]], (1.2, 0.7), 1.8, sway=FEEL)
    limbs += [face, outer, inner, feel, oar]
    side = rib(f"Side{k}", "Core", [P(0.4, -5.8), P(2.6, -7.0), P(2.6, -16.0), P(1.8, -26.0), P(0.6, -LONG)], (1.1, 0.9), 1.8)
    limbs.append(side)
    for j in range(12):          # the fringe: each limb a pair of fine barbs, shorter toward the tail
        s = 0.12 + 0.068 * j
        q = K.rz(K.along(side, s)[0])
        w = 15.0 - 0.95 * j
        limbs.append(rib(f"Fringe{k}_{j}", f"Side{k}", [K.along(side, s)[0], P(q[0] + w * 0.5, q[1] + 0.4), P(q[0] + w, q[1] - 3.4), P(q[0] + w * 0.5, q[1] - 1.4), K.along(side, min(1.0, s + 0.03))[0]], (0.9, 0.5), 2.4, sway=dict(BEAT, phase=0.6 * j)))
    prisms += K.plates(outer, (0.22, 0.32, 0.41), (0.5, 1.6, 3.4)) + K.plates(inner, (0.20, 0.34), (0.5, 1.4, 3.2))
membranes += [K.web("Cap0", "Cap1", 2), K.web("Side0", "Side1", 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Bow{k}", f"Quill{k}",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = ["Oar{k}"] + [f"Fringe{{k}}_{j}" for j in range(12)]
FORMS = {
    "Time": K.form(limbs, N, "a soap bubble went past, very fast.", grow=[("stream", "Bow{k}", 0.48, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "four horns, and all of them mean it.", grow=[("blade", "Quill{k}", 0.4, (1.0, 0.0, -0.3), 4.0)], thorns=["Side{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the commonest thing in the sea, once.", grow=[("prop", "Bow{k}", 0.3, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "all the colours, and nobody there yet to see them.", grow=[("thread", "Feeler{k}", 0.97, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Marrella",
    "premise": "A small face under four great swept horns, two like a bow and two straight down its back, with a feathered fringe beating inside them. Once it was the commonest thing in the sea.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 14.0,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Marrella splendens", "kept": ["two pairs of swept horns", "long feelers", "the feathered fringe of limbs"],
              "changed": ["no up: two faces the same", "a sting between the horns"], "vessel": "no hull hides inside its own horns"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 28.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 1.4, "feel": "Light and quick. The horns keep it level while the fringe does all the work."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
