"""The Chinchilla: eighty hairs to a root.

THE REAL ANIMAL (Chinchilla lanigera): the long-tailed chinchilla of the high dry Andes. Where you have one hair it has
sixty, which is too many for fleas to walk through and for water to dry out of, so it washes in dust. It was nearly hunted
out for coats. It holds its food in both hands and looks worried about it, with reason.

THE HYPERSEA'S: N = 2, one chinchilla from in front, sitting up in a ball of its own fur: two great round ears, two large
dark eyes, long whiskers, and two small hands holding one seed head.

PRISMS: 1 on each ear (2) + 1 on each cheek (2) + 4 down each side (8) + 1 sting = 13.
MOTION (science): it turns the seed round. The whiskers go on the whole time.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 78.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(6.0, 2.0), P(12.0, -1.0), P(16.6, -7.0), P(18.0, -14.0), P(15.6, -21.0), P(9.0, -26.0), P(0.5, -27.6)], (2.0, 1.7), 2.6, sway=BOB)
    limbs.append(head)
    ear = shape(f"Ear{k}", head, [P(7.0, 1.0), P(8.0, 9.0), P(13.0, 16.0), P(20.0, 17.0), P(25.0, 11.0), P(24.0, 3.0), P(19.0, -3.0), P(14.4, -5.0)], (1.9, 1.6), 2.6)
    limbs.append(ear)
    K.splay(ear, a, 3.0)
    limbs.append(ring(f"Lamp{k}", head, 10.4, -9.0, 2.6, a, (1.6, 1.6)))
    limbs.append(rib(f"Nose{k}", "Core", [near(core, P(0.0, -15.0)), P(2.4, -15.6), P(1.6, -17.8), P(0.5, -18.6), P(2.0, -21.0), P(4.4, -20.0)], (2.0, 1.4), 1.2))
    for j, z in enumerate((-13.0, -18.6, -24.0)):
        limbs.append(rib(f"Whisk{k}_{j}", "Core", [near(core, P(0.0, -18.0)), P(6.0, -18.0), P(18.0, (z - 18.0) / 2), P(30.0, z), P(39.0, z - 1.0)], (1.5, 0.8), 2.8))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -24.0)), P(12.0, -23.0), P(20.0, -27.0), P(28.0, -37.0), P(32.6, -49.0), P(31.0, -61.0), P(24.0, -70.0), P(12.0, -74.0), P(0.5, -75.0)], (2.0, 1.7), 3.0)          # mostly fur
    dark = rib(f"Dark{k}", "Core", [near(core, P(0.0, -32.0)), P(6.0, -33.0), P(9.6, -38.0), P(10.0, -45.0), P(7.0, -50.6), P(0.5, -52.0)], (1.5, 1.3), 2.2)          # the hollow it holds the seed in
    limbs += [side, dark]
    membranes.append(K.web(side, dark, 4, every=3.0))
    hand = shape(f"Reach{k}", dark, [P(9.6, -36.6), P(6.4, -39.0), P(3.6, -39.0), P(2.6, -41.6), P(4.4, -43.6), P(8.0, -43.4), P(10.0, -42.0)], (1.6, 1.3), 1.6)
    limbs.append(hand)
    limbs.append(shape(f"Seed{k}", core, [P(0.5, -34.0), P(2.6, -36.0), P(2.0, -41.0), P(1.6, -47.6), P(0.5, -48.6)], (1.6, 1.3), 1.6))
    foot = shape(f"Stride{k}", side, [P(8.0, -70.0), P(17.0, -68.0), P(23.0, -72.0), P(23.0, -77.0), P(8.0, -78.0), P(5.6, -74.0)], (1.7, 1.4), 2.2)
    limbs.append(foot)
    K.splay(foot, a, 7.0)
    prisms += K.plates(ear, (0.82,), (0.6, 2.0, 3.8)) + K.plates(head, (0.56,), (0.6, 2.0, 4.0)) + K.plates(side, (0.30, 0.42, 0.54, 0.66), (0.6, 2.0, 4.4))
membranes += [K.web("Pad0", "Pad1", 5, every=2.8)]
for k in range(N):
    for part in (f"Ear{k}", f"Reach{k}", f"Seed{k}", f"Stride{k}"):
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebSide{k}Dark{k}"], 0.8)
K.round_out(membranes, ["WebPad0Pad1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}", "Ear{k}", "Reach{k}", "Seed{k}", "Whisk{k}_0", "Whisk{k}_1", "Whisk{k}_2"]
FORMS = {
    "Time": K.form(limbs, N, "round and round.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "sixty for every one.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "mostly fur.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "longer whiskers.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Chinchilla",
    "premise": "A ball of fur with great round ears, holding a seed in both hands and looking worried about it. You may not touch it. You want to.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 18.6,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Chinchilla lanigera (long-tailed chinchilla)", "kept": ["great round ears", "a ball of fur", "a seed in both hands"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 40.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 6.2, "speed_ease": 1.4, "feel": "Bounces off the walls, politely."},
}
