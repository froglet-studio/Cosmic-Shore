"""The Mesocricetus: everything it owns is in its face.

THE REAL ANIMAL (Mesocricetus auratus): the golden hamster. Its cheeks are pouches that go back past its shoulders, and it
can fill them until its head is wider than the rest of it. In the wild it comes from a few fields round Aleppo, sleeps two
metres down beside a store of wheat, and does not want company. Nearly every one in the world comes from one litter.

THE HYPERSEA'S: N = 2, one hamster from in front, sitting up with a sunflower seed in both hands: two cheeks full to
bursting, round ears, the heart on its brow, two pink feet and a floor of grain.

PRISMS: 2 on each cheek (4) + 3 down each side (6) + 1 under each heap (2) + 1 sting = 13.
MOTION (science): chewing; stopping; chewing.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 84.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(7.0, 2.6), P(14.0, 0.0), P(19.0, -6.0), P(27.0, -11.0), P(32.0, -19.0), P(30.0, -28.0), P(21.0, -33.0), P(10.0, -32.0), P(0.5, -30.0)], (2.0, 1.7), 2.6, sway=BOB)          # the head, and the cheek
    limbs.append(head)
    limbs.append(shape(f"Ear{k}", head, [P(8.0, 2.0), P(9.6, 8.0), P(15.0, 11.4), P(20.6, 8.6), P(21.0, 2.0), P(17.0, -4.0)], (1.7, 1.5), 2.2))
    # a dark mask round the eyes and nose, with the eye, the nose and the teeth bright in it
    mask = rib(f"Mask{k}", None, [P(0.4, -1.8), P(4.0, -4.0), P(11.0, -4.6), P(15.0, -9.0), P(14.0, -14.6), P(9.0, -17.0), P(9.6, -22.0), P(6.0, -26.0), P(0.5, -26.6)], (1.7, 1.4), 2.2, sway=BOB)
    limbs.append(mask)
    membranes.append(K.web(head, mask, 3, every=2.8))
    limbs.append(ring(f"Lamp{k}", mask, 9.4, -10.4, 3.0, a, (1.7, 1.7)))
    limbs.append(shape(f"Muzzle{k}", core, [P(0.6, -13.0), P(3.6, -13.0), P(4.0, -15.6), P(0.6, -18.0)], (1.5, 1.3), 1.6))
    limbs.append(rib(f"Smile{k}", "Core", [near(core, P(0.0, -17.6)), P(1.6, -21.0), P(5.0, -22.0), P(7.6, -20.0)], (1.5, 1.2), 1.8))
    for j, z in enumerate((-15.0, -18.0)):
        limbs.append(rib(f"Whisker{k}_{j}", f"Mask{k}", [near(mask, P(10.0, z - 1.0)), P(24.0, z + 1.0 - 2.0 * j), P(39.0, z + 5.0 - 6.0 * j)], (1.1, 0.7), 3.0))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -30.0)), P(14.0, -31.0), P(24.0, -36.0), P(29.0, -45.0), P(29.0, -55.0), P(22.0, -63.0), P(10.0, -67.0), P(0.5, -67.6)], (2.0, 1.6), 3.0)
    limbs.append(side)
    limbs.append(shape(f"Reach{k}", side, [P(19.0, -34.0), P(16.0, -38.0), P(10.0, -39.0), P(5.0, -38.0), P(3.6, -41.0), P(5.0, -44.0), P(12.0, -45.6), P(20.0, -44.0), P(24.0, -39.0)], (1.6, 1.3), 2.2))          # a hand on the seed
    K.splay(limbs[-1], a, 5.0)
    limbs.append(shape(f"Stride{k}", side, [P(12.0, -60.0), P(20.0, -59.0), P(27.0, -62.0), P(30.0, -67.0), P(25.0, -70.0), P(14.0, -70.0), P(8.0, -67.0)], (1.6, 1.3), 2.4))          # a foot
    K.splay(limbs[-1], a, 6.0)
    seed = rib(f"Seed{k}", "Core", [near(core, P(0.0, -31.6)), P(3.0, -35.0), P(4.6, -41.0), P(3.6, -46.6), P(0.5, -49.0)], (1.6, 1.4), 2.0)
    limbs.append(seed)
    top = rib(f"Heap{k}", "Core", [near(core, P(0.0, -70.0)), P(12.0, -71.0), P(26.0, -70.0), P(38.0, -72.0), P(46.0, -76.0), P(50.0, -82.0)], (1.8, 1.5), 2.8)
    low = rib(f"HeapIn{k}", "Core", [near(core, P(0.0, -81.0)), P(12.0, -82.0), P(26.0, -81.4), P(38.0, -82.4), P(50.0, -82.0)], (1.7, 1.4), 2.8)
    limbs += [top, low]
    membranes.append(K.web(top, low, 3, every=3.4))
    prisms += K.plates(head, (0.46, 0.66), (0.6, 2.0, 4.0)) + K.plates(side, (0.36, 0.52, 0.68), (0.6, 2.0, 4.0)) + K.plates(low, (0.60,), (0.6, 2.0, 4.4))
membranes += [K.web("Side0", "Side1", 5, every=3.2), K.web("Seed0", "Seed1", 3, every=2.4)]
for k in range(N):
    for part in (f"Lamp{k}", f"Ear{k}", f"Muzzle{k}", f"Reach{k}", f"Stride{k}"):
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebPad{k}Mask{k}"], 0.9)
    K.round_out(membranes, [f"WebLamp{k}Lamp{k}In"], 1.0)
    K.round_out(membranes, [f"WebEar{k}Ear{k}In"], 0)
K.round_out(membranes, ["WebSide0Side1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Muzzle{k}", "Smile{k}", "Whisker{k}_0", "Whisker{k}_1", "Ear{k}"]
FORMS = {
    "Time": K.form(limbs, N, "for later.", grow=[("stream", "Side{k}", 0.55, (1.0, 0.0, -0.4), 16.0)]),
    "Charge": K.form(limbs, N, "does not want company.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "half its own weight, in its face.", grow=[("prop", "Pad{k}", 0.66, (1.0, 0.0, -0.3), 6.0)]),
    "Space": K.form(limbs, N, "two metres down, and dark, and full of wheat.", grow=[("thread", "Heap{k}", 0.80, (1.0, 0.0, 0.2), 22.0)]),
}


SPEC = {
    "species": "Mesocricetus",
    "premise": "A round creature sitting up on a heap of grain, with a seed in both hands and two cheeks already full. It is for keeping something for later.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Mesocricetus auratus (golden hamster)", "kept": ["cheeks wider than the shoulders", "a seed held in both hands", "round ears"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 2.2, "feel": "Busy, and then suddenly not."},
}
