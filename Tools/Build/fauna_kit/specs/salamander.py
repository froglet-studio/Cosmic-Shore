"""The Salamander: a face like a shovel, wider than the body behind it, loose skin in a frill down each side, stub limbs and a tail with a fin all round.

THE REAL ANIMAL (Andrias japonicus): the giant salamander: as long as a person, flat, small lamps far forward on a huge blunt face, a wrinkled fold from limb to limb, a deep finned tail.
THE HYPERSEA'S: N = 2, seen from above.

PRISMS: 2 on the flank, 1 on each limb = 4 a side, + 1 sting = 9.
MOTION (science): it walks the river bed, bending into each step, and swims with the tail alone.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 34.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


BEND = {"dir": [0, 1, 0], "amp": 4.0, "waves": 0.7, "pow": 1.4}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -23.0], [0, 0, -LONG]], girth=(1.8, 1.1), design="core", step=3.0)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 24.0], [0, 0, -LONG - 34.0]], girth=(1.1, 0.3), design="spar", step=2.6, sway=BEND)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Mask{k}", None, [P(0.3, -1.8), P(0.3, 10.6), P(3.6, 10.0), P(7.0, 7.0), P(8.6, 2.0), P(8.2, -3.6), P(6.4, -8.4)], (1.3, 1.1))
    jaw = rib(f"Jaw{k}", f"Mask{k}", [P(0.3, 8.8), P(3.2, 8.2), P(5.8, 5.6), P(7.2, 1.6), P(7.2, -1.8)], (1.0, 0.9), 1.8)
    lamp = rib(f"Lamp{k}", f"Jaw{k}", [P(5.6, 5.8)] + [P(*q) for q in loop(4.4, 5.4, 0.6, 0.7, 7)], (0.9, 0.9), 0.7)
    dot = rib(f"Nib{k}", f"Mask{k}", [P(1.6, 8.6), P(1.2, 8.0), P(1.6, 7.6), P(2.0, 8.0)], (0.8, 0.8), 0.6)
    side = rib(f"Side{k}", "Core", [P(0.6, -6.4), P(6.2, -8.2), P(6.6, -13.0), P(6.8, -20.0), P(6.2, -28.0), P(4.6, -34.0), P(3.6, -42.0), P(2.6, -52.0), P(1.6, -62.0), P(0.7, -67.0)], (1.4, 0.6), 2.4)
    frill = [K.along(side, 0.17)[0]]
    for j in range(7):                                                             # the loose fold, limb to limb
        z = -12.6 - 2.5 * j
        frill += [P(9.0 - 0.10 * j, z), P(7.9 - 0.10 * j, z - 1.3)]
    fold = rib(f"Frill{k}", f"Side{k}", frill + [K.along(side, 0.42)[0]], (1.0, 0.8), 1.3)
    fin = rib(f"Fin{k}", "Core", [P(0.5, -32.0), P(3.6, -36.6), P(5.2, -43.0), P(6.0, -52.0), P(5.2, -61.0), P(2.6, -68.6), P(0.3, -70.4)], (0.9, 0.5), 2.2, sway=BEND)
    limbs += [face, jaw, lamp, dot, side, fold, fin]
    fore = K.pawed(f"Fore{k}", side, (0.10, 0.16), [(11.2, -11.4), (13.6, -8.0)], a, widths=(1.6, 1.4, 2.1), claws=0, reach=0, step=2.0, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.42, 0.48), [(10.4, -32.6), (12.6, -37.0)], a, widths=(1.7, 1.5, 2.1), claws=0, reach=0, step=2.0, sway=HIND)
    limbs += fore + hind
    for h, (paw, r0, z0, fwd, count, sw) in enumerate(((fore[0], 14.0, -6.8, 1.0, 4, FORE), (hind[0], 13.0, -38.2, -1.0, 5, HIND))):       # blunt round toes, no hooks
        for j in range(count):
            m = (j - (count - 1) / 2) / ((count - 1) / 2)
            want = K.lifted(r0 + 1.5 * m, a, z0 - 0.7 * abs(m) * fwd, 0.1 * r0)
            at = K.along(paw, min((s / 200 for s in range(201)), key=lambda s: math.dist(K.along(paw, s)[0], want)))[0]
            end = K.lifted(r0 + 3.0 * m + 0.6, a, z0 + 2.4 * fwd * (1.0 - 0.35 * abs(m)), 0.1 * r0)
            limbs.append(K.grown(f"Toe{k}_{h}{j}", paw["name"], [at, end], girth=(1.0, 1.2), design="rib", section=2, step=1.5, sway=sw))
    prisms += K.plates(side, (0.22, 0.34), (0.6, 1.8, 3.6)) + K.plates(fore[0], (0.18,), (0.5, 1.4, 2.6)) + K.plates(hind[0], (0.18,), (0.5, 1.4, 2.6))
membranes += [K.web("Mask0", "Mask1", 3), K.web("Side0", "Side1", 2), K.web("Fin0", "Fin1", 3)]
tip = K.grown("TailTip", "Tail", [[0, 0, -LONG - 34.0], [0, 0, -LONG - 37.4]], girth=(0.3, 0.1), design="spar", step=1.6, sway=BEND)
limbs.append(tip)
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tip, -LONG - 37.0, 5.0))
SKIN = [f"Toe{{k}}_{h}{j}" for h, n in ((0, 4), (1, 5)) for j in range(n)] + ["Side{k}", "Hind{k}", "Mask{k}", "Jaw{k}", "Lamp{k}", "Nib{k}", "Frill{k}", "Fin{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the river is up, and it is going upstream.", grow=[("stream", "Side{k}", 0.62, (0.9, 0.0, -0.9), 20.0)]),
    "Charge": K.form(limbs, N, "something is in its den.", grow=[("blade", "Side{k}", 0.46, (1.0, 0.0, -0.3), 6.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "older than the bridge, and as heavy.", grow=[("prop", "Side{k}", 0.44, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "still water, still salamander.", grow=[("thread", "Side{k}", 0.80, (0.7, 0.0, -1.0), 22.0)]),
}


SPEC = {
    "species": "Salamander",
    "premise": "A face like a shovel, a frill of loose skin down each side and a finned tail. It is for lying on the river bed for a hundred years with its mouth nearly shut.",
    "role": "predator",
    "symmetry": N,
    "lead": 11.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Andrias japonicus (Japanese giant salamander)", "kept": ["the huge flat face", "tiny lamps far forward", "the fold from limb to limb", "the finned tail"],
              "changed": ["spread flat, so both sides are its top", "a sting past the end of the tail"], "vessel": "no hull is a salamander"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 1.4, "feel": "Slow, soft and sure. It bends through a turn from end to end."},
}
