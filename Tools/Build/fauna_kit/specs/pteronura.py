"""The Pteronura: it signs its name on its throat.

THE REAL ANIMAL (Pteronura brasiliensis): the giant otter of the Amazon, as long as a person, called the river wolf there because
the family hunts together and does not give way to caimans. It is dark brown and velvety, with cream blotches on the throat, and
no two have the same ones. When two meet they stand up out of the water with their necks stretched, to show who they are.

THE HYPERSEA'S: N = 2, one otter from in front, standing up in the river, drawn by its marks: a thin bright edge, tiny ears, bulging
eyes, a broad whiskered muzzle, the pale signature down its throat, a fish held in both webbed hands, and rings on the water.

PRISMS: 1 on each cheek (2) + 3 down each side (6) + 1 on each hand (2) + 1 on each ripple (2) + 1 sting = 13.
MOTION (science): it periscopes.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 100.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(8.0, 1.2), P(15.0, -2.0), P(19.0, -8.0), P(20.0, -15.0), P(19.4, -23.0), P(17.0, -31.0), P(16.6, -42.0), P(20.0, -54.0), P(26.0, -66.0), P(29.0, -78.0)], (2.0, 1.7), 2.8, sway=BOB)
    inner = rib(f"Mask{k}", None, [P(0.4, -0.8), P(7.0, -1.4), P(13.2, -4.0), P(16.4, -9.2), P(17.2, -15.2), P(16.6, -23.0), P(14.2, -31.0), P(13.8, -42.4), P(17.0, -55.4), P(22.6, -67.0), P(25.4, -78.0)], (1.6, 1.3), 2.8, sway=BOB)
    limbs += [head, inner]
    membranes.append(K.web(head, inner, 2, every=2.6))
    ear = shape(f"Horn{k}", head, [near(head, P(16.6, -4.0)), P(19.6, -1.4), P(23.4, -3.0), P(23.6, -7.6), near(head, P(19.4, -10.0))], (2.2, 1.8), 1.8, sway=BOB)
    limbs.append(ear)
    eye_ = shape(f"Bead{k}", inner, [near(inner, P(15.8, -8.0)), P(11.6, -7.0), P(9.0, -9.6), P(10.0, -12.8), P(13.4, -13.6), near(inner, P(17.0, -12.0))], (2.4, 1.9), 1.6, sway=BOB)
    limbs.append(eye_)
    pad = shape(f"Lip{k}", core, [P(0.4, -14.6), P(4.0, -13.6), P(9.4, -16.0), P(12.0, -21.0), P(9.4, -25.4), P(4.0, -26.0), P(0.4, -24.4)], (2.2, 1.8), 2.0, sway=BOB)
    limbs.append(pad)
    limbs.append(ring(f"LampNose{k}", pad, 2.4, -16.6, 1.3, a, (1.6, 1.6), step=0.9))
    for j, (r, z) in enumerate(((27.0, -15.0), (29.0, -21.0), (27.0, -27.0))):
        limbs.append(rib(f"Hair{k}_{j}", f"Lip{k}", [near(pad, P(10.8, -18.6 - 1.4 * j)), P(19.0, (z - 19.0) / 2), P(r, z)], (3.4, 1.6), 2.8, sway=BOB))
    sign = shape(f"Bib{k}", core, [P(0.5, -29.6), P(6.0, -29.0), P(10.6, -32.0), P(8.0, -36.0), P(11.0, -41.0), P(7.6, -45.6), P(9.0, -51.0), P(4.0, -53.0), P(0.5, -50.6)], (2.0, 1.6), 2.2)          # its signature
    limbs.append(sign)
    fish = shape(f"Drop{k}", core, [P(0.5, -58.6), P(8.0, -58.0), P(14.0, -61.0), P(22.0, -56.6), P(20.4, -63.6), P(22.6, -70.0), P(14.0, -66.6), P(8.0, -69.0), P(0.5, -69.0)], (2.0, 1.6), 2.4)
    limbs.append(fish)
    hand = shape(f"Reach{k}", inner, [near(inner, P(18.6, -59.0)), P(10.0, -72.0), P(5.0, -71.0), P(3.0, -74.0), P(6.0, -78.0), P(13.0, -78.0), near(inner, P(22.0, -66.0))], (2.0, 1.6), 2.4)
    limbs.append(hand)
    for j, (z, w) in enumerate(((-83.0, 48.0), (-92.0, 32.0))):
        limbs.append(shape(f"Bough{k}_{j}", core, [P(0.5, z), P(w * 0.4, z + 1.0), P(w * 0.7, z - 1.0), P(w, z - 1.6), P(w * 0.7, z - 5.6), P(w * 0.4, z - 5.0), P(0.5, z - 5.6)], (1.8, 1.4), 3.6))
    prisms += K.plates(head, (0.26, 0.52, 0.68, 0.84), (0.6, 2.0, 3.8)) + K.plates(fish, (0.36,), (0.6, 1.8, 3.2)) + K.plates(limbs[-2], (0.40,), (0.6, 2.0, 4.0))
for k in range(N):
    for part in (f"Horn{k}", f"Bead{k}", f"Lip{k}", f"Bib{k}", f"Drop{k}", f"Reach{k}", f"Bough{k}_0", f"Bough{k}_1"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Bead{k}", "LampNose{k}", "Bib{k}", "Drop{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it periscopes.", grow=[("stream", "Pad{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "it does not give way.", grow=[("blade", "Pad{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Reach{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a bigger fish.", grow=[("prop", "Pad{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the whole family.", grow=[("thread", "Pad{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Pteronura",
    "premise": "A very large dark otter, standing up out of the river with a fish in its hands. The pale marks on its throat are its name. It is showing you, so you will know it next time.",
    "role": "predator",
    "symmetry": N,
    "lead": 5.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pteronura brasiliensis (giant otter)", "kept": ["a pale throat pattern of its own", "a broad whiskered muzzle", "it stands up out of the water"],
              "changed": ["the heart on its brow", "one otter made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 60.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 6.8, "speed_ease": 1.0, "feel": "Fast, sinuous, with company."},
}
