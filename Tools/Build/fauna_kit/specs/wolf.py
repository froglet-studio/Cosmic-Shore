"""Wolf: the Pack Wolf, a celestial persistence hunter: a broad brow, a long square muzzle, two pricked triangles, a deep ruff and a great brush.

THE REAL ANIMAL: a wide wedge of a face with two upright triangles on it, a long muzzle, a thick ruff over narrow hips, long limbs that never stop trotting, and a full brush held straight behind.
THE HYPERSEA'S: N = 2, seen from above. The Fennec is all ears; this one is all ruff and muzzle. (Until 2026-12-24 it was a cone, three bent sticks and a feather.)

PRISMS: 1 on each stride (4) + 1 on each pricked triangle (2) + 1 sting = 7, the count and sizes it always had.
MOTION: a tireless lope, the strides crossing; the brush swings behind.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 54.0
SWING = {"dir": [0, 1, 0], "amp": 3.4, "waves": 0.5, "pow": 1.4}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -28.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)
tail = K.grown("Pith", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 28.0]], girth=(0.7, 0.15), design="spar", section=2, step=3.4, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.1, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(0.6, -3.0), P(6.0, -7.4), P(8.0, -4.6), P(6.2, 0.6), P(3.5, 3.6), P(3.0, 10.0), P(2.2, 15.0), P(0.3, 16.4)], girth=(1.0, 0.7), design="rib", section=2, step=1.9)
    front = K.grown(f"Prick{k}", f"Face{k}", [K.along(face, 0.48)[0], P(8.8, 0.4), P(12.0, -2.6), P(15.0, -8.4)], girth=(1.2, 0.5), design="rib", section=2, step=2.0)
    rear = K.grown(f"Hem{k}", f"Face{k}", [K.along(face, 0.17)[0], P(6.0, -8.0), P(9.4, -8.6), P(15.0, -8.4)], girth=(0.8, 0.5), design="rib", section=2, step=2.0)
    ruff = [P(0.6, -3.1)]
    for j, (r, z) in enumerate(((5.4, -12.0), (8.6, -18.0), (9.0, -24.0), (7.4, -30.0))):          # the ruff: a mane, its hem barely notched
        ruff += [P(r - 0.7, z + 1.6), P(r, z - 1.4)]
    mane = K.grown(f"Ruff{k}", None, ruff + [P(0.5, -34.0)], girth=(1.0, 0.6), design="rib", section=2, step=2.0)
    side = K.grown(f"Side{k}", f"Ruff{k}", [K.along(mane, 0.74)[0], P(4.9, -37.0), P(5.8, -47.0), P(4.4, -52.4), P(0.7, -LONG + 0.2)], girth=(0.9, 0.6), design="rib", section=2, step=2.4)
    limbs += [face, front, rear, mane, side]
    membranes.append(K.web(front, rear, 3))
    for tag, root, share, pts, ph in (("Fore", mane, 0.42, ((15.0, -23.0), (21.0, -17.0), (20.0, -9.0), (24.0, -3.0)), 0.0), ("Hind", side, 0.36, ((13.0, -49.0), (18.0, -57.0), (16.4, -65.0), (20.0, -71.0)), 2.4)):
        stride = K.grown(f"{tag}{k}", root["name"], [K.along(root, share)[0]] + [U(*q) for q in pts], girth=(2.4, 0.9), design="spar", section=2, step=3.0, sway={"dir": [0, 0, 1], "amp": 4.4, "waves": 0.2, "phase": ph + math.pi * k})
        limbs.append(stride)
        prisms += K.plates(stride, (0.52,), (0.6, 1.6, 4.0))
    prisms += K.plates(rear, (0.62,), (0.5, 1.2, 2.5))
    brush = K.grown(f"Brush{k}", f"Side{k}", [K.along(side, 0.97)[0], P(2.6, -LONG - 4.0), P(6.4, -LONG - 12.0), P(6.0, -LONG - 20.0), P(0.6, -LONG - 29.0)], girth=(0.9, 0.5), design="rib", section=2, step=2.4, sway=SWING)
    limbs.append(brush)
    for j in range(2):                                                                               # the long hair of the brush
        at, _ = K.along(brush, 0.42 + 0.24 * j)
        r, z = math.hypot(at[0], at[1]), at[2]
        limbs.append(K.grown(f"Tuft{k}_{j}", f"Brush{k}", [at, P(r + 1.8, z - 3.0), P(r + 1.6, z - 6.6)], girth=(0.6, 0.1), design="spar", section=2, step=2.6, sway=SWING))
membranes += [K.web("Face0", "Face1", 3), K.web("Ruff0", "Ruff1", 4), K.web("Side0", "Side1", 3), K.web("Brush0", "Brush1", 3)]
prisms.append({"name": "Sting", "spindle": "Pith", "kind": "danger", "role": "stinger", "at": [0, 0, -LONG - 30.0], "size": [0.6, 0.6, 5.0], "axis": [0, 0, 1]})
SKIN = ["Hem{k}", "Ruff{k}", "Side{k}"] + [f"Tuft{{k}}_{j}" for j in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "the chase: it has all night.", grow=[("stream", "Prick{k}", 0.96, (0.8, 0.0, -0.8), 26.0)]),
    "Charge": K.form(limbs, N, "the fang: every hair up.", grow=[("blade", "Fore{k}", 0.96, (0.6, 0.0, 0.8), 7.0)], thorns=["Brush{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the elder, in its winter coat.", grow=[("prop", "Hind{k}", 0.50, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the one that left the pack.", grow=[("thread", "Prick{k}", 0.96, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Wolf",
    "premise": "The Pack Wolf: a persistence hunter grown round its Etherion, a fanged snout ahead, two pricked triangles and a deep ruff, a "
               "great brush behind. It runs in fives and never stops: it wins by outlasting.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.6,
    "lead": 17.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "grey wolf (Canis lupus), African wild dog", "kept": ["fanged snout", "pricked ears", "bushy tail", "tireless lope"],
              "changed": ["both faces are the same: no up", "the brush hides a sting"],
              "vessel": "no hull is a snout and brush"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 40.0, "attack": "lunge", "turn_rate": 6.0, "speed_ease": 2.5,
                   "feel": "Tireless lope: never the fastest burst, never slows. Run the gazelle down, then lunge."},
}
