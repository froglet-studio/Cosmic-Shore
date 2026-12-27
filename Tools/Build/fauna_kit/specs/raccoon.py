"""The Raccoon: a dark mask across a pointed face, clever hands, and a fat tail of rings.

THE REAL ANIMAL (Procyon lotor): a black mask, round lobes, a hunched plump body, fore hands with five long fingers that feel for things in water, and a
bushy tail banded dark and pale.
THE HYPERSEA'S: N = 2, seen from above and spread like a hide. The mask and every other ring of the tail are skinned; the rest is bare wire.

PRISMS: 3 down the flank, 1 on each limb, 1 on the tail = 6 a side, + 1 sting = 13.
MOTION (science): a rolling amble, hips higher than shoulders; the tail sways a beat late.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 40.0
FORE = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.4, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10, start=0.0):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(start + 2 * math.pi * i / n), z + rz * math.sin(start + 2 * math.pi * i / n)) for i in range(n + 1)]


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -27.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=3.0)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 28.0], [0, 0, -LONG - 34.0]], girth=(0.8, 0.2), design="spar", step=3.0, sway=SWING)
tip = K.grown("Tip", "Tail", [[0, 0, -LONG - 33.0], [0, 0, -LONG - 36.0], [0, 0, -LONG - 38.0]], girth=(0.4, 0.1), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = K.grown(f"Mask{k}", None, [P(0.3, -2.0), P(0.3, 11.6), P(1.7, 10.8), P(2.4, 7.4), P(4.8, 4.2), P(9.2, 0.0), P(8.4, -4.4), P(5.6, -8.0), P(0.5, -9.2)], girth=(1.1, 0.8), design="rib", section=2, step=1.8)
    lamp = K.grown(f"Lamp{k}", f"Mask{k}", [K.along(face, 0.03)[0]] + [P(*q) for q in loop(3.6, 0.0, 1.4, 1.2, 9)], girth=(1.1, 1.1), design="rib", section=2, step=0.9)
    band = K.grown(f"Band{k}", f"Mask{k}", [K.along(face, 0.42)[0], P(2.0, 3.8), P(4.8, 2.6), P(8.4, 0.2)], girth=(0.6, 0.5), design="rib", section=2, step=1.4)
    under = K.grown(f"Smudge{k}", f"Mask{k}", [K.along(face, 0.02)[0], P(1.6, -2.4), P(4.6, -3.0), P(8.4, 0.0)], girth=(0.6, 0.5), design="rib", section=2, step=1.4)
    nib = K.grown(f"Nib{k}", f"Mask{k}", [K.along(face, 0.37)[0], P(1.3, 9.2), P(0.3, 8.2)], girth=(0.9, 0.6), design="rib", section=2, step=0.9)
    lobe = K.grown(f"Lobe{k}", f"Mask{k}", [K.along(face, 0.68)[0], P(10.8, -1.4), P(12.6, -4.4), P(11.0, -7.4), P(7.6, -6.8)], girth=(0.9, 0.7), design="rib", section=2, step=1.4)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -9.6), P(6.8, -12.4), P(9.0, -19.0), P(11.4, -28.0), P(10.0, -35.6), P(5.6, -39.6), P(0.5, -LONG - 0.4)], girth=(1.2, 0.8), design="rib", section=2, step=3.5)
    limbs += [face, lamp, band, under, nib, lobe, side]
    membranes.append(K.web(band, under, 3))
    fore = K.pawed(f"Fore{k}", side, (0.22, 0.32), [(13.4, -14.0), (17.4, -7.0), (19.0, -1.0)], a, widths=(2.0, 1.1, 1.7), claws=5, step=4.3, reach=4.2, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.62, 0.73), [(16.0, -33.0), (19.6, -40.0), (20.6, -47.0)], a, widths=(2.4, 1.3, 2.0), claws=4, step=4.3, reach=2.8, sway=HIND)
    limbs += fore + hind
    for j, (z0, z1, w0, w1) in enumerate(((0.6, 6.0, 2.0, 4.6), (6.0, 11.4, 4.6, 6.0), (11.4, 16.8, 6.0, 6.4), (16.8, 22.2, 6.4, 5.8), (22.2, 27.6, 5.8, 4.4), (27.6, 33.2, 4.4, 1.0))):          # the rings
        ring = K.grown(f"Ring{k}_{j}", "Tail" if j else "Core", [[0, 0, -LONG - z0], P(w0 * 0.9, -LONG - z0 - 0.3), P(0.5 * (w0 + w1) + 0.7, -LONG - 0.5 * (z0 + z1)), P(w1 * 0.9, -LONG - z1 + 0.3), [0, 0, -LONG - z1]], girth=(0.8, 0.8), design="rib", section=2, step=1.8, sway=SWING)
        limbs.append(ring)
    prisms += K.plates(side, (0.28, 0.46, 0.66), (0.5, 1.7, 3.6)) + K.plates(fore[0], (0.20,), (0.5, 1.5, 3.2)) + K.plates(hind[0], (0.20,), (0.5, 1.5, 3.2)) + K.plates(K.find(limbs, f"Ring{k}_2"), (0.50,), (0.5, 1.6, 3.4))
membranes += [K.web(f"Ring0_{j}", f"Ring1_{j}", 5) for j in (1, 3, 5)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
membranes += [K.web("Side0", "Side1", 4, every=2.6)]
prisms.append(K.sting(tip, -LONG - 38.4, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "the long night: ribbons off its hips.", grow=[("stream", "Side{k}", 0.62, (0.8, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "caught in the light: hooks on the hands.", grow=[("blade", "Ring{k}_3", 0.5, (0.8, 0.0, -0.8), 10.0)], thorns=["Fore{k}"], bare=["Side{k}", "Hind{k}", "Mask{k}", "Lobe{k}", "Lamp{k}", "Nib{k}", "Band{k}", "Smudge{k}"] + [f"Ring{{k}}_{j}" for j in (0, 1, 2, 3, 4, 5)]),
    "Mass": K.form(limbs, N, "the fat one, before winter: braced and low.", grow=[("prop", "Side{k}", 0.52, (1.0, 0.0, -0.3), 8.0)]),
    "Space": K.form(limbs, N, "gone over the wall: threads trail from its tail.", grow=[("thread", "Ring{k}_4", 0.5, (0.3, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "Raccoon",
    "premise": "A dark mask across a pointed face, clever hands, and a fat tail of rings. It is for the thing you put down and cannot find again.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 12.6,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Procyon lotor (raccoon)", "kept": ["the mask", "five long fingers on the fore hands", "the plump hunched body", "the ringed tail"],
              "changed": ["spread flat, so both sides are its top", "a sting past the last ring"], "vessel": "no hull is a raccoon"},
    "spindles": [core] + limbs + [tail, tip],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 28.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 1.4,
                   "feel": "Busy and close to things. It turns on the spot, takes what is there and ambles off."},
}
