"""The Tarsier: two lamps, and an animal to carry them. Each is as big as its whole mind. Behind them are thin round lobes, fingers with pads like coins, folded jumping limbs, and a bare tail with a tuft.

THE REAL ANIMAL (Tarsius): it cannot move its great lamps, so it turns its whole face half way round, and leaps forty times its own length.
THE HYPERSEA'S: N = 2, seen from above and spread like a hide, the way it lands on a trunk. The Lemur is a mask and a banded tail; this is all lamps and pads.

PRISMS: 1 on the lamp, 2 on the flank and 2 on the limbs a side, + 1 sting = 11.
MOTION (science): it folds, waits, and opens all at once.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 30.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)

tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 25.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []
rope = tail
tail = K.grown("Tip", "Tail", [[0, 0, -LONG - 25.0], [0, 0, -LONG - 30.0], [0, 0, -LONG - 34.0]], girth=(0.5, 0.2), design="spar", step=2.0, sway=SWING)
limbs.append(rope)

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Brow{k}", None, [P(0.3, -1.8), P(0.3, 6.4), P(3.4, 7.2), P(8.0, 6.0), P(11.4, 2.4), P(12.0, -2.6), P(9.6, -7.0), P(5.4, -9.4), P(0.4, -9.8)], (1.5, 1.2), 1.8)
    lamp = rib(f"Lamp{k}", f"Brow{k}", [K.along(face, 0.02)[0]] + [P(*q) for q in loop(5.7, -0.8, 4.9, 4.9, 18)], (1.8, 1.6), 1.5)
    spark = rib(f"Spark{k}", f"Lamp{k}", [P(1.0, -0.8)] + [P(*q) for q in loop(5.7, -0.8, 1.7, 1.7, 9)], (1.5, 1.5), 1.0)
    lobe = rib(f"Lobe{k}", f"Brow{k}", [K.along(face, 0.48)[0], P(14.6, 5.4), P(18.8, 4.0), P(19.4, -2.0), P(15.4, -5.2), K.along(face, 0.66)[0]], (1.3, 0.9), 1.8)
    fold = rib(f"Fold{k}", f"Lobe{k}", [K.along(lobe, 0.30)[0], P(14.8, 0.6), K.along(lobe, 0.72)[0]], (0.8, 0.6), 1.6)
    side = rib(f"Side{k}", "Core", [P(0.5, -10.0), P(4.6, -11.0), P(6.4, -16.0), P(6.6, -22.0), P(5.0, -28.0), P(0.5, -LONG)], (1.4, 1.0), 2.0)
    limbs += [face, lamp, spark, lobe, fold, side]
    def limb(tag, shares, joints, widths, own, spread, reach):
        made = K.pawed(f"{tag}{k}", side, shares, joints, a, widths=widths, claws=0, step=2.6, sway=own)
        limbs.extend(made)
        (r0, z0), (r1, z1) = joints[-2], joints[-1]
        base = math.atan2(z1 - z0, r1 - r0)
        for j in range(3):          # long fingers, each with a round pad
            q = base + spread * (j - 1)
            u = (math.cos(q), math.sin(q))
            at = (r1 + u[0] * (reach + 1.4), z1 + u[1] * (reach + 1.4))
            tip = min((K.along(made[0], s / 100)[0] for s in range(101)), key=lambda p: math.dist(p, K.lifted(r1 + u[0] * 1.2, a, z1 + u[1] * 1.2, 0.1 * r1)))
            ring = [(at[0] - 1.4 * math.cos(q + 2 * math.pi * i / 7), at[1] - 1.4 * math.sin(q + 2 * math.pi * i / 7)) for i in range(8)]
            limbs.append(rib(f"{tag}Pad{k}_{j}", f"{tag}{k}", [tip] + [K.lifted(r, a, z, 0.1 * r1) for r, z in ring], (1.0, 0.9), 1.0, sway=own))
        return made[0]
    fore = limb("Fore", (0.20, 0.32), [(12.6, -14.0), (19.6, -10.6), (25.0, -5.0)], (1.4, 0.9, 1.0), FORE, 0.74, 4.8)
    hind = limb("Hind", (0.66, 0.84), [(15.4, -21.0), (21.0, -29.0), (15.0, -38.0), (18.6, -45.0)], (2.4, 1.0, 1.1), HIND, 0.74, 4.8)
    tuft = rib(f"Tuft{k}", "Tail", [[0, 0, -LONG - 24.0], P(2.0, -LONG - 28.0), P(2.6, -LONG - 32.0), P(1.6, -LONG - 36.0), P(0.3, -LONG - 38.0)], (1.2, 0.8), 1.6, sway=SWING)
    limbs.append(tuft)
    prisms += K.plates(lamp, (0.72,), (0.5, 1.5, 3.2)) + K.plates(side, (0.42, 0.62), (0.5, 1.5, 3.2)) + K.plates(fore, (0.22,), (0.5, 1.3, 2.8)) + K.plates(hind, (0.18,), (0.5, 1.4, 3.0))
membranes += [K.web("Side0", "Side1", 3), K.web("Tuft0", "Tuft1", 3), K.web("Lobe0", "Fold0", 2), K.web("Lobe1", "Fold1", 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}", f"Lamp{k}",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 33.8, 5.0))
SKIN = ["Spark{k}", "Fold{k}", "Tuft{k}"] + [f"ForePad{{k}}_{j}" for j in range(3)] + [f"HindPad{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "forty times its own length, from sitting.", grow=[("stream", "Hind{k}", 0.4, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "it saw you first. it saw everything first.", grow=[("blade", "Brow{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "folded up small, and looking.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "the night, all of it, and every small thing in it.", grow=[("thread", "Lobe{k}", 0.5, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Tarsier",
    "premise": "Two lamps, each as big as its whole mind, and a small animal folded up behind them with pads on its fingers and a tuft on its tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 7.4,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Tarsier (Tarsius)", "kept": ["the enormous lamps", "thin round lobes", "long fingers with round pads", "folded jumping limbs", "the tufted tail"],
              "changed": ["spread flat, so both sides are its top", "a sting inside the tuft"], "vessel": "no hull is mostly lamps"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 8.0, "speed_ease": 1.4, "feel": "Nothing, nothing, nothing, and then a leap. It lands facing the other way."},
}
