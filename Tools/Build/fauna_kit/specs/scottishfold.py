"""The Scottishfold: nobody has told it that it is not an owl.

THE REAL ANIMAL (Felis catus, the Scottish fold): every one of them comes from Susie, a white barn cat found on a farm near
Coupar Angus in 1961 with her ears folded down over her head like a cap. One gene bends the cartilage. It does so in every joint
as well, which hurts, and for that reason several countries no longer let people breed them.

THE HYPERSEA'S: N = 2, one cat from in front, sitting like a bottle: a perfectly round head with two small ears folded flat to it,
enormous round eyes, round whisker pads, a tiny nose, and a round body with its paws together and its tail round them.

PRISMS: 2 on each cheek (4) + 3 down each side (6) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): it looks. It goes on looking.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 92.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(8.0, 0.6), P(16.0, -3.4), P(22.4, -11.0), P(24.4, -20.0), P(22.4, -29.0), P(16.0, -36.6), P(8.0, -40.6), P(0.5, -41.6)], (2.0, 1.7), 2.4, sway=BOB)
    limbs.append(head)
    ear = shape(f"Horn{k}", head, [near(head, P(9.0, 0.2)), P(13.0, 1.8), P(19.0, -1.6), P(22.4, -8.0), P(17.0, -8.4), P(12.0, -6.6), P(8.4, -3.4)], (2.8, 2.2), 2.2, sway=BOB)          # folded down
    limbs.append(ear)
    limbs.append(ring(f"Lamp{k}", head, 10.6, -17.0, 4.6, a, (2.4, 2.4), step=1.2))
    nose = shape(f"Nose{k}", core, [P(0.4, -23.4), P(2.6, -23.4), P(1.6, -25.8), P(0.4, -26.8)], (3.4, 2.8), 1.6, sway=BOB)
    limbs.append(nose)
    pad = shape(f"Lip{k}", core, [P(0.4, -28.0), P(4.0, -26.6), P(9.0, -28.0), P(10.0, -32.0), P(6.4, -35.0), P(2.0, -34.0)], (2.8, 2.2), 2.0, sway=BOB)
    limbs.append(pad)
    for j, (r, z) in enumerate(((33.0, -25.0), (34.0, -31.0), (31.0, -37.0))):          # whiskers
        limbs.append(rib(f"Hair{k}_{j}", f"Lip{k}", [near(pad, P(9.4, -29.0 - 1.0 * j)), P(20.0, (z - 29.0) / 2 - 1.0), P(r, z)], (3.4, 1.6), 3.0, sway=BOB))
    flank = shape(f"Side{k}", core, [P(5.4, -47.0), P(12.0, -45.0), P(17.6, -48.0), P(23.0, -58.0), P(26.0, -70.0), P(24.6, -80.0), P(16.0, -83.0), P(10.6, -80.0), P(9.6, -66.0), P(8.0, -56.0)], (2.0, 1.6), 3.0)
    flank["path"][0] = near(core, P(0.0, -46.4))
    limbs.append(flank)
    leg = shape(f"Fore{k}", core, [P(0.8, -50.0), P(4.6, -53.0), P(6.6, -64.0), P(7.6, -76.0), P(10.0, -84.0), P(7.6, -88.0), P(1.6, -88.0), P(0.8, -80.0)], (2.0, 1.6), 2.8)
    limbs.append(leg)
    tail_ = shape(f"Train{k}", flank, [near(flank, P(24.8, -78.0)), P(31.0, -82.0), P(28.0, -89.0), P(19.0, -92.0), P(12.0, -91.0), P(12.4, -87.0), near(flank, P(17.0, -82.8))], (2.0, 1.6), 2.8)
    limbs.append(tail_)
    prisms += K.plates(head, (0.56, 0.72), (0.6, 2.0, 3.6)) + K.plates(flank, (0.30, 0.42, 0.54), (0.6, 2.0, 3.8)) + K.plates(tail_, (0.30,), (0.6, 1.8, 3.4))
membranes.append(K.web("Pad0", "Pad1", 5, every=2.8))
for k in range(N):
    for part in (f"Horn{k}", f"Nose{k}", f"Lip{k}", f"Side{k}", f"Fore{k}", f"Train{k}"):
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebPad0Pad1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}", "Lip{k}", "Horn{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it looks.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "it goes on looking.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a rounder head.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a longer look.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Scottishfold",
    "premise": "A cat with a perfectly round head and its ears folded down like a cap. Its eyes are enormous. It has been looking at you since before you came in.",
    "role": "predator",
    "symmetry": N,
    "lead": 5.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Felis catus (Scottish fold)", "kept": ["ears folded flat", "a round head", "enormous round eyes"],
              "changed": ["the heart on its brow", "one cat made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 50.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 6.4, "speed_ease": 1.2, "feel": "Watches. Then a very quick paw."},
}
