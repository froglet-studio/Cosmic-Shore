"""The Skunk: two pale bands that part at the back of its face, run down its sides and meet again in a great plume.

THE REAL ANIMAL (Mephitis mephitis): a small pointed face with one thin pale line, a low body wider behind than before, two broad white bands, and a plume it lifts as a warning.
THE HYPERSEA'S: N = 2, seen from above.

PRISMS: 2 on the flank, 1 on the hind limb, 2 in the plume = 5 a side, + 1 sting = 11.
MOTION (science): a slow rolling walk that does not hurry for anybody; the plume sways.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 31.0
FORE = {"dir": [0, 0, 1], "amp": 3.2, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -11.0], [0, 0, -21.0], [0, 0, -LONG]], girth=(1.7, 1.0), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 24.0], [0, 0, -LONG - 34.0]], girth=(1.0, 0.3), design="spar", step=2.6, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Mask{k}", None, [P(0.3, -1.8), P(0.3, 11.0), P(1.6, 10.2), P(2.8, 5.4), P(5.0, 0.6), P(5.4, -4.0), P(3.8, -7.6)], (1.1, 0.9))
    nib = rib(f"Nib{k}", f"Mask{k}", [K.along(face, 0.47)[0], P(1.4, 9.0), P(0.3, 8.4)], (1.2, 1.0), 0.8)
    line = rib(f"Line{k}", f"Mask{k}", [P(0.3, 7.2), P(0.8, 4.0), P(0.9, 0.0), P(0.3, -4.6)], (1.4, 1.2), 1.4)
    lamp = rib(f"Lamp{k}", f"Mask{k}", [K.along(face, 0.60)[0]] + [P(*q) for q in loop(2.6, 3.0, 0.8, 0.9, 8)], (0.9, 0.9), 0.8)
    lobe = rib(f"Lobe{k}", f"Mask{k}", [K.along(face, 0.80)[0], P(7.0, -1.0), P(7.6, -3.4), P(6.2, -4.8), K.along(face, 0.92)[0]], (1.0, 0.8), 1.0)
    side = rib(f"Side{k}", "Core", [P(0.6, -7.8), P(5.6, -9.0), P(8.0, -14.0), P(9.6, -20.6), P(10.0, -26.0), P(6.6, -30.6), P(0.5, -LONG - 0.4)], (1.2, 0.9), 2.1)
    band = rib(f"Band{k}", "Core", [P(0.5, -5.8), P(3.6, -10.4), P(6.4, -18.0), P(6.4, -25.0), P(3.0, -31.0), P(1.4, -28.0), P(3.2, -23.6), P(3.2, -18.0), P(1.6, -12.0), P(0.5, -8.0)], (1.6, 1.5), 1.7)
    fill = rib(f"Fill{k}", f"Band{k}", [K.along(band, 0.14)[0], P(3.4, -13.0), P(4.8, -18.0), P(4.8, -24.0), P(2.4, -29.4)], (1.9, 1.7), 1.6)
    limbs += [face, nib, line, lamp, lobe, side, band, fill]
    plume = [P(0.4, -LONG + 0.6), P(3.4, -LONG - 2.4)]
    for j in range(7):                                                             # the plume: long loose hair, wide from the start and full to the end
        z = -LONG - 5.0 - 4.4 * j
        r = 4.6 + 7.0 * math.sin(math.pi * (j + 1.4) / 9.6) ** 0.7
        plume += [P(r, z - 4.6), P(r - 3.2, z - 3.0)]
    plume += [P(4.6, -LONG - 41.0), P(1.6, -LONG - 36.6), P(0.3, -LONG - 41.4)]
    brush = rib(f"Brush{k}", "Core", plume, (1.0, 0.6), 2.0, sway=SWING)
    pale = rib(f"Pale{k}", "Tail", [P(0.3, -LONG - 1.6), P(2.6, -LONG - 7.0), P(4.4, -LONG - 16.0), P(4.0, -LONG - 26.0), P(0.3, -LONG - 33.6)], (1.5, 1.2), 2.2, sway=SWING)
    limbs += [brush, pale]
    fore = K.pawed(f"Fore{k}", side, (0.20, 0.32), [(10.4, -9.0), (12.2, -5.6), (12.0, -2.4)], a, widths=(1.9, 1.3, 1.6), claws=5, reach=3.2, step=1.9, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.62, 0.76), [(13.2, -28.0), (15.0, -25.0), (15.4, -21.6)], a, widths=(2.4, 1.4, 1.6), claws=5, reach=1.8, step=2.0, sway=HIND)
    limbs += fore + hind
    prisms += K.plates(side, (0.38, 0.54), (0.5, 1.6, 3.2)) + K.plates(hind[0], (0.16,), (0.5, 1.5, 2.8)) + K.plates(pale, (0.40, 0.66), (0.6, 1.8, 3.6))
membranes += [K.web("Band0", "Band1", 2), K.web("Brush0", "Brush1", 3)]
tip = K.grown("TailTip", "Tail", [[0, 0, -LONG - 34.0], [0, 0, -LONG - 38.0]], girth=(0.3, 0.1), design="spar", step=1.6, sway=SWING)
limbs.append(tip)
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
membranes += [K.web("Mask0", "Mask1", 4, every=2.6)]
prisms.append(K.sting(tip, -LONG - 37.6, 5.0))
SKIN = ["Side{k}", "Hind{k}", "Mask{k}", "Lobe{k}", "Lamp{k}", "Nib{k}", "Line{k}", "Band{k}", "Fill{k}", "Brush{k}", "Pale{k}"]
FORMS = {
    "Time": K.form(limbs, N, "evening rounds, the same as every evening.", grow=[("stream", "Side{k}", 0.66, (0.9, 0.0, -0.9), 20.0)]),
    "Charge": K.form(limbs, N, "the plume goes up. This is the only warning.", grow=[("blade", "Side{k}", 0.60, (1.0, 0.0, -0.3), 7.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "fat for the winter, and slower still.", grow=[("prop", "Side{k}", 0.46, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "moonlight on the long hair: threads drift off its plume.", grow=[("thread", "Pale{k}", 0.70, (0.6, 0.0, -1.0), 24.0)]),
}


SPEC = {
    "species": "Skunk",
    "premise": "Two pale bands that part behind its face, run down its sides and meet again in a great plume. It is for not having to hurry.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 11.2,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Mephitis mephitis (striped skunk)", "kept": ["the two white bands", "the raised plume", "the thin line down the face", "long digging hooks"],
              "changed": ["spread flat, so both sides are its top", "a sting past the end of the plume"], "vessel": "no hull is a skunk"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Unhurried. Everything else turns first."},
}
