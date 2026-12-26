"""The Vulture: broad plank wings with long open fingers, a bare thin neck out of a thick ruff, and a short wedge of a tail.

THE REAL ANIMAL (Gyps fulvus): it turns for hours without a beat, wings held flat, the longest feathers parted like fingers.
THE HYPERSEA'S: N = 2, seen from above, soaring.

PRISMS: 3 on the front edge of the wing, 2 on the fingers, 1 on the tail = 6 a side, + 1 sting = 13.
MOTION (science): it soars. One slow beat, then nothing for a long time.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 30.0
FORE = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

FLAP = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 18.0]], girth=(0.7, 0.2), design="spar", step=2.4, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, a=a: K.lifted(r, a, z, 0.12 * r)
    crown = rib(f"Crown{k}", None, [P(0.3, -1.8), P(0.3, 8.6), P(1.4, 7.4), P(1.7, 4.2), P(2.9, 1.8), P(2.9, -1.6), P(1.6, -4.4), P(1.5, -9.0)], (0.9, 0.8), 1.5)
    hook = rib(f"Hook{k}", f"Crown{k}", [K.along(crown, 0.50)[0], P(0.5, 4.8), P(0.3, 6.4)], (0.9, 0.6), 1.0)
    lamp = rib(f"Lamp{k}", f"Crown{k}", [K.along(crown, 0.64)[0]] + [P(*q) for q in loop(1.9, 0.2, 0.6, 0.6, 7)], (0.9, 0.9), 0.7)
    limbs += [crown, hook, lamp]
    for j, (r, z) in enumerate(((3.6, -6.6), (6.0, -7.4), (7.6, -9.6), (7.8, -12.6))):          # the ruff, one thick tuft after another
        limbs.append(rib(f"Ruff{k}_{j}", "Core", [P(0.5, -9.0 - 0.7 * j), P(0.55 * r, 0.5 * (z - 9.0) + 0.6), P(r, z), P(0.7 * r, z - 1.8), P(0.6, -10.4 - 0.7 * j)], (0.9, 0.9), 1.3))
    side = rib(f"Side{k}", "Core", [P(0.6, -11.0), P(5.4, -13.0), P(6.8, -18.0), P(5.0, -25.0), P(2.0, -LONG)], (1.2, 0.9), 2.0)
    limbs.append(side)
    lead = rib(f"Lead{k}", "Core", [P(0.6, -11.6), U(9.0, -9.0), U(19.0, -5.0), U(29.0, -4.6), U(39.0, -8.0), U(46.0, -12.0)], (1.7, 0.9), 2.8, sway=FLAP)
    hem = [P(0.6, -23.0)]
    for r, z in ((8.0, -26.0), (14.0, -27.4), (20.0, -28.4), (26.0, -28.6), (32.0, -28.0), (37.0, -26.4)):
        hem += [U(r - 1.8, z + 2.6), U(r, z)]
    hind = rib(f"Hind{k}", "Core", hem + [U(40.0, -22.0), U(45.6, -12.8)], (0.9, 0.6), 2.4, sway=FLAP)
    limbs += [lead, hind]
    membranes.append(K.web(lead, hind, 6))
    fingers = []
    for j, (t, tip) in enumerate(((0.99, (60.0, -13.0)), (0.97, (59.6, -19.0)), (0.94, (57.0, -24.6)), (0.90, (53.0, -29.0)), (0.86, (48.0, -32.0)))):          # five open fingers
        q = K.along(lead if j < 3 else hind, t if j < 3 else (0.93 if j == 3 else 0.88))[0]
        r0, z0 = math.hypot(q[0], q[1]), q[2]
        mr, mz = 0.5 * (r0 + tip[0]), 0.5 * (z0 + tip[1])
        d = math.hypot(tip[0] - r0, tip[1] - z0); nr, nz = -(tip[1] - z0) / d, (tip[0] - r0) / d
        f = rib(f"Finger{k}_{j}", f"Lead{k}" if j < 3 else f"Hind{k}", [q, U(mr + nr * 1.3, mz + nz * 1.3), U(*tip), U(mr - nr * 1.3, mz - nz * 1.3), q], (0.8, 0.8), 2.4, sway=FLAP)
        fingers.append(f); limbs.append(f)
    fan = rib(f"Fan{k}", "Core", [P(0.5, -LONG + 1.0), P(3.4, -LONG - 2.0), P(7.0, -LONG - 10.0), P(4.4, -LONG - 13.0), P(0.3, -LONG - 14.0)], (1.2, 0.8), 2.0, sway=SWING)
    limbs.append(fan)
    prisms += K.plates(lead, (0.30, 0.54, 0.78), (0.6, 1.8, 4.0)) + K.plates(fingers[1], (0.30,), (0.5, 1.3, 3.2)) + K.plates(fingers[3], (0.30,), (0.5, 1.3, 3.2)) + K.plates(fan, (0.45,), (0.5, 1.5, 3.2))
membranes += [K.web("Side0", "Side1", 4), K.web("Fan0", "Fan1", 4)]
prisms.append(K.sting(tail, -LONG - 18.6, 5.0))
SKIN = ["Side{k}", "Crown{k}", "Hook{k}", "Lamp{k}", "Hind{k}", "Fan{k}"] + [f"Ruff{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "round and round on one warm breath.", grow=[("stream", "Finger{k}_0", 0.50, (0.5, 0.0, -1.0), 30.0)]),
    "Charge": K.form(limbs, N, "the others are full. It has just arrived.", grow=[("blade", "Hind{k}", 0.46, (0.2, 0.0, -1.0), 9.0)], thorns=["Lead{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "on the dead tree, shoulders up, with all day to spare.", grow=[("prop", "Hind{k}", 0.30, (0.1, 0.0, -1.0), 8.0)]),
    "Space": K.form(limbs, N, "a speck, and it has seen you.", grow=[("thread", "Finger{k}_1", 0.50, (1.0, 0.0, -0.3), 32.0)]),
}


SPEC = {
    "species": "Vulture",
    "premise": "Broad plank wings with long open fingers, a bare thin neck out of a thick ruff, and a short wedge of a tail.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 8.8,
    "sway_hz": 0.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Griffon vulture (Gyps fulvus)", "kept": ["plank wings", "open fingers", "the ruff", "the bare neck"],
              "changed": ["no up: two faces the same", "a sting behind the wedge"], "vessel": "no hull soars on open fingers"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 34.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 2.6, "speed_ease": 1.4, "feel": "Patient: it hardly beats, turns wide, and is never in a hurry to land."},
}
