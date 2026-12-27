"""The Leopard: rings of dark all over a long low body, small round lobes, heavy forelimbs and a tail as long as the rest.

THE REAL ANIMAL (Panthera pardus): the marks are rings, open in the middle; the body is long, the limbs short and thick, the tail long enough to balance it along a bough.
THE HYPERSEA'S: N = 2, seen from above.

PRISMS: 2 on the flank, 1 on each limb, 1 on the tail's side = 5 a side, + 1 sting = 11.
MOTION (science): a low stalk; the tail swings slowly behind.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 43.0
FORE = {"dir": [0, 0, 1], "amp": 3.8, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.8, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -29.0], [0, 0, -LONG]], girth=(1.8, 1.0), design="core", step=3.2)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 13.0], [0, 0, -LONG - 26.0], [0, 0, -LONG - 38.0]], girth=(1.1, 0.6), design="spar", step=2.8, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Mask{k}", None, [P(0.3, -1.8), P(0.3, 8.8), P(2.4, 8.4), P(3.4, 5.8), P(5.6, 2.8), P(6.4, -1.6), P(5.0, -6.0)], (1.2, 1.0))
    nib = rib(f"Nib{k}", f"Mask{k}", [P(0.3, 7.8), P(1.5, 7.4), P(0.3, 5.6)], (1.3, 1.2), 0.8)
    lamp = rib(f"Lamp{k}", f"Mask{k}", [K.along(face, 0.70)[0], P(4.4, 3.4), P(3.0, 3.0), P(2.2, 1.8), P(3.8, 1.8), P(4.8, 2.6)], (1.1, 1.1), 0.9)
    lobe = rib(f"Lobe{k}", f"Mask{k}", [K.along(face, 0.84)[0], P(7.6, -0.6), P(8.2, -3.0), P(6.8, -4.6), K.along(face, 0.96)[0]], (1.1, 0.9), 1.0)
    side = rib(f"Side{k}", "Core", [P(0.6, -6.6), P(6.6, -8.0), P(9.0, -13.0), P(8.4, -21.0), P(8.0, -29.0), P(8.2, -36.0), P(5.6, -41.6), P(0.5, -LONG - 0.4)], (1.3, 1.0), 2.3)
    limbs += [face, nib, lamp, lobe, side]
    spots = ((5.6, -11.8, 1.5), (2.7, -16.0, 1.4), (5.6, -20.0, 1.5), (2.7, -24.2, 1.4), (5.4, -28.2, 1.5), (2.7, -32.4, 1.4), (5.2, -36.6, 1.5))
    for j, (r, z, s) in enumerate(spots):                                          # the rings
        limbs.append(rib(f"Ring{k}_{j}", "Core", [P(0.3, z)] + [P(*q) for q in loop(r, z, s, s, 8)], (0.5, 1.7), 1.1))
    fore = K.pawed(f"Fore{k}", side, (0.14, 0.27), [(14.0, -8.0), (16.4, -2.6), (16.6, 3.0)], a, widths=(2.9, 2.0, 2.5), claws=4, reach=2.0, step=2.2, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.66, 0.82), [(13.6, -40.0), (15.0, -46.0), (17.0, -51.0)], a, widths=(3.0, 1.7, 2.2), claws=4, reach=1.8, step=2.2, sway=HIND)
    rope = rib(f"Rope{k}", "Core", [P(0.4, -LONG + 0.8), P(1.7, -LONG - 5.0), P(1.6, -LONG - 14.0), P(1.7, -LONG - 24.0), P(2.0, -LONG - 33.0), P(1.6, -LONG - 38.6), P(0.3, -LONG - 40.4)], (0.9, 0.7), 2.4, sway=SWING)
    limbs += fore + hind + [rope]
    for j in range(4):                                                             # bands down the tail
        z = -LONG - 10.0 - 7.4 * j
        limbs.append(rib(f"Hoop{k}_{j}", "Tail", [P(0.3, z), P(1.9, z - 0.6), P(1.9, z - 2.2), P(0.3, z - 2.6)], (1.5, 1.5), 1.2, sway=SWING))
    prisms += K.plates(side, (0.38, 0.56), (0.6, 1.8, 3.6)) + K.plates(fore[0], (0.17,), (0.6, 1.8, 3.4)) + K.plates(hind[0], (0.17,), (0.6, 1.8, 3.4)) + K.plates(rope, (0.34,), (0.5, 1.4, 3.0))
membranes += [K.web("Side0", "Side1", 2)]
tip = K.grown("TailTip", "Tail", [[0, 0, -LONG - 38.0], [0, 0, -LONG - 42.0]], girth=(0.4, 0.1), design="spar", step=1.6, sway=SWING)
limbs.append(tip)
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
membranes += [K.web("Mask0", "Mask1", 4, every=2.6)]
prisms.append(K.sting(tip, -LONG - 41.6, 5.0))
SKIN = ["Side{k}", "Hind{k}", "Mask{k}", "Lobe{k}", "Lamp{k}", "Nib{k}", "Rope{k}"] + [f"Ring{{k}}_{j}" for j in range(7)] + [f"Hoop{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "one leap from the bough to the ground.", grow=[("stream", "Side{k}", 0.62, (0.9, 0.0, -0.9), 22.0)]),
    "Charge": K.form(limbs, N, "it has stopped moving. That is worse.", grow=[("blade", "Side{k}", 0.50, (1.0, 0.0, -0.3), 7.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "fed, and draped over a bough.", grow=[("prop", "Side{k}", 0.46, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "dusk, and only the rings to see.", grow=[("thread", "Rope{k}", 0.60, (0.6, 0.0, -1.0), 24.0)]),
}


SPEC = {
    "species": "Leopard",
    "premise": "Dark rings all over a long low body, and a tail as long as the rest of it. It is for having been there for some time.",
    "role": "predator",
    "symmetry": N,
    "lead": 9.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Panthera pardus (leopard)", "kept": ["rings open in the middle", "the very long tail", "small round lobes", "thick forelimbs"],
              "changed": ["spread flat, so both sides are its top", "a sting past the end of the tail"], "vessel": "no hull is a leopard"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 40.0, "mouth_reach": 38.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.4, "feel": "Slow, slow, and then all at once. The tail carries it round."},
}
