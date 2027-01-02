"""The Nyala: it was never there, and it had stripes.

THE REAL ANIMAL (Tragelaphus angasii, the nyala): an antelope of thick river bush. The bull is dark and shaggy, with a fringe from chin to belly, white stripes down his sides, and a white crest that he raises along his
whole back when he meets another bull. Then both walk past each other very slowly, sideways, and usually that is all.

THE HYPERSEA'S: N = 2, one bull from in front: two long horns bowed out like a lyre with pale tips, wide leaf ears, a white chevron between the eyes, white spots on the cheeks, a white muzzle, a long
shaggy fringe down the throat, and fine white stripes down each dark side.

PRISMS: 4 on each side of the body (8) + 2 on each leg (4) + 1 sting = 13.
MOTION (science): it walks past you, sideways, very slowly.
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.6), P(6.0, 0.0), P(10.0, -4.0), P(10.4, -11.0), P(7.6, -19.0), P(6.0, -26.0), P(6.4, -31.0), P(4.0, -35.0), P(0.5, -36.0)], (2.0, 1.7), 1.9, sway=BOB)
    limbs.append(head)
    horn = shape(f"Horn{k}", head, [near(head, P(3.0, 0.4)), P(6.6, 6.0), P(12.6, 11.0), P(14.0, 16.0), P(10.8, 22.0), P(11.6, 23.8), P(17.6, 17.0), P(16.6, 9.0), P(10.6, 3.0), near(head, P(6.6, -0.6))], (1.9, 1.6), 1.9, sway=BOB)
    limbs.append(horn)
    ear = shape(f"HornB{k}", head, [near(head, P(9.4, -3.4)), P(16.0, -0.6), P(24.6, -2.6), P(29.0, -8.0), P(22.6, -9.6), P(15.0, -8.6), near(head, P(10.2, -7.0))], (1.8, 1.5), 1.8, sway=BOB)
    limbs.append(ear)
    chev = shape(f"Mask{k}", core, [P(0.5, -11.0), P(3.4, -9.6), P(7.0, -7.0), P(7.4, -9.0), P(4.0, -12.4), P(0.5, -14.4)], (1.4, 1.1), 1.3, sway=BOB)
    limbs.append(chev)
    limbs.append(ring(f"Lamp{k}", head, 7.6, -11.6, 1.3, a, (1.7, 1.7), step=0.6))
    muz = shape(f"Nose{k}", core, [P(0.5, -29.6), P(4.6, -29.0), P(5.4, -32.0), P(3.4, -34.6), P(0.5, -35.4)], (1.4, 1.1), 1.3, sway=BOB)
    limbs.append(muz)
    limbs.append(shape(f"Cheek{k}", head, [near(head, P(7.0, -20.0)), P(5.0, -18.6), P(3.6, -20.6), P(5.0, -23.0)], (1.4, 1.1), 1.2, sway=BOB))
    fringe = shape(f"Dome{k}", core, [P(0.5, -39.0), P(5.0, -39.0), P(8.4, -46.0), P(7.0, -50.0), P(9.4, -56.0), P(6.4, -61.0), P(7.0, -67.0), P(3.4, -71.0), P(0.5, -74.0)], (1.7, 1.4), 1.8)
    limbs.append(fringe)
    side = rib(f"Side{k}", f"Pad{k}", [near(head, P(7.0, -30.0)), P(14.0, -36.0), P(21.0, -43.0), P(24.0, -54.0), P(23.0, -66.0), P(17.0, -75.0), P(8.0, -78.6)], (2.2, 1.8), 2.2)
    limbs.append(side)
    for j, (z, u) in enumerate(((-45.0, 20.6), (-52.0, 22.0), (-59.0, 22.4), (-66.0, 21.0))):
        limbs.append(shape(f"Lock{j}{k}", side, [near(side, P(u + 1.4, z)), P(17.4, z - 1.6), P(12.6, z - 5.0), P(17.4, z - 3.8)], (1.4, 1.1), 1.4))
    leg = shape(f"Fore{k}", side, [near(side, P(9.0, -78.0)), P(9.4, -87.0), P(8.4, -96.0), P(13.0, -96.0), P(13.6, -87.0), near(side, P(15.0, -76.6))], (1.7, 1.4), 1.9)
    limbs.append(leg)
    prisms += K.plates(side, (0.40, 0.52, 0.64, 0.76), (0.5, 1.5, 2.8)) + K.plates(leg, (0.26, 0.66), (0.5, 1.4, 2.6))
for k in range(N):
    for part in [f"Horn{k}", f"HornB{k}", f"Mask{k}", f"Nose{k}", f"Cheek{k}", f"Dome{k}", f"Fore{k}"] + [f"Lock{j}{k}" for j in range(4)]:
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}"]

K.stout_all(["Side#", "Pad#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it walks past you, sideways, very slowly.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "one step nearer.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "more fringe.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the crest goes up.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Nyala",
    "premise": "A dark shaggy antelope with a fringe down its front and white stripes down its sides. When it is angry it walks past you very slowly. It is very angry.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 25.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Tragelaphus angasii (nyala bull)", "kept": ["long horns bowed like a lyre", "a shaggy fringe down the throat", "a white chevron between the eyes and stripes down the sides"],
              "changed": ["the heart on its brow", "one antelope made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 60.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 8.0, "speed_ease": 0.45, "feel": "Slow. Slower. Sideways."},
}
