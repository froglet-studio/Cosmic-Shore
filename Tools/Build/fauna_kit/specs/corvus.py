"""The Corvus: two ravens, with something to say.

THE REAL ANIMAL (Corvus corax): the raven. A pair stays together for life and spends a good deal of it sitting side by side,
bill to bill, talking quietly in noises they use with nobody else. They hide food, and watch who is watching, and hide it
again. They play in snow.

THE HYPERSEA'S: N = 2, a raven to each side, side on, on one bare branch, the two great bills meeting at the heart: a flat
brow, a ragged beard, a long folded wing and the wedge of the tail below the branch.

PRISMS: 5 along each back (10) + 1 on the branch to each side (2) + 1 sting = 13.
MOTION (science): a nod; the beard lifts; a nod back.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 88.0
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
    back = rib(f"Upper{k}", None, [P(0.3, 1.8), P(7.0, 5.0), P(14.0, 6.4), P(20.0, 7.0), P(28.0, 9.0), P(35.0, 4.0), P(38.0, -5.0), P(45.0, -14.0), P(56.0, -27.0), P(68.0, -45.0), P(82.0, -66.0), P(91.0, -84.0), P(92.0, -99.0)], (1.9, 1.5), 4.0, sway=BOB)
    belly = rib(f"Lower{k}", None, [P(0.4, -1.8), P(8.0, -2.4), P(15.0, -3.6), P(19.0, -8.0), P(20.0, -20.0), P(23.0, -34.0), P(31.0, -47.0), P(43.0, -55.0), P(55.0, -61.0), P(66.0, -72.0), P(77.0, -88.0), P(92.0, -99.0)], (1.8, 1.4), 4.0, sway=BOB)
    limbs += [back, belly]
    membranes.append(K.web(back, belly, 3, every=2.8))
    limbs.append(rib(f"Gape{k}", f"Upper{k}", [near(back, P(1.0, 1.0)), P(8.0, 1.6), P(15.0, 1.4), P(20.0, 0.0)], (1.4, 1.2), 2.4, sway=BOB))          # where the bill opens
    limbs.append(ring(f"Lamp{k}", back, 23.0, 2.6, 2.2, a, (1.3, 1.3)))
    limbs.append(shape(f"Beard{k}", belly, [P(18.0, -4.6), P(15.4, -12.0), P(18.6, -11.4), P(14.4, -21.0), P(19.4, -19.0), P(17.0, -30.0), P(25.0, -31.0), P(26.0, -14.0)], (1.4, 1.1), 2.2, sway=BOB))          # the ragged throat
    limbs.append(shape(f"Sail{k}", back, [P(40.0, -12.0), P(34.0, -24.0), P(37.0, -39.0), P(49.0, -51.0), P(66.0, -64.0), P(84.0, -82.0), P(74.0, -60.0), P(62.0, -40.0), P(50.0, -22.0)], (1.6, 1.3), 3.4))          # the folded wing
    for j, (r0, z0, r1, z1) in enumerate(((42.0, -34.0, 74.0, -68.0), (47.0, -28.0, 76.0, -65.0))):          # its long feathers
        limbs.append(rib(f"Vane{k}_{j}", f"Sail{k}", [near(limbs[-1 - j], P(r0, z0)), P(0.5 * (r0 + r1), 0.5 * (z0 + z1) + 1.6), P(r1, z1)], (1.4, 1.0), 3.4))
    for j, r in enumerate((33.0, 43.0)):          # the legs, and claws round the branch
        limbs.append(shape(f"Stride{k}_{j}", belly, [P(r - 3.0, -46.0 - 6.0 * j), P(r - 1.6, -62.0), P(r - 7.0, -66.0), P(r - 6.0, -71.0), P(r, -67.6), P(r + 6.0, -71.0), P(r + 6.0, -66.0), P(r + 1.6, -62.0), P(r + 4.0, -49.0 - 6.0 * j)], (1.4, 1.2), 2.6))
        K.splay(limbs[-1], a, 5.0 - 10.0 * j)
    top = rib(f"Bough{k}", "Core", [near(core, P(0.0, -67.0)), P(14.0, -66.0), P(30.0, -68.0), P(46.0, -67.0), P(60.0, -70.0)], (1.8, 1.3), 3.8)
    low = rib(f"BoughIn{k}", "Core", [near(core, P(0.0, -74.0)), P(14.0, -73.0), P(30.0, -74.0), P(46.0, -72.4), P(60.0, -71.0)], (1.7, 1.3), 3.8)
    limbs += [top, low]
    membranes.append(K.web(top, low, 3, every=3.2))
    limbs.append(shape(f"Twig{k}", low, [P(14.0, -73.0), P(17.0, -82.0), P(24.0, -91.0), P(21.0, -81.0), P(19.0, -73.6)], (1.3, 1.0), 2.8))
    prisms += K.plates(back, (0.42, 0.52, 0.62, 0.73, 0.85), (0.6, 2.0, 4.4)) + K.plates(low, (0.30,), (0.6, 2.0, 4.4))
for k in range(N):
    for part in (f"Lamp{k}", f"Beard{k}", f"Sail{k}", f"Stride{k}_0", f"Stride{k}_1", f"Twig{k}"):
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebUpper{k}Lower{k}", f"WebBough{k}BoughIn{k}"], 0.7)
    K.round_out(membranes, [f"WebLamp{k}Lamp{k}In"], 0)
    K.round_out(membranes, [f"WebSail{k}Sail{k}In"], 1.5)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Gape{k}", "Beard{k}", "Vane{k}_0", "Vane{k}_1", "Twig{k}"]
FORMS = {
    "Time": K.form(limbs, N, "upside down, for the fun of it.", grow=[("stream", "Upper{k}", 0.94, (0.6, 0.0, -0.8), 20.0)]),
    "Charge": K.form(limbs, N, "a word that carries two miles.", grow=[("blade", "Upper{k}", 0.40, (0.5, 0.3, 1.0), 13.0)], thorns=["Bough{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a nest they have used for years.", grow=[("prop", "Lower{k}", 0.60, (0.2, 0.0, -1.0), 7.0)]),
    "Space": K.form(limbs, N, "the whole valley, and what is hidden in it.", grow=[("thread", "Sail{k}", 0.48, (1.0, 0.0, 0.4), 28.0)]),
}


SPEC = {
    "species": "Corvus",
    "premise": "Two ravens on a bare branch, bill to bill, saying something nobody else is meant to hear. It is for keeping a secret.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Corvus corax (raven)", "kept": ["the great bill", "the ragged beard", "the wedge of the tail"],
              "changed": ["a pair whose bills meet at the heart"], "vessel": "Rhino"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 4.8, "speed_ease": 1.0, "feel": "Slow heavy strokes, then a roll for no reason."},
}
