"""The Rhino: a great horn with a small one behind it, on a wide square face, and a body in plates.

THE REAL ANIMAL (Ceratotherium, Rhinoceros): one long horn and one short in line, a wide square lip, funnel lobes far back, folds of hide that hang like armour
at the shoulder and the hip, and short thick limbs on three broad toes.
THE HYPERSEA'S: N = 2, seen from above. The horns lie along the line of travel, and the folds are bands across it.

PRISMS: 4 down the flank, 1 on each limb = 6 a side, + 1 sting = 13.
MOTION (science): a heavy trot; then the horn goes down and it does not turn.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 60.0
FORE = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.4, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10, start=0.0):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(start + 2 * math.pi * i / n), z + rz * math.sin(start + 2 * math.pi * i / n)) for i in range(n + 1)]


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -40.0], [0, 0, -LONG]], girth=(2.4, 1.4), design="core", step=3.4)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 7.0], [0, 0, -LONG - 14.0]], girth=(0.7, 0.2), design="spar", step=3.0, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = K.grown(f"Mask{k}", None, [P(0.4, -2.0), P(0.3, 6.6), P(4.6, 6.4), P(6.0, 3.4), P(5.2, -2.0), P(7.6, -8.6), P(8.0, -13.4), P(5.4, -16.8), P(0.5, -17.6)], girth=(1.4, 1.0), design="rib", section=2, step=2.0)
    horn = K.grown(f"Horn{k}", f"Mask{k}", [K.along(face, 0.05)[0], P(2.5, 0.6), P(2.2, 6.0), P(1.2, 12.6), P(0.2, 18.4)], girth=(1.4, 0.5), design="rib", section=2, step=2.0)
    second = K.grown(f"Stub{k}", f"Mask{k}", [K.along(face, 0.0)[0], P(2.1, -8.8), P(1.5, -5.4), P(0.2, -1.6)], girth=(1.0, 0.5), design="rib", section=2, step=1.6)
    lamp = K.grown(f"Lamp{k}", f"Mask{k}", [K.along(face, 0.02)[0], P(3.4, -4.2)] + [P(*q) for q in loop(4.6, -5.4, 0.9, 1.0, 8)], girth=(0.9, 0.9), design="rib", section=2, step=0.9)
    lobe = K.grown(f"Lobe{k}", f"Mask{k}", [K.along(face, 0.74)[0], P(10.6, -10.4), P(14.0, -11.6), P(15.4, -14.2), P(12.0, -15.4), P(7.6, -14.8)], girth=(0.9, 0.6), design="rib", section=2, step=1.6)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -18.0), P(9.0, -19.4), P(13.4, -26.0), P(12.4, -34.0), P(13.6, -43.0), P(13.8, -51.0), P(9.4, -58.0), P(0.5, -LONG - 0.4)], girth=(1.5, 1.0), design="rib", section=2, step=3.8)
    limbs += [face, horn, second, lamp, lobe, side]
    for j, (z, w, bow) in enumerate(((-23.4, 11.4, 2.4), (-30.6, 12.4, 3.0), (-34.0, 12.0, 3.0), (-46.0, 13.2, -3.0), (-49.6, 13.4, -3.0), (-55.0, 11.0, -2.4))):      # the folds of hide
        limbs.append(K.grown(f"Fold{k}_{j}", "Core", [[0, 0, z + bow], P(w * 0.5, z + bow * 0.7), P(w * 0.97, z)], girth=(0.9, 0.7), design="rib", section=2, step=2.4))
    membranes += [K.web(f"Fold{k}_0", f"Fold{k}_1", 3), K.web(f"Fold{k}_2", f"Fold{k}_3", 5), K.web(f"Fold{k}_4", f"Fold{k}_5", 3)]
    fore = K.pawed(f"Fore{k}", side, (0.24, 0.36), [(18.6, -23.6), (22.0, -17.0), (23.0, -11.0)], a, widths=(3.0, 2.4, 2.9), claws=3, reach=1.6, step=3.5, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.66, 0.78), [(18.6, -56.0), (21.6, -63.0), (22.0, -69.6)], a, widths=(3.0, 2.4, 2.9), claws=3, reach=1.6, step=3.5, sway=HIND)
    limbs += fore + hind
    tassel = K.grown(f"Tassel{k}", "Tail", [[0, 0, -LONG - 8.0], P(1.5, -LONG - 10.4), P(0.3, -LONG - 13.0)], girth=(0.4, 0.3), design="rib", section=2, step=1.6, sway=SWING)
    limbs.append(tassel)
    prisms += K.plates(side, (0.22, 0.42, 0.56, 0.72), (0.6, 2.0, 4.2)) + K.plates(fore[0], (0.22,), (0.6, 1.8, 3.8)) + K.plates(hind[0], (0.22,), (0.6, 1.8, 3.8))
tip = K.grown("Tip", "Tail", [[0, 0, -LONG - 13.0], [0, 0, -LONG - 16.0], [0, 0, -LONG - 19.0]], girth=(0.4, 0.1), design="spar", step=2.0, sway=SWING)
membranes += [K.web("Horn0", "Horn1", 2), K.web("Stub0", "Stub1", 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}", f"Lobe{k}",):
        K.fill(outline, limbs, membranes, prisms)
membranes += [K.web("Side0", "Side1", 4, every=2.6), K.web("Mask0", "Mask1", 4, every=2.6)]
prisms.append(K.sting(tip, -LONG - 19.2, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "the long trot at dusk: ribbons off its shoulders.", grow=[("stream", "Side{k}", 0.24, (0.9, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the charge: hooked limbs behind the horn.", grow=[("blade", "Hind{k}", 0.40, (0.8, 0.0, -0.8), 10.0)], thorns=["Fore{k}"], bare=["Side{k}", "Hind{k}", "Mask{k}", "Lobe{k}"] + [f"Fold{{k}}_{j}" for j in (0, 1, 2, 3, 4, 5)]),
    "Mass": K.form(limbs, N, "the plated one: braced at the shoulder and the hip.", grow=[("prop", "Side{k}", 0.48, (1.0, 0.0, -0.2), 8.0)]),
    "Space": K.form(limbs, N, "alone on the flat: threads hang from its hide.", grow=[("thread", "Side{k}", 0.74, (0.3, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "Rhino",
    "premise": "A great horn with a small one behind it, on a wide square face, and a body in plates. It is for the second when you see that it has seen you and has chosen a direction.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 18.8,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ceratotherium and Rhinoceros (rhinoceroses)", "kept": ["two horns in line", "the wide square lip", "folds of hide like armour", "three broad toes"],
              "changed": ["the horns lie along the line of travel", "a sting past the tail"], "vessel": "no hull is a rhino"},
    "spindles": [core] + limbs + [tail, tip],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 36.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.8,
                   "feel": "It takes a while to reach its speed, and then it is very hard to turn and harder to stop."},
}
