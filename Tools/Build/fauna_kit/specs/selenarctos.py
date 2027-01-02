"""The Selenarctos: it has the moon on its chest, and it is not going to discuss it.

THE REAL ANIMAL (Ursus thibetanus): the Asiatic black bear, from Iran to Japan, called the moon bear for the white crescent on its
chest. It has ears too large and too round for it, like a toy's. It lives half its life in trees, breaking branches in towards it
to eat the fruit, and leaves them behind as a platform to sit on. It can walk a quarter of a mile on its hind legs.

THE HYPERSEA'S: N = 2, one of them from in front, standing up and roaring, drawn by its marks alone: a thin bright edge, great
round ears, small eyes, an open mouth with long teeth and a tongue, and the white crescent on its chest.

PRISMS: 2 on each cheek (4) + 2 on each shoulder (4) + 2 on each forefoot (4) + 1 sting = 13.
MOTION (science): it stands up to see better.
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(8.0, 1.2), P(16.0, -2.0), P(22.6, -9.0), P(26.0, -19.0), P(25.6, -31.0), P(20.0, -42.0), P(11.0, -48.4), P(0.5, -50.0)], (2.0, 1.7), 2.6, sway=BOB)
    inner = rib(f"Mask{k}", None, [P(0.4, -0.8), P(7.4, -1.2), P(14.6, -4.0), P(20.4, -10.4), P(23.4, -19.4), P(23.0, -30.4), P(18.0, -40.0), P(10.0, -45.8), P(0.5, -47.4)], (1.6, 1.3), 2.6, sway=BOB)
    limbs += [head, inner]
    membranes.append(K.web(head, inner, 2, every=2.4))
    ear = shape(f"Horn{k}", head, [near(head, P(12.6, -0.4)), P(13.6, 6.0), P(19.0, 10.0), P(26.0, 7.0), P(28.0, -0.6), near(head, P(22.6, -8.0))], (2.0, 1.6), 2.4, sway=BOB)
    limbs.append(ear)
    cx = [sum(q[c] for q in ear["path"]) / len(ear["path"]) for c in range(3)]
    rim = rib(f"Rim{k}", f"Horn{k}", [near(ear, ear["path"][0])] + [[cx[c] + (q[c] - cx[c]) * 0.6 for c in range(3)] for q in ear["path"][1:-1]] + [near(ear, ear["path"][-1])], (1.5, 1.2), 2.4, sway=BOB)
    limbs.append(rim)
    membranes.append(K.web(ear, rim, 2, every=2.4))
    eye_ = shape(f"Bead{k}", inner, [near(inner, P(18.0, -7.2)), P(14.0, -8.4), P(10.0, -11.4), P(13.0, -13.0), near(inner, P(20.6, -11.0))], (2.4, 1.9), 1.6, sway=BOB)
    limbs.append(eye_)
    snout = shape(f"Nose{k}", core, [P(0.4, -9.0), P(4.0, -9.4), P(6.4, -13.0), P(4.0, -15.6), P(0.4, -16.0)], (2.4, 1.9), 1.8, sway=BOB)
    limbs.append(snout)
    limbs.append(ring(f"LampNose{k}", snout, 2.6, -12.4, 1.1, a, (1.5, 1.5), step=0.9))
    lip = rib(f"Lip{k}", "Core", [near(core, P(0.0, -18.4)), P(6.0, -18.6), P(12.4, -20.0), P(17.0, -24.6), P(18.0, -31.0), P(14.6, -37.6), P(8.0, -41.6), P(0.5, -42.6)], (2.0, 1.7), 2.2, sway=BOB)          # the whole mouth
    gum = rib(f"Gum{k}", "Core", [near(core, P(0.0, -21.0)), P(5.6, -21.2), P(10.8, -22.6), P(14.4, -26.0), P(15.2, -31.0), P(12.4, -36.0), P(7.0, -39.2), P(0.5, -40.0)], (1.7, 1.4), 2.2, sway=BOB)
    limbs += [lip, gum]
    membranes.append(K.web(lip, gum, 2, every=2.2))
    for j, (r0, r1, g, e) in enumerate(((6.0, 9.6, -21.6, -31.6), (11.0, 13.6, -23.4, -28.6), (6.4, 9.6, -38.4, -30.0 - 3.0))):          # teeth
        limbs.append(shape(f"Tooth{k}_{j}", gum, [near(gum, P(r0, g)), P((r0 + r1) / 2 + (0.6 if j == 2 else 0.0), e), near(gum, P(r1, g + (-0.6 if j < 2 else 1.4)))], (1.8, 1.5), 1.8, sway=BOB))
    tongue = shape(f"Drop{k}", core, [P(0.4, -30.0), P(3.6, -31.0), P(5.0, -35.0), P(3.6, -38.4), P(0.4, -39.0)], (2.2, 1.8), 1.8, sway=BOB)
    limbs.append(tongue)
    out = rib(f"Side{k}", f"Pad{k}", [near(head, P(20.0, -42.0)), P(26.6, -47.0), P(33.0, -55.0), P(35.0, -65.0), P(32.0, -75.0)], (2.0, 1.6), 2.8)
    hem = rib(f"Hem{k}", f"Pad{k}", [near(head, P(17.0, -44.4)), P(24.0, -49.6), P(29.6, -56.6), P(31.4, -65.0), P(28.6, -73.4)], (1.6, 1.3), 2.8)
    limbs += [out, hem]
    membranes.append(K.web(out, hem, 2, every=2.8))
    bar = shape(f"Bib{k}", core, [P(0.5, -62.0), P(7.0, -60.6), P(14.0, -56.0), P(21.0, -50.4), P(26.0, -52.0), P(21.0, -60.0), P(12.0, -67.0), P(0.5, -70.0)], (2.2, 1.8), 2.4)          # the moon
    limbs.append(bar)
    paw = shape(f"Fore{k}", out, [near(out, P(32.2, -74.4)), P(32.0, -80.0), P(34.6, -87.0), P(30.6, -85.6), P(28.0, -89.4), P(25.0, -85.6), P(20.6, -87.4), P(21.6, -79.0), near(hem, P(28.6, -73.2))], (2.0, 1.6), 2.4)
    limbs.append(paw)
    prisms += K.plates(head, (0.40, 0.54), (0.6, 2.0, 3.6)) + K.plates(out, (0.42, 0.64), (0.6, 2.0, 3.8)) + K.plates(paw, (0.10, 0.90), (0.6, 1.6, 2.8))
for k in range(N):
    for part in [f"Bead{k}", f"Nose{k}", f"Drop{k}", f"Bib{k}", f"Fore{k}"] + [f"Tooth{k}_{j}" for j in range(3)]:
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Bead{k}", "Tooth{k}_0", "Tooth{k}_1", "Tooth{k}_2", "Drop{k}"]
FORMS = {
    "Time": K.form(limbs, N, "a short roar.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "long teeth.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a fatter autumn.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the next fruit tree.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Selenarctos",
    "premise": "A black bear with ears like a toy's and a white crescent moon on its chest. It has stood up to roar at you. It is really much more interested in the fruit.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 11.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ursus thibetanus (Asiatic black bear)", "kept": ["a white crescent on the chest", "large round ears", "it stands on its hind legs"],
              "changed": ["the heart on its brow", "one bear made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 46.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 4.8, "speed_ease": 1.6, "feel": "Heavy, then surprisingly up a tree."},
}
