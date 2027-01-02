"""The Bison: all shoulders. A shaggy mantle twice as wide as its hips, a low broad face under it, and two short hooks.

THE REAL ANIMAL (Bison bison): the hump and the mantle of hair carry the head low; the horns are short, thick and turn in at the end; behind the mantle the body is smooth and narrow.
THE HYPERSEA'S: N = 2, seen from above.

PRISMS: 3 on the mantle, 1 on the flank, 1 on each limb = 6 a side, + 1 sting = 13.
MOTION (science): a rocking gallop, forelimbs and hind limbs in turn.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 44.0
FORE = {"dir": [0, 0, 1], "amp": 3.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -30.0], [0, 0, -LONG]], girth=(2.4, 1.1), design="core", step=3.4)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 13.0]], girth=(0.5, 0.2), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Mask{k}", None, [P(0.3, -1.8), P(0.3, 12.0), P(3.4, 11.6), P(4.6, 9.0), P(5.6, 4.6), P(8.0, 0.8), P(8.4, -4.6)], (1.4, 1.2))
    nib = rib(f"Nib{k}", f"Mask{k}", [P(0.3, 10.6)] + [P(*q) for q in loop(1.7, 10.0, 0.8, 0.8, 8)], (1.0, 1.0), 0.8)
    lamp = rib(f"Lamp{k}", f"Mask{k}", [K.along(face, 0.66)[0]] + [P(*q) for q in loop(4.2, 4.8, 0.8, 0.9, 8)], (1.0, 1.0), 0.8)
    hook = rib(f"Hook{k}", f"Mask{k}", [K.along(face, 0.90)[0], P(10.2, -0.8), P(12.8, 1.8), P(12.8, 5.6), P(10.8, 8.8), P(11.0, 5.4), P(9.8, 2.8), P(7.6, 1.6), K.along(face, 0.80)[0]], (1.7, 1.0), 1.4)
    lobe = rib(f"Lobe{k}", f"Mask{k}", [K.along(face, 0.96)[0], P(9.4, -4.4), P(10.0, -6.6), P(7.8, -6.4), K.along(face, 1.0)[0]], (1.0, 0.7), 1.3)
    curl = rib(f"Curl{k}", f"Mask{k}", [P(0.3, 3.0), P(2.0, 1.6), P(3.6, -0.6), P(4.4, -3.8)], (1.0, 0.9), 1.2)
    limbs += [face, nib, lamp, hook, lobe, curl]
    rag = [P(0.6, -4.6)]
    line = ((8.0, -5.4), (14.0, -8.4), (17.4, -12.4), (18.4, -17.0), (17.2, -21.6), (14.4, -25.6), (10.6, -28.8), (5.4, -30.6))
    for j, (r, z) in enumerate(line):                                              # the mantle: a ragged edge of hanging locks
        rag += [P(r + 1.6, z + 0.4), P(r - 1.6, z - 1.8)]
    mantle = rib(f"Mantle{k}", "Core", rag + [P(0.6, -31.4)], (1.5, 1.0), 1.9)
    ridge = rib(f"Ridge{k}", "Core", [P(0.5, -6.0), P(5.0, -8.4), P(9.6, -13.0), P(8.6, -17.0), P(10.2, -18.4), P(9.0, -22.4), P(6.0, -26.0), P(0.5, -27.4)], (1.4, 1.1), 2.0)
    side = rib(f"Side{k}", "Core", [P(0.6, -24.0), P(11.0, -26.0), P(10.6, -32.0), P(9.8, -38.0), P(6.4, -42.8), P(0.5, -LONG - 0.4)], (1.2, 0.9), 2.4)
    limbs += [mantle, ridge, side]
    fore = K.pawed(f"Fore{k}", mantle, (0.34, 0.46), [(21.4, -10.4), (24.0, -5.6), (24.6, -0.4)], a, widths=(3.0, 1.7, 2.0), claws=0, step=2.3, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.56, 0.76), [(13.6, -42.4), (15.0, -47.4), (17.0, -52.4)], a, widths=(2.6, 1.3, 1.7), claws=0, step=2.3, sway=HIND)
    limbs += fore + hind
    for key, limb, r0, z0, r1, z1 in ((f"Cleft{k}_0", fore[0], 23.6, -2.0, 24.8, 1.4), (f"Cleft{k}_1", hind[0], 16.0, -50.6, 17.6, -54.0)):      # the split hoof
        want = K.lifted(r1, a, z1, 0.1 * r1)
        t = min((s / 200 for s in range(201)), key=lambda s: math.dist(K.along(limb, s)[0], want))
        limbs.append(rib(key, limb["name"], [K.along(limb, t)[0], K.lifted(r0, a, z0, 0.1 * r0)], (0.8, 0.5), 1.2, sway=limb.get("sway")))
    prisms += K.plates(mantle, (0.28, 0.50, 0.72), (0.7, 2.2, 4.2)) + K.plates(side, (0.46,), (0.6, 1.8, 3.6)) + K.plates(fore[0], (0.18,), (0.6, 1.8, 3.4)) + K.plates(hind[0], (0.18,), (0.6, 1.6, 3.2))
    limbs.append(rib(f"Tuft{k}", "Tail", [P(0.3, -LONG - 9.0), P(1.9, -LONG - 12.6), P(1.4, -LONG - 16.4), P(0.3, -LONG - 13.0)], (0.7, 0.4), 1.4, sway=SWING))
membranes += [K.web("Mantle0", "Mantle1", 3), K.web("Side0", "Side1", 3)]
tip = K.grown("TailTip", "Tail", [[0, 0, -LONG - 13.0], [0, 0, -LONG - 17.0]], girth=(0.3, 0.1), design="spar", step=1.6, sway=SWING)
limbs.append(tip)
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
membranes += [K.web("Mask0", "Mask1", 4, every=2.6)]
prisms.append(K.sting(tip, -LONG - 16.6, 5.0))
SKIN = ["Side{k}", "Hind{k}", "Mask{k}", "Lobe{k}", "Lamp{k}", "Nib{k}", "Curl{k}", "Ridge{k}", "Mantle{k}", "Tuft{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the whole plain moving, and this one at the front.", grow=[("stream", "Mantle{k}", 0.62, (1.0, 0.0, -0.8), 22.0)]),
    "Charge": K.form(limbs, N, "it lowers its face.", grow=[("blade", "Mantle{k}", 0.40, (1.0, 0.0, 0.5), 7.0)], thorns=["Hook{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a hill that has turned round to look at you.", grow=[("prop", "Mantle{k}", 0.52, (1.0, 0.0, -0.3), 6.0)]),
    "Space": K.form(limbs, N, "snow on its back, and more snow coming.", grow=[("thread", "Mantle{k}", 0.74, (0.9, 0.0, -0.8), 24.0)]),
}


SPEC = {
    "species": "Bison",
    "premise": "All shoulders: a shaggy mantle twice as wide as its hips, a low broad face under it and two short hooks. It is for standing in the storm and facing into it.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Bison bison (American bison)", "kept": ["the mantle and the hump", "short horns that turn in", "narrow smooth hindquarters", "the thin tasselled tail"],
              "changed": ["spread flat, so both sides are its top", "a sting past the tassel"], "vessel": "no hull is a bison"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 34.0, "mouth_reach": 38.0, "attack": "whip", "turn_rate": 3.2, "speed_ease": 1.4, "feel": "Slow to start and very hard to turn. Point it first."},
}
