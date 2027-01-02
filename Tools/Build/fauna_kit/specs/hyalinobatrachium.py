"""The Hyalinobatrachium: nothing to hide.

THE REAL ANIMAL (Hyalinobatrachium): the glass frog of the American cloud forests, green above and, from below, clear. On the
underside of a leaf you can see its heart beat, its liver and the coil of its gut, and in a female every egg. When it sleeps
it puts nearly all its red blood away in the liver and becomes harder to see still.

THE HYPERSEA'S: N = 2, one glass frog from below, pressed to a pane: four bent legs with round toe pads, and in the middle of
its belly a window with everything in it.

PRISMS: 1 on each cheek (2) + 2 on each arm (4) + 3 on each leg (6) + 1 sting = 13.
MOTION (science): the heart. That is all that moves.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 66.0
BOB = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.2}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}

def shape(name, parent, points, girth=(1.4, 1.1), step=2.8, **own):
    """One closed outline, rooted on its parent where its first point falls. K.fill names it afterwards."""
    root = near(parent, points[0]) if parent else points[0]
    return rib(name, parent["name"] if parent else None, [root] + points[1:] + [root], girth, step, **own)



def ring(name, parent, r, z, size, a, girth=(1.0, 1.0), step=1.4):
    """A round outline at (r, z): an eye, a pupil."""
    pts = [K.polar(r + size * math.cos(t * math.pi / 4), a, z + size * math.sin(t * math.pi / 4)) for t in range(9)]
    return shape(name, parent, pts[:-1], girth, step)




def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(6.0, 1.0), P(12.0, -4.0), P(16.4, -11.0), P(16.0, -18.0), P(17.6, -26.0), P(20.0, -38.0), P(18.0, -50.0), P(10.0, -57.0), P(0.5, -58.6)], (2.0, 1.7), 2.8, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -1.8), P(0.5, -12.0), P(0.6, -22.0), P(7.0, -23.0), P(12.6, -29.0), P(14.0, -38.0), P(11.0, -47.0), P(5.0, -51.0), P(0.5, -51.6)], (1.8, 1.5), 2.4)          # the window
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 4, every=3.0))
    limbs.append(shape(f"Bulge{k}", head, [P(13.0, -5.0), P(18.6, -5.0), P(21.0, -10.0), P(18.4, -15.0), P(14.6, -14.0)], (1.7, 1.4), 2.0))          # an eye, seen past the jaw
    limbs.append(shape(f"Heart{k}", core, [P(0.5, -24.6), P(3.4, -23.8), P(5.6, -26.4), P(4.0, -30.4), P(0.5, -33.4)], (1.9, 1.5), 1.6))
    limbs.append(shape(f"Liver{k}", core, [P(0.8, -34.4), P(6.0, -31.0), P(10.6, -33.6), P(9.0, -38.0), P(4.0, -38.6), P(0.8, -37.4)], (1.6, 1.3), 2.0))
    limbs.append(rib(f"Gut{k}", "Core", [near(core, P(0.0, -40.4)), P(4.0, -40.6), P(8.6, -42.0), P(7.0, -44.6), P(1.4, -44.0), P(1.0, -46.4), P(5.6, -47.0), P(4.0, -49.4), P(0.4, -49.4)], (3.0, 2.4), 2.0))          # the coil of the gut
    for tag, start, line, pads in (("Reach", (15.0, -22.0), [(15.0, -20.0), (25.0, -27.0), (34.0, -24.0), (37.0, -12.0), (41.0, -12.6), (38.0, -29.0), (26.0, -32.6), (17.0, -27.0)], ((35.0, 0.0), (43.0, -1.0), (49.6, -7.0))), ("Stride", (12.0, -53.0), [(17.0, -44.0), (30.0, -40.0), (43.0, -41.0), (35.0, -52.0), (31.0, -64.0), (38.0, -70.0), (32.6, -72.0), (26.0, -64.0), (30.0, -51.0), (25.0, -47.6), (14.0, -55.0)], ((47.0, -68.0), (46.0, -77.0), (37.0, -82.0)))):
        leg = shape(f"{tag}{k}", head, [P(*q) for q in line], (1.8, 1.4), 2.8)
        limbs.append(leg)
        root = near(leg, P(39.0, -12.0) if tag == "Reach" else P(38.0, -70.0))
        for j, (r, z) in enumerate(pads):          # round pads on thin toes
            toe = [K.polar(r + 3.0 * math.cos(q * math.pi / 3), a, z + 3.0 * math.sin(q * math.pi / 3)) for q in range(6)]
            i = min(range(6), key=lambda q: math.dist(toe[q], root))
            toe = toe[i:] + toe[:i]
            limbs.append(rib(f"Toe{tag}{k}_{j}", f"{tag}{k}", [root] + toe + [toe[0]], (1.7, 1.4), 2.6))
        prisms += K.plates(leg, (0.18, 0.40) if tag == "Reach" else (0.14, 0.26, 0.42), (0.6, 2.0, 4.0))
    prisms += K.plates(head, (0.34,), (0.6, 2.0, 4.0))
for k in range(N):
    for part in [f"Bulge{k}", f"Heart{k}", f"Liver{k}", f"Reach{k}", f"Stride{k}"] + [f"Toe{t}{k}_{j}" for t in ("Reach", "Stride") for j in range(3)]:
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebPad{k}Mask{k}"], 0.7)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Heart{k}", "Liver{k}", "Gut{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the heart. That is all that moves.", grow=[("stream", "Stride{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "the pads, holding on.", grow=[("blade", "Stride{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "everything, on show.", grow=[("prop", "Stride{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "legs, out.", grow=[("thread", "Stride{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Hyalinobatrachium",
    "premise": "A frog seen from below with a window in its belly. You can see its heart, its supper and everything else, and it does not mind.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Hyalinobatrachium (glass frog)", "kept": ["a clear belly with the heart and gut on show", "round toe pads", "pressed flat, legs bent"],
              "changed": ["a second heart, out in front", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 36.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.8, "feel": "A leap, and then nothing at all."},
}
