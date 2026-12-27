"""The Daubentonia: tap, tap.

THE REAL ANIMAL (Daubentonia madagascariensis): the aye-aye of Madagascar, a lemur with a bat's ears, a beaver's teeth and,
on each hand, one middle finger as thin as wire. It taps along a branch, listens for the hollow place, gnaws a hole and
hooks out the grub. It is the woodpecker of an island that has none.

THE HYPERSEA'S: N = 2, one aye-aye from in front, sitting on a bough: the ears, two ringed lamps, two long front teeth,
shaggy sides, and two hands, each with its long thin finger down on the wood.

PRISMS: 2 on each cheek (4) + 2 on each arm (4) + 2 down each side (4) + 1 sting = 13.
MOTION (science): tap, tap. The ears turn. Tap.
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


TAP = {"dir": [1, 0, 0], "amp": 2.6, "waves": 0.2, "pow": 1.6}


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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(6.0, 2.0), P(11.4, -0.6), P(15.0, -6.0), P(15.6, -12.0), P(12.0, -18.0), P(7.0, -23.0), P(0.5, -25.0)], (2.0, 1.7), 2.4, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -1.8), P(1.4, -5.0), P(5.0, -3.8), P(9.6, -4.6), P(11.8, -9.0), P(9.6, -13.6), P(5.0, -13.6), P(3.0, -11.0), P(3.6, -15.6), P(4.0, -19.0), P(0.5, -20.0)], (1.6, 1.4), 2.2, sway=BOB)          # round the dark ring of each eye
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 3, every=2.4))
    limbs.append(rib(f"Blaze{k}", "Core", [near(core, P(0.0, -6.0)), P(1.8, -8.0), P(2.4, -13.0), P(2.6, -17.0), P(0.5, -18.6)], (1.7, 1.4), 1.8))
    limbs.append(ring(f"Lamp{k}", mask, 6.8, -8.8, 2.9, a, (1.6, 1.6)))
    limbs.append(ring(f"Iris{k}", mask, 6.8, -8.8, 1.0, a, (1.2, 1.2), step=0.8))
    limbs.append(shape(f"Tooth{k}", core, [P(0.5, -19.4), P(2.4, -19.4), P(2.2, -25.0), P(0.8, -27.6)], (1.6, 1.3), 1.6))
    ear = shape(f"Ear{k}", head, [P(10.0, 0.4), P(12.0, 8.0), P(17.0, 14.0), P(24.0, 15.0), P(28.6, 9.0), P(28.0, 1.0), P(22.6, -6.0), P(15.4, -9.0)], (1.8, 1.5), 2.6)          # a bat's
    limbs.append(ear)
    K.splay(ear, a, 4.0)
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -24.0)), P(10.0, -23.6), P(16.0, -28.0), P(15.0, -34.0), P(20.0, -40.0), P(18.0, -46.0), P(23.0, -54.0), P(20.0, -60.0), P(22.0, -70.0), P(13.0, -70.0), P(8.0, -76.0), P(0.5, -74.0)], (2.0, 1.6), 3.0)          # shaggy
    limbs.append(side)
    arm = shape(f"Reach{k}", side, [P(14.0, -28.0), P(25.0, -29.0), P(35.0, -35.0), P(41.0, -45.0), P(43.0, -56.0), P(37.0, -56.6), P(35.0, -48.0), P(29.0, -40.0), P(16.0, -38.0)], (1.7, 1.4), 2.6)
    limbs.append(arm)
    K.splay(arm, a, 5.0)
    for j, (r0, r1, z1, w) in enumerate(((37.8, 32.6, -63.0, 1.1), (39.4, 38.0, -78.0, 0.6), (41.0, 43.4, -66.6, 1.1), (42.4, 48.6, -62.0, 1.1))):          # one of them is not like the others, and it is knocking
        limbs.append(shape(f"Digit{k}_{j}", arm, [P(r0 - w, -56.0), P(r1 - w, z1), P(r1 + 0.1, z1 - 1.6), P(r1 + w, z1), P(r0 + w, -56.0)], (1.4, 1.1), 1.8, **({"sway": TAP} if j == 1 else {})))
        K.splay(limbs[-1], a, 5.0)
    leg = shape(f"Stride{k}", side, [P(9.0, -60.0), P(19.0, -60.0), P(24.0, -68.0), P(20.0, -76.0), P(23.0, -82.0), P(10.0, -82.0), P(12.0, -75.0), P(14.0, -69.0)], (1.6, 1.4), 2.4)
    limbs.append(leg)
    K.splay(leg, a, 6.0)
    limbs.append(rib(f"Bough{k}", "Core", [near(core, P(0.0, -80.0)), P(14.0, -80.6), P(30.0, -80.0), P(44.0, -77.0), P(56.0, -73.0)], (2.0, 1.4), 3.6))
    limbs.append(rib(f"Under{k}", "Core", [near(core, P(0.0, -88.0)), P(14.0, -88.0), P(30.0, -87.0), P(44.0, -82.0), P(56.0, -73.4)], (1.8, 1.3), 3.6))
    membranes.append(K.web(f"Bough{k}", f"Under{k}", 2, every=3.4))
    prisms += K.plates(head, (0.46, 0.64), (0.6, 2.0, 3.8)) + K.plates(arm, (0.12, 0.22), (0.6, 2.0, 4.0)) + K.plates(side, (0.50, 0.64), (0.6, 2.0, 4.2))
membranes += [K.web("Side0", "Side1", 5, every=3.4), K.web("Blaze0", "Blaze1", 3, every=2.0)]
for k in range(N):
    for part in [f"Ear{k}", f"Tooth{k}", f"Reach{k}", f"Stride{k}"] + [f"Digit{k}_{j}" for j in range(4)]:
        K.fill(part, limbs, membranes, prisms)
    membranes.append(K.web(f"Lamp{k}", f"Iris{k}", 2, every=1.8))
    K.round_out(membranes, [f"WebPad{k}Mask{k}"], 0.9)
K.round_out(membranes, ["WebSide0Side1"], 0.8)
K.round_out(membranes, ["WebBlaze0Blaze1"], 1.4)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Iris{k}", "Blaze{k}", "Tooth{k}", "Ear{k}"] + [f"Digit{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "tap, tap.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "teeth that never stop growing.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a good grub.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "one finger longer.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Daubentonia",
    "premise": "A shaggy animal with a bat's ears and a beaver's teeth, and on each hand one very long thin finger. It is knocking on the branch.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 16.6,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Daubentonia madagascariensis (aye-aye)", "kept": ["ears like a bat", "one long thin finger on each hand", "two long front teeth"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 4.8, "speed_ease": 2.0, "feel": "Knocks first."},
}
