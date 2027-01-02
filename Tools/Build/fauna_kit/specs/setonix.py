"""The Setonix: pleased to see you.

THE REAL ANIMAL (Setonix brachyurus): the quokka, a wallaby the size of a cat from an island off Perth. The corners of its
mouth turn up. It is not smiling, that is only how its face is made, but nobody who has met one believes this. It climbs
small trees, stores its winter in its tail, and walks up to people to see what they are.

THE HYPERSEA'S: N = 2, one quokka from in front, sitting up: round ears, dark eyes, the mouth turned up at both
corners, the heart on its brow, two short arms, two very long feet, and a joey looking out of the pouch.

PRISMS: 2 on each cheek (4) + 3 down each side (6) + 1 on each foot (2) + 1 sting = 13.
MOTION (science): a nibble; a look; a nibble.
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(6.0, 2.4), P(11.0, 0.0), P(15.0, -6.0), P(19.0, -14.0), P(20.6, -22.0), P(17.0, -29.0), P(9.0, -33.0), P(0.5, -34.0)], (2.0, 1.7), 2.6, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -1.8), P(5.0, -5.6), P(8.0, -7.0), P(11.0, -7.6), P(13.0, -10.6), P(11.6, -13.8), P(6.4, -15.6), P(8.0, -20.4), P(12.6, -21.6), P(14.8, -19.6), P(13.0, -24.0), P(7.0, -27.0), P(0.5, -28.0)], (1.6, 1.4), 2.4, sway=BOB)          # past the eye, then out along the smile
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 3, every=2.8))
    limbs.append(shape(f"Ear{k}", head, [P(6.6, 2.4), P(6.4, 7.6), P(10.0, 11.6), P(15.0, 10.6), P(17.0, 5.0), P(14.4, -3.6)], (1.7, 1.5), 2.2))
    limbs.append(rib(f"Blaze{k}", "Core", [near(core, P(0.0, -2.0)), P(5.4, -6.0), P(6.6, -11.0), P(7.0, -15.0), P(8.0, -19.6), P(6.0, -23.0), P(0.5, -23.0)], (1.6, 1.4), 2.4))          # the long muzzle
    limbs.append(ring(f"Lamp{k}", mask, 10.2, -9.8, 1.5, a, (1.4, 1.4)))
    limbs.append(shape(f"Muzzle{k}", core, [P(0.6, -15.6), P(4.0, -15.0), P(4.4, -17.6), P(0.6, -20.0)], (1.6, 1.4), 1.8))
    limbs.append(rib(f"Smile{k}", "Core", [near(core, P(0.0, -20.0)), P(2.0, -24.6), P(7.6, -24.4), P(12.4, -22.0), P(15.0, -18.4)], (1.7, 1.4), 2.0))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -31.0)), P(9.0, -31.6), P(12.6, -37.0), P(15.0, -47.0), P(22.0, -58.0), P(25.0, -70.0), P(17.0, -80.0), P(0.5, -82.0)], (2.0, 1.6), 3.0)
    limbs.append(side)
    limbs.append(shape(f"Reach{k}", side, [P(12.0, -37.0), P(18.0, -42.0), P(17.0, -50.0), P(10.0, -55.0), P(5.6, -52.6), P(9.0, -50.0), P(12.0, -47.0), P(11.6, -42.0)], (1.5, 1.2), 2.2))          # a short arm, the hand hanging
    K.splay(limbs[-1], a, 5.0)
    # the pouch, and who is in it
    limbs.append(rib(f"Pouch{k}", f"Side{k}", [near(side, P(20.0, -58.0)), P(15.0, -66.0), P(8.0, -70.0), P(0.5, -71.0)], (1.8, 1.5), 2.6))
    joey = rib(f"Pup{k}", "Core", [near(core, P(0.0, -55.6)), P(3.6, -56.0), P(6.6, -60.0), P(6.4, -65.0), P(3.6, -68.6), P(0.5, -69.6)], (1.7, 1.4), 2.0)
    limbs.append(joey)
    limbs.append(ring(f"PupLamp{k}", joey, 3.2, -60.0, 1.1, a, (1.7, 1.7)))
    limbs.append(rib(f"PupSmile{k}", f"Pup{k}", [near(joey, P(0.5, -64.0)), P(1.8, -65.4), P(3.4, -64.4)], (1.6, 1.4), 1.2))
    limbs.append(shape(f"PupEar{k}", joey, [P(3.0, -56.0), P(3.0, -52.6), P(5.6, -51.4), P(7.4, -54.6), P(6.4, -58.6)], (1.5, 1.3), 1.6))
    limbs.append(shape(f"Stride{k}", side, [P(18.0, -58.0), P(28.0, -56.0), P(35.0, -62.0), P(36.0, -72.0), P(31.0, -80.0), P(30.0, -88.0), P(28.0, -96.0), P(22.0, -98.0), P(18.6, -93.0), P(19.0, -86.0), P(20.0, -78.0)], (1.7, 1.4), 2.8))          # a haunch and a very long foot
    K.splay(limbs[-1], a, 6.0)
    for j, r in enumerate((22.0, 25.6)):
        limbs.append(rib(f"Claw{k}_{j}", f"Stride{k}", [near(K.find(limbs, f"Stride{k}"), P(r, -97.0)), P(r - 0.4, -92.0), P(r - 0.4, -87.0)], (1.4, 1.0), 2.0))
    prisms += K.plates(head, (0.46, 0.64), (0.6, 2.0, 4.0)) + K.plates(side, (0.34, 0.48, 0.62), (0.6, 2.0, 4.2)) + K.plates(K.find(limbs, f"Stride{k}"), (0.36,), (0.6, 2.0, 4.0))
membranes += [K.web("Side0", "Side1", 5, every=3.6), K.web("Blaze0", "Blaze1", 3, every=2.6), K.web("Pup0", "Pup1", 3, every=2.6)]
for k in range(N):
    for part in (f"PupEar{k}", f"Lamp{k}", f"Ear{k}", f"Muzzle{k}", f"Reach{k}", f"Stride{k}"):
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebPad{k}Mask{k}"], 0.9)
    K.round_out(membranes, [f"WebLamp{k}Lamp{k}In", f"WebEar{k}Ear{k}In"], 0)
K.round_out(membranes, ["WebSide0Side1"], 0.8)
K.round_out(membranes, ["WebBlaze0Blaze1", "WebPup0Pup1"], 1.4)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Muzzle{k}", "Blaze{k}", "Smile{k}", "Ear{k}", "PupEar{k}", "PupLamp{k}", "PupSmile{k}", "Pouch{k}", "Claw{k}_0", "Claw{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "a nibble at a time.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "still smiling.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the winter, in its tail.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "one island, and all of it.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Setonix",
    "premise": "A round-eared creature sitting up, its mouth turned up at the corners, with a smaller one looking out of its pouch. It is for saying hello to.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Setonix brachyurus (quokka)", "kept": ["a mouth turned up at the corners", "a joey in the pouch", "two very long feet"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 32.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 5.4, "speed_ease": 2.0, "feel": "Hops over to see what you are."},
}
