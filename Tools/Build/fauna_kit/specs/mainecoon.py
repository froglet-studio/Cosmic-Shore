"""The Mainecoon: it chirps.

THE REAL ANIMAL (Felis catus, the Maine Coon): the biggest cat a house can hold, up to a metre and more from nose to tail. It is not part raccoon, whatever they told you in Maine. It does not miaow so much as chirp and trill, it likes
water, and its feet are tufted snowshoes.

THE HYPERSEA'S: N = 2, one from in front, sitting: a square face with a big muzzle, tall wide ears with a lynx tuft at each tip, a dark stripe on the brow, long whiskers, a vast ragged ruff in points, a
long shaggy coat in locks, and big round tufted feet.

PRISMS: 5 on each side (10) + 1 on each foot (2) + 1 sting = 13.
MOTION (science): it sits, blinks slowly, and chirps.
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.4), P(6.0, 0.4), P(12.6, -3.0), P(14.4, -10.0), P(12.0, -16.4), P(8.6, -22.6), P(0.6, -25.6)], (1.9, 1.6), 1.7, sway=BOB)
    inner = rib(f"Mask{k}", core["name"], [P(0.5, -2.6), P(1.6, -3.4), P(1.7, -7.0), P(0.9, -10.6), P(0.9, -14.6), P(0.9, -18.0), P(0.5, -25.0)], (1.3, 1.1), 1.7, sway=BOB)
    limbs += [head, inner]
    membranes.append(K.web(head, inner, 2, every=1.5))
    limbs.append(ring(f"Lamp{k}", head, 7.4, -10.4, 1.8, a, (1.9, 1.9), step=0.6))
    ear = shape(f"Ear{k}", head, [near(head, P(3.8, 0.2)), P(7.6, 6.0), P(12.0, 11.0), P(15.6, 18.6), P(16.6, 10.0), P(16.6, 2.6), near(head, P(13.6, -5.6))], (1.7, 1.4), 1.7, sway=BOB)
    limbs.append(ear)
    limbs.append(shape(f"Nose{k}", core, [P(0.4, -14.6), P(2.0, -14.6), P(1.2, -17.0), P(0.4, -17.8)], (1.5, 1.2), 1.1, sway=BOB))
    for j, z in enumerate((-9.6, -14.4)):
        limbs.append(rib(f"Cheek{j}{k}", f"Pad{k}", [near(head, P(11.0, z - 2.0)), P(17.0, z - 3.0 - j), P(23.0, z - 3.0 - 3 * j)], (0.9, 0.5), 1.5, sway=BOB))
    ruff = rib(f"Rim{k}", f"Pad{k}", [near(head, P(13.4, -13.0)), P(20.0, -16.0), P(19.0, -21.0), P(25.0, -26.0), P(20.6, -30.0), P(23.4, -38.0), P(16.6, -37.0), P(16.0, -45.0), P(10.6, -42.0), P(8.0, -50.0), P(4.6, -45.0), P(0.6, -54.0)], (1.7, 1.4), 1.8)
    chin = rib(f"Dome{k}", f"Pad{k}", [near(head, P(13.0, -14.6)), P(12.8, -18.0), P(11.6, -20.4), P(10.0, -22.6), P(8.4, -24.4), P(6.4, -26.4), P(4.6, -27.6), P(2.6, -28.4), P(1.4, -31.0), P(0.8, -36.0), P(0.8, -43.0), P(0.5, -53.4)], (1.3, 1.0), 1.8)
    limbs += [ruff, chin]
    membranes.append(K.web(ruff, chin, 2, every=1.4))
    side = rib(f"Side{k}", f"Rim{k}", [near(ruff, P(22.6, -35.0)), P(24.0, -44.0), P(23.0, -50.0), P(27.0, -57.0), P(25.0, -64.0), P(28.0, -72.0), P(23.0, -80.0)], (1.9, 1.6), 2.0)
    flank = rib(f"Hind{k}", f"Rim{k}", [near(ruff, P(16.8, -37.0)), P(16.6, -47.0), P(17.0, -54.0), P(17.6, -61.0), P(17.6, -68.0), P(17.0, -74.0), P(18.0, -80.0)], (1.5, 1.2), 2.0)
    limbs += [side, flank]
    membranes.append(K.web(side, flank, 2, every=1.7))
    leg = shape(f"Fore{k}", ruff, [near(ruff, P(13.4, -43.4)), P(14.0, -49.0), P(13.6, -56.0), P(13.4, -68.0), P(13.0, -76.0), P(5.4, -76.0), P(5.0, -66.0), P(5.0, -56.0), P(5.0, -52.0), P(8.0, -51.0)], (1.7, 1.4), 1.9)
    limbs.append(leg)
    foot = shape(f"Claw{k}", leg, [near(leg, P(12.8, -76.0)), P(15.4, -80.0), P(14.6, -85.0), P(9.6, -86.4), P(4.0, -85.0), P(3.4, -80.0), near(leg, P(5.4, -76.0))], (1.5, 1.2), 1.5)
    limbs.append(foot)
    prisms += K.plates(side, (0.20, 0.36, 0.52, 0.68, 0.84), (0.5, 1.5, 2.8)) + K.plates(foot, (0.3,), (0.5, 1.4, 2.6))
for k in range(N):
    for part in [f"Ear{k}", f"Fore{k}", f"Claw{k}"]:
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Ear{k}", "Rim{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it sits, blinks slowly, and chirps.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "one paw, very fast.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the winter coat.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "all of the coat.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Mainecoon",
    "premise": "A cat the size of a small dog, with a ruff, a square chin and snowshoes. It says 'prrp'. It means dinner. It is always dinner.",
    "role": "predator",
    "symmetry": N,
    "lead": 20.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Felis catus (Maine Coon)", "kept": ["a square muzzle", "tufted ears", "a vast ragged ruff and a shaggy coat"],
              "changed": ["the heart on its brow", "one cat made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 70.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 9.0, "speed_ease": 0.45, "feel": "Sit. Blink. Prrp."},
}
