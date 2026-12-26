"""The WhaleShark: a face as wide and flat as a shovel, a broad back covered in rows of pale spots, and a tall slow tail.

THE REAL ANIMAL (Rhincodon typus): the mouth is at the very front and nearly as wide as the body, long ridges run down its sides, spots lie in rows between pale bars, and the whole animal moves as if it had all year.
THE HYPERSEA'S: N = 2, seen from above, where the spots and the wide mouth are plain.

PRISMS: 3 on the flank, 2 on the great fin, 1 on the tail = 6 a side, + 1 sting = 13.
MOTION (science): the tail sweeps slowly from side to side and the body hardly follows.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 60.0
FORE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -40.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

SWEEP = {"dir": [0, 1, 0], "amp": 5.0, "waves": 0.4, "pow": 1.8}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 16.0]], girth=(0.7, 0.2), design="spar", step=2.6, sway=SWEEP)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    side = rib(f"Side{k}", None, [P(0.3, -1.8), P(0.3, 12.6), P(6.0, 12.4), P(11.0, 10.4), P(12.6, 4.0), P(13.2, -6.0), P(12.6, -18.0), P(10.0, -32.0), P(6.4, -46.0), P(3.0, -57.0), P(2.0, -LONG - 1.0)], (1.6, 1.0), 2.6)
    lip = rib(f"Lip{k}", f"Side{k}", [K.along(side, 0.17)[0], P(0.6, 9.4), P(6.0, 9.2), P(10.4, 7.6)], (1.0, 0.8), 1.8)
    ridge = rib(f"Ridge{k}", f"Side{k}", [K.along(side, 0.01)[0], P(3.4, -6.0), P(4.8, -18.0), P(4.0, -34.0), P(2.2, -50.0)], (0.8, 0.5), 3.0)
    limbs += [side, lip, ridge]
    fin = rib(f"Paddle{k}", f"Side{k}", [K.along(side, 0.36)[0], P(20.0, -10.0), P(28.0, -17.0), P(34.0, -27.0), P(27.0, -25.0), P(19.0, -22.0), P(12.0, -20.0)], (1.4, 0.8), 2.4, sway=FORE)
    small = rib(f"Small{k}", f"Side{k}", [K.along(side, 0.74)[0], P(11.0, -44.0), P(13.6, -49.6), P(9.0, -49.0), P(5.6, -48.6)], (1.0, 0.7), 1.8)
    limbs += [fin, small]
    for j, (t, r, z) in enumerate(((0.20, 8.4, 0.0), (0.38, 9.0, -9.0), (0.54, 8.2, -18.6), (0.70, 6.4, -28.0), (0.84, 4.8, -37.6))):          # the spots, in a row down each side
        limbs.append(rib(f"Spot{k}_{j}", f"Ridge{k}", [K.along(ridge, t)[0]] + [P(*q) for q in loop(r, z, 1.5, 1.7, 8)], (1.1, 1.1), 1.1))
    fluke = rib(f"Fluke{k}", "Core", [P(0.5, -LONG + 0.6), P(5.6, -LONG - 5.0), P(13.0, -LONG - 13.6), P(17.0, -LONG - 20.0), P(9.6, -LONG - 14.6), P(3.4, -LONG - 9.6), P(0.4, -LONG - 8.0)], (1.4, 0.8), 2.2, sway=SWEEP)
    limbs.append(fluke)
    prisms += K.plates(side, (0.46, 0.62, 0.78), (0.6, 2.0, 4.2)) + K.plates(fin, (0.24, 0.62), (0.6, 1.8, 3.8)) + K.plates(fluke, (0.36,), (0.6, 1.8, 3.6))
membranes += [K.web("Side0", "Side1", 6), K.web("Fluke0", "Fluke1", 3), K.web("Lip0", "Lip1", 2)]
prisms.append(K.sting(tail, -LONG - 16.6, 6.0))
SKIN = ["Side{k}", "Lip{k}", "Ridge{k}", "Fluke{k}", "Small{k}", "Spot{k}_0", "Spot{k}_1", "Spot{k}_2", "Spot{k}_3", "Spot{k}_4"]
FORMS = {
    "Time": K.form(limbs, N, "up from the deep at dusk: water off both fins.", grow=[("stream", "Paddle{k}", 0.50, (0.5, 0.0, -1.0), 26.0)]),
    "Charge": K.form(limbs, N, "the skin is ten centimetres thick, and it has turned round.", grow=[("blade", "Small{k}", 0.40, (1.0, 0.0, -0.4), 8.0)], thorns=["Paddle{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a reef that moves.", grow=[("prop", "Side{k}", 0.62, (1.0, 0.0, -0.3), 7.0)]),
    "Space": K.form(limbs, N, "a hundred years, one lap of the world.", grow=[("thread", "Fluke{k}", 0.46, (0.5, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "WhaleShark",
    "premise": "A flat face as wide as a shovel, a broad back with pale spots in rows, long stiff fins, and a tall slow tail.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 13.6,
    "sway_hz": 0.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Whale shark (Rhincodon typus)", "kept": ["the wide flat face", "rows of pale spots", "long ridges", "the tall sweeping tail"],
              "changed": ["no up: two faces the same", "a sting behind the tail"], "vessel": "no hull is a spotted giant that filters the water"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 1.6, "speed_ease": 1.4, "feel": "Enormous and unhurried: turn early, and let the small things come along."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
