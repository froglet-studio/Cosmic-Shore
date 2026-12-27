"""The Fox: a sharp white-cheeked face, two black-tipped triangles, thin dark limbs and a brush as big as the rest of it.

THE REAL ANIMAL (Vulpes vulpes): it trots in a straight line, one foot in front of another, and leaps high to land on what it heard.
THE HYPERSEA'S: N = 2, seen from above.

PRISMS: 2 on the flank, 1 on the hind limb, 1 on the brush = 4 a side, + 1 sting = 9.
MOTION (science): a level trot; the brush floats a beat behind.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 26.0
FORE = {"dir": [0, 0, 1], "amp": 4.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -9.0], [0, 0, -17.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)

BRUSH = {"dir": [0, 1, 0], "amp": 4.0, "waves": 0.6, "pow": 1.4, "phase": 0.8}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 20.0], [0, 0, -LONG - 30.0]], girth=(0.8, 0.3), design="spar", step=2.4, sway=BRUSH)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Face{k}", None, [P(0.3, -1.8), P(0.3, 11.6), P(1.3, 11.2), P(2.0, 7.6), P(3.4, 4.2), P(7.4, 0.6), P(6.6, -2.4), P(4.6, -5.0), P(2.6, -8.0)], (1.1, 0.9), 1.6)
    cheek = rib(f"Cheek{k}", f"Face{k}", [K.along(face, 0.44)[0], P(1.7, 5.0), P(2.4, 0.4), P(5.6, -1.2)], (0.9, 0.8), 1.4)
    nib = rib(f"Nib{k}", f"Face{k}", [K.along(face, 0.39)[0], P(0.9, 9.8), P(0.3, 9.2)], (1.3, 1.2), 0.7)
    lamp = rib(f"Lamp{k}", f"Cheek{k}", [K.along(cheek, 0.40)[0]] + [P(*q) for q in loop(3.0, 1.8, 0.7, 1.1, 7)], (1.0, 1.0), 0.8)
    tri = rib(f"Tri{k}", f"Face{k}", [K.along(face, 0.62)[0], P(9.6, 1.6), P(14.6, 0.6), P(10.8, -3.0), P(6.4, -5.2)], (1.0, 0.9), 3.4)
    dark = rib(f"Dark{k}", f"Tri{k}", [K.along(tri, 0.10)[0], P(9.4, 0.4), P(12.6, 0.0), P(9.8, -2.0), P(7.0, -3.4)], (0.9, 0.9), 3.0)
    limbs += [face, cheek, nib, lamp, tri, dark]
    side = rib(f"Side{k}", "Core", [P(0.6, -7.6), P(4.2, -10.4), P(5.0, -14.4), P(4.2, -19.0), P(4.6, -23.0), P(2.6, -26.0), P(0.6, -LONG - 0.6)], (1.2, 0.9), 1.8)
    limbs.append(side)
    fore = K.pawed(f"Fore{k}", side, (0.32, 0.44), [(10.4, -14.6), (15.4, -13.0), (19.6, -10.0)], a, widths=(1.5, 0.9, 1.3), claws=3, step=2.0, reach=0.8, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.64, 0.80), [(10.0, -24.0), (12.6, -29.0), (15.6, -34.0)], a, widths=(2.3, 1.0, 1.3), claws=3, step=2.0, reach=0.8, sway=HIND)
    limbs += fore + hind
    brush = rib(f"Brush{k}", "Core", [P(0.5, -LONG + 0.4), P(1.6, -LONG - 4.0), P(4.2, -LONG - 10.0), P(5.6, -LONG - 17.0), P(5.0, -LONG - 23.0), P(2.6, -LONG - 28.4), P(0.3, -LONG - 31.4)], (1.2, 0.9), 2.0, sway=BRUSH)
    limbs.append(brush)
    limbs.append(rib(f"White{k}", f"Brush{k}", [K.along(brush, 0.69)[0], P(4.0, -LONG - 20.4), P(2.6, -LONG - 23.4), P(1.4, -LONG - 20.8), P(0.4, -LONG - 23.6)], (1.3, 1.1), 1.4, sway=BRUSH))
    for j in range(3):          # long hair along the brush
        q = K.along(brush, 0.26 + 0.14 * j)[0]; r = math.hypot(q[0], q[1])
        limbs.append(rib(f"Lock{k}_{j}", f"Brush{k}", [q, P(r * 0.7, q[2] - 3.4), P(r * 0.3, q[2] - 4.4)], (0.8, 0.5), 1.8, sway=BRUSH))
    prisms += K.plates(side, (0.40, 0.58), (0.5, 1.5, 3.2)) + K.plates(hind[0], (0.22,), (0.5, 1.4, 3.0)) + K.plates(brush, (0.52,), (0.5, 1.6, 3.4))
membranes += [K.web("Face0", "Face1", 4), K.web("Side0", "Side1", 4), K.web("Brush0", "Brush1", 5), K.web("Tri0", "Dark0", 2), K.web("Tri1", "Dark1", 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 31.8, 4.4))
SKIN = ["Side{k}", "Face{k}", "Cheek{k}", "Nib{k}", "Lamp{k}", "Tri{k}", "Dark{k}", "Hind{k}", "Brush{k}", "White{k}"] + [f"Lock{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "a red line across the snow, and gone through the hedge.", grow=[("stream", "Brush{k}", 0.60, (0.6, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "cornered, and it has stopped being charming.", grow=[("blade", "Side{k}", 0.52, (1.0, 0.0, -0.3), 8.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "curled up with its nose under its own blanket.", grow=[("prop", "Side{k}", 0.50, (1.0, 0.0, -0.3), 6.0)]),
    "Space": K.form(limbs, N, "a cough in the dark, three fields over.", grow=[("thread", "Tri{k}", 0.36, (1.0, 0.0, -0.6), 20.0)]),
}


SPEC = {
    "species": "Fox",
    "premise": "A sharp white-cheeked face, two black-tipped triangles, thin dark limbs and a brush as big as the rest of it.",
    "role": "predator",
    "symmetry": N,
    "lead": 11.7,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Red fox (Vulpes vulpes)", "kept": ["the sharp muzzle", "the triangle lobes with dark tips", "the great brush with a white end"],
              "changed": ["no up: two faces the same", "a sting at the end of the brush"], "vessel": "no hull has a brush"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 34.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.4, "feel": "Light and level: a quick trot, a clean turn, and one high leap when it matters."},
}
