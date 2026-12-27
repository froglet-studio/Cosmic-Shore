"""The Kitten: a head too big for it, two tall triangles, long whiskers, soft round feet and a tail that is all question mark.

THE REAL ANIMAL (Felis catus, eight weeks): everything is short but the whiskers; it pounces sideways at things that are not there.
THE HYPERSEA'S: N = 2, seen from above in mid pounce. The tail is straight, for it cannot curl to one side.

PRISMS: 2 on the flank, 1 on the fore limb, 1 on the hind limb = 4 a side, + 1 sting = 9.
MOTION (science): a bounce, both front feet together, then both behind.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 20.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -13.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)

tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 16.0], [0, 0, -LONG - 23.0]], girth=(1.0, 0.5), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Face{k}", None, [P(0.3, -1.8), P(0.3, 4.4), P(3.0, 4.2), P(6.4, 2.8), P(8.4, -0.6), P(7.8, -4.4), P(4.8, -7.4), P(2.0, -8.6), P(0.5, -8.6)], (1.1, 0.9), 1.6)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.03)[0]] + [P(*q) for q in loop(3.8, 0.0, 1.5, 1.6, 10)], (1.1, 1.1), 0.9)
    slit = rib(f"Slit{k}", f"Lamp{k}", [K.along(lamp, 0.36)[0], P(3.8, 0.4), P(3.8, -1.0)], (0.9, 0.9), 0.8)
    nib = rib(f"Nib{k}", f"Lamp{k}", [K.along(lamp, 0.02)[0], P(1.3, -3.4), P(0.3, -4.6)], (1.0, 0.8), 0.8)
    pad = rib(f"Pad{k}", f"Nib{k}", [K.along(nib, 0.98)[0], P(1.0, -5.8), P(2.4, -6.0), P(3.2, -4.6)], (0.7, 0.7), 0.9)
    tri = rib(f"Tri{k}", f"Face{k}", [K.along(face, 0.215)[0], P(4.8, 6.4), P(8.0, 9.4), P(8.8, 9.2), P(9.4, 4.6), P(8.6, 0.0)], (1.0, 0.9), 1.2)
    inner = rib(f"Inner{k}", f"Tri{k}", [K.along(tri, 0.14)[0], P(6.0, 5.6), P(7.8, 7.4), P(8.2, 4.4), P(7.8, 2.0)], (0.8, 0.8), 1.4)
    limbs += [face, lamp, slit, nib, pad, tri, inner]
    membranes.append(K.web(tri, inner, 2))
    for j, (r, z) in enumerate(((14.6, -1.6), (15.4, -4.2), (14.6, -6.8))):
        limbs.append(K.grown(f"Hair{k}_{j}", f"Pad{k}", [K.along(pad, 0.70 + 0.12 * j)[0], P(0.55 * r, 0.5 * (z - 4.6)), P(r, z)], girth=(0.4, 0.1), design="spar", section=2, step=2.4))
    side = rib(f"Side{k}", "Core", [P(0.6, -6.6), P(4.4, -8.4), P(5.0, -12.0), P(5.6, -16.0), P(4.4, -19.4), P(0.6, -LONG - 0.4)], (1.2, 0.9), 1.8)
    limbs.append(side)
    fore = K.pawed(f"Fore{k}", side, (0.24, 0.38), [(11.6, -12.0), (17.0, -10.6), (21.0, -8.0)], a, widths=(1.7, 1.4, 2.2), claws=3, step=2.0, reach=1.0, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.64, 0.80), [(11.0, -18.4), (14.6, -22.6), (16.0, -27.0)], a, widths=(2.3, 1.5, 2.3), claws=3, step=2.0, reach=1.0, sway=HIND)
    limbs += fore + hind
    plume = rib(f"Plume{k}", "Core", [P(0.5, -LONG + 0.6), P(0.9, -LONG - 3.0), P(1.0, -LONG - 11.0), P(0.9, -LONG - 19.0), P(0.3, -LONG - 23.0)], (0.9, 0.9), 2.0, sway=SWING)
    limbs.append(plume)
    prisms += K.plates(side, (0.40, 0.60), (0.5, 1.5, 3.0)) + K.plates(fore[0], (0.22,), (0.5, 1.4, 2.8)) + K.plates(hind[0], (0.22,), (0.5, 1.4, 2.8))
membranes += [K.web("Face0", "Face1", 5), K.web("Side0", "Side1", 4), K.web("Plume0", "Plume1", 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 23.6, 4.2))
SKIN = ["Side{k}", "Face{k}", "Lamp{k}", "Slit{k}", "Nib{k}", "Pad{k}", "Tri{k}", "Inner{k}", "Hind{k}", "Plume{k}"]
FORMS = {
    "Time": K.form(limbs, N, "up, over, and away from nothing at all.", grow=[("stream", "Hind{k}", 0.50, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "sideways, fur up, twice its own size.", grow=[("blade", "Side{k}", 0.52, (1.0, 0.0, -0.3), 7.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "asleep where it stopped.", grow=[("prop", "Side{k}", 0.50, (1.0, 0.0, -0.3), 5.0)]),
    "Space": K.form(limbs, N, "a thread, and it goes on for ever.", grow=[("thread", "Plume{k}", 0.60, (0.6, 0.0, -1.0), 20.0)]),
}


SPEC = {
    "species": "Kitten",
    "premise": "A head too big for it, two tall triangles, long whiskers and soft round feet, in the middle of a pounce.",
    "role": "predator",
    "symmetry": N,
    "lead": 9.6,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Domestic kitten (Felis catus)", "kept": ["the oversized head", "tall triangle lobes", "long whiskers", "soft round feet"],
              "changed": ["no up: two faces the same", "a straight tail, with a sting at its tip"], "vessel": "no hull pounces"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 32.0, "mouth_reach": 12.0, "attack": "whip", "turn_rate": 6.4, "speed_ease": 1.4, "feel": "All bounce: it leaps, overshoots, and spins round to do it again."},
}
