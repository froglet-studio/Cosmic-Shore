"""The Tympanuchus: boom.

THE REAL ANIMAL (Tympanuchus cupido): the greater prairie chicken. At dawn in April the cocks meet on a bare hill that their
great-grandfathers used, put up two long tufts of feathers behind the head like horns, blow up an orange bag on each side of
the neck, stamp very fast and boom. It sounds like somebody blowing across a bottle, and it carries for two miles.

THE HYPERSEA'S: N = 2, one cock from in front, stooped and stamping: two feather horns straight up, two round bags full of
air, the tail in a fan behind him, wings dropped to the ground, and feathered feet.

PRISMS: 4 round each side of the fan (8) + 2 on each wing (4) + 1 sting = 13.
MOTION (science): the bags fill; the feet go too fast to see.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 82.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(4.6, 1.8), P(8.0, -1.4), P(9.0, -6.6), P(7.0, -11.0), P(3.6, -13.0), P(0.5, -13.4)], (2.0, 1.6), 2.2, sway=BOB)
    limbs.append(head)
    limbs.append(ring(f"Lamp{k}", head, 5.0, -5.4, 1.2, a, (1.4, 1.4), step=1.0))
    limbs.append(shape(f"Brow{k}", head, [P(3.0, 1.8), P(6.0, 3.6), P(9.4, 0.0), P(8.4, -2.4)], (1.8, 1.4), 1.6))
    limbs.append(rib(f"Beak{k}", "Core", [near(core, P(0.0, -5.0)), P(2.8, -8.0), P(3.0, -13.0), P(1.6, -18.0), P(0.5, -21.6)], (2.2, 1.6), 1.4))
    horn = shape(f"Tuft{k}", head, [P(7.6, -3.0), P(10.0, 7.0), P(13.0, 17.6), P(16.6, 18.6), P(17.0, 8.0), P(14.0, -3.0), P(9.0, -8.0)], (1.8, 1.4), 2.2)          # the horns
    limbs.append(horn)
    K.splay(horn, a, -4.0)
    bag = shape(f"Bag{k}", head, [P(7.6, -12.4), P(12.0, -11.0), P(18.6, -12.4), P(22.4, -18.4), P(21.0, -25.6), P(14.4, -30.0), P(7.0, -28.6), P(3.4, -22.0)], (2.0, 1.6), 2.2)          # full
    limbs.append(bag)
    K.splay(bag, a, 8.0)
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -33.0)), P(8.0, -33.6), P(18.0, -36.0), P(24.0, -43.0), P(24.0, -53.0), P(18.0, -61.0), P(8.0, -65.0), P(0.5, -66.0)], (2.0, 1.6), 3.0)
    limbs.append(side)
    wing = shape(f"Vane{k}", side, [P(20.0, -38.0), P(29.0, -41.0), P(34.0, -51.0), P(35.0, -64.0), P(32.0, -76.0), P(29.0, -68.0), P(26.0, -73.0), P(24.6, -62.0), P(23.6, -50.0)], (1.7, 1.4), 2.6)          # dropped to the ground
    limbs.append(wing)
    K.splay(wing, a, 5.0)
    for j, (t0, t1) in enumerate(((0.62, 0.80), (0.84, 1.02), (1.06, 1.24), (1.28, 1.46))):          # the fan behind: four feathers a side
        s = lambda t, R: P(8.0 + R * math.sin(t), -36.0 + R * math.cos(t))
        limbs.append(shape(f"Quill{k}_{j}", side, [s(t0 + 0.06, 18.0), s(t0, 34.0), s(t0 + 0.02, 43.0), s((t0 + t1) / 2, 46.0), s(t1 - 0.02, 43.0), s(t1, 34.0), s(t1 - 0.06, 18.0)], (1.6, 1.3), 3.6))
        K.splay(limbs[-1], a, -9.0)
        prisms += K.plates(limbs[-1], (0.60,), (0.6, 2.0, 4.0))
    leg = shape(f"Stride{k}", side, [P(6.0, -60.0), P(14.0, -59.0), P(14.6, -69.0), P(19.0, -78.0), P(12.6, -76.0), P(11.0, -81.0), P(8.0, -76.0), P(3.0, -78.0), P(6.4, -69.0)], (1.6, 1.3), 2.2)
    limbs.append(leg)
    K.splay(leg, a, 5.0)
    prisms += K.plates(wing, (0.16, 0.28), (0.6, 2.0, 4.2))
membranes += [K.web("Pad0", "Pad1", 5, every=2.4), K.web("Side0", "Side1", 5, every=3.8), K.web("Beak0", "Beak1", 3, every=1.8)]
for k in range(N):
    for part in [f"Brow{k}", f"Tuft{k}", f"Bag{k}", f"Vane{k}", f"Stride{k}"] + [f"Quill{k}_{j}" for j in range(4)]:
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebBag{k}Bag{k}In"], 1.0)
K.round_out(membranes, ["WebSide0Side1", "WebPad0Pad1"], 0.8)
K.round_out(membranes, ["WebBeak0Beak1"], 1.6)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Beak{k}", "Brow{k}", "Bag{k}"] + [f"Quill{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "stamp, stamp, stamp.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "boom.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "two bags of air.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "two miles off.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Tympanuchus",
    "premise": "A stout bird with two feather horns, its tail in a fan and a great round bag of air on each side of its neck. It is dancing. Do not laugh.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 19.6,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Tympanuchus cupido (greater prairie chicken)", "kept": ["a round bag of air on each side of the neck", "two feather horns", "a fanned tail"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 34.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.8, "feel": "Stamps, booms, and stamps."},
}
