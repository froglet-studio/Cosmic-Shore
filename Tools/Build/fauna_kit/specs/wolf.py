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
    face = K.grown(f"Face{k}", None, [P(0.6, -3.0), P(5.4, -6.4), P(6.6, -3.4), P(5.4, 1.4), P(2.9, 5.0), P(2.3, 11.0), P(1.7, 15.2), P(0.3, 16.4)], girth=(1.0, 0.7), design="rib", section=2, step=1.9)
    ring = [P(3.3 - 1.5 * math.cos(th) + 0.7 * math.sin(th), -0.4 + 0.9 * math.sin(th) - 0.8 * math.cos(th)) for th in (2 * math.pi * i / 8 for i in range(9))]
    lamp = K.grown(f"Lamp{k}", f"Face{k}", [K.along(face, 0.03)[0], P(1.2, -2.4)] + ring, girth=(0.9, 0.9), design="rib", section=2, step=0.9)    # slanted
    nib = K.grown(f"Nib{k}", f"Face{k}", [K.along(face, 0.93)[0], P(1.5, 13.4), P(0.3, 12.0)], girth=(0.9, 0.6), design="rib", section=2, step=1.0)
    front = K.grown(f"Prick{k}", f"Face{k}", [K.along(face, 0.46)[0], P(8.6, -1.6), P(11.4, -5.4), P(13.4, -10.4)], girth=(1.2, 0.5), design="rib", section=2, step=2.0)
    rear = K.grown(f"Hem{k}", f"Face{k}", [K.along(face, 0.20)[0], P(7.0, -7.6), P(10.0, -9.2), P(13.4, -10.4)], girth=(0.8, 0.5), design="rib", section=2, step=2.0)
    ruff = [P(0.6, -3.1), P(4.6, -7.4)]
    for r, z in ((9.6, -13.6), (10.8, -19.6), (10.2, -25.6), (8.0, -31.2)):                             # the ruff: long hair in points, laid back
        ruff += [P(r - 2.4, z + 4.4), P(r, z - 1.0), P(r - 2.6, z + 0.8)]
    mane = K.grown(f"Ruff{k}", None, ruff + [P(0.5, -34.0)], girth=(1.0, 0.6), design="rib", section=2, step=1.6)
    side = K.grown(f"Side{k}", f"Ruff{k}", [K.along(mane, 0.74)[0], P(4.9, -37.0), P(5.8, -47.0), P(4.4, -52.4), P(0.7, -LONG + 0.2)], girth=(0.9, 0.6), design="rib", section=2, step=2.4)
    limbs += [face, lamp, nib, front, rear, mane, side]
    membranes.append(K.web(front, rear, 3))
    # each limb is one closed outline, slim to the wrist and then a broad paw with its claws
    for tag, root, share, pts, claws, ph in (
            ("Fore", mane, 0.50, ((14.4, -25.6), (19.4, -21.4), (20.6, -13.0), (23.6, -8.8), (24.0, -5.0), (21.4, -3.6), (19.0, -5.8), (18.0, -11.6), (16.6, -18.4), (12.6, -21.4)), ((22.0, -0.8), (24.2, -1.4), (26.0, -3.2)), 0.0),
            ("Hind", side, 0.36, ((11.6, -43.0), (17.0, -47.6), (16.4, -56.0), (19.0, -63.0), (22.4, -66.6), (21.4, -70.6), (17.6, -70.4), (15.8, -64.4), (13.4, -56.8), (11.4, -50.4)), ((17.8, -73.6), (20.4, -74.2), (23.2, -73.0)), 2.4)):
        swing = {"dir": [0, 0, 1], "amp": 4.4, "waves": 0.2, "phase": ph + math.pi * k}
        base = K.along(root, share)[0]
        stride = K.grown(f"{tag}{k}", root["name"], [base] + [U(*q) for q in pts] + [K.along(root, share + (0.05 if tag == "Fore" else 0.12))[0]], girth=(1.1, 0.8), design="rib", section=2, step=2.2, sway=swing)
        limbs.append(stride)
        for j, q in enumerate(claws):
            limbs.append(K.grown(f"{tag}Claw{k}_{j}", f"{tag}{k}", [K.along(stride, (0.575, 0.53, 0.49)[j])[0], U(*q)], girth=(0.6, 0.1), design="spar", section=2, step=1.8, sway=swing))
        prisms += K.plates(stride, (0.20,), (0.6, 1.6, 4.0))
    prisms += K.plates(rear, (0.62,), (0.5, 1.2, 2.5))
    brush = K.grown(f"Brush{k}", f"Side{k}", [K.along(side, 0.97)[0], P(2.6, -LONG - 4.0), P(6.4, -LONG - 12.0), P(6.0, -LONG - 20.0), P(0.6, -LONG - 29.0)], girth=(0.9, 0.5), design="rib", section=2, step=2.4, sway=SWING)
    limbs.append(brush)
    for j in range(2):                                                                               # the long hair of the brush
        at, _ = K.along(brush, 0.42 + 0.24 * j)
        r, z = math.hypot(at[0], at[1]), at[2]
        limbs.append(K.grown(f"Tuft{k}_{j}", f"Brush{k}", [at, P(r + 1.8, z - 3.0), P(r + 1.6, z - 6.6)], girth=(0.6, 0.1), design="spar", section=2, step=2.6, sway=SWING))
membranes += [K.web("Face0", "Face1", 3), K.web("Ruff0", "Ruff1", 4), K.web("Side0", "Side1", 3), K.web("Brush0", "Brush1", 3)]
prisms.append({"name": "Sting", "spindle": "Pith", "kind": "danger", "role": "stinger", "at": [0, 0, -LONG - 30.0], "size": [0.6, 0.6, 5.0], "axis": [0, 0, 1]})
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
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
    "possession": {"top_speed": 30.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 2.5,
                   "feel": "Tireless lope: never the fastest burst, never slows. Run the gazelle down, then lunge."},
}
