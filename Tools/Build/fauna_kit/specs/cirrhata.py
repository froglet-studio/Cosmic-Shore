"""The Cirrhata: eyebrows to the shoulders.

THE REAL ANIMAL (Fratercula cirrhata, the tufted puffin): all black but for its face. In spring it grows a white mask, a big orange beak and two long golden plumes, and in autumn it drops all three, beak plates and
all. It carries up to twenty little fish home at once, crosswise, and digs a burrow as long as a person.

THE HYPERSEA'S: N = 2, one puffin from in front: a dark crown, a white mask with a small ringed eye on each side, a huge deep bright beak with dark
grooves, long pale plumes sweeping back from the eyes and curling down past the neck, a round all-dark body with folded wings, and two
bright webbed feet.

PRISMS: 2 on each plume (4) + 3 on each wing (6) + 1 on each flank (2) + 1 sting = 13.
MOTION (science): it whirrs, and lands badly.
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
    head = rib(f"Pad{k}", None, [P(0.4, 2.8), P(8.0, 2.4), P(14.6, -1.6), P(18.0, -8.0), P(18.4, -16.0), P(18.0, -24.0)], (2.6, 2.2), 2.0, sway=BOB)
    limbs.append(head)
    mask = rib(f"Mask{k}", core["name"], [P(0.5, -3.0), P(5.6, -3.4), P(12.0, -4.0), P(15.6, -8.0), P(15.4, -15.0), P(12.6, -21.0), P(8.6, -25.0)], (1.7, 1.4), 1.9, sway=BOB)
    gap = rib(f"Dome{k}", core["name"], [P(0.5, -3.2), P(3.0, -5.4), P(6.4, -8.4), P(9.0, -7.0), P(12.0, -9.0), P(9.0, -11.6), P(8.8, -17.0), P(8.0, -23.6)], (1.3, 1.1), 1.9, sway=BOB)
    limbs += [mask, gap]
    membranes.append(K.web(mask, gap, 2, every=1.2))
    limbs.append(ring(f"Lamp{k}", gap, 10.0, -9.2, 1.0, a, (1.7, 1.7), step=0.5))
    plate = shape(f"Nose{k}", core, [P(0.4, -7.4), P(3.0, -9.4), P(5.6, -13.0), P(6.4, -18.0), P(0.4, -17.0)], (1.6, 1.3), 1.6, sway=BOB)
    tip = shape(f"Cheek{k}", core, [P(0.4, -19.4), P(6.4, -20.4), P(5.8, -26.0), P(3.0, -31.0), P(0.4, -33.0)], (1.6, 1.3), 1.6, sway=BOB)
    limbs += [plate, tip]
    plume = shape(f"Horn{k}", head, [near(head, P(15.0, -2.0)), P(21.0, -2.6), P(27.0, -7.0), P(31.0, -15.0), P(32.0, -25.0), P(29.0, -34.0), P(23.6, -37.0), P(27.0, -30.0), P(27.0, -21.0), P(23.6, -13.0), near(head, P(18.2, -9.6))], (1.8, 1.4), 2.0, sway=BOB)
    limbs.append(plume)
    wing = rib(f"Side{k}", f"Pad{k}", [near(head, P(18.0, -22.0)), P(24.6, -34.0), P(29.0, -46.0), P(28.0, -58.0), P(22.0, -69.0), P(14.0, -76.0)], (2.6, 2.2), 2.4)
    limbs.append(wing)
    belly = rib(f"Lock{k}", f"Side{k}", [near(wing, P(25.6, -36.0)), P(20.0, -44.0), P(18.6, -56.0), P(15.0, -66.0), P(7.0, -71.0), P(0.5, -72.0)], (2.4, 2.0), 2.4)
    limbs.append(belly)
    foot = shape(f"Fore{k}", core, [P(2.6, -72.0), P(8.0, -71.6), P(11.0, -76.0), P(18.6, -82.0), P(12.0, -82.6), P(9.0, -87.0), P(6.4, -82.6), P(1.6, -83.6), P(5.0, -77.0)], (1.6, 1.3), 1.7)
    limbs.append(foot)
    prisms += K.plates(plume, (0.24, 0.40), (0.5, 1.4, 2.6)) + K.plates(wing, (0.36, 0.56, 0.76), (0.6, 1.8, 3.2)) + K.plates(belly, (0.40,), (0.5, 1.5, 2.8))
for k in range(N):
    for part in (f"Horn{k}", f"Nose{k}", f"Cheek{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}", "Nose{k}"]

K.stout_all(["Side#", "Pad#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it whirrs, and lands badly.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a beakful, crosswise.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it stands at the door of its hole.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "plumes up.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Cirrhata",
    "premise": "A black bird with a white mask, an orange beak and eyebrows down to its shoulders. In winter it puts all of it away in a drawer.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Fratercula cirrhata (tufted puffin)", "kept": ["long pale plumes from the eyes", "a huge grooved beak", "a white mask on an all-dark body"],
              "changed": ["the heart on its crown", "one puffin made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 66.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 8.0, "speed_ease": 0.3, "feel": "A blur of wings, and a bump."},
}
