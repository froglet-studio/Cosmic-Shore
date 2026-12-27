"""The Hopper: a small face with two tall lobes, tiny hands, two enormous folded hind limbs and a tail as heavy as one of them.

THE REAL ANIMAL (Macropus, the kangaroos; it was drawn first from jerboas, and the game has a Jerboa now): a body that is mostly hips, hind limbs with feet as long as its shins, short
arms held in front, and a thick tail that it stands on.
THE HYPERSEA'S: N = 2, seen from above and spread like a hide in the middle of a bound.
(Until 2026-12-24 it was three folded ribbons round a stick.)

PRISMS: 1 on the flank, 2 on the hind limb = 3 a side, + 1 sting = 7, the count it always had.
MOTION (science): a bound: both hind limbs together, the tail counting the beat.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 40.0
ARMS = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4}
SPRING = {"dir": [0, 0, 1], "amp": 6.0, "waves": 0.2, "pow": 1.3}
SWING = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.4, "pow": 1.6}

def loop(r, z, rr, rz, n=10, start=0.0):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(start + 2 * math.pi * i / n), z + rz * math.sin(start + 2 * math.pi * i / n)) for i in range(n + 1)]


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -27.0], [0, 0, -LONG]], girth=(1.4, 1.8), design="core", step=3.0)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 28.0], [0, 0, -LONG - 42.0]], girth=(1.4, 0.2), design="spar", step=3.4, sway=SWING)
tip = K.grown("Tip", "Tail", [[0, 0, -LONG - 41.0], [0, 0, -LONG - 44.0], [0, 0, -LONG - 46.0]], girth=(0.4, 0.1), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = K.grown(f"Mask{k}", None, [P(0.3, -1.8), P(0.3, 11.4), P(1.9, 10.8), P(2.6, 6.6), P(4.0, 2.0), P(4.2, -2.6), P(2.6, -6.8)], girth=(1.0, 0.8), design="rib", section=2, step=1.8)
    lamp = K.grown(f"Lamp{k}", f"Mask{k}", [K.along(face, 0.03)[0]] + [P(*q) for q in loop(2.7, 0.8, 1.0, 1.2, 8)], girth=(0.9, 0.9), design="rib", section=2, step=0.9)
    nib = K.grown(f"Nib{k}", f"Mask{k}", [K.along(face, 0.52)[0], P(1.4, 9.4), P(0.3, 8.6)], girth=(0.8, 0.6), design="rib", section=2, step=0.9)
    lobe = K.grown(f"Lobe{k}", f"Mask{k}", [K.along(face, 0.80)[0], P(7.4, 2.4), P(12.4, 1.6), P(18.0, -2.4), P(13.6, -5.0), P(7.4, -4.6), K.along(face, 0.92)[0]], girth=(0.9, 0.6), design="rib", section=2, step=1.6)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -7.0), P(3.2, -9.6), P(4.8, -15.0), P(6.4, -22.0), P(9.6, -30.0), P(9.0, -37.0), P(5.4, -43.0), P(4.0, -50.0), P(3.0, -62.0), P(1.6, -74.0), P(0.3, -LONG - 42.0)], girth=(1.2, 0.5), design="rib", section=2, step=2.8)
    limbs += [face, lamp, nib, lobe, side]
    arm = K.pawed(f"Fore{k}", side, (0.14, 0.18), [(9.4, -14.4), (13.6, -12.6), (15.6, -9.0)], a, widths=(1.0, 0.7, 1.1), claws=3, reach=1.8, step=1.8, sway=ARMS)
    # the hind limb: a great thigh out to the side, a shin back, and a foot as long as the shin, forward
    thigh = K.grown(f"Haunch{k}", f"Side{k}", [K.along(side, 0.31)[0], P(13.0, -23.0), P(18.6, -20.6), P(21.6, -23.4), P(19.6, -28.6), P(14.6, -33.6), K.along(side, 0.42)[0]], girth=(1.3, 0.9), design="rib", section=2, step=2.2, sway=SPRING)
    shin = K.pawed(f"Shin{k}", thigh, (0.50, 0.60), [(22.6, -34.0), (25.0, -44.0)], a, widths=(1.7, 1.0, 1.2), claws=0, step=2.4, sway=SPRING)
    foot = K.pawed(f"Pad{k}", shin[0], (0.44, 0.52), [(28.0, -38.0), (30.2, -28.0), (31.0, -19.0)], a, widths=(1.4, 1.2, 1.5), claws=3, reach=3.0, step=2.4, sway=SPRING)
    limbs += arm + [thigh] + shin + foot
    prisms += K.plates(side, (0.20,), (0.5, 1.6, 3.4)) + K.plates(thigh, (0.24, 0.66), (0.5, 1.8, 3.8))
membranes += [K.web("Side0", "Side1", 3), K.web("Mask0", "Mask1", 3)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Haunch{k}", f"Shin{k}", f"Lobe{k}",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tip, -LONG - 46.4, 5.0))

K.stout_all(["Pad#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "the bound that goes on: ribbons off its hips.", grow=[("stream", "Haunch{k}", 0.50, (0.6, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the kick: a hooked spur on each haunch.", grow=[("blade", "Haunch{k}", 0.40, (0.9, 0.0, -0.8), 10.0)], thorns=["Haunch{k}"], bare=["Side{k}", "Mask{k}", "Lobe{k}"]),
    "Mass": K.form(limbs, N, "the big one that does not move aside: braced and square.", grow=[("prop", "Side{k}", 0.36, (0.8, 0.0, -1.0), 8.0)]),
    "Space": K.form(limbs, N, "far off, still going: threads trail from the haunches.", grow=[("thread", "Haunch{k}", 0.56, (0.3, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "Hopper",
    "premise": "Two enormous folded hind limbs, tiny hands, and a tail as heavy as the rest of it. It is for the top of the bound, where it can still change its mind.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 12.8,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Macropus (kangaroos)", "kept": ["a body that is mostly hips", "feet as long as the shins", "small arms held in front", "the thick tail"],
              "changed": ["spread flat, so both sides are its top", "a sting past the tail"], "vessel": "no hull is a kangaroo"},
    "spindles": [core] + limbs + [tail, tip],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {'top_speed': 28.0, 'mouth_reach': 32.0, 'attack': 'whip', 'turn_rate': 7.0, 'motion': {'kind': 'pulse', 'period': 1.2, 'kick': 2.2, 'glide': 0.45, 'glide_turn': 10.0}, 'feel': 'It bounds: a hard kick, a float in which it turns sharply, a kick again. Nimble, nervous, quick to graze.'},
}
