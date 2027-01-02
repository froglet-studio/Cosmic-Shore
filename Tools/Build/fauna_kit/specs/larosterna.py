"""The Larosterna: it dresses for the cliff.

THE REAL ANIMAL (Larosterna inca): the Inca tern, a slate-grey seabird of the cold coast of Peru with a red bill and, from the
corner of it, a long white moustache that curls back past its cheek. Both sexes wear one, and the longer it is the healthier the
bird and the fatter its chicks. It steals fish out of the mouths of sea lions.

THE HYPERSEA'S: N = 2, one tern from in front, standing on its rock: a smooth round head, a sharp bill pointing down at you, a
moustache curled at both ends, wings folded at its sides with the points crossed behind, and two webbed feet.

PRISMS: 1 on each cheek (2) + 1 on each curl (2) + 3 on each wing (6) + 1 on each foot (2) + 1 sting = 13.
MOTION (science): the moustache lifts in the wind.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 86.0
BOB = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.2}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}

def shape(name, parent, points, girth=(1.4, 1.1), step=2.8, **own):
    """One closed outline, rooted on its parent where its first point falls. K.fill names it afterwards."""
    root = near(parent, points[0]) if parent else points[0]
    return rib(name, parent["name"] if parent else None, [root] + points[1:] + [root], girth, step, **own)



def ring(name, parent, r, z, size, a, girth=(1.0, 1.0), step=1.4):
    """A round outline at (r, z): an eye, a pupil."""
    pts = [K.polar(r + size * math.cos(t * math.pi / 4), a, z + size * math.sin(t * math.pi / 4)) for t in range(9)]
    return shape(name, parent, pts[:-1], girth, step)


CURL = {"dir": [0, 1, 0], "amp": 2.4, "waves": 0.4, "pow": 1.6}


def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(7.0, 1.2), P(12.6, -3.4), P(15.0, -11.0), P(14.0, -18.0), P(13.0, -23.0)], (2.0, 1.7), 2.4, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -2.0), P(0.6, -8.0), P(3.6, -11.0), P(5.0, -15.0), P(9.0, -17.0), P(12.0, -21.6)], (1.7, 1.4), 2.4, sway=BOB)
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 4, every=2.4))
    limbs.append(ring(f"Lamp{k}", head, 8.4, -8.4, 1.8, a, (1.7, 1.7), step=1.0))
    limbs.append(shape(f"Bill{k}", core, [P(0.4, -10.4), P(2.6, -12.6), P(3.4, -16.6), P(1.8, -24.0), P(0.4, -30.0)], (2.4, 1.8), 2.0))
    curl = shape(f"Reach{k}", core, [near(core, P(0.0, -17.6)), P(5.4, -17.6), P(12.0, -22.0), P(20.0, -28.0), P(28.0, -28.6), P(33.0, -23.0), P(32.0, -16.6), P(27.0, -14.8), P(25.0, -18.6), P(28.0, -20.4), P(28.6, -22.6), P(25.0, -24.6), P(20.0, -23.0), P(14.0, -18.6), P(7.0, -14.6)], (1.9, 1.5), 2.0, sway=CURL)          # and it is waxed
    limbs.append(curl)
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -28.0)), P(7.0, -28.4), P(11.4, -33.0), P(14.0, -43.0), P(13.0, -56.0), P(9.0, -67.0), P(0.5, -72.0)], (2.0, 1.6), 3.0)
    limbs.append(side)
    wing = shape(f"Vane{k}", side, [P(12.6, -34.0), P(18.0, -36.0), P(22.0, -46.0), P(22.4, -60.0), P(20.0, -76.0), P(15.0, -95.0), P(15.0, -76.0), P(16.6, -60.0), P(16.0, -46.0)], (1.8, 1.4), 3.0)
    limbs.append(wing)
    K.splay(wing, a, -5.0)
    foot = shape(f"Stride{k}", side, [P(5.0, -69.0), P(8.0, -68.0), P(8.4, -77.0), P(15.0, -85.0), P(10.0, -84.0), P(7.6, -87.0), P(5.0, -84.0), P(1.6, -85.6), P(5.4, -77.0)], (1.7, 1.3), 2.2)
    limbs.append(foot)
    prisms += K.plates(head, (0.50,), (0.6, 2.0, 3.8)) + K.plates(curl, (0.26,), (0.5, 1.8, 3.6)) + K.plates(wing, (0.14, 0.26, 0.38), (0.6, 2.0, 4.0)) + K.plates(foot, (0.44,), (0.5, 1.6, 3.0))
membranes += [K.web("Side0", "Side1", 5, every=3.0)]
for k in range(N):
    for part in (f"Bill{k}", f"Vane{k}", f"Stride{k}"):
        K.fill(part, limbs, membranes, prisms)
    K.stout([f"Reach{k}"], limbs, membranes, K.angles(N)[k], wide=(1.2, 0.9)) if False else K.fill(f"Reach{k}", limbs, membranes, prisms)
K.round_out(membranes, ["WebSide0Side1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Bill{k}", "Reach{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the moustache lifts in the wind.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a sharp bill.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "somebody else's fish.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a longer moustache.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Larosterna",
    "premise": "A neat grey seabird with a long white moustache, waxed and curled at both ends. It took your fish. It was very polite about it.",
    "role": "predator",
    "symmetry": N,
    "lead": 7.0,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Larosterna inca (Inca tern)", "kept": ["a long curled moustache", "a sharp bill", "it nests on cliffs"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 58.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 6.6, "speed_ease": 1.2, "feel": "Steps off the edge and is gone."},
}
