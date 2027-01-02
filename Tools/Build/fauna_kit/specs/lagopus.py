"""The Lagopus: warm.

THE REAL ANIMAL (Vulpes lagopus, the Arctic fox): it does not begin to shiver until about seventy degrees below zero. It has fur on the
soles of its feet and small round ears that lose little heat, and it sleeps with its tail over its nose. One young female walked
from Svalbard to Canada, over the ice, in seventy-six days.

THE HYPERSEA'S: N = 2, one fox from in front, sitting: a broad round white head, two short round ears, two dark eyes and a small dark nose at
the end of a short muzzle, thick white cheeks, a deep white chest, and an enormous tail brought round over its feet.

PRISMS: 2 on each cheek (4) + 3 down each side (6) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): it listens, then jumps straight up.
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
    head = rib(f"Pad{k}", None, [P(0.4, 2.0), P(8.0, 1.8), P(16.0, -1.0), P(22.0, -7.0), P(27.0, -14.0), P(24.0, -16.0), P(27.0, -22.0), P(22.0, -23.0), P(22.0, -28.0), P(15.0, -28.0), P(9.0, -32.0), P(0.5, -34.6)], (2.0, 1.7), 2.4, sway=BOB)
    face = rib(f"Mask{k}", None, [P(0.4, -2.0), P(0.8, -9.0), P(0.9, -12.4), P(5.6, -12.8), P(7.4, -10.0), P(10.6, -9.4), P(12.8, -12.0), P(11.0, -15.6), P(7.6, -16.0), P(5.6, -13.9), P(0.9, -13.8), P(0.8, -18.0), P(0.9, -24.6), P(3.4, -25.0), P(3.0, -27.6), P(1.4, -28.8), P(0.9, -30.0), P(0.5, -34.0)], (1.6, 1.3), 2.2, sway=BOB)
    limbs += [head, face]
    membranes.append(K.web(head, face, 2, every=2.0))
    ear = shape(f"Horn{k}", head, [near(head, P(12.4, 0.4)), P(14.6, 6.4), P(18.4, 9.0), P(22.4, 6.6), P(24.4, 1.0), P(23.6, -4.0), near(head, P(20.6, -5.4))], (2.0, 1.6), 2.0, sway=BOB)
    limbs.append(ear)
    limbs.append(ring(f"Lamp{k}", face, 9.6, -12.6, 1.6, a, (2.2, 2.2), step=0.8))
    side = rib(f"Side{k}", core["name"], [P(0.5, -39.6), P(9.0, -36.6), P(17.0, -34.0), P(22.0, -40.0), P(27.0, -48.0), P(30.0, -56.0), P(30.0, -64.0), P(26.0, -70.0)], (2.0, 1.7), 2.6)
    inn = rib(f"Rim{k}", core["name"], [P(0.5, -39.6), P(0.8, -46.0), P(0.8, -53.0), P(0.8, -61.0), P(2.0, -66.0), P(8.0, -69.0), P(16.0, -71.6), P(24.0, -71.4)], (1.6, 1.3), 2.6)
    limbs += [side, inn]
    membranes.append(K.web(side, inn, 2, every=2.0))
    out = [P(0.5, -69.0), P(8.0, -72.4), P(18.0, -75.6), P(27.0, -74.0), P(33.4, -66.0), P(34.4, -56.0), P(38.0, -49.0)]
    low = [P(0.5, -88.0), P(7.0, -91.4), P(13.0, -89.0), P(20.0, -91.0), P(26.0, -87.6), P(34.0, -87.0), P(37.6, -80.6), P(44.0, -76.0), P(43.6, -68.0), P(47.0, -60.0), P(43.4, -54.0), P(39.0, -49.6)]
    top = rib(f"Fan{k}", core["name"], out, (1.8, 1.5), 2.6, sway=SWING)
    hem = rib(f"Fore{k}", core["name"], low, (1.8, 1.5), 2.6, sway=SWING)
    limbs += [top, hem]
    membranes.append(K.web(top, hem, 2, every=2.0))
    prisms += K.plates(head, (0.34, 0.54), (0.6, 1.6, 3.0)) + K.plates(side, (0.46, 0.62, 0.78), (0.6, 1.8, 3.4)) + K.plates(hem, (0.70,), (0.6, 1.6, 3.0))
for k in range(N):
    for part in (f"Horn{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it listens, then jumps straight up.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a yap in the dark.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it curls up small.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "every hair on end.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Lagopus",
    "premise": "A round white fox with short ears, sitting on its own tail. It is perfectly warm. It has noticed that you are not.",
    "role": "predator",
    "symmetry": N,
    "lead": 16.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Vulpes lagopus (Arctic fox)", "kept": ["a broad white head with short round ears", "small dark eyes and nose", "a huge tail over its feet"],
              "changed": ["the heart on its brow", "one fox made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 74.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 9.0, "speed_ease": 0.4, "feel": "Light quick trot, sudden stop, straight up and nose down."},
}
