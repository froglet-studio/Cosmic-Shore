"""The Beaver: two long front teeth, a round heavy body, webbed hind paddles, and a flat tail like the blade of an oar.

THE REAL ANIMAL (Castor): a blunt face with two chisels in front, tiny lobes, a body like a barrel, small hands, broad webbed hind paddles, and a wide flat
scaled tail that slaps the water.
THE HYPERSEA'S: N = 2, seen from above and spread like a hide; the scales of the tail are a lattice.

PRISMS: 3 down the flank, 1 on the hind paddle, 2 on the rim of the tail = 6 a side, + 1 sting = 13.
MOTION (science): the hind paddles push in turn, the tail rides up and down behind them.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 40.0
FORE = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.5, "pow": 1.8}
ROW = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.3, "pow": 1.4}


def loop(r, z, rr, rz, n=10, start=0.0):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(start + 2 * math.pi * i / n), z + rz * math.sin(start + 2 * math.pi * i / n)) for i in range(n + 1)]


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -27.0], [0, 0, -LONG]], girth=(2.0, 1.2), design="core", step=3.0)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 28.0], [0, 0, -LONG - 34.0]], girth=(1.0, 0.2), design="spar", step=3.0, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = K.grown(f"Mask{k}", None, [P(0.3, -2.0), P(0.3, 8.0), P(3.4, 7.6), P(5.4, 4.6), P(6.4, 0.0), P(7.0, -5.0), P(5.8, -8.6), P(0.5, -9.4)], girth=(1.2, 0.9), design="rib", section=2, step=1.8)
    chisel = K.grown(f"Chisel{k}", f"Mask{k}", [K.along(face, 0.335)[0], P(0.35, 12.6), P(1.9, 12.6), P(2.0, 7.9)], girth=(1.0, 0.9), design="rib", section=2, step=1.4)
    lamp = K.grown(f"Lamp{k}", f"Mask{k}", [K.along(face, 0.03)[0]] + [P(*q) for q in loop(3.9, -0.4, 1.2, 1.2, 9)], girth=(0.9, 0.9), design="rib", section=2, step=0.9)
    nib = K.grown(f"Nib{k}", f"Mask{k}", [K.along(face, 0.28)[0]] + [P(*q) for q in loop(1.4, 5.4, 1.0, 0.9, 7)], girth=(0.8, 0.7), design="rib", section=2, step=0.9)
    lobe = K.grown(f"Lobe{k}", f"Mask{k}", [K.along(face, 0.72)[0], P(8.6, -3.0), P(9.6, -5.2), P(8.4, -7.2), P(6.4, -7.0)], girth=(0.8, 0.7), design="rib", section=2, step=1.2)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -9.8), P(7.6, -11.6), P(11.4, -18.0), P(13.0, -26.0), P(11.4, -34.0), P(6.0, -39.6), P(0.5, -LONG - 0.4)], girth=(1.2, 0.9), design="rib", section=2, step=2.4)
    limbs += [face, chisel, lamp, nib, lobe, side]
    fore = K.pawed(f"Fore{k}", side, (0.20, 0.28), [(13.0, -10.4), (14.4, -4.6), (14.6, -0.6)], a, widths=(1.5, 1.0, 1.4), claws=3, reach=2.4, sway=FORE)
    limbs += fore
    # the hind paddle: five toes with skin between them
    hock = K.grown(f"Hock{k}", f"Side{k}", [K.along(side, 0.64)[0], P(14.6, -34.6), P(17.6, -37.0)], girth=(2.0, 1.6), design="spar", section=2, step=2.0, sway=HIND)
    limbs.append(hock)
    toes = []
    for j in range(5):
        th = math.radians(8 - 27 * j)
        toes.append(K.grown(f"Toe{k}_{j}", f"Hock{k}", [K.along(hock, 1.0)[0], P(17.6 + 5.4 * math.cos(th), -37.0 + 5.4 * math.sin(th)), P(17.6 + (10.4 + 1.2 * math.sin(math.pi * j / 4)) * math.cos(th - 0.1), -37.0 + (10.4 + 1.2 * math.sin(math.pi * j / 4)) * math.sin(th - 0.1))], girth=(0.8, 0.5), design="rib", section=2, step=2.2, sway=ROW))
    limbs += toes
    membranes += [K.web(toes[j], toes[j + 1], 2) for j in range(4)]
    paddle = K.grown(f"Paddle{k}", "Core", [P(0.5, -LONG + 0.6), P(3.0, -LONG - 2.6), P(6.6, -LONG - 8.0), P(9.0, -LONG - 16.0), P(8.8, -LONG - 24.0), P(5.6, -LONG - 31.0), P(0.4, -LONG - 33.4)], girth=(1.2, 0.8), design="rib", section=2, step=2.4, sway=SWING)
    limbs.append(paddle)
    for j in range(6):                                                             # the scales: slanted bars that cross those of the other side
        z = 5.0 + 4.6 * j
        w = 8.4 * math.sin(math.pi * min(1.0, (z + 3.0) / 34.0)) ** 0.7
        limbs.append(K.grown(f"Scale{k}_{j}", "Tail", [[0, 0, -LONG - z], P(w * 0.5, -LONG - z - 2.4), P(w * 0.94, -LONG - z - 1.0)], girth=(0.6, 0.4), design="rib", section=2, step=2.2, sway=SWING))
    prisms += K.plates(side, (0.28, 0.48, 0.68), (0.5, 1.8, 3.8)) + K.plates(toes[2], (0.55,), (0.5, 1.5, 3.2)) + K.plates(paddle, (0.40, 0.66), (0.5, 1.8, 3.8))
membranes += [K.web("Paddle0", "Paddle1", 5), K.web("Chisel0", "Chisel1", 2)]
tip = K.grown("Tip", "Tail", [[0, 0, -LONG - 33.0], [0, 0, -LONG - 36.0], [0, 0, -LONG - 38.0]], girth=(0.5, 0.1), design="spar", step=2.0, sway=SWING)
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}",):
        K.fill(outline, limbs, membranes, prisms)
membranes += [K.web("Side0", "Side1", 4, every=2.6), K.web("Mask0", "Mask1", 4, every=2.6)]
prisms.append(K.sting(tip, -LONG - 38.2, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "the long pull upstream: ribbons off its flanks.", grow=[("stream", "Side{k}", 0.60, (0.8, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the slap: hooks along the rim of the tail.", grow=[("blade", "Paddle{k}", 0.52, (0.9, 0.0, -0.8), 10.0)], thorns=["Side{k}"], bare=["Paddle{k}", "Mask{k}", "Fore{k}", "Lobe{k}", "Lamp{k}", "Nib{k}"] + [f"Toe{{k}}_{j}" for j in range(5)] + [f"Scale{{k}}_{j}" for j in range(6)]),
    "Mass": K.form(limbs, N, "the builder: braced, broad and full.", grow=[("prop", "Side{k}", 0.46, (1.0, 0.0, -0.3), 8.0)]),
    "Space": K.form(limbs, N, "the far side of the pond: threads trail from the tail.", grow=[("thread", "Paddle{k}", 0.62, (0.4, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "Beaver",
    "premise": "Two long front teeth, a round heavy body, webbed paddles and a tail like the blade of an oar. It is for anyone who has moved a river one stick at a time.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 13.4,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Castor (beavers)", "kept": ["two chisels in front", "the barrel of a body", "webbed hind paddles", "the wide flat scaled tail"],
              "changed": ["spread flat, so both sides are its top", "a sting past the tail"], "vessel": "no hull is a beaver"},
    "spindles": [core] + limbs + [tail, tip],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.1,
                   "feel": "Round, steady and strong. It is slow to get going and nothing much stops it."},
}
