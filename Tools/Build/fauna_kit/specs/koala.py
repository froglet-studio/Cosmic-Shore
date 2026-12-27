"""The Koala: two great ragged round lobes, a long smooth nose down the middle of a round face, and hands made for holding on.

THE REAL ANIMAL (Phascolarctos cinereus): lobes nearly as wide as the face and fringed with long hair, a nose like a dark spoon, two thumbs on each hand, no tail to speak of.
THE HYPERSEA'S: N = 2, seen from above.

PRISMS: 2 on the flank, 1 on each limb = 4 a side, + 1 sting = 9.
MOTION (science): a slow hand-over-hand climb.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 31.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -11.0], [0, 0, -21.0], [0, 0, -LONG]], girth=(1.9, 1.1), design="core", step=3.0)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 2.4], [0, 0, -LONG - 4.6]], girth=(0.6, 0.2), design="spar", step=1.6, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Mask{k}", None, [P(0.3, -1.8), P(0.3, 7.6), P(4.0, 7.4), P(6.6, 4.8), P(7.6, 0.6), P(7.2, -3.8), P(4.8, -7.4)], (1.2, 1.0))
    nib = rib(f"Nib{k}", f"Mask{k}", [P(0.3, 6.8), P(2.0, 6.4), P(2.6, 4.2), P(2.2, 0.6), P(0.3, -1.0)], (1.8, 1.7), 1.1)
    core2 = rib(f"Nob{k}", f"Nib{k}", [K.along(nib, 0.2)[0], P(1.3, 5.2), P(1.5, 3.4), P(1.2, 1.2), P(0.3, 0.2)], (1.7, 1.7), 1.1)
    lamp = rib(f"Lamp{k}", f"Mask{k}", [K.along(face, 0.60)[0]] + [P(*q) for q in loop(4.2, 3.0, 0.8, 0.9, 8)], (1.2, 1.2), 0.8)
    fringe = [K.along(face, 0.70)[0]]
    for j in range(8):                                                             # the great ragged lobe
        b = math.radians(70.0 - 27.0 * j)
        fringe += [P(12.4 + 5.6 * math.cos(b), -1.4 + 5.8 * math.sin(b)), P(12.4 + 4.0 * math.cos(b - 0.24), -1.4 + 4.2 * math.sin(b - 0.24))]
    lobe = rib(f"Lobe{k}", f"Mask{k}", fringe + [K.along(face, 0.90)[0]], (1.1, 0.9), 1.3)
    inner = rib(f"Inner{k}", f"Mask{k}", [K.along(face, 0.76)[0], P(10.4, 1.4), P(13.4, 0.8), P(14.4, -1.8), P(12.4, -3.8), P(9.6, -3.2), K.along(face, 0.86)[0]], (1.0, 1.0), 1.4)
    side = rib(f"Side{k}", "Core", [P(0.6, -7.6), P(7.0, -8.8), P(9.8, -13.0), P(11.4, -19.0), P(11.0, -25.0), P(7.6, -30.0), P(0.5, -LONG - 0.4)], (1.3, 1.0), 2.3)
    bib = rib(f"Bib{k}", "Core", [P(0.5, -9.4), P(4.0, -11.0), P(4.6, -15.0), P(2.6, -19.0), P(0.5, -20.0)], (1.0, 0.9), 1.8)
    limbs += [face, nib, core2, lamp, lobe, inner, side, bib]
    fore = K.pawed(f"Fore{k}", side, (0.20, 0.34), [(16.4, -10.0), (20.4, -5.0), (21.0, 1.0)], a, widths=(2.7, 1.9, 2.1), claws=5, reach=4.0, step=2.2, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.66, 0.80), [(15.4, -30.6), (17.6, -35.0), (17.6, -39.6)], a, widths=(2.8, 1.9, 2.1), claws=5, reach=2.8, step=2.2, sway=HIND)
    limbs += fore + hind
    prisms += K.plates(side, (0.44, 0.60), (0.6, 1.9, 3.8)) + K.plates(fore[0], (0.17,), (0.6, 1.7, 3.2)) + K.plates(hind[0], (0.17,), (0.6, 1.7, 3.2))
membranes += [K.web("Side0", "Side1", 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}", f"Lobe{k}",):
        K.fill(outline, limbs, membranes, prisms)
membranes += [K.web("Mask0", "Mask1", 4, every=2.6)]
prisms.append(K.sting(tail, -LONG - 5.0, 5.0))
SKIN = ["Side{k}", "Hind{k}", "Mask{k}", "Lobe{k}", "Inner{k}", "Lamp{k}", "Nib{k}", "Nob{k}", "Bib{k}"]
FORMS = {
    "Time": K.form(limbs, N, "awake, for once.", grow=[("stream", "Side{k}", 0.62, (0.9, 0.0, -0.9), 20.0)]),
    "Charge": K.form(limbs, N, "somebody is in its tree.", grow=[("blade", "Side{k}", 0.50, (1.0, 0.0, -0.3), 6.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "wedged in the fork and not coming down.", grow=[("prop", "Side{k}", 0.46, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "asleep, twenty hours of it, very high up.", grow=[("thread", "Lobe{k}", 0.50, (1.0, 0.0, 0.1), 22.0)]),
}


SPEC = {
    "species": "Koala",
    "premise": "Two great ragged lobes and a long smooth nose. It is for holding on to one thing and closing its lamps.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 9.0,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Phascolarctos cinereus (koala)", "kept": ["the fringed lobes", "the long spoon of a nose", "long holding hooks", "no tail to speak of"],
              "changed": ["spread flat, so both sides are its top", "a sting where the tail would be"], "vessel": "no hull is a koala"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 3.2, "speed_ease": 1.4, "feel": "Slow. It would rather be holding something."},
}
