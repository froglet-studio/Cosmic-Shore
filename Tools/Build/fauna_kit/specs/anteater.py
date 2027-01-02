"""The Anteater: a face drawn out into a long thin tube, hooked hands, and a tail like a great broom.

THE REAL ANIMAL (Myrmecophaga tridactyla): a tube of a snout with a longer tongue in it, small lamps and lobes, a pale-edged dark wedge from chest to shoulder,
hooked claws it walks on the knuckles to spare, and a tail of hair as wide as its body.
THE HYPERSEA'S: N = 2, seen from above and spread like a hide; the broom hangs in long points.

PRISMS: 2 down the flank, 1 on each limb, 2 on the broom = 6 a side, + 1 sting = 13.
MOTION (science): a slow shuffle, snout sweeping; the broom sways after it like a sail.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 48.0
FORE = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.4, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10, start=0.0):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(start + 2 * math.pi * i / n), z + rz * math.sin(start + 2 * math.pi * i / n)) for i in range(n + 1)]


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -16.0], [0, 0, -32.0], [0, 0, -LONG]], girth=(1.6, 1.0), design="core", step=3.0)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 30.0], [0, 0, -LONG - 40.0]], girth=(1.0, 0.2), design="spar", step=3.4, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = K.grown(f"Mask{k}", None, [P(0.5, -2.0), P(3.0, -1.0), P(2.3, 5.0), P(1.5, 12.0), P(1.1, 19.0), P(0.2, 20.6)], girth=(1.0, 0.7), design="rib", section=2, step=2.2)
    cheek = K.grown(f"Cheek{k}", None, [P(0.6, -2.2), P(3.0, -1.0), P(4.0, -5.4), P(3.8, -10.4), P(4.4, -14.6)], girth=(1.0, 0.8), design="rib", section=2, step=2.0)
    lamp = K.grown(f"Lamp{k}", f"Cheek{k}", [K.along(cheek, 0.02)[0], P(1.2, -4.0)] + [P(*q) for q in loop(2.4, -4.6, 0.8, 0.8, 7)], girth=(0.7, 0.7), design="rib", section=2, step=0.8)
    lobe = K.grown(f"Lobe{k}", f"Cheek{k}", [K.along(cheek, 0.62)[0], P(6.2, -7.6), P(7.4, -9.6), P(6.0, -11.4), P(4.0, -11.0)], girth=(0.7, 0.6), design="rib", section=2, step=1.2)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -14.4), P(6.8, -17.6), P(8.8, -24.0), P(8.0, -34.0), P(8.6, -41.0), P(5.6, -46.6), P(0.5, -LONG - 0.4)], girth=(1.2, 0.8), design="rib", section=2, step=2.4)
    wedge = K.grown(f"Wedge{k}", "Core", [P(0.6, -14.6), P(5.0, -19.6), P(4.6, -26.0), P(2.4, -33.0), P(0.3, -40.0)], girth=(0.8, 0.5), design="rib", section=2, step=2.2)
    limbs += [face, cheek, lamp, lobe, side, wedge]
    fore = K.pawed(f"Fore{k}", side, (0.24, 0.36), [(15.0, -20.0), (19.4, -12.6), (19.0, -5.6)], a, widths=(2.4, 1.8, 2.2), claws=0, sway=FORE)
    limbs += fore
    for j, (t, r0, z0, r1, z1) in enumerate(((0.56, 20.4, 0.6, 14.6, 2.4), (0.50, 18.4, 0.0, 13.4, 0.0), (0.44, 16.6, -2.4, 12.8, -3.0))):          # the great hooks, turned in
        limbs.append(K.grown(f"Hook{k}_{j}", f"Fore{k}", [K.along(fore[0], t)[0], P(r0, z0), P(r1, z1)], girth=(1.0, 0.1), design="spar", section=2, step=1.8, sway=FORE))
    hind = K.pawed(f"Hind{k}", side, (0.64, 0.76), [(14.6, -45.0), (18.0, -51.0), (18.6, -57.0)], a, widths=(2.4, 1.7, 2.2), claws=3, reach=2.0, sway=HIND)
    limbs += hind
    hem = [P(0.5, -LONG + 0.6), P(4.0, -LONG - 2.0)]
    for j in range(6):                                                             # the broom: long hair in hanging points
        z = -LONG - 8.4 - 5.6 * j
        w = 12.6 * math.sin(math.pi * (0.30 + 0.60 * j / 5)) ** 0.8 + 1.0
        hem += [P(w - 3.0, z + 3.4), P(w, z - 2.6), P(max(0.6, w - 3.4), z - 0.6)]
    broom = K.grown(f"Broom{k}", "Core", hem + [P(0.4, -LONG - 41.0)], girth=(0.8, 0.5), design="rib", section=2, step=2.0, sway=SWING)
    limbs.append(broom)
    prisms += K.plates(side, (0.30, 0.52), (0.5, 1.8, 3.8)) + K.plates(fore[0], (0.20,), (0.5, 1.6, 3.6)) + K.plates(hind[0], (0.20,), (0.5, 1.6, 3.6)) + K.plates(broom, (0.36, 0.62), (0.5, 1.6, 3.4))
membranes += [K.web("Side0", "Wedge0", 3), K.web("Side1", "Wedge1", 3), K.web("Broom0", "Broom1", 5), K.web("Mask0", "Mask1", 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}", f"Lobe{k}",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 41.6, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "the slow evening: ribbons off the broom.", grow=[("stream", "Broom{k}", 0.40, (0.6, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "reared up with its arms open: hooks and barbs.", grow=[("blade", "Hind{k}", 0.40, (0.8, 0.0, -0.8), 10.0)], thorns=["Fore{k}"], bare=["Side{k}", "Hind{k}"]),
    "Mass": K.form(limbs, N, "asleep under its own tail: braced and round.", grow=[("prop", "Side{k}", 0.50, (1.0, 0.0, -0.2), 8.0)]),
    "Space": K.form(limbs, N, "a shape in tall grass: threads trail from the broom.", grow=[("thread", "Broom{k}", 0.70, (0.3, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "Anteater",
    "premise": "A face drawn out into a long thin tube, hooked hands, and a tail like a great broom. It is for things that are made for one job and do it slowly.",
    "role": "predator",
    "symmetry": N,
    "lead": 21.4,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Myrmecophaga tridactyla (giant anteater)", "kept": ["the tube of a snout", "great hooks turned in", "the wedge across the shoulder", "the broom of a tail"],
              "changed": ["spread flat, so both sides are its top", "a sting past the broom"], "vessel": "no hull is an anteater"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 1.0,
                   "feel": "Slow, with a very long reach. It sweeps the snout, and the broom swings the other way."},
}
