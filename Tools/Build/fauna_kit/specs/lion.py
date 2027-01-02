"""The Lion: a face in the middle of a great ring of tufts, on a long low body with four broad paws and a tassel behind.

THE REAL ANIMAL (Panthera leo): a mane that makes the front of it twice as wide as the rest, a square muzzle, round lobes low on the sides of the face,
a deep chest and a narrow waist, heavy paws, and the only tufted tail among the cats.
THE HYPERSEA'S: N = 2, seen from above and spread like a hide: muzzle forward, lamps behind it, the ruff all round them.

PRISMS: 3 at the rear of the ruff, 2 down the side, 1 on each limb = 7 a side, + 1 sting = 15.
MOTION (science): a slow rolling walk, shoulders first; the tassel swings last.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 50.0
STRIDE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.4, "pow": 1.4}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -16.0], [0, 0, -34.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=3.0)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 24.0], [0, 0, -LONG - 33.0]], girth=(0.9, 0.2), design="spar", step=3.0, sway={"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 2.0})
tip = K.grown("Tip", "Tail", [[0, 0, -LONG - 32.0], [0, 0, -LONG - 35.0], [0, 0, -LONG - 38.0]], girth=(0.5, 0.15), design="spar", step=2.0)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    mask = K.grown(f"Mask{k}", None, [P(0.3, -1.8), P(0.4, 9.6), P(3.4, 9.4), P(4.6, 6.0), P(5.0, 2.4), P(7.2, -1.6), P(6.4, -6.4), P(0.6, -8.4)], girth=(1.2, 0.9), design="rib", section=2, step=2.0)
    ring = [P(3.7 - 1.6 * math.cos(th), -0.6 + 1.5 * math.sin(th)) for th in (2 * math.pi * i / 9 for i in range(10))]
    lamp = K.grown(f"Lamp{k}", f"Mask{k}", [K.along(mask, 0.03)[0]] + ring, girth=(1.0, 1.0), design="rib", section=2, step=1.0)
    nib = K.grown(f"Nib{k}", f"Mask{k}", [K.along(mask, 0.25)[0], P(2.2, 8.2), P(0.4, 5.6), P(0.4, 3.4), P(1.6, 2.6)], girth=(0.9, 0.5), design="rib", section=2, step=1.2)
    # the ruff: long tufts, each a point and a notch
    ruff = K.grown(f"Ruff{k}", "Core", [P(0.5, -8.6)] + [P(max(0.5, r * math.cos(w)), -2.0 + r * math.sin(w)) for j in range(9) for r, w in
                   ((15.6 + 0.4 * j, math.radians(-80 + 19.0 * j)), (11.4, math.radians(-80 + 19.0 * (j + 0.5))))], girth=(1.2, 0.8), design="rib", section=2, step=2.2)
    lobe = K.grown(f"Lobe{k}", f"Mask{k}", [P(7.0, -1.8), P(9.8, 0.4), P(11.2, -2.4), P(9.8, -5.2), P(6.8, -5.4)], girth=(0.9, 0.7), design="rib", section=2, step=1.4)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -14.0), P(8.6, -17.0), P(9.4, -23.0), P(6.0, -33.0), P(8.6, -42.0), P(6.0, -48.0), P(0.5, -LONG - 0.4)], girth=(1.2, 0.8), design="rib", section=2, step=2.4)
    fore = K.grown(f"Fore{k}", f"Side{k}", [P(9.0, -19.0), P(15.6, -21.6), P(21.6, -17.0), P(23.4, -9.6), P(26.4, -7.4), P(26.2, -3.8), P(22.8, -2.4), P(19.6, -4.2), P(19.4, -8.6), P(17.4, -14.4), P(9.2, -20.0)], girth=(1.2, 0.8), design="rib", section=2, step=2.2, sway=STRIDE)
    hind = K.grown(f"Hind{k}", f"Side{k}", [P(8.6, -41.6), P(15.0, -38.6), P(19.4, -43.0), P(20.4, -50.6), P(23.0, -53.0), P(22.0, -56.6), P(17.6, -57.0), P(15.6, -53.4), P(15.2, -47.4), P(8.0, -45.0)], girth=(1.2, 0.8), design="rib", section=2, step=2.2, sway=STRIDE)
    tassel = K.grown(f"Tassel{k}", "Tail", [[0, 0, -LONG - 22.0], P(2.6, -LONG - 24.6), P(4.2, -LONG - 29.0), P(2.4, -LONG - 33.0), P(0.3, -LONG - 34.6)], girth=(0.6, 0.4), design="rib", section=2, step=1.8)
    limbs += [mask, lamp, nib, ruff, lobe, side, fore, hind, tassel]
    for j, (r, z) in enumerate(((21.0, -1.0), (23.4, -0.2), (26.2, -1.2))):
        limbs.append(K.grown(f"Claw{k}_{j}", f"Fore{k}", [K.along(fore, (0.62, 0.575, 0.52)[j])[0], P(r, z)], girth=(0.6, 0.1), design="spar", section=2, step=1.6, sway=STRIDE))
    prisms += K.plates(ruff, (0.045, 0.155, 0.27), (0.6, 1.8, 3.8)) + K.plates(side, (0.32, 0.66), (0.6, 1.8, 3.8)) + K.plates(fore, (0.20,), (0.6, 1.8, 3.8)) + K.plates(hind, (0.22,), (0.6, 1.8, 3.8))
membranes += [K.web("Side0", "Side1", 4), K.web("Tassel0", "Tassel1", 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}", f"Lobe{k}",):
        K.fill(outline, limbs, membranes, prisms)
membranes += [K.web("Mask0", "Mask1", 4, every=2.6)]
prisms.append(K.sting(tip, -LONG - 38.2, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "the long evening: ribbons off the ruff.", grow=[("stream", "Ruff{k}", 0.16, (0.8, 0.0, -1.0), 26.0)]),
    "Charge": K.form(limbs, N, "the one that has decided: hooked paws and a barbed ruff.", grow=[("blade", "Hind{k}", 0.52, (0.3, 0.0, -1.0), 11.0)], thorns=["Fore{k}"], bare=["Side{k}", "Hind{k}"]),
    "Mass": K.form(limbs, N, "the old king, asleep: braced from flank to flank.", grow=[("prop", "Side{k}", 0.66, (0.9, 0.0, -0.4), 9.0)]),
    "Space": K.form(limbs, N, "a shape on the ridge: threads drift off its ruff.", grow=[("thread", "Ruff{k}", 0.05, (0.3, 0.0, -1.0), 30.0)]),
}


SPEC = {
    "species": "Lion",
    "premise": "A face in the middle of a great ring of tufts, on a long low body with a tassel behind. It is for the feeling of being looked at by something that is not in a hurry.",
    "role": "predator",
    "symmetry": N,
    "lead": 16.0,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Panthera leo (lion)", "kept": ["the ring of the mane", "the square muzzle", "broad paws", "the tufted tail"],
              "changed": ["spread flat, so both sides are its top", "a sting past the tassel"], "vessel": "no hull is a cat"},
    "spindles": [core] + limbs + [tail, tip],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.2,
                   "feel": "Heavy and easy at a walk, then a short hard rush that it cannot hold for long."},
}


K.solid(SPEC, thin=K.THIN + ("Tassel",))          # drawn flat, then given its thickness
