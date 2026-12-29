"""The Rotifer: a clear trumpet with two turning wheels of hairs on its front, a grinding mill inside, and a jointed foot that ends in two toes.

THE REAL ANIMAL (Philodina roseola): the wheels do not turn, the hairs only beat in order; it pulls food down between them, and creeps like a leech.
THE HYPERSEA'S: N = 2, seen from above.

PRISMS: 3 on the trumpet = 3 a side, + 1 sting = 7.
MOTION (science): a wave runs round each wheel for ever; the foot folds and stretches.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 40.0
FORE = {"dir": [0, 0, 1], "amp": 1.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 1.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


WHEEL = {"dir": [0, 0, 1], "amp": 1.6, "waves": 0.4, "pow": 1.0}

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -13.0], [0, 0, -27.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 4.0], [0, 0, -LONG - 9.0]], girth=(0.6, 0.2), design="spar", step=1.8, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    side = rib(f"Side{k}", None, [P(0.3, -1.8), P(0.3, 2.6), P(2.0, 1.0), P(4.4, -0.6), P(5.2, -4.0), P(6.4, -10.0), P(7.4, -17.0), P(6.6, -24.0), P(4.0, -30.0), P(2.6, -34.0)], (1.2, 1.0), 2.0)
    limbs.append(side)
    wheel = rib(f"Wheel{k}", f"Side{k}", [K.along(side, 0.24)[0]] + [P(6.0 - 4.6 * math.cos(b), 3.6 + 3.4 * math.sin(b)) for b in (-0.9, -0.2, 0.5, 1.2, 1.9, 2.6, 3.3, 4.0, 4.7, 5.4)], (1.6, 1.4), 1.4)
    hub = rib(f"Hub{k}", f"Wheel{k}", [K.along(wheel, 0.10)[0]] + [P(6.0 - 2.4 * math.cos(b), 3.6 + 1.7 * math.sin(b)) for b in (-0.9, 0.0, 0.9, 1.8, 2.7, 3.6, 4.5, 5.4)], (0.9, 0.9), 1.4)
    limbs += [wheel, hub]
    membranes.append(K.web(wheel, hub, 3))
    for j in range(13):          # the hairs of the wheel, all bent the same way
        b = -0.2 + 5.3 * j / 12
        want = P(6.0 - 4.6 * math.cos(b), 3.6 + 3.4 * math.sin(b))
        t = min((s / 200 for s in range(201)), key=lambda s: math.dist(K.along(wheel, s)[0], want))
        c = b + 0.34
        limbs.append(K.grown(f"Hair{k}_{j}", f"Wheel{k}", [K.along(wheel, t)[0], P(6.0 - 6.6 * math.cos(b + 0.1), 3.6 + 5.2 * math.sin(b + 0.1)), P(6.0 - 7.6 * math.cos(c), 3.6 + 6.0 * math.sin(c))], girth=(0.5, 0.1), design="spar", section=2, step=2.0, sway=dict(WHEEL, phase=0.8 * j)))
    mill = rib(f"Mill{k}", "Core", [P(0.5, -9.0), P(2.6, -9.6), P(3.4, -12.0), P(2.2, -14.4), P(0.5, -13.6)], (1.8, 1.5), 1.2)
    limbs.append(mill)
    limbs += [rib(f"Tooth{k}_{j}", f"Mill{k}", [K.along(mill, 0.42 + 0.12 * j)[0], P(1.8, -11.2 - 0.9 * j), P(0.5, -11.4 - 0.9 * j)], (0.9, 0.9), 0.9) for j in range(3)]
    egg = rib(f"Egg{k}", "Core", [P(0.5, -18.0), P(3.0, -19.0), P(4.0, -22.0), P(2.8, -25.4), P(0.5, -26.4)], (1.3, 1.1), 1.5)
    limbs.append(egg)
    for j in range(3):          # the foot, drawn in like a spyglass
        z = -33.0 - 5.0 * j; r = 3.2 - 0.7 * j
        limbs.append(rib(f"Joint{k}_{j}", "Core" if j < 2 else "Tail", [P(0.4, z + 0.6), P(r, z), P(r - 0.3, z - 3.6), P(0.5, z - 4.4)], (1.3, 1.1), 1.4, sway=SWING))
    toe = rib(f"Toe{k}", "Tail", [P(0.3, -LONG - 5.0), P(2.6, -LONG - 7.4), P(5.0, -LONG - 11.4)], (1.2, 0.3), 1.6, sway=SWING)
    limbs.append(toe)
    prisms += K.plates(side, (0.46, 0.62, 0.78), (0.6, 1.7, 3.4))
membranes += [K.web("Side0", "Side1", 5), K.web("Egg0", "Egg1", 3)]
tip = K.grown("TailTip", "Tail", [[0, 0, -LONG - 9.0], [0, 0, -LONG - 12.0]], girth=(0.4, 0.15), design="spar", step=1.4, sway=SWING)
limbs.append(tip)
prisms.append(K.sting(tip, -LONG - 12.2, 4.0))
SKIN = ["Side{k}", "Wheel{k}", "Hub{k}", "Mill{k}", "Egg{k}", "Toe{k}"] + [f"Joint{{k}}_{j}" for j in range(3)] + [f"Tooth{{k}}_{j}" for j in range(3)] + [f"Hair{{k}}_{j}" for j in range(13)]
FORMS = {
    "Time": K.form(limbs, N, "let go, and spinning away behind its own wheels.", grow=[("stream", "Toe{k}", 0.90, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "the mill has started. Do not go in.", grow=[("blade", "Side{k}", 0.62, (1.0, 0.0, -0.4), 8.0)], thorns=["Toe{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "dried to a speck, and waiting for rain.", grow=[("prop", "Side{k}", 0.62, (1.0, 0.0, 0.0), 5.0)]),
    "Space": K.form(limbs, N, "two small wheels, turning in all that water.", grow=[("thread", "Side{k}", 0.40, (1.0, 0.0, 0.0), 20.0)]),
}


SPEC = {
    "species": "Rotifer",
    "premise": "A clear trumpet with two turning wheels of hairs on its front, a grinding mill inside, and a jointed foot with two toes.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 10.0,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Rotifer (Philodina roseola)", "kept": ["the two wheels of hairs", "the mill", "the spyglass foot", "two toes"],
              "changed": ["no up: two faces the same", "a sting between the toes"], "vessel": "no hull is a trumpet"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "It hangs by its foot and pulls the world toward it, then lets go and spins off somewhere else."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
