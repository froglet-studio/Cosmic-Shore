"""The Microraptor: a small sharp feathered hunter with four wings: a long pair on its arms, a second pair on its legs, and a thin stiff tail with a diamond of feathers at the end.

THE REAL ANIMAL (Microraptor gui): black with a crow's shine, and it glided from tree to tree on all fours.
THE HYPERSEA'S: N = 2, seen from above, with both pairs of wings spread. The Archaeopteryx has one pair and a feathered tail; count this one's.

PRISMS: 2 on the front wing, 1 on the back wing and 1 on the tail fan a side, + 1 sting = 9.
MOTION (science): front wings and back wings beat a little apart; the tail stays straight as a rod.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 30.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -LONG]], girth=(1.3, 0.9), design="core", step=2.8)
FLAP = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.25, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 24.0], [0, 0, -LONG - 49.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 4.0
BACK = dict(FLAP, phase=1.4)
rope = tail
tail = K.grown("Tip", "Tail", [[0, 0, -LONG - 49.0], [0, 0, -LONG - 53.0], [0, 0, -LONG - 57.0]], girth=(0.5, 0.2), design="spar", step=2.0, sway=SWING)
limbs.append(rope)
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.10 * r)
    cap = rib(f"Cap{k}", None, [P(1.9, 1.8), P(2.7, 4.6), P(2.6, 7.6), P(1.6, 10.4), P(1.1, 13.6), P(0.1, 15.6)], (1.4, 0.9), 1.3)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.32)[0]] + [P(*q) for q in loop(1.5, 6.0, 0.6, 0.7, 7)], (1.2, 1.2), 0.7)
    side = rib(f"Side{k}", None, [P(1.9, 1.8), P(2.4, -1.4), P(4.6, -5.0), P(5.4, -11.0), P(4.2, -18.0), P(1.6, -26.0)], (1.3, 1.0), 1.9)
    limbs += [cap, lamp, side]
    for tag, s, bones, tips, g in (("Fore", 0.22, ((9.0, -4.4), (14.6, 1.4), (21.0, 0.6), (28.0, -5.0)), ((9.4, -17.6), (14.6, -18.8), (20.0, -19.4), (25.6, -18.8), (31.0, -17.0), (35.4, -13.4)), FLAP), ("Hind", 0.66, ((8.6, -19.4), (13.4, -23.0), (18.6, -29.0)), ((9.8, -34.6), (14.4, -38.4), (19.4, -40.6), (24.0, -39.8)), BACK)):
        bone = rib(f"{tag}{k}", f"Side{k}", [K.along(side, s)[0]] + [U(*q) for q in bones], (1.8, 0.9), 2.1, sway=g)
        limbs.append(bone)
        quills = []
        for j, (r, z) in enumerate(tips):          # feathers, each a closed leaf
            sh = 0.24 + 0.76 * j / (len(tips) - 1)
            q = K.rz(K.along(bone, sh)[0])
            q = (q[0], q[1] + S)
            d = math.hypot(r - q[0], z - q[1])
            w = 1.6
            m = lambda f, h, q=q, r=r, z=z, d=d: U(q[0] + (r - q[0]) * f - (z - q[1]) / d * h, q[1] + (z - q[1]) * f + (r - q[0]) / d * h)
            quills.append(rib(f"{tag}Quill{k}_{j}", f"{tag}{k}", [K.along(bone, sh)[0], m(0.45, w), m(0.86, w), m(1.0, 0.0), m(0.86, -w), m(0.45, -w), K.along(bone, max(0.0, sh - 0.05))[0]], (1.0, 0.7), 2.7, sway=g))
        limbs += quills
        prisms += K.plates(bone, (0.70, 0.90) if tag == "Fore" else (0.62,), (0.5, 1.5, 3.4))
    for j, (r, z) in enumerate(((17.4, 8.0), (20.6, 7.0))):          # claws at the bend of the front wing
        limbs.append(rib(f"Hook{k}_{j}", f"Fore{k}", [K.along([l for l in limbs if l["name"] == f"Fore{k}"][0], 0.50 + 0.05 * j)[0], U(r - 1.2, z - 3.0), U(r, z), U(r + 1.6, z - 1.4)], (1.1, 0.4), 1.4, sway=FLAP))
    fan = []
    for j in range(4):          # the diamond at the end of the tail
        z0 = -LONG - 26.0 - 5.0 * j
        r, z = ((4.6, z0 - 7.6), (7.0, z0 - 9.0), (6.0, z0 - 10.4), (3.2, z0 - 11.4))[j]
        fan.append(rib(f"Fan{k}_{j}", "Tail", [[0, 0, z0], K.polar(0.62 * r + 0.9, a, z0 - 3.6), K.polar(r, a, z), K.polar(0.45 * r, a, z0 - 5.4), [0, 0, z0 - 2.2]], (1.0, 0.7), 1.9, sway=SWING))
    limbs += fan
    prisms += K.plates(fan[1], (0.42,), (0.5, 1.2, 2.8))
membranes += [K.web("Side0", "Side1", 2), K.web("Cap0", "Cap1", 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"ForeQuill{k}_0", f"ForeQuill{k}_1", f"ForeQuill{k}_2", f"ForeQuill{k}_3", f"ForeQuill{k}_4", f"ForeQuill{k}_5", f"HindQuill{k}_0", f"HindQuill{k}_1", f"HindQuill{k}_2", f"HindQuill{k}_3",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 56.6, 4.8))
SKIN = ["Lamp{k}", "Hook{k}_0", "Hook{k}_1"] + [f"ForeQuill{{k}}_{j}" for j in range(6)] + [f"HindQuill{{k}}_{j}" for j in range(4)]

K.stout_all(["Fore#", "Hind#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "four wings is two more than you were ready for.", grow=[("stream", "Fore{k}", 0.97, (0.5, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "it lands on things. That is the whole plan.", grow=[("blade", "Side{k}", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a crow from before there were crows.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "the long quiet between two trees.", grow=[("thread", "Hind{k}", 0.97, (1.0, 0.0, 0.3), 28.0)]),
}


SPEC = {
    "species": "Microraptor",
    "premise": "A small black hunter with four wings and a diamond on its tail. It has never seen the need for the ground.",
    "role": "predator",
    "symmetry": N,
    "lead": 11.8,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Microraptor gui", "kept": ["wings on its arms and its legs", "claws at the bend", "a rod of a tail with a diamond of feathers"],
              "changed": ["no up: two faces the same", "a sting inside the diamond"], "vessel": "no hull has two pairs of wings"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 34.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 5.2, "speed_ease": 1.4, "feel": "Quick, flat and sudden. The back wings turn it and the tail keeps it honest."},
}
