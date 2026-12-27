"""The Hedgehog: a round dome of spines with a small pointed face let into the front of it, two round lobes, and four little feet at the hem.

THE REAL ANIMAL (Erinaceus europaeus): it snuffles along at a steady trundle, stops, and is a ball of points before you have decided to touch it.
THE HYPERSEA'S: N = 2, seen from above.

PRISMS: 5 round the hem of the dome a side, + 1 sting = 11.
MOTION (science): short quick steps under a coat that hardly moves.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 25.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -16.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)

tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 4.0], [0, 0, -LONG - 8.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []


def spines(k, row, parent, a, r0, z0, rr, rz, n, tall):
    """One bent wire that runs along an arc of the dome and throws out a spine at every step, all combed back."""
    points = [K.along(parent, 0.10 + 0.05 * row)[0]]
    for i in range(n + 1):
        t = math.radians(28.0 + (166.0 - 28.0) * i / n)
        r, z = r0 + rr * math.sin(t), z0 + rz * math.cos(t)
        points.append(K.polar(r, a, z))
        if i < n:          # up one side of a spine and down the other
            u = t + math.radians(60.0 / n)
            points.append(K.polar(r0 + (rr + tall) * math.sin(u), a, z0 + (rz + tall) * math.cos(u) - 1.6))
    return rib(f"Row{k}_{row}", parent["name"], points, (0.7, 0.35), 2.1)


for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Face{k}", None, [P(0.3, -1.8), P(0.3, 7.6), P(1.1, 7.2), P(1.6, 5.2), P(3.0, 2.8), P(4.8, 0.2), P(5.4, -3.0), P(4.0, -5.4)], (1.1, 0.9), 1.6)
    nib = rib(f"Nib{k}", f"Face{k}", [K.along(face, 0.42)[0], P(1.5, 6.9), P(1.3, 7.8), P(0.3, 8.0)], (1.4, 1.2), 0.7)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.70)[0]] + [P(*q) for q in loop(2.4, 1.9, 0.7, 0.7, 7)], (1.2, 1.2), 0.7)
    lobe = rib(f"Lobe{k}", f"Face{k}", [K.along(face, 0.80)[0], P(5.8, 1.8), P(7.2, 1.6), P(7.8, 0.2), P(7.0, -1.4), P(5.4, -1.6)], (1.1, 1.0), 1.0)
    dome = rib(f"Dome{k}", "Core", [P(0.5, -3.4), P(4.0, -3.6), P(7.6, -5.0), P(10.4, -8.0), P(12.0, -12.4), P(12.0, -17.0), P(10.4, -21.6), P(7.4, -25.0), P(3.8, -26.8), P(0.5, -27.2)], (1.3, 1.0), 2.0)
    limbs += [face, nib, lamp, lobe, dome]
    limbs += [spines(k, j, dome, a, 0.4, -15.4, rr, rz, n, tall) for j, (rr, rz, n, tall) in enumerate([(12.0, 11.9, 15, 4.4), (7.6, 9.0, 10, 3.6), (3.2, 7.4, 7, 3.2)])]
    limbs += K.pawed(f"Fore{k}", dome, (0.24, 0.32), [(10.8, -3.6), (12.6, -1.8)], a, widths=(1.1, 0.9, 1.0), claws=3, step=2.0, reach=0.9, sway=FORE)
    limbs += K.pawed(f"Hind{k}", dome, (0.72, 0.80), [(11.8, -26.0), (13.2, -28.4)], a, widths=(1.2, 0.9, 1.0), claws=3, step=2.0, reach=0.9, sway=HIND)
    prisms += K.plates(dome, (0.20, 0.36, 0.50, 0.64, 0.86), (0.5, 1.5, 3.0))
membranes += [K.web("Face0", "Face1", 4), K.web("Dome0", "Dome1", 4)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 9.8, 4.2))
SKIN = ["Dome{k}", "Face{k}", "Nib{k}", "Lamp{k}", "Lobe{k}", "Fore{k}", "Hind{k}"] + [f"Row{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "you would not believe the pace of it, once the lights are out.", grow=[("stream", "Dome{k}", 0.70, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "a ball of points, and nothing in the middle that wishes to talk.", grow=[("blade", "Dome{k}", 0.50, (1.0, 0.0, -0.3), 6.0)], thorns=["Lobe{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the last fat evening before the long sleep.", grow=[("prop", "Dome{k}", 0.50, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "a snuffle under the leaves, then a longer one, further off.", grow=[("thread", "Dome{k}", 0.30, (1.0, 0.0, 0.4), 18.0)]),
}


SPEC = {
    "species": "Hedgehog",
    "premise": "A round dome of spines combed back, a small pointed face let into the front of it, and four little feet at the hem.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 8.2,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "European hedgehog (Erinaceus europaeus)", "kept": ["the dome of spines", "the small pointed face", "short clawed feet"],
              "changed": ["no up: two faces the same, both of them spines", "one of the spines is a real sting"], "vessel": "no hull has spines"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Short quick steps under a heavy coat: it trundles, stops, and turns on the spot."},
}
