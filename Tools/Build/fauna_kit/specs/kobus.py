"""The Kobus: somebody has painted a ring on its seat, and will not say who.

THE REAL ANIMAL (Kobus ellipsiprymnus, the waterbuck): a heavy shaggy antelope that is never far from water and runs into it when chased. Its coat is oily and smells of turpentine, and lions
would rather eat something else. The white ring behind is said to come from sitting on a freshly painted lavatory.

THE HYPERSEA'S: N = 2, one waterbuck from in front: two very long ringed horns sweeping out and up, a dark shaggy head and neck, a white streak over each eye, a
white muzzle round a dark nose, white-lined round ears, a broad white collar under the chin like a bib, and dark legs with a white band above
each hoof.

PRISMS: 2 on each side of the collar (4) + 3 on each flank (6) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): it walks into the water, and stays there.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 108.0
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
    skull = rib(f"Mask{k}", None, [P(0.4, 2.8), P(6.4, 2.4), P(10.4, -2.0), P(10.4, -9.0), P(8.4, -17.0), P(8.0, -26.0)], (2.4, 2.0), 2.2, sway=BOB)
    limbs.append(skull)
    limbs.append(ring(f"Lamp{k}", skull, 7.0, -9.6, 1.3, a, (2.0, 2.0), step=0.7))
    brow = shape(f"Pad{k}", skull, [near(skull, P(8.6, -0.4)), P(6.6, -4.0), P(3.8, -9.0), P(3.0, -14.0), P(2.2, -9.0), P(4.4, -3.4)], (1.6, 1.3), 1.6, sway=BOB)
    limbs.append(brow)
    muz = rib(f"Dome{k}", None, [P(0.4, -2.8), P(0.8, -12.0), P(1.4, -18.6), P(5.6, -21.0), P(8.0, -26.0), P(7.4, -31.4), P(4.0, -34.6), P(0.5, -35.0)], (1.8, 1.5), 1.9, sway=BOB)
    limbs.append(muz)
    nos = rib(f"Nose{k}", f"Dome{k}", [near(muz, P(1.2, -17.6)), P(1.0, -20.6), P(4.6, -22.6), P(4.4, -26.4), P(1.0, -29.0), P(0.6, -33.6)], (1.3, 1.1), 1.9, sway=BOB)
    limbs.append(nos)
    membranes.append(K.web(muz, nos, 2, every=1.4))
    horn = shape(f"Horn{k}", skull, [near(skull, P(2.6, 2.8)), P(5.0, 9.0), P(10.4, 15.0), P(13.6, 20.6), P(12.6, 26.4), P(17.0, 21.0), P(15.6, 13.6), P(10.6, 6.6), near(skull, P(7.0, 2.0))], (1.9, 1.5), 1.9, sway=BOB)
    limbs.append(horn)
    ear = shape(f"Neck{k}", skull, [near(skull, P(9.6, -2.0)), P(15.0, -0.4), P(21.0, -2.0), P(22.4, -7.0), P(17.0, -9.4), near(skull, P(10.6, -7.0))], (1.8, 1.4), 1.8, sway=BOB)
    limbs.append(ear)
    side = rib(f"Side{k}", f"Mask{k}", [near(skull, P(9.4, -14.0)), P(15.0, -24.0), P(17.6, -36.0), P(24.0, -46.0), P(28.0, -57.0), P(26.0, -69.0), P(21.0, -76.0)], (2.4, 2.0), 2.4)
    limbs.append(side)
    bib = rib(f"Cheek{k}", f"Mask{k}", [near(skull, P(8.8, -16.0)), P(13.4, -24.0), P(15.0, -33.0), P(12.0, -42.0), P(6.0, -48.0), P(0.5, -50.0)], (1.9, 1.5), 1.9, sway=BOB)
    bib2 = rib(f"Rim{k}", f"Mask{k}", [near(skull, P(8.2, -22.0)), P(10.0, -29.0), P(8.6, -36.0), P(4.6, -40.0), P(0.5, -41.4)], (1.5, 1.2), 1.9, sway=BOB)
    limbs += [bib, bib2]
    membranes.append(K.web(bib, bib2, 2, every=1.5))
    leg = rib(f"Fore{k}", f"Side{k}", [near(side, P(21.6, -75.0)), P(20.0, -86.0), P(18.0, -97.0), P(18.0, -103.0)], (2.2, 1.8), 2.2)
    limbs.append(leg)
    legi = rib(f"HornB{k}", f"Side{k}", [near(side, P(22.0, -74.6)), P(13.0, -80.0), P(12.0, -90.0), P(11.4, -103.0)], (2.0, 1.6), 2.2)
    limbs.append(legi)
    sock = shape(f"Lock{k}", leg, [near(leg, P(18.0, -101.0)), P(18.6, -106.0), P(15.0, -107.0), P(11.4, -106.0), P(11.6, -101.6), P(15.0, -100.6)], (1.6, 1.3), 1.6)
    limbs.append(sock)
    prisms += K.plates(bib, (0.34, 0.62), (0.5, 1.5, 2.8)) + K.plates(side, (0.42, 0.58, 0.74), (0.6, 1.8, 3.2)) + K.plates(leg, (0.50,), (0.5, 1.5, 2.8))
for k in range(N):
    for part in (f"Pad{k}", f"Horn{k}", f"Neck{k}", f"Lock{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}", "Neck{k}"]

K.stout_all(["Side#", "Mask#", "Fore#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it walks into the water, and stays there.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "both horns, level.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it stands to the chest and waits.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "bib out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Kobus",
    "premise": "A shaggy antelope with a white bib, dressed for dinner. It smells of turpentine, so it dines alone.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 27.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Kobus ellipsiprymnus (waterbuck)", "kept": ["long sweeping horns", "a white bib", "a white streak over each eye"],
              "changed": ["the heart on its brow", "one antelope made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 66.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 0.5, "feel": "Heavy, wet, and not worried."},
}
