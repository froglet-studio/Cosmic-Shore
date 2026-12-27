"""The Warthog: a long wedge of a face with a flat disc at the end of it, two tusks that curl out and up, and a comb of bristle down its back.

THE REAL ANIMAL (Phacochoerus africanus): heavy in the shoulder and narrow in the hips, a long flat snout ending in a disc of gristle, tusks that curl out and up, a mane, and a thin tail with a tassel.
THE HYPERSEA'S: N = 2, seen from above and spread like a hide; the bristle is one zigzag line on either side of the axis.

PRISMS: 4 down the flank, 1 on each limb = 6 a side, + 1 sting = 13.
MOTION (science): a stiff quick trot, then a straight rush.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 49.0
FORE = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.4, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10, start=0.0):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(start + 2 * math.pi * i / n), z + rz * math.sin(start + 2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -18.0], [0, 0, -34.0], [0, 0, -LONG]], girth=(2.0, 1.1), design="core", step=3.4)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 11.0]], girth=(0.5, 0.2), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Mask{k}", None, [P(0.3, -1.8), P(0.3, 10.8), P(2.4, 10.6), P(2.5, 6.0), P(4.0, 1.0), P(6.4, -4.0), P(8.0, -10.0), P(6.6, -15.0)], (1.2, 0.9))
    disc = rib(f"Disc{k}", f"Mask{k}", [K.along(face, 0.42)[0], P(0.3, 13.2), P(2.6, 13.0), P(3.7, 11.8), P(2.6, 10.6), P(0.3, 10.4)], (1.5, 1.5), 1.1)
    nib = rib(f"Nib{k}", f"Disc{k}", [K.along(disc, 0.35)[0]] + [P(*q) for q in loop(1.5, 11.9, 0.5, 0.7, 6)], (1.1, 1.1), 0.6)
    tusk = rib(f"Tusk{k}", f"Mask{k}", [K.along(face, 0.56)[0], P(4.8, 6.8), P(6.8, 9.2), P(6.6, 12.4), P(5.6, 9.6), P(4.0, 8.0), P(2.6, 7.4)], (1.3, 0.8), 1.3)
    lamp = rib(f"Lamp{k}", f"Mask{k}", [K.along(face, 0.02)[0]] + [P(*q) for q in loop(3.4, -2.8, 0.7, 0.9, 7)], (1.0, 1.0), 0.8)
    lobe = rib(f"Lobe{k}", f"Mask{k}", [K.along(face, 0.80)[0], P(11.0, -7.4), P(14.0, -11.6), P(9.8, -12.0), K.along(face, 0.90)[0]], (1.1, 0.8), 1.5)
    side = rib(f"Side{k}", "Core", [P(0.6, -13.6), P(10.0, -15.4), P(14.0, -22.0), P(13.4, -31.0), P(11.0, -40.0), P(7.4, -47.0), P(0.5, -LONG - 0.4)], (1.4, 1.0), 2.4)
    limbs += [face, disc, nib, tusk, lamp, lobe, side]
    comb = [P(0.4, -11.0)]
    for j in range(7):                                                             # the comb of bristle down its back, highest at the shoulder
        z, r = -12.6 - 4.2 * j, 5.6 - 0.45 * j
        comb += [P(r, z - 3.0), P(1.5, z - 3.4)]
    limbs.append(rib(f"Bristle{k}", "Core", comb + [P(0.4, -43.4)], (1.0, 0.6), 1.9))
    fore = K.pawed(f"Fore{k}", side, (0.22, 0.33), [(18.4, -16.0), (21.0, -9.0), (20.8, -2.4)], a, widths=(2.6, 1.5, 1.8), claws=2, reach=2.0, step=2.6, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.70, 0.81), [(15.4, -48.4), (18.0, -55.0), (17.6, -61.6)], a, widths=(2.8, 1.5, 1.8), claws=2, reach=2.0, step=2.6, sway=HIND)
    limbs += fore + hind
    prisms += K.plates(side, (0.17, 0.41, 0.54, 0.68), (0.6, 1.9, 3.9)) + K.plates(fore[0], (0.18,), (0.6, 1.6, 3.4)) + K.plates(hind[0], (0.18,), (0.6, 1.6, 3.4))
    limbs.append(rib(f"Tassel{k}", "Tail", [P(0.2, -LONG - 6.4), P(1.6, -LONG - 9.0), P(1.2, -LONG - 11.6), P(0.2, -LONG - 12.4)], (0.7, 0.4), 1.2, sway=SWING))
membranes += [K.web("Disc0", "Disc1", 2), K.web("Bristle0", "Bristle1", 2)]
tip = K.grown("TailTip", "Tail", [[0, 0, -LONG - 11.0], [0, 0, -LONG - 13.0]], girth=(0.3, 0.1), design="spar", step=1.4, sway=SWING)
limbs.append(tip)
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}", f"Lobe{k}", f"Tusk{k}",):
        K.fill(outline, limbs, membranes, prisms)
membranes += [K.web("Side0", "Side1", 4, every=2.6)]
prisms.append(K.sting(tip, -LONG - 12.6, 5.0))
SKIN = ["Side{k}", "Hind{k}", "Mask{k}", "Lobe{k}", "Lamp{k}", "Nib{k}", "Disc{k}", "Bristle{k}", "Tassel{k}", "Tusk{k}"]
FORMS = {
    "Time": K.form(limbs, N, "out of the long grass and across: ribbons off its shoulders.", grow=[("stream", "Side{k}", 0.24, (0.8, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the reason for the tusks.", grow=[("blade", "Hind{k}", 0.40, (0.8, 0.0, -0.8), 9.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the old one in the wallow: caked, braced and immovable.", grow=[("prop", "Side{k}", 0.48, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a grunt in the dark, somewhere: threads trail from its coat.", grow=[("thread", "Side{k}", 0.74, (0.4, 0.0, -1.0), 26.0)]),
}


SPEC = {
    "species": "Warthog",
    "premise": "A long wedge of a face with a flat disc at the end of it, two tusks that curl out and up, and a comb of bristle down its back. It is for the moment the long grass stops moving.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 14.2,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Phacochoerus africanus (common warthog)", "kept": ["the nose disc with two holes", "tusks that curl outside the lip", "a comb of bristle", "heavy shoulders and narrow hips"],
              "changed": ["spread flat, so both sides are its top", "a sting past the end of the tail"], "vessel": "no hull is a warthog"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 34.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 1.6, "feel": "All shoulder. Slow to turn, and once it has a line it keeps it."},
}
