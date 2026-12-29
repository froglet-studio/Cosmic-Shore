"""The Cowfish: a hard box of a body laid out in tiles, two long horns off the front like a cow's, two more at the back corners, little round fins that whirr, and a thin stalk with a fan of a tail.

THE REAL ANIMAL (Lactoria cornuta): armour all in one piece, so only the fins and the tail can move.
THE HYPERSEA'S: N = 2, seen from above. No other fish here is a box.

PRISMS: 2 on the box and 1 on each horn a side, + 1 sting = 9.
MOTION (science): the box never bends; the side fins whirr and the tail sculls.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 32.0
FORE = {"dir": [0, 0, 1], "amp": 7.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -11.0], [0, 0, -21.0], [0, 0, -LONG]], girth=(1.5, 0.9), design="core", step=2.8)

WAVE = {"dir": [0, 1, 0], "amp": 7.0, "waves": 0.5, "pow": 1.8}
S = 6.5
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 15.0], [0, 0, -LONG - 30.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=WAVE)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Prow{k}", None, [P(2.0, 4.8), P(1.8, 7.0), P(0.2, 8.0)], (1.4, 1.1), 1.2)
    side = rib(f"Box{k}", None, [P(2.0, 4.8), P(4.6, 4.4), P(7.6, 1.6), P(8.6, -4.0), P(9.6, -12.0), P(10.6, -21.0), P(10.8, -24.0), P(5.6, -26.0), P(1.6, -29.0)], (1.8, 1.2), 2.0)
    lamp = rib(f"Lamp{k}", f"Box{k}", [K.along(side, 0.17)[0]] + [P(*q) for q in loop(5.6, 0.2, 1.7, 1.8, 9)], (1.6, 1.6), 1.0)
    horn = rib(f"Horn{k}", f"Box{k}", [K.along(side, 0.05)[0], P(4.5, 9.4), P(5.6, 15.0), P(7.2, 22.0), P(6.7, 14.6), P(6.2, 8.6), K.along(side, 0.12)[0]], (0.8, 0.7), 1.7)
    spur = rib(f"Spur{k}", f"Box{k}", [K.along(side, 0.66)[0], P(11.6, -28.0), P(12.6, -34.0), P(13.8, -41.0), P(11.2, -34.0), P(9.4, -29.0), K.along(side, 0.77)[0]], (0.8, 0.7), 1.8)
    limbs += [face, side, lamp, horn, spur]
    for j, (r0, w, n, start) in enumerate(((2.5, 1.0, 9, -3.4), (6.2, -1.0, 9, -3.4))):          # the tiles: two zigzags that close six-sided cells between them
        zig = [P(r0 + (w if (i // 2) % 2 else -w), start - 2.35 * i) for i in range(n)]
        limbs.append(rib(f"Tile{k}_{j}", "Core" if j == 0 else f"Tile{k}_0", ([P(0.5, start)] if j == 0 else [K.polar(1.6, a, start - S)]) + zig, (1.0, 1.0), 1.7))
    for j in range(4):
        q = K.along(side, 0.27 + 0.085 * j)[0]
        c = K.rz(q)
        limbs.append(rib(f"Seam{k}_{j}", f"Box{k}", [q, K.polar(7.2 if j % 2 else 5.4, a, c[1] + 0.3)], (0.9, 0.9), 1.4))
    fin = rib(f"Whirr{k}", f"Box{k}", [K.along(side, 0.36)[0], P(12.4, -8.0), P(14.8, -11.0), P(14.6, -14.6), P(12.2, -14.6), K.along(side, 0.44)[0]], (1.0, 0.7), 1.7, sway=FORE)
    rays = [rib(f"Ray{k}_{j}", f"Box{k}", [K.along(side, 0.39 + 0.03 * j)[0], P(r, z)], (0.6, 0.4), 2.0, sway=FORE) for j, (r, z) in enumerate(((13.8, -11.4), (13.2, -13.6)))]
    stalk = rib(f"Stalk{k}", f"Box{k}", [K.along(side, 1.0)[0], P(1.4, -36.0), P(1.4, -42.0), P(4.0, -49.0), P(5.0, -57.0), P(0.4, -59.0)], (1.2, 0.8), 2.0, sway=WAVE)
    limbs += [fin] + rays + [stalk]
    for j, (r, z) in enumerate(((1.3, -58.0), (3.0, -57.2))):
        limbs.append(rib(f"Fan{k}_{j}", f"Stalk{k}", [K.along(stalk, 0.40)[0], P(0.7 * r + 0.3, -50.0), P(r, z)], (0.7, 0.5), 2.0, sway=WAVE))
    prisms += K.plates(side, (0.30, 0.52), (0.5, 1.7, 3.6)) + K.plates(spur, (0.24,), (0.5, 1.2, 2.8)) + K.plates(fin, (0.30,), (0.5, 1.2, 2.6))
membranes += [K.web("Box0", "Box1", 2)]
prisms.append(K.sting(tail, -LONG - 29.6, 5.0))
SKIN = ["Lamp{k}", "Ray{k}_0", "Ray{k}_1", "Fan{k}_0", "Fan{k}_1"] + [f"Tile{{k}}_{j}" for j in range(2)] + [f"Seam{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "a small box, leaving.", grow=[("stream", "Whirr{k}", 0.5, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "four corners, all of them sharp.", grow=[("blade", "Box{k}", 0.45, (1.0, 0.0, -0.3), 5.0)], thorns=["Spur{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "packed very well.", grow=[("prop", "Box{k}", 0.45, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "what is in the box?", grow=[("thread", "Whirr{k}", 0.5, (1.0, 0.0, 0.3), 26.0)]),
}


SPEC = {
    "species": "Cowfish",
    "premise": "A box with horns. It hums when it is worried. It is quite often worried.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 15.7,
    "sway_hz": 2.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Longhorn cowfish (Lactoria cornuta)", "kept": ["two long horns in front", "two spurs behind", "a hard tiled box", "small whirring fins"],
              "changed": ["no up: two faces the same", "a sting past the fan"], "vessel": "no hull is a box with horns"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "It hovers, turns on the spot and hums. The box does not bend, so steer with the tail."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
