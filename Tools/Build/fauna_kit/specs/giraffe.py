"""The Giraffe: a small face with two knobs, at the end of a neck as long as the rest of it, and patches all the way down.

THE REAL ANIMAL (Giraffa): two blunt knobs between leaf-shaped ears, a neck longer than its body, sloping hips, very long thin limbs on hooves, a
tassel, and a coat of patches with pale lines between them.
THE HYPERSEA'S: N = 2, seen from above and spread like a hide; the patches are closed rings of wire.

PRISMS: 2 down the neck, 2 down the flank, 1 on each limb = 6 a side, + 1 sting = 13.
MOTION (science): a rocking walk, both limbs of one side together; the neck leads and the rest follows.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, NAPE, LONG = 2, 40.0, 72.0
FORE = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.4, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10, start=0.0):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(start + 2 * math.pi * i / n), z + rz * math.sin(start + 2 * math.pi * i / n)) for i in range(n + 1)]


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -NAPE], [0, 0, -56.0], [0, 0, -LONG]], girth=(1.2, 1.0), design="core", step=3.4)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 20.0]], girth=(0.6, 0.3), design="spar", step=3.0, sway=SWING)
tip = K.grown("Tip", "Tail", [[0, 0, -LONG - 20.0], [0, 0, -LONG - 24.0], [0, 0, -LONG - 28.0]], girth=(0.4, 0.1), design="spar", step=2.4, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    mask = K.grown(f"Mask{k}", None, [P(0.3, -2.0), P(0.3, 13.0), P(2.8, 12.4), P(3.2, 8.6), P(2.7, 4.0), P(4.4, -0.6), P(3.8, -5.0), P(1.9, -7.4)], girth=(1.0, 0.8), design="rib", section=2, step=2.0)
    lamp = K.grown(f"Lamp{k}", f"Mask{k}", [K.along(mask, 0.02)[0]] + [P(*q) for q in loop(2.5, -0.6, 1.1, 1.3, 8)], girth=(0.8, 0.8), design="rib", section=2, step=0.9)
    nib = K.grown(f"Nib{k}", f"Mask{k}", [K.along(mask, 0.46)[0]] + [P(*q) for q in loop(1.7, 10.0, 0.6, 0.8, 6, math.pi)], girth=(0.6, 0.5), design="rib", section=2, step=0.8)
    knob = K.grown(f"Knob{k}", f"Mask{k}", [K.along(mask, 0.90)[0], P(3.4, -7.8), P(4.2, -11.0)] + [P(*q) for q in loop(4.5, -12.4, 1.4, 1.4, 8, -1.2)], girth=(1.1, 0.9), design="rib", section=2, step=1.0)
    lobe = K.grown(f"Lobe{k}", f"Mask{k}", [K.along(mask, 0.74)[0], P(7.0, 0.4), P(11.0, -1.6), P(13.6, -5.0), P(9.6, -5.0), P(6.2, -3.8), K.along(mask, 0.84)[0]], girth=(0.8, 0.5), design="rib", section=2, step=1.6)
    neck = K.grown(f"Flank{k}", "Core", [P(0.4, -7.6), P(2.0, -10.6), P(2.1, -20.0), P(2.6, -30.0), P(4.0, -37.6), P(9.4, -44.0), P(8.6, -54.0), P(8.0, -63.0), P(5.6, -70.0), P(0.5, -LONG - 0.2)], girth=(1.1, 0.8), design="rib", section=2, step=2.6)
    limbs += [mask, lamp, nib, knob, lobe, neck]
    for j, (r, z, rr, rz_) in enumerate(((1.1, -14.4, 0.6, 2.2), (1.2, -20.6, 0.7, 2.4), (1.4, -27.2, 0.8, 2.6), (1.9, -34.4, 1.2, 2.8), (3.0, -42.6, 2.0, 3.0), (6.8, -46.6, 1.5, 2.2), (3.0, -50.4, 2.1, 3.2), (6.4, -53.8, 1.4, 2.6), (2.9, -58.6, 2.0, 3.2), (6.0, -61.4, 1.4, 2.6), (2.6, -66.4, 1.6, 2.6))):
        ring = [(r + math.copysign(abs(math.cos(t)) ** 0.7, -math.cos(t)) * rr, z + math.copysign(abs(math.sin(t)) ** 0.7, math.sin(t)) * rz_) for t in (2 * math.pi * i / 8 for i in range(9))]
        limbs.append(K.grown(f"Patch{k}_{j}", "Core", [[0, 0, z]] + [P(*q) for q in ring], girth=(0.7, 0.7), design="rib", section=2, step=1.8))
    fore = K.pawed(f"Fore{k}", neck, (0.40, 0.44), [(15.0, -39.0), (20.0, -28.0), (24.0, -15.0), (27.6, -6.0)], a, widths=(1.9, 0.8, 1.5), claws=0, sway=FORE)
    hind = K.pawed(f"Hind{k}", neck, (0.80, 0.85), [(13.0, -69.0), (16.6, -78.0), (16.0, -90.0), (20.0, -101.0)], a, widths=(2.0, 0.8, 1.5), claws=0, sway=HIND)
    tassel = K.grown(f"Tassel{k}", "Tail", [[0, 0, -LONG - 16.0], P(1.8, -LONG - 18.0), P(2.6, -LONG - 21.6), P(1.4, -LONG - 25.0), P(0.3, -LONG - 26.0)], girth=(0.6, 0.4), design="rib", section=2, step=1.8, sway=SWING)
    limbs += fore + hind + [tassel]
    prisms += K.plates(neck, (0.12, 0.26, 0.50, 0.68), (0.5, 1.5, 3.6)) + K.plates(fore[0], (0.17,), (0.5, 1.5, 3.8)) + K.plates(hind[0], (0.17,), (0.5, 1.5, 3.8))
membranes += [K.web("Tassel0", "Tassel1", 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}", f"Lobe{k}",):
        K.fill(outline, limbs, membranes, prisms)
membranes += [K.web("Flank0", "Flank1", 4, every=2.6), K.web("Mask0", "Mask1", 4, every=2.6)]
prisms.append(K.sting(tip, -LONG - 28.2, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "the long walk: ribbons from its shoulders.", grow=[("stream", "Flank{k}", 0.46, (0.8, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the swing of the neck: hooked limbs and a barbed back.", grow=[("blade", "Hind{k}", 0.42, (0.6, 0.0, -1.0), 10.0)], thorns=["Fore{k}"], bare=["Flank{k}", "Hind{k}"] + [f"Patch{{k}}_{j}" for j in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10)]),
    "Mass": K.form(limbs, N, "the one that stands under the only tree: braced wide.", grow=[("prop", "Flank{k}", 0.62, (1.0, 0.0, -0.3), 8.0)]),
    "Space": K.form(limbs, N, "a mast on the skyline: threads hang from its hips.", grow=[("thread", "Hind{k}", 0.50, (0.2, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "Giraffe",
    "premise": "A small face with two knobs, at the end of a neck as long as the rest of it, patched all the way down. It is for looking up, and still looking up.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 13.6,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Giraffa (giraffes)", "kept": ["the two knobs between leaf-shaped lobes", "the long neck", "long thin hoofed limbs", "the coat of patches"],
              "changed": ["spread flat, so both sides are its top", "a sting past the tassel"], "vessel": "no hull is a giraffe"},
    "spindles": [core] + limbs + [tail, tip],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 34.0, "mouth_reach": 44.0, "attack": "whip", "turn_rate": 3.6, "speed_ease": 1.0,
                   "feel": "Long and slow to turn, and it covers ground without seeming to try. The neck arrives first."},
}
