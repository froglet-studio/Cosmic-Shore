"""The Archaeopteryx: half way there. Broad round feathered wings with three hooked fingers still on the front edge, a toothed face, and behind it a long bony tail with a pair of feathers at every joint.

THE REAL ANIMAL (Archaeopteryx lithographica): a hundred and fifty million years old, pressed flat in limestone with every feather showing.
THE HYPERSEA'S: N = 2, seen from above, as the stone shows it. No bird here has fingers, and none has a tail like a fern.

PRISMS: 3 on the wing and 2 on the tail's feathers a side, + 1 sting = 11.
MOTION (science): short quick beats and a long glide; the tail steers like a paddle.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 24.0
FORE = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -16.0], [0, 0, -LONG]], girth=(1.5, 0.9), design="core", step=2.8)
FLAP = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.25, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 17.0], [0, 0, -LONG - 35.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []
rope = tail
tail = K.grown("Tip", "Tail", [[0, 0, -LONG - 35.0], [0, 0, -LONG - 39.0], [0, 0, -LONG - 43.0]], girth=(0.5, 0.2), design="spar", step=2.0, sway=SWING)
limbs.append(rope)
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, a=a: K.lifted(r, a, z, 0.08 * r)
    face = rib(f"Crown{k}", None, [P(0.3, -1.8), P(0.3, 10.4), P(1.4, 9.4), P(2.0, 5.6), P(3.6, 2.6), P(3.8, -1.0), P(2.6, -4.6)], (1.3, 1.0), 1.5)
    lamp = rib(f"Lamp{k}", f"Crown{k}", [K.along(face, 0.74)[0]] + [P(*q) for q in loop(2.2, 0.8, 0.9, 1.0, 7)], (1.2, 1.1), 0.8)
    side = rib(f"Side{k}", "Core", [P(0.5, -4.8), P(2.6, -7.0), P(4.6, -11.0), P(4.2, -17.0), P(2.4, -22.0), P(1.0, -LONG)], (1.2, 0.9), 1.8)
    arm = rib(f"Arm{k}", "Core", [P(0.6, -8.0), U(6.0, -7.6), U(12.0, -9.8), U(17.0, -4.6), U(22.0, 0.4), U(27.6, -3.0), U(34.0, -10.0)], (1.7, 0.8), 2.2, sway=FLAP)
    limbs += [face, lamp, side, arm]
    quills = []          # long feathers that fan off the arm, each a closed leaf
    for j, (s, r, z) in enumerate(((0.16, 7.6, -23.0), (0.27, 13.0, -26.6), (0.37, 19.0, -27.6), (0.48, 25.4, -27.0), (0.60, 31.4, -25.0), (0.72, 36.6, -21.6), (0.86, 39.6, -16.6))):
        q = K.rz(K.along(arm, s)[0])
        dr, dz = r - q[0], z - q[1]
        d = math.hypot(dr, dz)
        w = 1.7
        m = lambda f, h: U(q[0] + dr * f - dz / d * h, q[1] + dz * f + dr / d * h)
        quills.append(rib(f"Quill{k}_{j}", f"Arm{k}", [K.along(arm, s)[0], m(0.45, w), m(0.85, w), m(1.0, 0.0), m(0.85, -w), m(0.45, -w), K.along(arm, min(1.0, s + 0.03))[0]], (1.0, 0.7), 2.6, sway=FLAP))
    limbs += quills
    for j, (r, z) in enumerate(((20.4, 8.6), (24.6, 8.4), (28.6, 5.4))):          # three fingers, hooked
        root = K.along(arm, 0.58 + 0.035 * j)[0]
        q = K.rz(root)
        limbs.append(rib(f"Hook{k}_{j}", f"Arm{k}", [root, U((q[0] + r) / 2 + 0.8, (q[1] + z) / 2 + 0.6), U(r, z), U(r + 1.8, z - 1.6)], (1.4, 0.5), 1.4, sway=FLAP))
    fronds = []
    for j in range(9):          # the tail: a pair of feathers at every joint, longer and then shorter
        z0 = -LONG - 3.0 - 3.7 * j
        L = (7.0, 9.0, 10.6, 11.8, 12.4, 12.4, 11.6, 10.0, 8.0)[j]
        th = 0.92 - 0.055 * j
        u = (math.sin(th), -math.cos(th))
        w = 1.15
        fronds.append(rib(f"Frond{k}_{j}", "Tail", [[0, 0, z0], P(u[0] * L * 0.5 - u[1] * w * 0.6 + 0.2, z0 + u[1] * L * 0.5 + u[0] * w), P(u[0] * L, z0 + u[1] * L), P(u[0] * L * 0.55 + u[1] * w * 0.6, z0 + u[1] * L * 0.55 - u[0] * w), [0, 0, z0 - 1.2]], (1.0, 0.7), 2.0, sway=SWING))
    limbs += fronds
    foot = rib(f"Perch{k}", f"Side{k}", [K.along(side, 0.60)[0], P(7.4, -20.6), P(9.4, -26.0), P(11.0, -29.0), P(8.4, -26.8), P(5.6, -22.0), K.along(side, 0.72)[0]], (1.0, 0.7), 1.8, sway=HIND)
    limbs.append(foot)
    prisms += K.plates(arm, (0.34, 0.83, 0.95), (0.5, 1.6, 3.4)) + K.plates(fronds[3], (0.42,), (0.5, 1.3, 2.8)) + K.plates(fronds[7], (0.42,), (0.5, 1.2, 2.6))
membranes += [K.web("Side0", "Side1", 3), K.web("Crown0", "Crown1", 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Quill{k}_0", f"Quill{k}_1", f"Quill{k}_2", f"Quill{k}_3", f"Quill{k}_4", f"Quill{k}_5", f"Quill{k}_6",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 42.8, 4.8))
SKIN = ["Lamp{k}", "Perch{k}"] + [f"Quill{{k}}_{j}" for j in range(7)] + [f"Hook{{k}}_{j}" for j in range(3)] + [f"Frond{{k}}_{j}" for j in range(9)]

K.stout_all(["Arm#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "a hundred and fifty million years, one beat.", grow=[("stream", "Quill{k}_3", 0.5, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "it kept the claws.", grow=[("blade", "Arm{k}", 0.55, (1.0, 0.0, -0.3), 4.0)], thorns=["Side{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "pressed flat, every feather showing.", grow=[("prop", "Arm{k}", 0.35, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the sky, before anything else had thought of it.", grow=[("thread", "Quill{k}_5", 0.5, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Archaeopteryx",
    "premise": "Broad round wings with three hooked fingers still on them, a toothed face, and a long tail with a pair of feathers at every joint. It was half way there and stayed.",
    "role": "predator",
    "symmetry": N,
    "lead": 10.4,
    "sway_hz": 1.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Archaeopteryx lithographica", "kept": ["feathered wings with three fingers", "the long bony tail feathered in pairs", "the toothed face"],
              "changed": ["no up: two faces the same", "a sting past the last feather"], "vessel": "no hull is half way to another"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 12.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.4, "feel": "Short quick beats, then a long glide steered from the tail. Not good at it yet, and first at it."},
}
