"""The Shiba: no.

THE REAL ANIMAL (Canis familiaris, the Shiba Inu): the smallest and oldest dog of Japan, for flushing birds out of brushwood. After
the war and an outbreak of distemper there were very few left, and all of today's come from three lines. It washes itself like a cat.
When it does not want something done to it, it makes a noise that owners call the Shiba scream. One of them became a coin.

THE HYPERSEA'S: N = 2, one dog from in front, all in its pale marks: two small thick triangles of ears, two pale spots for eyebrows,
pale cheeks that run down into a pale muzzle with a small closed smile, and a pale chest between dark shoulders, sitting down.

PRISMS: 1 on each ear (2) + 4 down each side (8) + 1 on each paw (2) + 1 sting = 13.
MOTION (science): it looks at you sideways.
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
    crown = rib(f"Pad{k}", None, [P(0.3, 1.8), P(8.0, 1.4), P(15.0, -1.6), P(20.0, -8.0), P(23.0, -16.0)], (2.0, 1.7), 2.4, sway=BOB)
    under = rib(f"Mask{k}", None, [P(0.4, -1.0), P(7.4, -1.4), P(13.6, -4.0), P(18.0, -9.6), P(20.4, -16.0)], (1.6, 1.3), 2.4, sway=BOB)
    limbs += [crown, under]
    membranes.append(K.web(crown, under, 2, every=2.4))
    ear = shape(f"Horn{k}", crown, [near(crown, P(8.6, 1.2)), P(11.0, 8.6), P(16.4, 14.0), P(20.6, 7.0), P(21.6, -2.0), near(crown, P(18.8, -6.4))], (2.0, 1.6), 2.4, sway=BOB)
    limbs.append(ear)
    brow = shape(f"Bead{k}", under, [near(under, P(12.4, -3.4)), P(12.0, -7.4), P(8.6, -8.4), P(5.4, -6.4), P(6.0, -3.4), near(under, P(8.0, -1.6))], (2.0, 1.6), 1.6, sway=BOB)
    limbs.append(brow)
    cheek = shape(f"Cheek{k}", crown, [near(crown, P(22.8, -15.6)), P(25.0, -22.0), P(22.0, -31.0), P(15.0, -37.0), P(8.0, -40.0), P(0.8, -40.6), P(0.8, -35.0), P(6.0, -33.4), P(9.6, -30.0), P(9.0, -24.6), P(14.0, -20.6), near(under, P(20.2, -15.4))], (2.0, 1.6), 2.4, sway=BOB)
    limbs.append(cheek)
    lid = shape(f"Lid{k}", cheek, [near(cheek, P(16.6, -18.6)), P(14.6, -13.4), P(10.0, -11.4), P(6.6, -14.0), P(9.4, -16.6), near(cheek, P(13.0, -21.6))], (2.0, 1.6), 1.6, sway=BOB)
    limbs.append(lid)
    limbs.append(ring(f"Lamp{k}", lid, 11.0, -14.2, 1.5, a, (1.8, 1.8), step=0.8))
    muzzle = shape(f"Dome{k}", core, [P(0.4, -19.0), P(3.6, -20.4), P(6.4, -25.0), P(7.0, -29.0), P(3.6, -31.6), P(0.4, -30.4)], (2.2, 1.8), 1.8, sway=BOB)
    limbs.append(muzzle)
    limbs.append(ring(f"LampNose{k}", muzzle, 1.9, -23.4, 1.1, a, (1.6, 1.6), step=0.7))
    out = rib(f"Side{k}", core["name"], [P(0.5, -43.6), P(12.0, -42.6), P(20.0, -46.0), P(24.0, -56.0), P(27.0, -68.0), P(32.0, -78.0), P(31.0, -88.0), P(18.0, -92.0)], (2.0, 1.7), 2.8)
    inn = rib(f"Rim{k}", core["name"], [P(0.5, -46.6), P(10.6, -46.0), P(17.0, -49.0), P(20.6, -57.0), P(23.0, -69.0), P(27.0, -78.0), P(26.6, -85.0), P(17.0, -88.0)], (1.6, 1.3), 2.8)
    limbs += [out, inn]
    membranes.append(K.web(out, inn, 2, every=2.6))
    chest = shape(f"Neck{k}", core, [P(0.5, -49.0), P(6.0, -48.8), P(12.0, -52.0), P(13.0, -60.0), P(9.0, -69.0), P(0.5, -75.0)], (2.0, 1.6), 2.6)
    limbs.append(chest)
    paw = shape(f"Fore{k}", core, [P(4.0, -72.0), P(11.0, -70.0), P(13.0, -80.0), P(16.0, -89.0), P(13.0, -93.0), P(5.0, -93.0), P(3.0, -88.0), P(5.0, -80.0)], (2.0, 1.6), 2.4)
    limbs.append(paw)
    prisms += K.plates(cheek, (0.10, 0.20), (0.6, 1.6, 3.2)) + K.plates(out, (0.40, 0.56, 0.72), (0.6, 1.8, 3.6)) + K.plates(paw, (0.36,), (0.6, 1.6, 3.2))
for k in range(N):
    for part in (f"Horn{k}", f"Bead{k}", f"Cheek{k}", f"Lid{k}", f"Dome{k}", f"Neck{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Bead{k}", "Lid{k}", "Dome{k}", "LampNose{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it looks at you sideways.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "the scream.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it will not be moved.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a wider look.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Shiba",
    "premise": "A small neat dog with pale cheeks and firm opinions. It heard you call. It is thinking about whether that was meant for it.",
    "role": "predator",
    "symmetry": N,
    "lead": 15.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Canis familiaris (Shiba Inu)", "kept": ["pale cheeks and eyebrows", "small thick ears", "a pale chest"],
              "changed": ["the heart on its brow", "one dog made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 60.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 0.6, "feel": "Trots where it was going anyway."},
}
