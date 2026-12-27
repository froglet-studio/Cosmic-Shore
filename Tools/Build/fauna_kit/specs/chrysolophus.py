"""The Chrysolophus: two gentlemen, comparing capes.

THE REAL ANIMAL (Chrysolophus pictus): the golden pheasant, from the mountains of middle China. The cock has a crest like
silk, a cape of barred feathers it can open across its face like a fan, so that only one eye looks over it, and a tail twice
as long as itself. It has the finest clothes of any bird in the forest and lives where it is too dark to see them.

THE HYPERSEA'S: N = 2, a cock to each side, side on, beak to beak at the heart: the crest laid back, the cape with its bars,
the breast, one leg up, and the tail going out and down in one long barred curve.

PRISMS: 4 down each tail (8) + 1 on each breast (2) + 1 on each cape (2) + 1 sting = 13.
MOTION (science): a bow; the tail follows, late.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 88.0
LEAN = {"dir": [1, 0, 0], "amp": 2.2, "waves": 0.2, "pow": 1.2}
TRAIL = {"dir": [0, 1, 0], "amp": 4.0, "waves": 0.4, "pow": 1.6}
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
    back = rib(f"Upper{k}", None, [P(0.3, 0.3), P(2.6, 0.2), P(4.0, 0.9), P(7.4, 1.6), P(9.0, 4.6), P(13.0, 6.2), P(18.0, 4.0), P(21.0, -2.0), P(24.0, -12.0), P(31.0, -21.0), P(40.0, -27.0), P(48.0, -32.0)], (1.9, 1.5), 3.0)
    belly = rib(f"Lower{k}", None, [P(0.3, -0.3), P(2.6, -0.4), P(4.0, -2.2), P(7.8, -1.6), P(10.6, -4.6), P(12.0, -10.0), P(9.0, -18.0), P(7.0, -28.0), P(11.0, -38.0), P(21.0, -44.0), P(34.0, -42.0), P(47.0, -37.0)], (1.9, 1.5), 3.0)
    limbs += [back, belly]
    membranes.append(K.web(back, belly, 3, every=3.2))
    limbs.append(ring(f"Lamp{k}", back, 11.4, 1.0, 1.2, a, (1.4, 1.4)))
    limbs.append(shape(f"Crest{k}", back, [P(8.4, 4.8), P(13.0, 9.6), P(21.0, 11.0), P(30.0, 7.0), P(35.0, 1.0), P(28.0, 2.0), P(22.0, 2.6), P(17.0, 4.6)], (1.5, 1.2), 2.4))          # silk, laid back
    # the cape: a fan from behind the eye over the neck, barred
    cape = shape(f"Cape{k}", back, [P(13.0, -3.0), P(20.0, 1.0), P(29.0, -4.0), P(35.0, -13.0), P(33.0, -21.0), P(26.0, -25.0), P(17.0, -23.0), P(12.0, -14.0)], (1.6, 1.3), 2.6)
    K.splay(cape, a, 5.0)
    limbs.append(cape)
    for j, (s0, s1) in enumerate(((0.10, 0.28), (0.46, 0.64), (0.82, 1.0))):
        for e, s in enumerate((s0, s1)):
            limbs.append(rib(f"Hem{k}_{j}_{e}", f"Cape{k}", [near(cape, P(12.0 + 3.0 * s, -5.0 - 17.0 * s)), P(16.0 + 7.0 * s, -3.6 - 16.0 * s), P(18.0 + 12.0 * s, -1.0 - 15.0 * s), P(20.0 + 14.6 * s, 0.6 - 14.0 * s)], (1.5, 1.2), 2.4))
            K.splay(limbs[-1], a, 6.0)
        membranes.append(K.web(f"Hem{k}_{j}_0", f"Hem{k}_{j}_1", 2, every=2.6))
    # the tail: twice as long as the bird
    up = rib(f"Train{k}", f"Upper{k}", [near(back, P(46.0, -31.0)), P(58.0, -32.0), P(72.0, -37.0), P(84.0, -47.0), P(93.0, -61.0), P(97.0, -86.0)], (1.8, 1.3), 3.4, sway=TRAIL)
    dn = rib(f"TrainIn{k}", f"Lower{k}", [near(belly, P(45.0, -37.0)), P(57.0, -39.0), P(70.0, -44.6), P(81.0, -54.0), P(90.0, -68.0), P(97.0, -86.0)], (1.8, 1.3), 3.4, sway=TRAIL)
    limbs += [up, dn]
    UP = [(46.0, -31.0), (58.0, -32.0), (72.0, -37.0), (84.0, -47.0), (93.0, -61.0), (97.0, -86.0)]
    DN = [(45.0, -37.0), (57.0, -39.0), (70.0, -44.6), (81.0, -54.0), (90.0, -68.0), (96.6, -85.0)]
    def on(line, s):
        x = s * (len(line) - 1); i = min(int(x), len(line) - 2); f = x - i
        return [line[i][n] + (line[i + 1][n] - line[i][n]) * f for n in (0, 1)]
    for j, (s0, s1) in enumerate(((0.00, 0.13), (0.21, 0.32), (0.40, 0.51), (0.59, 0.69), (0.77, 0.90))):          # the bars are what is solid, the gaps are what is dark
        for e, s in enumerate((s0, s1)):
            (r0, z0), (r1, z1) = on(UP, s), on(DN, s)
            limbs.append(rib(f"Bar{k}_{j}_{e}", f"Train{k}", [near(up, P(r0, z0)), P((r0 + r1) / 2 + 1.6, (z0 + z1) / 2 - 0.6), P(r1, z1)], (1.6, 1.4), 2.6, sway=TRAIL))
        membranes.append(K.web(f"Bar{k}_{j}_0", f"Bar{k}_{j}_1", 3, every=2.6))
    limbs.append(shape(f"Stride{k}_0", belly, [P(20.0, -40.0), P(21.0, -47.0), P(24.0, -53.0), P(21.4, -62.0), P(20.2, -70.4), P(15.0, -73.0), P(9.6, -75.6), P(17.0, -75.0), P(22.0, -73.4), P(29.0, -75.6), P(22.8, -70.4), P(23.6, -62.0), P(27.4, -53.0), P(31.0, -47.0), P(33.0, -40.0)], (1.6, 1.3), 2.8))
    K.splay(limbs[-1], a, 4.0)
    limbs.append(shape(f"Stride{k}_1", belly, [P(16.0, -38.0), P(12.0, -45.0), P(9.6, -50.6), P(12.6, -58.0), P(8.6, -61.6), P(5.0, -67.0), P(10.6, -64.0), P(15.6, -65.6), P(15.0, -58.0), P(12.8, -51.0), P(18.0, -47.0), P(24.0, -41.0)], (1.6, 1.3), 2.8))          # one foot up
    K.splay(limbs[-1], a, -4.0)
    prisms += K.plates(up, (0.30, 0.48, 0.66, 0.84), (0.6, 2.0, 4.4)) + K.plates(belly, (0.52,), (0.6, 2.0, 4.4)) + K.plates(cape, (0.52,), (0.6, 2.0, 4.0))
for k in range(N):
    for part in (f"Lamp{k}", f"Crest{k}", f"Stride{k}_0", f"Stride{k}_1"):
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebUpper{k}Lower{k}"], 0.75)
    K.round_out(membranes, [f"WebLamp{k}Lamp{k}In"], 0)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Crest{k}", "Hem{k}_0_0", "Hem{k}_1_0", "Hem{k}_2_0"] + [f"Bar{{k}}_{j}_{e}" for j in range(5) for e in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "the tail arrives later.", grow=[("stream", "Train{k}", 0.90, (0.6, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "every feather up.", grow=[("blade", "Upper{k}", 0.78, (0.4, 0.3, 1.0), 13.0)], thorns=["Train{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a good solid bird, underneath.", grow=[("prop", "Lower{k}", 0.66, (0.4, 0.0, -1.0), 7.0)]),
    "Space": K.form(limbs, N, "twice as long as itself.", grow=[("thread", "Train{k}", 0.70, (1.0, 0.0, 0.3), 28.0)]),
}


SPEC = {
    "species": "Chrysolophus",
    "premise": "Two cock birds in crests and barred capes, beak to beak, each with a tail twice as long as itself. It is for wearing your best where nobody can see.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 11.4,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Chrysolophus pictus (golden pheasant)", "kept": ["a crest like silk", "a barred cape", "a barred tail twice as long as the bird"],
              "changed": ["a pair whose beaks meet at the heart"], "vessel": "Dolphin"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 32.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 1.8, "feel": "A bow, and then the tail."},
}
