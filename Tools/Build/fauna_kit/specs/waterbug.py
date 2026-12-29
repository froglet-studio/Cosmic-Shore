"""The Giant Water Bug: a leaf-shaped hunter with two thick folding arms held out in front like a wrestler's, and two pairs of fringed oars.

THE REAL ANIMAL (Lethocerus americanus): it eats fish, frogs and now and then a snake. The father carries the eggs in some of its kin.
THE HYPERSEA'S: N = 2, seen from above. The Backswimmer is all oars and the WaterScorpion is all tail; this one is all arms.

PRISMS: 4 round the back a side, + 1 sting = 9.
MOTION (science): both pairs of oars pull together, then trail; the arms wait open.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 60.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -39.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

OAR = {"dir": [0.2, 0, 1], "amp": 8.0, "waves": 0.1, "pow": 1.3}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
HAIR = {"dir": [0.3, 0, 1], "amp": 1.4, "waves": 0.2, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 30.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 6.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(2.2, 4.4), P(6.0, 1.8), P(6.4, 4.0), P(4.0, 7.6), P(1.6, 10.6), P(0.3, 12.6)], (1.7, 1.5), 1.5)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.24)[0]] + [P(*q) for q in loop(6.0, 5.0, 1.6, 2.2, 8)], (1.5, 1.5), 1.1)
    collar = rib(f"Collar{k}", None, [P(2.2, 4.4), P(7.0, 0.8), P(10.6, -4.0), P(13.4, -11.0), P(9.0, -13.0), P(0.4, -13.6)], (1.9, 1.6), 1.9)          # a shield wider at the back
    shell = rib(f"Shell{k}", f"Collar{k}", [P(13.4, -11.0), P(15.4, -20.0), P(16.0, -31.0), P(13.6, -43.0), P(8.0, -54.0), P(1.2, -61.0)], (2.0, 1.4), 2.2)          # the edge of the folded wing cases
    limbs += [cap, lamp, collar, shell]
    wedge = rib(f"Wedge{k}", "Core", [[0, 0, -13.6 - S], P(6.0, -13.4), P(3.6, -20.0), P(0.3, -25.0)], (1.6, 1.3), 1.8)          # the small triangle between them
    cross = rib(f"Cross{k}", "Core", [[0, 0, -25.0 - S], P(4.0, -32.0), P(8.6, -39.0), P(12.6, -44.4)], (1.6, 1.3), 2.0)          # the cases overlap in a slant
    vein = rib(f"Vein{k}", f"Collar{k}", [min((K.along(collar, i / 60)[0] for i in range(61)), key=lambda p: math.dist(p, P(9.4, -13.0))), P(9.6, -22.0), P(9.4, -32.0), P(8.6, -39.0)], (1.0, 0.8), 2.2)
    limbs += [wedge, cross, vein]
    for j in range(4):          # the thin part of the cases, veined
        limbs.append(rib(f"Net{k}_{j}", f"Cross{k}", [K.along(cross, 0.10 + 0.27 * j)[0], P((0.9, 2.4, 3.8, 6.0)[j], (-57.0, -54.6, -52.0, -51.0)[j])], (0.8, 0.6), 2.4))
    arm = rib(f"Reach{k}", f"Collar{k}", [K.along(collar, 0.22)[0], P(12.6, 0.0), P(19.0, 5.0), P(24.6, 11.0)], (4.4, 2.4), 1.5, sway=FORE)          # the swollen upper arm
    fold = rib(f"Fold{k}", f"Reach{k}", [P(24.6, 11.0), P(24.6, 17.6), P(20.0, 23.4), P(13.4, 25.4), P(8.4, 22.6)], (2.4, 0.8), 1.7, sway=FORE)          # and the hook that shuts on it
    limbs += [arm, fold]
    for j in range(2):          # oars
        root = min((K.along(shell, i / 80)[0] for i in range(81)), key=lambda p: math.dist(p, P(14.6, (-15.0, -23.0)[j])))
        knee, foot = ((27.0, -12.0), (29.0, -31.0))[j], ((37.0, -27.0), (32.0, -56.0))[j]
        oar = rib(f"Oar{k}_{j}", f"Shell{k}", [root, P(*knee), P((knee[0] + foot[0]) / 2 + 2.4, (knee[1] + foot[1]) / 2), P(*foot)], (2.4, 1.0), 1.9, sway=dict(OAR, phase=0.5 * j))
        limbs.append(oar)
        for i in range(5):          # the fringe on the back of each
            p = K.along(oar, 0.50 + 0.105 * i)[0]
            q, back = K.along(oar, min(1.0, 0.50 + 0.105 * i + 0.06))[0], K.along(oar, 0.44 + 0.105 * i)[0]
            d = [q[c] - back[c] for c in range(3)]
            n = math.sqrt(sum(c * c for c in d)) or 1
            u = [math.cos(a), math.sin(a)]
            run, down = (d[0] * u[0] + d[1] * u[1]) / n, d[2] / n
            side = run * 0.75 + down          # half along the oar, half off its inner edge, in the plane the bug lies in
            out = [side * u[0], side * u[1], down * 0.75 - run]
            L = 4.2 if j else 3.6
            limbs.append(rib(f"Hair{k}_{j}_{i}", f"Oar{k}_{j}", [p, [p[c] + out[c] * L for c in range(3)]], (0.9, 0.4), 1.6, sway=HAIR))
    prisms += K.plates(shell, (0.18, 0.36, 0.54, 0.72), (0.5, 1.8, 4.0))
membranes += [K.web("Shell0", "Shell1", 3), K.web("Collar0", "Collar1", 2), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 29.6, 5.0))
SKIN = ["Lamp{k}", "Wedge{k}", "Vein{k}"] + [f"Net{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "two oars a side, and all four pull at once.", grow=[("stream", "Oar{k}_1", 0.7, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "come closer. The arms are only resting.", grow=[("blade", "Fold{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Collar{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a leaf, if a leaf could wrestle.", grow=[("prop", "Shell{k}", 0.4, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "oars out, and a very long glide.", grow=[("thread", "Oar{k}_0", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "WaterBug",
    "premise": "It is a leaf that grew arms because it wanted yours.",
    "role": "predator",
    "symmetry": N,
    "lead": 19.6,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Giant water bug (Lethocerus americanus)", "kept": ["two thick arms that fold shut", "a leaf-shaped back with crossed cases", "fringed oars"],
              "changed": ["no up: two faces the same", "a sting where the breathing straps are"], "vessel": "no hull waits with its arms open"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 12.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "One pull, then drift with the arms open."},
}


K.solid(SPEC, hoops=4, line=False)          # drawn flat, then given its thickness
