"""The Yi: a dinosaur the size of a magpie that tried the bat's idea about wings, once, with feathers on as well.

THE REAL ANIMAL (Yi qi): one stone, from China, with the shortest name any dinosaur has. From each wrist grows a long rod of bone that no other dinosaur owns, and between the rod, the fingers and the body are scraps of bare skin. It glided, probably. It had fuzz on its head and four long ribbons for a tail. The idea did not catch on.
THE HYPERSEA'S: N = 2. In one plane, two broad skin wings stretched over three long clawed fingers with a rod out behind the wrist to hold the sheet open. In the other, a short deep head with a brush of a crest, and four long ribbon feathers with paddle tips.

PRISMS: 2 along each wing's longest finger (4) + 1 on each wing rod (2) + 1 on each ribbon (4) + 1 sting = 11.
MOTION (science): a fall, a flap of doubt, a glide. The ribbons settle the argument.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 122.0
FORE = {"dir": [0, 0, 1], "amp": 3.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -36.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

GLIDE = {"dir": [0, 1, 0], "amp": 9.0, "waves": 0.3, "pow": 1.4}
STREAM = {"dir": [1, 0, 0], "amp": 9.0, "waves": 0.8, "pow": 1.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 28.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 12.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the wings and the width of the body
    face = rib(f"Face{k}", None, [P(1.8, 10.4), P(7.0, 9.0), P(8.0, 15.0), P(5.0, 21.0), P(2.4, 25.0), P(0.3, 27.0)], (2.1, 1.5), 2.2)
    limbs.append(face)
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.44)[0]] + [P(*q) for q in loop(5.0, 15.6, 1.7, 1.8, 8)], (1.5, 1.5), 1.2))
    for j, (t, r, z) in enumerate(((0.62, 12.6, 14.0), (0.48, 14.6, 8.0), (0.34, 14.8, 2.0), (0.20, 13.4, -4.0), (0.08, 11.6, -9.0))):          # the brush of a crest
        q = K.along(face, t)[0]
        limbs.append(rib(f"Tuft{k}_{j}", f"Face{k}", [q, P(r, z)], (1.6, 0.3), 3.4))
    side = rib(f"Side{k}", None, [P(1.8, 10.4), P(6.0, 0.0), P(8.0, -14.0), P(6.4, -30.0), P(2.8, -46.0), P(1.8, -54.0)], (2.1, 1.5), 3.0)
    limbs.append(side)
    for j, (t, r, L) in enumerate(((0.96, 7.0, 78.0), (0.86, 21.0, 68.0))):          # four ribbons, each with a paddle at the end
        q = K.along(side, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        mid = rib(f"Train{k}_{j}", f"Side{k}", [q, P(r0 + (r - r0) * 0.5, z0 - 0.3 * L), P(r, z0 - 0.7 * L), P(r + 2.0, z0 - L)], (1.6, 0.8), 4.0, sway=dict(STREAM, phase=0.8 * j))
        limbs.append(mid)
        at = K.along(mid, 0.64)[0]
        pad = [rib(f"Paddle{k}_{j}_{i}", f"Train{k}_{j}", [at, P(r + 1.0 + d, z0 - 0.84 * L), P(r + 2.0, z0 - 1.02 * L)], (1.2, 0.7), 4.0, sway=dict(STREAM, phase=0.8 * j)) for i, d in enumerate((5.4, -5.4))]
        limbs += pad
        membranes.append(K.web(pad[0], pad[1], 2))
        prisms += K.plates(mid, (0.40,), (0.5, 1.8, 4.2))
    flank = rib(f"Case{k}", None, [Q(1.8, 10.4), Q(6.0, 2.0), Q(8.0, -12.0), Q(6.0, -30.0), Q(2.0, -52.0)], (1.9, 1.5), 3.4)
    limbs.append(flank)
    arm = rib(f"Fore{k}", f"Case{k}", [K.along(flank, 0.18)[0], Q(20.0, -10.0), Q(33.0, 4.0)], (3.0, 2.0), 2.8, sway=GLIDE)          # to the wrist
    limbs.append(arm)
    w = K.along(arm, 0.98)[0]
    long = rib(f"Finger{k}_0", f"Fore{k}", [w, Q(50.0, -2.0), Q(65.0, -18.0), Q(74.0, -38.0)], (2.2, 0.8), 3.2, sway=GLIDE)
    two = rib(f"Finger{k}_1", f"Fore{k}", [w, Q(46.0, 6.0), Q(56.0, 4.0)], (1.7, 0.5), 3.0, sway=GLIDE)
    three = rib(f"Finger{k}_2", f"Fore{k}", [w, Q(40.0, 10.0), Q(46.0, 13.0)], (1.6, 0.5), 3.0, sway=GLIDE)
    rod = rib(f"Rod{k}", f"Fore{k}", [w, Q(42.0, -18.0), Q(49.0, -44.0)], (2.4, 0.9), 3.2, sway=GLIDE)          # the bone that no other dinosaur has
    leg = rib(f"Stride{k}", f"Case{k}", [K.along(flank, 0.64)[0], Q(17.0, -36.0), Q(22.0, -48.0), Q(20.0, -60.0)], (2.2, 0.8), 3.0, sway=GLIDE)
    limbs += [long, two, three, rod, leg]
    membranes += [K.web(long, rod, 2), K.web(rod, leg, 2)]
    prisms += K.plates(long, (0.36, 0.66), (0.5, 1.9, 4.6)) + K.plates(rod, (0.62,), (0.5, 1.9, 4.4))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2), K.web("Case0", "Case1", 3)]
prisms.append(K.sting(tail, -LONG - 27.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "Stride{k}", "Finger{k}_2"] + [f"Tuft{{k}}_{j}" for j in range(5)] + [f"Paddle{{k}}_{j}_{i}" for j in range(2) for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "it has let go of the branch. It has not decided yet.", grow=[("stream", "Train{k}_0", 0.95, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "the rod was never for holding the skin.", grow=[("blade", "Rod{k}", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Finger{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "the idea is catching on.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the ribbons are still up the tree.", grow=[("thread", "Train{k}_0", 0.95, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "Yi",
    "premise": "It tried the bat's idea about wings, once. It had feathers on as well.",
    "role": "predator",
    "symmetry": N,
    "lead": 15.4,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Yi (Yi qi)", "kept": ["skin wings on long fingers with a rod behind the wrist", "a brush of a crest on a short head", "four long ribbons for a tail"],
              "changed": ["ribbons above and below, because there is no up", "a sting among the ribbons"], "vessel": "no hull had one idea and stopped"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Fall. Doubt. Glide."},
}
