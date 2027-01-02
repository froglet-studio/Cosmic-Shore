"""The Probosciger: he has brought his own drum.

THE REAL ANIMAL (Probosciger aterrimus): the palm cockatoo of New Guinea and the tip of Australia, black, with a crest like a
bundle of burnt grass, bare red cheeks that blush, and the largest bill of any cockatoo, which never quite closes. He is the only
bird known to make a tool for music: he bites a stick to length and beats it on a hollow trunk, in his own rhythm.

THE HYPERSEA'S: N = 2, one of them from in front, on his bough: the ragged crest standing up, the great hooked bill between two
bare cheeks, wings folded, claws on the wood and the long tail below.

PRISMS: 1 on each cheek (2) + 3 on each wing (6) + 1 on each side of the bough (2) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): tap. Tap. Tap-tap.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 96.0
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


CREST = {"dir": [0, 1, 0], "amp": 2.4, "waves": 0.35, "pow": 1.6}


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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(6.0, 1.0), P(12.0, -3.6), P(15.0, -11.0), P(15.0, -20.0), P(12.0, -28.0), P(7.0, -33.0)], (2.0, 1.7), 2.6, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -1.8), P(0.6, -5.0), P(4.0, -6.6), P(6.6, -11.0), P(7.4, -18.0), P(6.6, -24.0), P(4.0, -29.0)], (1.6, 1.4), 2.6, sway=BOB)
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 3, every=2.6))
    limbs.append(ring(f"Lamp{k}", head, 10.8, -10.4, 1.4, a, (1.7, 1.7), step=1.0))
    limbs.append(shape(f"Cheek{k}", head, [near(head, P(14.0, -23.0)), P(12.6, -16.0), P(9.6, -16.6), P(8.4, -21.0), P(8.6, -26.0), P(11.0, -27.0)], (2.6, 2.2), 1.8))          # it blushes
    limbs.append(shape(f"Bill{k}", core, [P(0.4, -7.0), P(3.0, -8.4), P(5.0, -13.0), P(5.0, -20.0), P(3.2, -27.0), P(1.6, -34.0), P(0.4, -38.0)], (2.8, 2.2), 2.0))
    for j, (r0, z0, r1, z1, w) in enumerate(((1.6, 1.0, 3.0, 24.0, 1.5), (4.0, 1.0, 9.0, 23.0, 1.5), (6.6, 0.4, 15.4, 19.0, 1.5), (9.0, -1.0, 20.6, 12.0, 1.4))):          # a bundle of burnt grass
        limbs.append(shape(f"Quill{k}_{j}", head, [near(head, P(r0, z0)), P((r0 + r1) / 2 - w - 0.6, (z0 + z1) / 2 + 1.0), P(r1 - 0.6, z1), P(r1 + 0.4, z1 - 0.6), P((r0 + r1) / 2 + w, (z0 + z1) / 2 - 1.0)], (2.0, 1.4), 2.8, sway=CREST))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -40.0)), P(8.0, -38.0), P(13.0, -42.0), P(15.6, -51.0), P(14.0, -61.0), P(8.0, -67.0), P(0.5, -68.0)], (2.0, 1.6), 3.0)
    limbs.append(side)
    wing = shape(f"Vane{k}", side, [near(side, P(11.0, -40.0)), P(20.0, -40.0), P(25.6, -48.0), P(26.0, -60.0), P(21.0, -75.0), P(16.0, -86.0), P(17.0, -72.0), P(18.6, -60.0), near(side, P(15.4, -50.0))], (1.8, 1.4), 3.0)
    limbs.append(wing)
    K.splay(wing, a, -5.0)
    bough = shape(f"Bough{k}", core, [P(0.5, -72.0), P(18.0, -71.0), P(36.0, -69.0), P(46.0, -65.0), P(42.0, -73.0), P(26.0, -78.0), P(0.5, -79.0)], (2.0, 1.6), 3.8)
    limbs.append(bough)
    for j, r in enumerate((5.0, 8.4)):
        limbs.append(shape(f"Claw{k}_{j}", bough, [near(bough, P(r, -72.0)), P(r - 1.4, -68.4), P(r + 1.4, -68.4), P(r + 1.4, -75.0), P(r, -78.0)], (2.8, 2.2), 2.0))
    train = shape(f"Train{k}", core, [P(0.5, -81.0), P(7.0, -81.0), P(9.6, -92.0), P(11.0, -105.0), P(6.0, -108.0), P(0.5, -108.0)], (1.8, 1.4), 3.2)
    limbs.append(train)
    prisms += K.plates(head, (0.56,), (0.6, 2.0, 3.8)) + K.plates(wing, (0.18, 0.30, 0.42), (0.6, 2.0, 4.0)) + K.plates(bough, (0.40,), (0.6, 2.0, 4.0)) + K.plates(train, (0.36,), (0.6, 2.0, 3.8))
membranes += [K.web("Side0", "Side1", 4, every=3.0)]
for k in range(N):
    for part in [f"Cheek{k}", f"Bill{k}", f"Vane{k}", f"Bough{k}", f"Train{k}"] + [f"Quill{k}_{j}" for j in range(4)]:
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebSide0Side1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Bill{k}", "Cheek{k}"] + [f"Quill{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "tap. Tap. Tap-tap.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "the bill, shut.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a bigger drum.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a longer crest.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Probosciger",
    "premise": "A big black parrot with a ragged standing crest, bare cheeks that blush and a bill that never quite closes. He drums. He takes requests from nobody.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 26.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Probosciger aterrimus (palm cockatoo)", "kept": ["a crest like burnt grass", "a great hooked bill", "bare cheeks that blush"],
              "changed": ["the heart on his brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 46.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 5.4, "speed_ease": 1.6, "feel": "Broad wingbeats, in four-four."},
}
