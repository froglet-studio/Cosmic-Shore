"""The Mouse: two round lobes as big as its face, a pointed nose with whiskers, a pear of a body and a long bare tail.

THE REAL ANIMAL (Mus musculus): small quick steps along a wall, then dead still. The tail is as long as all the rest.
THE HYPERSEA'S: N = 2, seen from above, running.

PRISMS: 2 on the flank, 1 on the hind limb = 3 a side, + 1 sting = 7.
MOTION (science): a fast patter of the feet; the tail follows in a long low wave.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 19.0
FORE = {"dir": [0, 0, 1], "amp": 2.8, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.8, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -6.0], [0, 0, -12.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)

tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 22.0], [0, 0, -LONG - 34.0]], girth=(1.5, 0.3), design="spar", step=2.4, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Face{k}", None, [P(0.3, -1.8), P(0.3, 9.6), P(1.2, 9.2), P(2.4, 5.6), P(4.2, 1.6), P(4.4, -2.0), P(3.0, -5.0)], (1.0, 0.9), 1.4)
    nib = rib(f"Nib{k}", f"Face{k}", [K.along(face, 0.46)[0], P(1.2, 8.2), P(0.3, 7.6)], (1.0, 0.8), 0.8)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.68)[0]] + [P(*q) for q in loop(2.4, 2.6, 0.7, 0.8, 7)], (1.1, 1.1), 0.7)
    lobe = rib(f"Lobe{k}", f"Face{k}", [K.along(face, 0.84)[0]] + [P(8.0 - 3.9 * math.cos(b), -2.4 + 4.3 * math.sin(b)) for b in (0.3, 1.0, 1.7, 2.4, 3.1, 3.8, 4.5, 5.2, 5.9, 6.5)], (1.0, 1.0), 1.4)
    inner = rib(f"Inner{k}", f"Lobe{k}", [K.along(lobe, 0.10)[0]] + [P(8.0 - 2.4 * math.cos(b), -2.4 + 2.7 * math.sin(b)) for b in (0.4, 1.3, 2.2, 3.1, 4.0, 4.9, 5.8, 6.4)], (0.7, 0.7), 1.3)
    limbs += [face, nib, lamp, lobe, inner]
    limbs.append(rib(f"Drum{k}", f"Inner{k}", [K.along(inner, 0.10)[0], P(6.6, -1.6), P(8.0, -2.4), P(9.0, -3.2)], (0.6, 0.6), 1.2))
    membranes += [K.web(lobe, inner, 3), K.web(inner, f"Drum{k}", 3)]
    for j, (r, z) in enumerate(((8.6, 9.4), (9.6, 7.4), (9.4, 5.2))):
        limbs.append(K.grown(f"Hair{k}_{j}", f"Face{k}", [K.along(face, 0.50 + 0.02 * j)[0], P(0.5 * r, 0.5 * (z + 7.8)), P(r, z)], girth=(0.4, 0.1), design="spar", section=2, step=2.2))
    side = rib(f"Side{k}", "Core", [P(0.6, -4.6), P(4.2, -6.8), P(6.4, -11.0), P(7.0, -14.4), P(5.0, -18.0), P(0.6, -LONG - 0.4)], (1.2, 0.9), 1.8)
    limbs.append(side)
    fore = K.pawed(f"Fore{k}", side, (0.30, 0.42), [(10.0, -9.6), (13.0, -8.8), (15.2, -7.0)], a, widths=(1.0, 0.7, 1.1), claws=4, step=1.8, reach=1.4, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.62, 0.78), [(10.6, -16.4), (13.4, -19.6), (15.4, -21.6)], a, widths=(1.8, 0.9, 1.4), claws=4, step=1.8, reach=1.6, sway=HIND)
    limbs += fore + hind
    prisms += K.plates(side, (0.42, 0.62), (0.5, 1.5, 3.0)) + K.plates(hind[0], (0.22,), (0.5, 1.2, 2.6))
membranes += [K.web("Face0", "Face1", 4), K.web("Side0", "Side1", 5)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 34.6, 4.2))
SKIN = ["Side{k}", "Face{k}", "Lamp{k}", "Nib{k}", "Lobe{k}", "Inner{k}", "Drum{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "along the wall, faster than its own feet.", grow=[("stream", "Hind{k}", 0.50, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "in a corner, and not as small as you thought.", grow=[("blade", "Side{k}", 0.55, (1.0, 0.0, -0.2), 7.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "round with somebody's cheese.", grow=[("prop", "Side{k}", 0.50, (1.0, 0.0, 0.0), 5.0)]),
    "Space": K.form(limbs, N, "a scratching behind the wall, some way along.", grow=[("thread", "Lobe{k}", 0.50, (1.0, 0.0, -0.2), 18.0)]),
}


SPEC = {
    "species": "Mouse",
    "premise": "Two round lobes as big as its face, a pointed nose with whiskers, a pear of a body and a long bare tail.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 10.0,
    "sway_hz": 1.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "House mouse (Mus musculus)", "kept": ["the big round lobes", "the pointed nose", "whiskers", "the long bare tail"],
              "changed": ["no up: two faces the same", "a sting at the tip of the tail"], "vessel": "no hull has a tail as long as itself"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 34.0, "mouth_reach": 10.0, "attack": "whip", "turn_rate": 6.8, "speed_ease": 1.4, "feel": "Quick and nervous: short runs, sudden stops, and it turns on nothing."},
}
