"""The Obscurus: a monkey in white spectacles.

THE REAL ANIMAL (Trachypithecus obscurus, the dusky leaf monkey of the Malay Peninsula): it eats leaves, up to two kilograms in a day, and
has a stomach in chambers, like a cow's, to deal with them. The grown ones are dark grey with a white ring round each eye and white
lips. Their babies are bright orange, and everybody in the troop wants to hold them.

THE HYPERSEA'S: N = 2, one monkey from in front, sitting: a round dark head with a pale wide-eyed ring round each eye, pale tufts over the
brow, white lips, dark arms, a pale belly, small feet, and a long tail hanging straight down, thicker at its end.

PRISMS: 2 on each side of the head (4) + 3 on each arm (6) + 1 on each foot (2) + 1 sting = 13.
MOTION (science): it looks, and goes on looking.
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
    crown = rib(f"Pad{k}", None, [P(0.3, 1.8), P(10.0, 0.6), P(18.0, -4.4), P(22.6, -13.0), P(22.4, -23.0), P(18.0, -31.0), P(11.0, -36.0), P(0.5, -38.0)], (2.0, 1.7), 2.4, sway=BOB)
    under = rib(f"Mask{k}", None, [P(0.4, -1.2), P(9.2, -2.0), P(16.0, -6.4), P(20.0, -14.0), P(19.8, -22.4), P(16.0, -29.0), P(9.8, -33.4), P(0.5, -35.0)], (1.6, 1.3), 2.4, sway=BOB)
    limbs += [crown, under]
    membranes.append(K.web(crown, under, 2, every=2.4))
    brow = shape(f"Bead{k}", under, [near(under, P(8.4, -2.0)), P(3.6, -3.4), P(2.6, -9.6), P(3.4, -13.0), P(6.6, -9.8), P(12.0, -9.4), P(17.0, -13.0), P(16.6, -8.4), near(under, P(12.6, -4.2))], (2.0, 1.6), 1.8, sway=BOB)
    limbs.append(brow)
    rim = shape(f"Dome{k}", brow, [near(brow, P(10.0, -9.4)), P(14.0, -12.6), P(15.8, -17.0), P(14.0, -21.4), P(9.6, -23.2), P(5.4, -21.4), P(3.6, -17.0), P(5.4, -12.6), near(brow, P(9.0, -9.4))], (2.0, 1.6), 1.7, sway=BOB)
    limbs.append(rim)
    limbs.append(ring(f"Lamp{k}", rim, 9.6, -17.0, 3.0, a, (2.6, 2.6), step=1.2))
    chin = shape(f"Cheek{k}", core, [P(0.4, -27.6), P(2.0, -27.0), P(2.6, -24.0), P(5.4, -25.4), P(7.4, -28.6), P(5.0, -31.8), P(0.4, -32.8)], (2.0, 1.6), 1.7, sway=BOB)
    limbs.append(chin)
    arm = rib(f"Side{k}", core["name"], [P(0.5, -40.4), P(10.0, -39.6), P(18.0, -43.0), P(24.0, -53.0), P(26.0, -65.0), P(23.0, -76.0), P(15.0, -81.0)], (2.0, 1.7), 2.8)
    lap = rib(f"Rim{k}", core["name"], [P(0.5, -43.2), P(9.4, -42.6), P(15.6, -46.0), P(20.4, -54.6), P(22.0, -65.0), P(19.6, -73.0), P(13.6, -77.0)], (1.6, 1.3), 2.8)
    limbs += [arm, lap]
    membranes.append(K.web(arm, lap, 2, every=2.6))
    belly = shape(f"Neck{k}", core, [P(0.5, -46.0), P(7.0, -47.0), P(12.0, -53.0), P(14.0, -63.0), P(11.0, -73.0), P(0.5, -77.0)], (2.0, 1.6), 2.6)
    limbs.append(belly)
    foot = shape(f"Fore{k}", core, [P(7.0, -79.4), P(12.0, -80.0), P(16.0, -83.0), P(17.0, -87.0), P(12.0, -88.6), P(7.0, -87.0)], (1.8, 1.5), 1.8)
    limbs.append(foot)
    tail = shape(f"Tail{k}", core, [P(0.5, -80.0), P(2.4, -83.0), P(3.4, -93.0), P(5.4, -101.0), P(3.6, -107.0), P(0.5, -108.6)], (1.8, 1.5), 2.4, sway=SWING)
    limbs.append(tail)
    prisms += K.plates(crown, (0.36, 0.60), (0.6, 1.6, 3.2)) + K.plates(arm, (0.40, 0.56, 0.72), (0.6, 1.8, 3.4)) + K.plates(foot, (0.50,), (0.5, 1.4, 2.6))
for k in range(N):
    for part in (f"Bead{k}", f"Dome{k}", f"Cheek{k}", f"Neck{k}", f"Fore{k}", f"Tail{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Bead{k}", "Dome{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it looks, and goes on looking.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "one sharp honk.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it holds on.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "eyes wider still.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Obscurus",
    "premise": "A quiet dark monkey with a white ring round each eye, as if it had just taken off its reading glasses. It has been chewing the same leaf since you arrived.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 16.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Trachypithecus obscurus (dusky leaf monkey)", "kept": ["a white ring round each eye", "white lips", "a long hanging tail"],
              "changed": ["the heart on its brow", "one monkey made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 60.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 8.0, "speed_ease": 0.4, "feel": "Long easy leaps, and a sit down after each one."},
}
