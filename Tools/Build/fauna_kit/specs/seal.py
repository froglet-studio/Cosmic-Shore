"""The Seal: a smooth spotted spindle with a blunt whiskered face, two short oars and a double fan held together behind.

THE REAL ANIMAL (Phoca vitulina): a body widest just behind the oars and tapering all the way back, a round head with no outer lobes, stiff whiskers, rings and spots, and hind flippers that close like two hands.
THE HYPERSEA'S: N = 2, seen from above.

PRISMS: 3 down the flank, 1 on the oar, 1 on the fan = 5 a side, + 1 sting = 11.
MOTION (science): the hind end sculls from side to side; the oars only steer.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 44.0
FORE = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


SCULL = {"dir": [0, 1, 0], "amp": 5.0, "waves": 0.5, "pow": 1.8}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -30.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=3.2)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 3.0], [0, 0, -LONG - 6.4]], girth=(0.8, 0.2), design="spar", step=1.8, sway=SCULL)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.12, a=a: K.lifted(r, a, z, h * r)
    face = rib(f"Mask{k}", None, [P(0.3, -1.8), P(0.3, 8.0), P(3.4, 7.8), P(4.6, 5.6), P(5.6, 2.0), P(6.2, -2.4), P(5.6, -7.0)], (1.2, 1.0))
    nib = rib(f"Nib{k}", f"Mask{k}", [P(0.3, 7.6), P(1.4, 7.0), P(0.9, 5.4), P(0.3, 5.0)], (1.2, 1.0), 0.8)
    pad = rib(f"Pad{k}", f"Mask{k}", [K.along(face, 0.52)[0], P(3.2, 4.8), P(2.0, 3.8), P(0.4, 4.4)], (1.0, 0.9), 1.0)
    lamp = rib(f"Lamp{k}", f"Mask{k}", [K.along(face, 0.68)[0]] + [P(*q) for q in loop(3.4, 0.6, 1.3, 1.5, 10)], (1.2, 1.2), 0.8)
    limbs += [face, nib, pad, lamp]
    for j, (r, z) in enumerate(((9.6, 9.4), (10.6, 6.0), (10.0, 2.6))):             # the whiskers
        limbs.append(K.grown(f"Bristle{k}_{j}", f"Pad{k}", [K.along(pad, 0.22 + 0.10 * j)[0], P(6.0, 6.8 - 1.4 * j), P(r, z)], girth=(0.35, 0.1), design="spar", section=2, step=2.0))
    side = rib(f"Side{k}", "Core", [P(0.6, -6.2), P(5.8, -7.4), P(9.4, -12.4), P(11.2, -19.0), P(10.4, -27.0), P(7.2, -35.0), P(3.6, -41.6), P(0.5, -LONG - 0.2)], (1.4, 0.8), 2.4)
    limbs.append(side)
    for j, (r, z, s) in enumerate(((5.6, -14.0, 1.7), (3.0, -19.6, 1.4), (7.4, -21.4, 1.8), (4.2, -26.4, 1.6), (6.4, -30.4, 1.3), (2.6, -33.4, 1.2))):
        limbs.append(rib(f"Spot{k}_{j}", "Core", [P(0.3, z + 0.8), P(*loop(r, z, s, s, 8)[0])] + [P(*q) for q in loop(r, z, s, s * 1.15, 8)[1:]], (0.9, 1.1), 1.2))
    oar = K.pawed(f"Oar{k}", side, (0.24, 0.38), [(14.4, -18.0), (16.6, -23.0)], a, widths=(3.2, 3.4, 3.4), claws=5, reach=1.2, step=2.2, sway=FORE)
    limbs += oar
    fan = rib(f"Fan{k}", "Core", [P(0.6, -LONG + 1.6), P(3.0, -LONG - 1.0), U(6.6, -LONG - 7.0), U(9.0, -LONG - 14.0), U(6.6, -LONG - 13.0), U(6.0, -LONG - 16.4), U(4.2, -LONG - 13.6), U(3.0, -LONG - 16.0), U(1.8, -LONG - 9.0), P(0.6, -LONG + 0.4)], (1.0, 0.7), 1.8, sway=SCULL)
    limbs.append(fan)
    for j, (r, z) in enumerate(((8.0, -LONG - 12.4), (5.6, -LONG - 14.4), (3.0, -LONG - 14.0))):
        limbs.append(K.grown(f"Ray{k}_{j}", f"Fan{k}", [K.along(fan, 0.10)[0], U(0.55 * r + 1.0, -LONG - 7.0), U(r, z)], girth=(0.7, 0.4), design="rib", section=2, step=2.4, sway=SCULL))
    prisms += K.plates(side, (0.30, 0.48, 0.66), (0.6, 1.9, 3.8)) + K.plates(oar[0], (0.20,), (0.5, 1.6, 3.0)) + K.plates(fan, (0.22,), (0.5, 1.6, 3.2))
membranes += [K.web("Side0", "Side1", 4)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Oar{k}",):
        K.fill(outline, limbs, membranes, prisms)
membranes += [K.web("Fan0", "Fan1", 4, every=2.6)]
prisms.append(K.sting(tail, -LONG - 6.8, 5.0))
SKIN = ["Side{k}", "Mask{k}", "Nib{k}", "Pad{k}", "Lamp{k}", "Oar{k}", "Fan{k}"] + [f"Spot{{k}}_{j}" for j in range(6)] + [f"Bristle{{k}}_{j}" for j in range(3)] + [f"Ray{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "one long glide under the ice.", grow=[("stream", "Side{k}", 0.70, (0.8, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "something large is below. Out, now.", grow=[("blade", "Side{k}", 0.50, (1.0, 0.0, -0.4), 7.0)], thorns=["Side{k}"], bare=[s for s in SKIN if s != "Side{k}"]),
    "Mass": K.form(limbs, N, "hauled out on the rock and as round as the rock.", grow=[("prop", "Side{k}", 0.52, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "asleep, hanging in open water.", grow=[("thread", "Fan{k}", 0.40, (0.7, 0.0, -1.0), 24.0)]),
}


SPEC = {
    "species": "Seal",
    "premise": "A smooth spotted spindle with a blunt whiskered face and two hands closed behind it. It is for looking at you from ten units off, and then not being there.",
    "role": "predator",
    "symmetry": N,
    "lead": 9.8,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Phoca vitulina (harbour seal)", "kept": ["no outer lobes", "spots and rings", "stiff whiskers", "the closed double fan behind"],
              "changed": ["spread flat, so both sides are its top", "a sting between the two fans"], "vessel": "no hull is a seal"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 36.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 6.5, "speed_ease": 1.4, "feel": "A push, then a very long glide. It rolls through turns."},
}
