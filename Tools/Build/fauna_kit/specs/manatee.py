"""The Manatee: a barrel that narrows both ways, two round paddles, and a tail like the blade of a great oar.

THE REAL ANIMAL (Trichechus manatus): a blunt bristled muzzle, tiny eyes, no neck, no hind limbs, and one flat round tail.
THE HYPERSEA'S: N = 2, seen from above.

PRISMS: 3 on the flank, 1 on the paddle, 1 on the tail = 5 a side, + 1 sting = 11.
MOTION (science): the whole tail rises and falls once, and it coasts a long way on that.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 46.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -16.0], [0, 0, -31.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

FLUKE = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.3, "pow": 1.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 28.0]], girth=(0.8, 0.2), design="spar", step=2.8, sway=FLUKE)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    side = rib(f"Side{k}", None, [P(0.3, -1.8), P(0.3, 8.6), P(4.4, 8.0), P(6.0, 4.6), P(6.4, 0.0), P(9.6, -7.0), P(13.4, -17.0), P(13.6, -27.0), P(10.0, -38.0), P(5.4, -LONG)], (1.6, 1.0), 2.4)
    snout = rib(f"Snout{k}", f"Side{k}", [K.along(side, 0.24)[0], P(4.0, 3.4), P(2.4, 5.0), P(0.4, 3.6)], (1.0, 0.8), 1.4)
    pore = rib(f"Pore{k}", f"Snout{k}", [K.along(snout, 0.55)[0]] + [P(*q) for q in loop(2.4, 6.6, 0.7, 0.8, 7)], (0.9, 0.9), 0.8)
    lamp = rib(f"Lamp{k}", f"Side{k}", [K.along(side, 0.33)[0]] + [P(*q) for q in loop(4.6, 0.6, 0.7, 0.7, 7)], (1.0, 1.0), 0.7)
    paddle = rib(f"Paddle{k}", f"Side{k}", [K.along(side, 0.42)[0], P(15.0, -5.0), P(20.6, -8.0), P(24.0, -14.0), P(23.6, -19.0), P(20.0, -19.6), P(16.0, -15.6), P(11.6, -12.6)], (1.4, 0.9), 2.0, sway=FORE)
    blade = rib(f"Blade{k}", "Core", [P(0.5, -LONG + 1.0), P(5.2, -LONG - 1.0), P(10.0, -LONG - 8.0), P(12.0, -LONG - 16.0), P(10.0, -LONG - 23.0), P(5.4, -LONG - 27.4), P(0.3, -LONG - 28.4)], (1.4, 0.8), 2.4, sway=FLUKE)
    limbs += [side, snout, pore, lamp, paddle, blade]
    for j, z in enumerate((-12.0, -21.0, -30.0)):          # the creases of its skin
        t = min((s / 200 for s in range(201)), key=lambda s: abs(K.along(side, s)[0][2] - z) if s > 0.35 else 99)
        q = K.along(side, t)[0]; r = math.hypot(q[0], q[1])
        limbs.append(rib(f"Fold{k}_{j}", f"Side{k}", [q, P(r * 0.62, z - 1.6), P(r * 0.34, z - 1.0)], (0.8, 0.4), 1.8))
    prisms += K.plates(side, (0.52, 0.66, 0.82), (0.6, 2.0, 4.2)) + K.plates(paddle, (0.30,), (0.6, 1.8, 3.6)) + K.plates(blade, (0.46,), (0.6, 1.9, 4.0))
membranes += [K.web("Side0", "Side1", 6), K.web("Blade0", "Blade1", 5)]
prisms.append(K.sting(tail, -LONG - 28.8, 5.0))
SKIN = ["Side{k}", "Snout{k}", "Pore{k}", "Lamp{k}", "Blade{k}", "Fold{k}_0", "Fold{k}_1", "Fold{k}_2"]
FORMS = {
    "Time": K.form(limbs, N, "one stroke, and a long quiet glide.", grow=[("stream", "Paddle{k}", 0.50, (0.5, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "even this one can be pushed too far.", grow=[("blade", "Blade{k}", 0.40, (1.0, 0.0, -0.4), 9.0)], thorns=["Paddle{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "asleep on the bottom, like a boulder with a pulse.", grow=[("prop", "Side{k}", 0.62, (1.0, 0.0, -0.3), 7.0)]),
    "Space": K.form(limbs, N, "a warm spring, far up a river nobody maps.", grow=[("thread", "Blade{k}", 0.62, (0.6, 0.0, -1.0), 26.0)]),
}


SPEC = {
    "species": "Manatee",
    "premise": "A barrel of a body, a blunt bristled muzzle, two round paddles, and a tail like the blade of a great oar.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 9.0,
    "sway_hz": 0.35,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "West Indian manatee (Trichechus manatus)", "kept": ["the barrel body", "round paddles", "the oar of a tail", "creased skin"],
              "changed": ["no up: two faces the same", "a sting behind the oar"], "vessel": "no hull is a grazing barrel with one oar"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 2.0, "speed_ease": 1.4, "feel": "Heavy and gentle: one push carries you a long way, and nothing turns quickly."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
