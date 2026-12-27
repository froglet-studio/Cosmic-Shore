"""The Thalarctos: two white bears, waiting for the ice.

THE REAL ANIMAL (Ursus maritimus, once Thalarctos): the polar bear. In autumn the males gather on the shore with nothing to
eat until the sea freezes, and stand up, and wrestle. Nobody is hurt. In spring they will meet again over a female and it
will be quite different, and each will know how much the other weighs.

THE HYPERSEA'S: N = 2, a bear to each side, side on, reared up, long necks crossing at the heart and forepaws on each
other's shoulders, on one floe with the cold water under it.

PRISMS: 4 down each back (8) + 1 on each thigh (2) + 1 under the floe to each side (2) + 1 sting = 13.
MOTION (science): they lean; they lean back; they breathe out.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 92.0
LEAN = {"dir": [1, 0, 0], "amp": 2.6, "waves": 0.2, "pow": 1.2}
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
    back = rib(f"Upper{k}", None, [P(0.3, 0.6), P(3.0, 0.4), P(4.2, 2.8), P(9.6, 3.4), P(13.0, 7.4), P(20.0, 8.0), P(25.0, 4.0), P(28.0, -4.0), P(36.0, -17.0), P(43.0, -33.0), P(48.0, -49.0), P(46.0, -62.0)], (2.0, 1.6), 3.4)
    belly = rib(f"Lower{k}", None, [P(0.4, -0.6), P(3.0, -0.4), P(4.6, -4.2), P(10.0, -6.0), P(16.0, -7.6), P(18.0, -13.0), P(16.0, -23.0), P(17.0, -37.0), P(22.0, -51.0), P(32.0, -61.0), P(46.0, -62.0)], (1.9, 1.5), 3.4)
    limbs += [back, belly]
    membranes.append(K.web(back, belly, 3, every=2.8))
    limbs.append(shape(f"Ear{k}", back, [P(18.6, 7.6), P(19.6, 11.0), P(23.0, 10.4), P(23.4, 5.6)], (1.5, 1.4), 1.8))
    limbs.append(ring(f"Lamp{k}", back, 12.0, 1.8, 1.3, a, (1.4, 1.4)))
    limbs.append(rib(f"Smile{k}", f"Lower{k}", [near(belly, P(4.6, -3.0)), P(7.0, -2.4), P(11.0, -3.2)], (1.5, 1.2), 1.8))
    limbs.append(shape(f"Reach{k}_0", belly, [P(17.0, -21.0), P(9.0, -21.0), P(1.0, -17.0), P(-8.0, -15.0), P(-15.0, -17.0), P(-14.0, -22.0), P(-7.0, -22.6), P(1.0, -26.0), P(9.0, -31.0), P(17.0, -32.0)], (1.7, 1.4), 2.8))          # a paw on the other's shoulder
    K.splay(limbs[-1], a, 7.0)
    limbs.append(shape(f"Reach{k}_1", belly, [P(18.0, -31.0), P(11.0, -36.0), P(6.0, -43.0), P(2.6, -49.0), P(3.4, -55.0), P(10.0, -55.0), P(17.0, -48.0), P(24.0, -42.0)], (1.6, 1.3), 2.8))
    K.splay(limbs[-1], a, -7.0)
    limbs.append(shape(f"Stride{k}_0", belly, [P(30.0, -44.0), P(24.0, -55.0), P(24.0, -66.0), P(27.0, -73.0), P(17.0, -78.0), P(17.0, -81.0), P(38.0, -81.0), P(38.0, -70.0), P(43.0, -59.0), P(42.0, -47.0)], (1.8, 1.5), 3.4))
    K.splay(limbs[-1], a, 6.0)
    limbs.append(shape(f"Stride{k}_1", belly, [P(38.0, -46.0), P(36.0, -60.0), P(40.0, -73.0), P(33.0, -78.6), P(33.0, -81.0), P(52.0, -81.0), P(52.0, -72.0), P(52.0, -60.0), P(48.0, -46.0)], (1.8, 1.5), 3.4))
    K.splay(limbs[-1], a, -6.0)
    top = rib(f"Floe{k}", "Core", [near(core, P(0.0, -81.0)), P(18.0, -81.6), P(38.0, -81.0), P(58.0, -82.0), P(70.0, -81.0)], (1.9, 1.6), 4.0)
    low = rib(f"FloeIn{k}", "Core", [near(core, P(0.0, -89.6)), P(12.0, -93.0), P(24.0, -89.0), P(36.0, -94.0), P(50.0, -88.0), P(60.0, -90.0), P(70.0, -81.0)], (1.8, 1.5), 4.0)
    limbs += [top, low]
    membranes.append(K.web(top, low, 3, every=3.6))
    prisms += K.plates(back, (0.50, 0.62, 0.74, 0.88), (0.6, 2.0, 4.4)) + K.plates(K.find(limbs, f"Stride{k}_1"), (0.62,), (0.6, 2.0, 4.4)) + K.plates(low, (0.60,), (0.6, 2.0, 4.6))
for k in range(N):
    for part in (f"Lamp{k}", f"Ear{k}", f"Reach{k}_0", f"Reach{k}_1", f"Stride{k}_0", f"Stride{k}_1"):
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebUpper{k}Lower{k}"], 0.75)
    K.round_out(membranes, [f"WebLamp{k}Lamp{k}In", f"WebEar{k}Ear{k}In"], 0)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Ear{k}", "Smile{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the ice comes later every year.", grow=[("stream", "Upper{k}", 0.96, (0.8, 0.0, -0.4), 20.0)]),
    "Charge": K.form(limbs, N, "a slap that could break a seal.", grow=[("blade", "Upper{k}", 0.62, (0.6, 0.3, 1.0), 13.0)], thorns=["Floe{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "half a ton, leaning.", grow=[("prop", "FloeIn{k}", 0.50, (0.2, 0.0, -1.0), 7.0)]),
    "Space": K.form(limbs, N, "white to the edge of the world.", grow=[("thread", "Floe{k}", 0.92, (1.0, 0.0, 0.3), 28.0)]),
}


SPEC = {
    "species": "Thalarctos",
    "premise": "Two white bears reared up on one piece of ice, leaning on each other. Nobody will be hurt today. It is for finding out how strong you are.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ursus maritimus (polar bear)", "kept": ["a long neck and a small ear", "reared up to wrestle", "one floe under both"],
              "changed": ["a pair whose muzzles cross at the heart"], "vessel": "Rhino"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Heavy, and enjoying it."},
}
