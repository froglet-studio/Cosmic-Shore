"""The Hippo: a muzzle wider than its brow with two pairs of tusks in it, tiny lobes, and a body like a barrel on four short posts.

THE REAL ANIMAL (Hippopotamus amphibius): nostrils, lamps and lobes all set on top in a line so that only they show above the water, an enormous square lip, curved tusks,
a smooth barrel of a body and short limbs with four toes.
THE HYPERSEA'S: N = 2, seen from above, which is how a real one is mostly seen.

PRISMS: 4 down the flank, 1 on each limb = 6 a side, + 1 sting = 13.
MOTION (science): it walks along the bottom; everything about it is slow except the mouth.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 62.0
FORE = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.4, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10, start=0.0):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(start + 2 * math.pi * i / n), z + rz * math.sin(start + 2 * math.pi * i / n)) for i in range(n + 1)]


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -42.0], [0, 0, -LONG]], girth=(2.4, 1.4), design="core", step=3.6)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 5.0], [0, 0, -LONG - 10.0]], girth=(0.7, 0.2), design="spar", step=2.4, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = K.grown(f"Mask{k}", None, [P(0.4, -2.0), P(0.3, 13.6), P(4.6, 14.4), P(8.8, 12.4), P(9.8, 8.0), P(7.8, 3.6), P(5.0, -0.6), P(4.8, -5.0), P(7.0, -9.4), P(6.4, -14.0), P(0.5, -16.4)], girth=(1.5, 1.1), design="rib", section=2, step=2.0)
    nostril = K.grown(f"Vent{k}", f"Mask{k}", [K.along(face, 0.20)[0], P(1.6, 9.0)] + [P(*q) for q in loop(3.8, 9.6, 1.5, 1.7, 9)], girth=(1.0, 1.0), design="rib", section=2, step=1.0)
    lamp = K.grown(f"Lamp{k}", f"Mask{k}", [K.along(face, 0.02)[0], P(1.8, -4.0)] + [P(*q) for q in loop(4.0, -5.0, 1.5, 1.5, 9)], girth=(1.0, 1.0), design="rib", section=2, step=0.9)
    lobe = K.grown(f"Lobe{k}", f"Mask{k}", [K.along(face, 0.80)[0], P(9.4, -10.0), P(10.8, -12.0), P(9.6, -14.4), P(6.8, -13.4)], girth=(0.8, 0.7), design="rib", section=2, step=1.3)
    limbs += [face, nostril, lamp, lobe]
    for j, (t, pts) in enumerate(((0.44, ((9.6, 14.2), (10.0, 16.4), (8.8, 17.8))), (0.35, ((3.4, 16.2), (3.2, 17.6))))):       # the tusks
        limbs.append(K.grown(f"Tusk{k}_{j}", f"Mask{k}", [K.along(face, t)[0]] + [P(*q) for q in pts], girth=(1.6, 0.3), design="spar", section=3, step=1.5))
    side = K.grown(f"Side{k}", "Core", [P(0.6, -16.8), P(8.6, -18.6), P(14.4, -25.0), P(17.0, -35.0), P(17.0, -45.0), P(14.4, -55.0), P(8.0, -61.0), P(0.5, -LONG - 0.4)], girth=(1.6, 1.1), design="rib", section=2, step=2.8)
    limbs.append(side)
    for j, (z, w) in enumerate(((-19.6, 7.6), (-22.4, 10.6))):                     # folds at the nape
        limbs.append(K.grown(f"Fold{k}_{j}", "Core", [[0, 0, z - 1.6], P(w * 0.5, z - 1.0), P(w * 0.96, z + 0.4)], girth=(0.8, 0.6), design="rib", section=2, step=2.4))
    fore = K.pawed(f"Fore{k}", side, (0.23, 0.33), [(20.4, -24.0), (23.6, -17.6), (24.4, -13.0)], a, widths=(3.2, 2.7, 3.0), claws=4, reach=1.5, step=2.6, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.68, 0.78), [(20.0, -57.0), (22.8, -63.6), (23.2, -68.0)], a, widths=(3.2, 2.7, 3.0), claws=4, reach=1.5, step=2.6, sway=HIND)
    limbs += fore + hind
    prisms += K.plates(side, (0.20, 0.40, 0.54, 0.68), (0.6, 2.0, 4.2)) + K.plates(fore[0], (0.20,), (0.6, 1.8, 3.6)) + K.plates(hind[0], (0.20,), (0.6, 1.8, 3.6))
    scut = K.grown(f"Tuft{k}", "Core", [P(0.4, -LONG + 0.4), P(1.8, -LONG - 4.0), P(2.2, -LONG - 8.0), P(0.3, -LONG - 9.0)], girth=(0.6, 0.4), design="rib", section=2, step=1.6)
    limbs.append(scut)
membranes += [K.web("Side0", "Side1", 4)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
membranes += [K.web("Mask0", "Mask1", 4, every=2.6)]
prisms.append(K.sting(tail, -LONG - 10.4, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "the walk along the bottom: ribbons off its flanks.", grow=[("stream", "Side{k}", 0.34, (0.8, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the open mouth: hooks behind the tusks.", grow=[("blade", "Hind{k}", 0.40, (0.8, 0.0, -0.8), 10.0)], thorns=["Fore{k}"], bare=["Side{k}", "Hind{k}", "Mask{k}", "Lobe{k}", "Lamp{k}", "Vent{k}"]),
    "Mass": K.form(limbs, N, "the one that owns the pool: braced, wide and round.", grow=[("prop", "Side{k}", 0.48, (1.0, 0.0, -0.2), 8.0)]),
    "Space": K.form(limbs, N, "two lamps and two lobes above the surface: threads trail below.", grow=[("thread", "Side{k}", 0.74, (0.4, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "Hippo",
    "premise": "A muzzle wider than its brow with tusks in it, and a body like a barrel. It is for things that look like a joke and are not one.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 18.0,
    "sway_hz": 0.45,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Hippopotamus amphibius (hippopotamus)", "kept": ["the enormous square lip", "two pairs of tusks", "tiny lobes far back", "the barrel of a body"],
              "changed": ["spread flat, so both sides are its top", "a sting under the tail"], "vessel": "no hull is a hippo"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {'top_speed': 27.0, 'mouth_reach': 40.0, 'attack': 'whip', 'turn_rate': 3.4, 'speed_ease': 1.0, 'feel': 'Heavy, calm and wide. It does not hurry, and it does not go round.'},
}
