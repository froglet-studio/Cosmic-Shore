"""The Dacelo: something was funny.

THE REAL ANIMAL (Dacelo novaeguineae): the laughing kookaburra, the largest kingfisher there is, and it does not fish. It sits
fluffed on a low branch in the Australian woods with a dark stripe through its eye, drops on snakes and lizards, and beats them on
the branch until they are soft. The family laughs together at dawn and at dusk, all of them at once, to tell the next family where
the border is.

THE HYPERSEA'S: N = 2, one bird from in front on its bough: a broad flat head, a wide dark stripe through each eye, a great dagger
of a beak pointing down, a pale round breast, short wings folded, and a barred tail under the wood.

PRISMS: 1 on each cheek (2) + 3 down each wing (6) + 1 on each side of the bough (2) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): the head goes back, and it starts.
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
    cap = rib(f"Pad{k}", None, [P(0.3, 1.8), P(9.0, 1.6), P(17.0, -0.6), P(23.0, -5.0), P(26.0, -10.0)], (2.0, 1.7), 2.4, sway=BOB)
    brow = rib(f"Mask{k}", "Core", [near(core, P(0.0, -6.4)), P(6.0, -7.0), P(12.0, -6.6), P(18.0, -7.4), P(24.6, -11.0)], (1.8, 1.5), 2.4, sway=BOB)
    limbs += [cap, brow]
    membranes.append(K.web(cap, brow, 3, every=2.4))
    lid = shape(f"Lid{k}", brow, [near(brow, P(8.6, -7.4)), P(11.6, -9.4), P(15.0, -9.6), P(16.4, -12.0), P(14.6, -15.0), P(11.0, -15.0), P(8.8, -12.4)], (1.7, 1.4), 1.8)
    limbs.append(lid)
    limbs.append(ring(f"Lamp{k}", lid, 12.6, -12.2, 1.7, a, (1.7, 1.7), step=1.0))
    cheek = shape(f"Cheek{k}", brow, [near(brow, P(23.0, -10.2)), P(24.6, -18.0), P(21.6, -26.0), P(15.0, -31.4), P(9.6, -31.0), P(10.4, -22.0), P(13.0, -18.4), P(19.0, -17.2), near(brow, P(20.6, -8.8))], (1.8, 1.4), 2.6, sway=BOB)
    limbs.append(cheek)
    beak = shape(f"Beak{k}", core, [P(0.4, -9.6), P(5.0, -10.4), P(7.0, -14.6), P(6.4, -22.0), P(4.4, -33.0), P(2.0, -43.0), P(0.4, -48.0)], (2.8, 2.2), 2.2, sway=BOB)
    limbs.append(beak)
    limbs.append(ring(f"LampNose{k}", beak, 2.4, -13.4, 0.5, a, (1.5, 1.5), step=0.9))
    body = shape(f"Side{k}", core, [P(0.5, -51.0), P(5.0, -44.0), P(8.0, -36.0), P(15.0, -34.6), P(20.6, -41.0), P(22.6, -53.0), P(20.0, -67.0), P(11.0, -76.0), P(0.5, -78.0)], (2.0, 1.6), 3.0)
    limbs.append(body)
    wing = shape(f"Vane{k}", body, [near(body, P(17.6, -37.0)), P(25.0, -37.6), P(30.4, -46.0), P(31.0, -58.0), P(27.0, -72.0), P(21.0, -83.0), P(21.0, -74.0), P(24.6, -63.0), near(body, P(22.8, -51.0))], (1.8, 1.4), 3.0)
    limbs.append(wing)
    K.splay(wing, a, -5.0)
    bough = shape(f"Bough{k}", core, [P(0.5, -84.0), P(18.0, -84.6), P(36.0, -83.0), P(48.0, -79.0), P(43.0, -87.0), P(26.0, -92.0), P(0.5, -92.0)], (2.0, 1.6), 3.8)
    limbs.append(bough)
    for j, z in enumerate((-94.0, -103.0)):          # the bars
        w = 6.4 + 0.8 * j
        limbs.append(shape(f"Train{k}_{j}", core, [P(0.5, z), P(w, z), P(w + 0.6, z - 6.4), P(0.5, z - 6.6)], (1.8, 1.4), 2.8))
    prisms += K.plates(cap, (0.86,), (0.6, 2.0, 3.8)) + K.plates(wing, (0.16, 0.27, 0.38), (0.6, 2.0, 4.0)) + K.plates(bough, (0.42,), (0.6, 2.0, 4.0)) + K.plates(limbs[-1], (0.44,), (0.6, 1.8, 3.4))
for k in range(N):
    for part in (f"Lid{k}", f"Cheek{k}", f"Beak{k}", f"Side{k}", f"Vane{k}", f"Bough{k}", f"Train{k}_0", f"Train{k}_1"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "LampNose{k}", "Beak{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it starts.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "it hits the branch with it.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the whole family.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "all the way to the border.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Dacelo",
    "premise": "A big flat-headed bird on a branch with a beak like a dagger. It looks very serious. In a moment it is going to laugh, and so will all the others.",
    "role": "predator",
    "symmetry": N,
    "lead": 5.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Dacelo novaeguineae (laughing kookaburra)", "kept": ["a broad head with a dark eye stripe", "a dagger beak", "a barred tail"],
              "changed": ["the heart on its brow", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 50.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 5.2, "speed_ease": 1.4, "feel": "Sits. Sits. Drops."},
}
