"""The Bordercollie: it is already looking at you.

THE REAL ANIMAL (Canis familiaris, the border collie): bred on the hills between England and Scotland to move sheep by staring at them. Shepherds call the
stare "the eye". Nearly every one alive descends from Old Hemp, born in 1893, who was quiet, and never had to bite. A collie called
Chaser learned the names of more than a thousand toys.

THE HYPERSEA'S: N = 2, one dog from in front: a black head with a narrow white blaze that widens over the muzzle to a dark nose, half-pricked
ears whose tips fold over, two steady lit eyes, a deep ragged white ruff and chest between black flanks, and two white front legs.

PRISMS: 4 down each side of the ruff (8) + 2 on each leg (4) + 1 sting = 13.
MOTION (science): it holds quite still, and then it is behind you.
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
    blaze = rib(f"Pad{k}", None, [P(0.4, 2.4), P(2.4, 2.0), P(2.2, -4.0), P(2.6, -10.0), P(5.4, -15.0), P(8.0, -19.6), P(7.0, -24.6), P(3.6, -27.4), P(0.5, -28.0)], (2.0, 1.6), 1.9, sway=BOB)
    mid = rib(f"Dome{k}", None, [P(0.4, 1.6), P(0.8, -2.0), P(0.8, -7.0), P(0.8, -12.0), P(1.0, -15.4), P(3.6, -16.0), P(3.4, -18.6), P(1.0, -20.4), P(0.5, -27.0)], (1.4, 1.2), 1.9, sway=BOB)
    limbs += [blaze, mid]
    membranes.append(K.web(blaze, mid, 2, every=1.4))
    skull = rib(f"Mask{k}", None, [P(0.4, 2.6), P(6.0, 2.4), P(11.0, 0.0), P(13.4, -6.0), P(13.0, -13.0), P(10.4, -19.0)], (2.2, 1.8), 2.2, sway=BOB)
    limbs.append(skull)
    limbs.append(ring(f"Lamp{k}", skull, 7.0, -9.0, 1.6, a, (2.2, 2.2), step=0.8))
    ear = shape(f"Horn{k}", skull, [near(skull, P(6.6, 2.2)), P(9.6, 8.0), P(13.0, 11.6), P(17.4, 11.0), P(21.4, 5.0), P(23.0, -2.4), P(18.0, 0.6), P(16.4, 3.0), P(14.4, 0.6), near(skull, P(12.6, -3.0))], (2.0, 1.6), 1.9, sway=BOB)
    limbs.append(ear)
    ruff = rib(f"Cheek{k}", f"Mask{k}", [near(skull, P(13.2, -10.0)), P(18.6, -15.0), P(16.8, -18.0), P(22.4, -23.0), P(20.0, -26.0), P(24.6, -32.0), P(21.4, -35.0), P(24.0, -42.0), P(20.0, -44.0), P(20.6, -51.0), P(15.6, -52.0), P(14.0, -59.0), P(9.6, -58.6), P(6.0, -65.6), P(3.4, -62.6), P(0.5, -68.0)], (1.9, 1.5), 2.4, sway=BOB)
    collar = rib(f"Rim{k}", f"Mask{k}", [near(skull, P(12.0, -16.0)), P(12.0, -21.0), P(11.0, -26.0), P(7.6, -31.0), P(3.0, -32.6), P(0.8, -32.8), P(0.8, -38.0), P(0.8, -44.0), P(0.8, -50.0), P(0.8, -56.0), P(0.5, -66.0)], (1.4, 1.2), 2.4, sway=BOB)
    limbs += [ruff, collar]
    membranes.append(K.web(ruff, collar, 2, every=1.8))
    side = rib(f"Side{k}", f"Cheek{k}", [near(ruff, P(22.6, -40.0)), P(27.0, -48.0), P(28.6, -58.0), P(26.0, -68.0), P(21.0, -76.0)], (2.4, 2.0), 2.6)
    limbs.append(side)
    leg = shape(f"Fore{k}", core, [P(2.8, -70.0), P(8.0, -65.0), P(13.6, -63.6), P(16.4, -70.0), P(15.0, -80.0), P(15.6, -90.0), P(17.6, -97.0), P(12.0, -99.6), P(5.6, -99.0), P(6.0, -84.0)], (2.0, 1.6), 2.4)
    limbs.append(leg)
    prisms += K.plates(ruff, (0.18, 0.31, 0.43, 0.55), (0.6, 1.6, 3.0)) + K.plates(leg, (0.26, 0.46), (0.6, 1.6, 3.0))
for k in range(N):
    for part in (f"Horn{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}", "Pad{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it holds quite still, and then it is behind you.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "it looks. Harder.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a stare that weighs something.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "ruff out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Bordercollie",
    "premise": "A black and white dog with a white stripe down its face. It has counted you. It will count you again when you move.",
    "role": "predator",
    "symmetry": N,
    "lead": 20.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Canis familiaris (border collie)", "kept": ["a white stripe down its face", "a ragged white ruff", "ears that fold over"],
              "changed": ["the heart on its brow", "one dog made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 78.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 10.0, "speed_ease": 0.35, "feel": "Still, still, and then round the far side."},
}
