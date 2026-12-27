"""The Scutiger: a house centipede, a short striped rod carried on thirty long bent limbs, each pair longer than the last, the final pair trailing like feelers.

THE REAL ANIMAL (Scutigera coleoptrata): the fastest thing on a cellar wall; it stops dead, all fifteen pairs of limbs in a fan, and looks at you.
THE HYPERSEA'S: N = 2, seen from above.

PRISMS: 4 down the rod a side, + 1 sting = 9.
MOTION (science): a wave runs up the limbs from the back, three steps in it at once.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 36.0
FORE = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -24.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

FEEL = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.8, "pow": 1.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 34.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

STEPS = 13
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Face{k}", None, [P(0.3, -1.8), P(0.3, 4.6), P(2.0, 4.2), P(3.4, 2.0), P(3.6, -0.6), P(2.8, -2.6), P(0.4, -3.0)], (1.2, 1.0), 1.4)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.66)[0]] + [P(*q) for q in loop(2.5, 0.6, 0.8, 1.0, 7)], (1.2, 1.2), 0.8)
    feel = rib(f"Feel{k}", f"Face{k}", [K.along(face, 0.48)[0], P(5.6, 8.0), P(11.0, 11.0), P(18.0, 12.6), P(26.0, 12.4), P(34.0, 10.0)], (0.9, 0.3), 2.0, sway=FEEL)
    limbs += [face, lamp, feel]
    for j in range(7):          # seven plates down the back
        z, r = -3.6 - 4.7 * j, (3.6, 4.0, 4.1, 4.0, 3.8, 3.4, 2.8)[j]
        limbs.append(rib(f"Plate{k}_{j}", "Core", [P(0.4, z), P(r * 0.8, z - 0.1), P(r, z - 1.0), P(r + 0.3, z - 3.8), P(r * 0.7, z - 4.2), P(0.4, z - 3.6)], (1.2, 1.0), 2.0))
    for j in range(STEPS):          # and a fan of limbs, two to a plate
        t = j / (STEPS - 1)
        plate = K.find(limbs, f"Plate{k}_{min(6, j // 2)}")
        q = K.along(plate, 0.44 if j % 2 == 0 else 0.62)[0]
        r0, z0 = K.rz(q)
        th = math.radians(38.0 - 108.0 * t)
        L = 15.0 + 13.0 * t
        up, out = (math.cos(th), math.sin(th)), (math.cos(th - 0.5), math.sin(th - 0.5))
        knee = (r0 + 0.45 * L * up[0], z0 + 0.45 * L * up[1])
        end = (knee[0] + 0.62 * L * out[0], knee[1] + 0.62 * L * out[1])
        beat = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.3, "phase": 0.9 * j}
        limbs.append(rib(f"Step{k}_{j}", plate["name"], [q, P((r0 + knee[0]) / 2, (z0 + knee[1]) / 2 + 0.6), P(*knee), P((knee[0] + end[0]) / 2 + 0.4, (knee[1] + end[1]) / 2 + 0.6), P(*end)], (1.1, 0.4), 2.3, sway=beat))
    last = K.find(limbs, f"Plate{k}_6")
    limbs.append(rib(f"Trail{k}", f"Plate{k}_6", [K.along(last, 0.74)[0], P(5.0, -42.0), P(8.4, -50.0), P(9.4, -60.0), P(8.0, -70.0)], (1.1, 0.3), 2.2, sway=SWING))
    prisms += [p for j in (0, 2, 4, 6) for p in K.plates(K.find(limbs, f"Plate{k}_{j}"), (0.52,), (0.5, 1.4, 3.2))]
membranes += [K.web(f"Plate0_{j}", f"Plate1_{j}", 3) for j in range(7)] + [K.web("Face0", "Face1", 3)]
prisms.append(K.sting(tail, -LONG - 35.0, 5.0))
SKIN = ["Face{k}", "Lamp{k}", "Feel{k}", "Trail{k}"] + [f"Plate{{k}}_{j}" for j in range(7)] + [f"Step{{k}}_{j}" for j in range(STEPS)]

K.stout_all(["Trail#"], limbs, membranes, N, (1.4, 0.9), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "a wall, a stripe, a wall.", grow=[("stream", "Plate{k}_5", 0.5, (0.5, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "thirty limbs, and the first two are fangs.", grow=[("blade", "Plate{k}_2", 0.5, (1.0, 0.0, -0.3), 7.0)], thorns=["Trail{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it has eaten everything else in the cellar.", grow=[("prop", "Plate{k}_3", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "it stopped when you did.", grow=[("thread", "Feel{k}", 0.5, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Scutiger",
    "premise": "A short striped rod carried on a fan of long bent limbs, each pair longer than the last, the final pair trailing behind.",
    "role": "predator",
    "symmetry": N,
    "lead": 13.0,
    "sway_hz": 2.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "House centipede (Scutigera coleoptrata)", "kept": ["the fan of long limbs", "the short plated rod", "the trailing last pair"],
              "changed": ["no up: two faces the same", "a sting between the trailing pair"], "vessel": "no hull runs on thirty limbs"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 40.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 8.0, "speed_ease": 1.4, "feel": "Flat out, then dead still. There is no walking."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
