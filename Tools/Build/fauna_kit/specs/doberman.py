"""The Doberman: it was drawn with a ruler.

THE REAL ANIMAL (Canis familiaris, the Dobermann): made in the 1880s by a tax collector in Apolda, Karl Friedrich Louis Dobermann,
who also ran the dog pound and wanted something to walk beside him on his rounds. He mixed whatever came in. It is black, with
rust-coloured marks: two spots over the eyes, the sides of the muzzle, two triangles on the chest and all four feet.

THE HYPERSEA'S: N = 2, one dog from in front, at attention, and nearly all of it is darkness: two tall narrow ears, a thin bright
outline, and inside it only its marks: brows, the sides of a long muzzle, a nose, two triangles on the chest, and its boots.

PRISMS: 1 on each cheek (2) + 3 down each side (6) + 2 on each boot (4) + 1 sting = 13.
MOTION (science): none, until it is needed.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 108.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(7.0, 1.4), P(13.4, -1.4), P(16.6, -8.0), P(16.6, -17.0), P(12.6, -24.0), P(10.6, -33.0), P(9.6, -42.0), P(5.6, -46.4), P(0.5, -47.4)], (2.0, 1.7), 2.4, sway=BOB)
    inner = rib(f"Mask{k}", None, [P(0.4, -1.4), P(6.4, -1.4), P(11.4, -3.6), P(14.4, -8.6), P(14.4, -16.4), P(10.6, -23.4), P(8.8, -33.0), P(7.8, -40.8), P(4.8, -44.4), P(0.5, -45.2)], (1.6, 1.3), 2.4, sway=BOB)
    limbs += [head, inner]
    membranes.append(K.web(head, inner, 2, every=2.4))
    ear = shape(f"Horn{k}", head, [near(head, P(6.0, 1.4)), P(7.0, 10.0), P(11.0, 19.0), P(15.6, 25.0), P(18.0, 14.0), P(18.4, 4.0), near(head, P(16.0, -6.0))], (2.0, 1.6), 2.6, sway=BOB)
    limbs.append(ear)
    cx = [sum(q[c] for q in ear["path"]) / len(ear["path"]) for c in range(3)]
    rim = rib(f"Rim{k}", f"Horn{k}", [near(ear, ear["path"][0])] + [[cx[c] + (q[c] - cx[c]) * 0.62 for c in range(3)] for q in ear["path"][1:-1]] + [near(ear, ear["path"][-1])], (1.5, 1.2), 2.6, sway=BOB)          # dark ears: a rim, and nothing in it
    limbs.append(rim)
    membranes.append(K.web(ear, rim, 2, every=2.4))
    spot = shape(f"Bead{k}", inner, [P(3.0, -8.0), P(5.6, -5.6), P(9.0, -6.6), P(9.0, -9.4), P(5.6, -10.4)], (2.6, 2.0), 1.6, sway=BOB)
    limbs.append(spot)
    eye_ = shape(f"BeadLow{k}", inner, [near(inner, P(14.4, -14.0)), P(9.6, -12.6), P(6.0, -15.4), P(9.0, -17.6), near(inner, P(14.2, -16.6))], (3.0, 2.4), 1.6, sway=BOB)
    limbs.append(eye_)
    side_ = shape(f"Lip{k}", inner, [P(3.4, -26.0), P(7.4, -24.6), P(7.6, -33.0), P(6.4, -40.0), P(2.0, -43.0), P(1.6, -40.4), P(3.6, -36.0)], (2.0, 1.6), 2.0, sway=BOB)
    limbs.append(side_)
    nose = shape(f"Nose{k}", core, [P(0.4, -31.0), P(2.6, -31.6), P(2.2, -35.4), P(0.4, -37.0)], (3.4, 2.8), 1.5, sway=BOB)
    limbs.append(nose)
    out = rib(f"Side{k}", f"Pad{k}", [near(head, P(9.6, -27.0)), P(13.0, -40.0), P(18.0, -50.0), P(23.0, -58.0), P(23.6, -68.0), P(21.0, -78.0), P(20.0, -88.0)], (2.0, 1.6), 3.0)
    hem = rib(f"Hem{k}", f"Pad{k}", [near(head, P(9.0, -30.0)), P(10.4, -41.6), P(15.0, -51.6), P(19.6, -59.4), P(20.0, -68.0), P(17.6, -77.0), P(16.6, -87.0)], (1.6, 1.3), 3.0)
    limbs += [out, hem]
    membranes.append(K.web(out, hem, 2, every=2.8))
    tri = shape(f"Bib{k}", core, [P(3.0, -56.0), P(11.0, -57.6), P(16.4, -62.0), P(10.0, -68.6), P(3.0, -69.0), P(2.0, -62.0)], (2.2, 1.8), 2.2)
    tri["path"].insert(0, near(core, P(0.0, -59.0))); tri["path"].pop()
    limbs.append(tri)
    boot = shape(f"Fore{k}", out, [near(out, P(20.0, -87.0)), P(20.0, -96.0), P(23.0, -106.0), P(17.0, -109.0), P(9.6, -106.6), P(11.0, -96.0), P(10.4, -87.0), P(9.6, -78.0), P(13.0, -84.0)], (2.0, 1.6), 2.6)
    limbs.append(boot)
    prisms += K.plates(head, (0.40,), (0.6, 1.8, 3.4)) + K.plates(out, (0.40, 0.56, 0.72), (0.6, 2.0, 3.8)) + K.plates(boot, (0.20, 0.34), (0.6, 1.8, 3.4))
for k in range(N):
    for part in (f"Bead{k}", f"BeadLow{k}", f"Lip{k}", f"Nose{k}", f"Bib{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Bead{k}", "BeadLow{k}", "Lip{k}", "Nose{k}"]
FORMS = {
    "Time": K.form(limbs, N, "at attention.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "it is needed.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a deeper chest.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "longer strides.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Doberman",
    "premise": "A tall black dog with sharp ears, of which you can see only the marks: two brows, a muzzle, two triangles on the chest. It has not moved. It has seen you.",
    "role": "predator",
    "symmetry": N,
    "lead": 26.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Canis familiaris (Dobermann)", "kept": ["tall cropped ears", "rust marks on black", "two triangles on the chest"],
              "changed": ["the heart on its brow", "one dog made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 62.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.0, "feel": "Still, then flat out."},
}
