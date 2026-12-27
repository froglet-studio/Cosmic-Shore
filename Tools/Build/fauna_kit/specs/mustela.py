"""The Mustela: the dance.

THE REAL ANIMAL (Mustela erminea): the stoat, called ermine in its white winter coat, when only the tip of the tail stays
black. It is as long as a hand and a half and as thick as a wrist. Sometimes it dances: it twists and leaps and turns over
itself for minutes on end, for no reason anybody has proved, and rabbits stop eating to watch.

THE HYPERSEA'S: N = 2, a stoat to each side, side on, reared up nose to nose, the long body bent like an S from the small
flat head to the haunch, the short paws out, the tail up behind with its tip.

PRISMS: 5 down each back (10) + 1 on each haunch (2) + 1 sting = 13.
MOTION (science): a sway; a sway the other way; a flick of the tip.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 92.0
LEAN = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.6, "pow": 1.0}
FLICK = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.5, "pow": 1.8}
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
    back = rib(f"Upper{k}", None, [P(0.3, 0.6), P(3.4, 1.2), P(8.0, 3.6), P(14.0, 5.4), P(20.0, 3.0), P(23.0, -5.0), P(23.0, -16.0), P(24.0, -28.0), P(30.0, -40.0), P(40.0, -52.0), P(47.0, -64.0), P(46.0, -75.0), P(40.0, -81.0)], (1.9, 1.5), 3.0)
    belly = rib(f"Lower{k}", None, [P(0.3, -0.6), P(3.4, -2.2), P(8.0, -4.0), P(12.6, -6.0), P(13.0, -14.0), P(12.0, -25.0), P(14.0, -37.0), P(20.0, -49.0), P(27.0, -60.0), P(29.0, -70.0), P(30.0, -78.0)], (1.9, 1.5), 3.0)
    limbs += [back, belly]
    membranes.append(K.web(back, belly, 3, every=2.8))
    limbs.append(shape(f"Ear{k}", back, [P(15.0, 5.0), P(15.6, 9.4), P(19.0, 9.6), P(21.0, 6.0), P(19.6, 2.6)], (1.5, 1.3), 1.8))
    limbs.append(ring(f"Lamp{k}", back, 9.6, 1.2, 1.2, a, (1.4, 1.4)))
    limbs.append(rib(f"Smile{k}", f"Lower{k}", [near(belly, P(4.0, -2.2)), P(7.0, -1.4), P(10.0, -2.0)], (1.4, 1.1), 1.8))
    # the white front, a line from the chin to between the legs: the colour change every stoat has
    limbs.append(rib(f"Bib{k}", f"Lower{k}", [near(belly, P(11.0, -5.0)), P(16.6, -7.0), P(17.0, -16.0), P(16.4, -26.0), P(19.0, -37.0), P(26.0, -49.0), P(33.0, -60.0), P(34.0, -70.0)], (1.5, 1.2), 3.0))
    limbs.append(shape(f"Reach{k}_0", belly, [P(14.0, -20.0), P(8.0, -22.0), P(2.6, -20.0), P(2.0, -23.0), P(8.0, -26.0), P(14.0, -28.0)], (1.5, 1.3), 2.2))
    K.splay(limbs[-1], a, 4.0)
    limbs.append(shape(f"Reach{k}_1", belly, [P(13.0, -26.0), P(8.0, -31.0), P(5.0, -36.0), P(7.0, -39.0), P(11.0, -36.0), P(15.0, -33.0)], (1.5, 1.3), 2.2))
    K.splay(limbs[-1], a, -4.0)
    limbs.append(shape(f"Stride{k}", back, [P(43.0, -58.0), P(32.0, -58.0), P(27.0, -66.0), P(29.0, -74.0), P(24.0, -79.0), P(15.0, -81.0), P(15.0, -84.0), P(38.0, -84.0), P(46.0, -76.0), P(48.0, -66.0)], (1.7, 1.4), 2.8))
    K.splay(limbs[-1], a, 5.0)
    # the tail, thin, and its tip, thick
    up = rib(f"Tail{k}", f"Upper{k}", [near(back, P(46.0, -72.0)), P(56.0, -77.0), P(66.0, -74.0), P(72.0, -64.0), P(74.0, -54.0)], (1.7, 1.3), 2.8, sway=FLICK)
    dn = rib(f"TailIn{k}", f"Upper{k}", [near(back, P(44.0, -77.0)), P(56.0, -82.0), P(69.0, -78.0), P(76.0, -66.0), P(77.0, -54.0)], (1.7, 1.3), 2.8, sway=FLICK)
    limbs += [up, dn]
    membranes.append(K.web(up, dn, 2, every=3.0))
    limbs.append(shape(f"Tuft{k}", up, [P(73.6, -58.0), P(72.4, -50.0), P(71.6, -42.0), P(72.0, -34.0), P(75.0, -39.0), P(77.6, -48.0), P(77.6, -58.0)], (1.7, 1.4), 2.6))
    prisms += K.plates(back, (0.34, 0.45, 0.56, 0.67, 0.78), (0.6, 2.0, 4.0)) + K.plates(K.find(limbs, f"Stride{k}"), (0.88,), (0.6, 2.0, 4.0))
for k in range(N):
    for part in (f"Lamp{k}", f"Ear{k}", f"Reach{k}_0", f"Reach{k}_1", f"Stride{k}", f"Tuft{k}"):
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebUpper{k}Lower{k}"], 0.8)
    K.round_out(membranes, [f"WebLamp{k}Lamp{k}In", f"WebEar{k}Ear{k}In"], 0)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Smile{k}", "Ear{k}", "Bib{k}"]
FORMS = {
    "Time": K.form(limbs, N, "for minutes on end.", grow=[("stream", "Tail{k}", 0.70, (0.8, 0.0, 0.6), 18.0)]),
    "Charge": K.form(limbs, N, "ten times its size, and it wins.", grow=[("blade", "Upper{k}", 0.50, (0.9, 0.3, 0.5), 11.0)], thorns=["Tail{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "as thick as a wrist.", grow=[("prop", "Upper{k}", 0.80, (0.8, 0.0, -0.6), 6.0)]),
    "Space": K.form(limbs, N, "down any hole there is.", grow=[("thread", "Upper{k}", 0.60, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Mustela",
    "premise": "Two long thin hunters, reared up nose to nose and swaying, each with a thick tip to its tail. It is for dancing until the others stop eating to watch.",
    "role": "predator",
    "symmetry": N,
    "lead": 11.6,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Mustela erminea (stoat)", "kept": ["a body like a letter S", "a small flat head", "a dark tip to the tail"],
              "changed": ["a pair whose noses meet at the heart"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 44.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 2.6, "feel": "Never in a straight line."},
}
