"""The Porpita: a blue button, a broad flat float ruled with rings and rays, in a short fringe of fine clubs.

THE REAL ANIMAL (Porpita porpita): not a jellyfish but a colony, thousands of small animals that agreed to be a button.
THE HYPERSEA'S: N = 9, face on. The Medusa hangs below its bell; this one has nothing below it at all, only a rim.

PRISMS: 1 on each ray (9) + 1 sting = 10.
MOTION (science): the button does not bend; the fringe curls in and opens, one side after the other.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 9, 14.0
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -5.0], [0, 0, -10.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 4.0], [0, 0, -LONG - 9.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

TAU = 2 * math.pi
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    ray = rib(f"Ray{k}", None, [P(1.6, -1.9), P(12.0, -2.4), P(24.0, -3.4), P(34.0, -5.4)], (1.2, 1.0), 2.4)          # a ruled line of the float
    limbs.append(ray)
    for j, (r, z) in enumerate(((19.0, -2.9), (34.0, -5.4))):          # the rings, wide and close to round
        limbs.append(rib(f"Ring{k}_{j}", f"Ray{k}", [K.along(ray, (r - 1.6) / 32.4)[0]] + [K.polar(r, a + u * TAU / N, z) for u in (0.25, 0.5, 0.75, 1.0)], ((1.0, 2.2)[j],) * 2, 2.6))
    rim = limbs[-1]
    for j in range(4):          # the fringe: short stalks all the way round, long and short by turns, each with a club on the end
        c = a + (j + 0.5) / 4 * TAU / N
        root = K.along(rim, (j + 0.5) / 4)[0]
        far = (15.0, 10.0)[j % 2]
        curl = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.3, "pow": 1.6, "phase": c}
        e = [K.polar(34.0 + far * u, c, -5.4 - 0.30 * far * u * u) for u in (0.5, 1.0)]
        knob = [K.polar(34.0 + far + 1.7 - 1.7 * math.cos(q * TAU / 5), c + 1.7 * math.sin(q * TAU / 5) / (34.0 + far), -5.4 - 0.30 * far) for q in range(1, 6)]
        limbs.append(rib(f"Fringe{k}_{j}", f"Ring{k}_1", [root] + e + knob, (0.8, 1.5), 2.6, sway=curl))
    prisms += K.plates(ray, (0.62,), (0.6, 2.2, 4.4))
for k in range(N):
    membranes.append(K.web(f"Ray{k}", f"Ray{(k + 1) % N}", 2))
prisms.append(K.sting(tail, -LONG - 8.6, 5.0))
SKIN = ["Ring{k}_0", "Ray{k}"] + [f"Fringe{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "the fringe opens on one side and closes on the other.", grow=[("stream", "Fringe{k}_0", 0.6, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "the fringe is the part to stay out of.", grow=[("blade", "Ring{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Tail"], bare=SKIN),
    "Mass": K.form(limbs, N, "a button off a very large coat.", grow=[("prop", "Ring{k}_1", 0.5, (1.0, 0.0, -0.2), 3.6)]),
    "Space": K.form(limbs, N, "fringe, and more fringe.", grow=[("thread", "Fringe{k}_2", 0.6, (1.0, 0.0, 0.3), 12.0)]),
}


SPEC = {
    "species": "Porpita",
    "premise": "Somebody's coat is open and they do not know why.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 3.0,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Blue button (Porpita porpita)", "kept": ["a broad flat float ruled with rings and rays", "a short fringe of clubbed limbs"],
              "changed": ["it flies face first, so there is no up", "a sting behind the button"], "vessel": "no hull is a button"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Drift flat on. Curl the fringe on one side to turn."},
}
