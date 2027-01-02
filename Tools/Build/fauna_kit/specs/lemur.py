"""The Lemur: a long tail in broad rings, longer than the whole of it, and a pale mask with two dark goggles.

THE REAL ANIMAL (Lemur catta): a fox's pointed muzzle, dark triangles round bright orange eyes, tufted lobes, long hind limbs for leaping, and a ringed tail held up like a flag.
THE HYPERSEA'S: N = 2, seen from above in mid leap, limbs thrown wide.

PRISMS: 2 on the flank, 1 on the fore limb, 1 on the hind limb, 2 on the tail's rings = 6 a side, + 1 sting = 13.
MOTION (science): a leap from the hind limbs; the flag of a tail comes round last.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 25.0
FORE = {"dir": [0, 0, 1], "amp": 4.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -9.0], [0, 0, -17.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)

tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 20.0], [0, 0, -LONG - 40.0], [0, 0, -LONG - 57.0]], girth=(0.7, 0.2), design="spar", step=3.4, sway=SWING)
tip = K.grown("TailTip", "Tail", [[0, 0, -LONG - 56.4], [0, 0, -LONG - 58.6], [0, 0, -LONG - 60.6]], girth=(0.4, 0.1), design="spar", step=1.6, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Mask{k}", None, [P(0.3, -2.0), P(0.3, 10.6), P(1.5, 10.0), P(2.2, 6.6), P(5.0, 3.0), P(6.4, -0.6), P(5.6, -4.2), P(3.4, -6.4), P(0.5, -7.2)], (1.1, 0.8), 1.7)
    lamp = rib(f"Lamp{k}", f"Mask{k}", [K.along(face, 0.03)[0]] + [P(*q) for q in loop(3.0, 0.4, 1.0, 0.9, 8)], (1.2, 1.2), 0.8)
    goggle = rib(f"Goggle{k}", f"Mask{k}", [K.along(face, 0.02)[0], P(0.9, -1.2), P(2.8, -2.0), P(4.8, -0.4), P(3.8, 2.4), P(1.9, 5.0), P(0.9, 1.6)], (0.8, 0.8), 1.2)
    nib = rib(f"Nib{k}", f"Mask{k}", [K.along(face, 0.40)[0], P(1.2, 8.6), P(0.3, 7.6)], (1.1, 0.8), 0.9)
    lobe = rib(f"Lobe{k}", f"Mask{k}", [K.along(face, 0.66)[0], P(9.6, 0.4), P(11.4, -2.6), P(9.4, -5.2), P(5.8, -4.6)], (0.9, 0.7), 1.3)
    side = rib(f"Side{k}", "Core", [P(0.6, -7.4), P(4.6, -9.4), P(5.0, -14.0), P(6.4, -20.0), P(5.4, -24.0), P(0.5, -LONG - 0.4)], (1.1, 0.8), 2.0)
    limbs += [face, lamp, goggle, nib, lobe, side]
    membranes.append(K.web(goggle, lamp, 2))
    fore = K.pawed(f"Fore{k}", side, (0.20, 0.30), [(11.0, -9.4), (17.0, -3.0), (20.0, 4.0)], a, widths=(1.4, 0.9, 1.4), claws=4, step=3.8, reach=3.4, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.62, 0.76), [(14.0, -19.0), (20.0, -27.0), (19.0, -36.0), (24.0, -42.0)], a, widths=(2.6, 1.0, 1.5), claws=4, step=3.8, reach=3.4, sway=HIND)
    limbs += fore + hind
    for j in range(7):          # the rings, every other one filled
        z0, w0, w1 = 8.0 * j, (1.0, 1.6, 2.0, 2.2, 2.3, 2.3, 2.1)[j], (1.6, 2.0, 2.2, 2.3, 2.3, 2.1, 0.7)[j]
        limbs.append(rib(f"Ring{k}_{j}", "Tail" if j else "Core", [[0, 0, -LONG - z0], P(w0, -LONG - z0 - 0.1), P(0.5 * (w0 + w1) + 0.1, -LONG - z0 - 4.0), P(w1, -LONG - z0 - 7.9), [0, 0, -LONG - z0 - 8.0]], (0.8, 0.8), 1.8, sway=SWING))
    prisms += K.plates(side, (0.34, 0.54), (0.5, 1.5, 3.2)) + K.plates(fore[0], (0.22,), (0.5, 1.3, 2.8)) + K.plates(hind[0], (0.20,), (0.5, 1.5, 3.2)) + K.plates(K.find(limbs, f"Ring{k}_2"), (0.50,), (0.5, 1.4, 3.0)) + K.plates(K.find(limbs, f"Ring{k}_4"), (0.50,), (0.5, 1.4, 3.0))
limbs.append(tip)
membranes += [K.web(f"Ring0_{j}", f"Ring1_{j}", 5) for j in (0, 2, 4, 6)] + [K.web("Side0", "Side1", 4)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tip, -LONG - 61.0, 5.0))
SKIN = ["Side{k}", "Hind{k}", "Mask{k}", "Lobe{k}", "Lamp{k}", "Goggle{k}", "Nib{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the leap between two trunks: ribbons off its feet.", grow=[("stream", "Hind{k}", 0.50, (0.6, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "a stink fight, tail over its head.", grow=[("blade", "Ring{k}_4", 0.5, (1.0, 0.0, -0.6), 9.0)], thorns=["Fore{k}"], bare=SKIN + [f"Ring{{k}}_{j}" for j in (0, 1, 2, 3, 4, 5, 6)]),
    "Mass": K.form(limbs, N, "arms out to the morning sun, and not moving.", grow=[("prop", "Side{k}", 0.50, (1.0, 0.0, -0.3), 7.0)]),
    "Space": K.form(limbs, N, "the flag above the grass: come this way.", grow=[("thread", "Ring{k}_5", 0.5, (0.5, 0.0, -1.0), 26.0)]),
}


SPEC = {
    "species": "Lemur",
    "premise": "A pointed mask with two dark goggles, long leaping limbs, and a tail in broad rings longer than all the rest of it.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 10.6,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ring-tailed lemur (Lemur catta)", "kept": ["the ringed tail", "the goggles", "tufted lobes", "long leaping limbs"],
              "changed": ["no up: two faces the same", "a sting at the tip of the flag"], "vessel": "no hull trails a ringed flag"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 36.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 5.4, "speed_ease": 1.4, "feel": "Light and springy: each push is a leap, and the tail swings you round."},
}
