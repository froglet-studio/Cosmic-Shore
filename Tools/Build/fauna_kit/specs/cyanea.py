"""The Cyanea: a lion's mane, which is mostly hair, and the hair is longer than a whale.

THE REAL ANIMAL (Cyanea capillata): the largest jelly there is. Its bell is cut into eight great lobes, each notched again, and from under every lobe hangs a bundle of a hundred and more hair-fine feelers. One washed up with feelers over thirty-six metres long. It keeps growing for as long as the water stays cold.
THE HYPERSEA'S: N = 8, crown first. A wide low bell cut deeply into eight lobes, and behind it a whole mane of long loose hairs, in eight bundles.

PRISMS: 1 on each lobe (8) + 1 sting = 9.
MOTION (science): the bell shuts. Some time later, the hair hears about it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 8, 96.0
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -74.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 30.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

TAU = 2 * math.pi
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    pulse = {"dir": [math.cos(a), math.sin(a), 0], "amp": 3.0, "waves": 0.2, "pow": 1.8}
    ray = rib(f"Ray{k}", None, [P(1.6, -1.9), P(14.0, -3.6), P(27.0, -8.0), P(38.0, -15.0), P(44.0, -23.0)], (2.2, 1.6), 3.8, sway=pulse)          # the middle of a lobe
    limbs.append(ray)
    side = [rib(f"Lobe{k}_{i}", f"Ray{k}", [K.along(ray, 0.05)[0]] + [K.polar(r, a + s * u * TAU / N, z) for r, u, z in ((20.0, 0.48, -5.4), (35.0, 0.45, -13.4), (45.0, 0.33, -23.0), (47.0, 0.16, -25.4))] + [K.along(ray, 0.985)[0]], (1.8, 1.4), 4.0, sway=pulse) for i, s in enumerate((-1.0, 1.0))]          # its two edges, with a notch at the end
    limbs += side
    membranes.append(K.web(side[0], side[1], 2))
    for j, (u, r0, r1, r2, L) in enumerate(((-0.24, 27.0, 33.0, 28.0, 98.0), (0.0, 30.0, 26.0, 36.0, 118.0), (0.24, 27.0, 31.0, 24.0, 108.0))):          # a bundle of hair
        c = a + u * TAU / N
        wave = {"dir": [math.cos(c), math.sin(c), 0], "amp": 8.0, "waves": 0.9, "pow": 1.2, "phase": 0.5 * j + 0.3 * k}
        limbs.append(rib(f"Hair{k}_{j}", f"Ray{k}", [K.along(ray, 0.62)[0], K.polar(r0, c, -26.0), K.polar(r1, c + 0.05, -52.0), K.polar(r2, c - 0.05, -78.0), K.polar(r1, c, -L)], (1.0, 0.4), 9.0, sway=wave))
    prisms += K.plates(ray, (0.66,), (0.6, 2.4, 5.0))
prisms.append(K.sting(tail, -LONG - 29.6, 5.0))
SKIN = ["Lobe{k}_0", "Lobe{k}_1"] + [f"Hair{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "the bell has gone. The hair is still arriving.", grow=[("stream", "Hair{k}_1", 0.7, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "you are nowhere near it, and it is touching you.", grow=[("blade", "Ray{k}", 0.6, (1.0, 0.0, -0.3), 8.0)], thorns=["Lobe{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "as long as the water stays cold, it grows.", grow=[("prop", "Lobe{k}_0", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "longer than a whale, and mostly not there.", grow=[("thread", "Hair{k}_1", 0.8, (1.0, 0.0, 0.3), 34.0)]),
}


SPEC = {
    "species": "Cyanea",
    "premise": "It is mostly hair, and the hair is longer than a whale.",
    "role": "predator",
    "symmetry": N,
    "lead": 3.0,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Lion's mane jelly (Cyanea capillata)", "kept": ["a wide bell cut into eight deep lobes", "a mane of long loose hairs in eight bundles", "a notch at the end of every lobe"],
              "changed": ["it flies crown first, so there is no up", "one sting below the middle"], "vessel": "no hull is mostly hair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Shut. Coast. Wait for the hair."},
}
