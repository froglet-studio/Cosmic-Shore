"""The Diplocaulus: a boomerang with an animal behind it. The whole front of it is one wide swept crescent, two small lamps set close together near the point, and behind that a flat soft body, four short weak limbs and a tail.

THE REAL ANIMAL (Diplocaulus magnicornis): a water beast older than the dinosaurs; its horns worked like a wing and lifted it off the river bed.
THE HYPERSEA'S: N = 2, seen from above. The Hammerhead's bar is straight and short; this one sweeps back past its own shoulders.

PRISMS: 3 on the crescent and 2 down the flank a side, + 1 sting = 11.
MOTION (science): it lies on the bed, tips the crescent, and the current lifts it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 44.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -30.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

BEND = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.7, "pow": 1.8}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 18.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    horn = rib(f"Horn{k}", None, [P(0.3, -1.8), P(0.3, 8.4), P(3.6, 7.6), P(8.4, 3.6), P(15.0, -3.6), P(22.0, -12.4), P(27.0, -22.0), P(28.4, -27.6), P(25.4, -25.6), P(18.4, -17.4), P(11.4, -11.0), P(5.6, -8.4), P(0.4, -8.0)], (1.7, 1.3), 2.0)
    seam = rib(f"Seam{k}", f"Horn{k}", [K.along(horn, 0.24)[0], P(5.0, 2.0), P(10.0, -4.4), P(16.4, -11.4), P(23.0, -20.2)], (1.0, 0.7), 2.2)
    lamp = rib(f"Lamp{k}", f"Horn{k}", [K.along(horn, 0.02)[0]] + [P(*q) for q in loop(2.5, 1.6, 1.3, 1.4, 9)], (1.5, 1.4), 0.9)
    limbs += [horn, seam, lamp]
    membranes.append(K.web(horn, seam, 5))
    for j in range(5):          # the pitted bone: short ribs across the crescent
        s = 0.31 + 0.042 * j
        limbs.append(rib(f"Pit{k}_{j}", f"Seam{k}", [K.along(seam, 0.12 + 0.19 * j)[0], K.along(horn, min(((abs(K.rz(K.along(horn, u / 100)[0])[0] - K.rz(K.along(seam, 0.12 + 0.19 * j)[0])[0] + 0.4), u / 100) for u in range(55, 97)))[1])[0]], (0.9, 0.7), 2.0))
    side = rib(f"Side{k}", "Core", [P(0.5, -9.8), P(4.6, -11.6), P(6.4, -17.0), P(7.0, -25.0), P(5.8, -33.0), P(3.6, -39.4), P(1.6, -LONG)], (1.4, 1.0), 2.2, sway=BEND)
    limbs.append(side)
    for j in range(5):          # soft folds across the back
        s = 0.24 + 0.12 * j
        q = K.rz(K.along(side, s)[0])
        limbs.append(rib(f"Fold{k}_{j}", f"Side{k}", [K.along(side, s)[0], P(q[0] * 0.5, q[1] - 1.4), P(0.2, q[1] - 0.8)], (0.9, 0.7), 2.0, sway=BEND))
    limbs += K.pawed(f"Fore{k}", side, (0.16, 0.24), [(10.6, -18.0), (13.0, -22.4)], a, widths=(1.3, 0.8, 1.2), claws=4, step=2.2, reach=1.9, sway=FORE)
    limbs += K.pawed(f"Hind{k}", side, (0.60, 0.69), [(9.6, -33.6), (12.0, -38.2)], a, widths=(1.3, 0.8, 1.2), claws=4, step=2.2, reach=1.9, sway=HIND)
    keel = rib(f"Fin{k}", "Core", [P(0.6, -LONG + 1.0), P(2.6, -LONG - 4.0), P(2.4, -LONG - 10.0), P(0.5, -LONG - 15.0)], (1.1, 0.7), 2.0, sway=SWING)
    limbs.append(keel)
    prisms += K.plates(horn, (0.40, 0.48), (0.5, 1.7, 3.8)) + K.plates(horn, (0.70,), (0.5, 1.5, 3.4)) + K.plates(side, (0.36, 0.60), (0.5, 1.5, 3.4))
membranes += [K.web("Side0", "Side1", 3), K.web("Fin0", "Fin1", 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 17.6, 5.2))
SKIN = ["Lamp{k}", "Fin{k}", "Fore{k}Claw_0", "Hind{k}Claw_0"] + [f"Pit{{k}}_{j}" for j in range(5)] + [f"Fold{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "the current does it, if you let it.", grow=[("stream", "Horn{k}", 0.55, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "nothing could get its mouth round it.", grow=[("blade", "Horn{k}", 0.52, (1.0, 0.0, -0.3), 5.0)], thorns=["Side{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "flat on the river bed, for the whole of the Permian.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "a wing that was never meant for air.", grow=[("thread", "Horn{k}", 0.55, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Diplocaulus",
    "premise": "A boomerang with an animal behind it: one wide swept crescent, two lamps close together near the point, and a soft flat body that follows. It flew, slowly, along the bottom.",
    "role": "predator",
    "symmetry": N,
    "lead": 8.4,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Diplocaulus magnicornis", "kept": ["the boomerang crescent", "two lamps close together", "the flat soft body", "four short limbs"],
              "changed": ["no up: two faces the same", "a sting at the tail's end"], "vessel": "no hull leads with a crescent"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Tip the crescent and it lifts. It turns wide, like something that is mostly wing."},
}
