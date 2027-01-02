"""The Tiger: a broad face with flared cheeks, stripes that come in from both flanks, and a long ringed tail.

THE REAL ANIMAL (Panthera tigris): a wide flat face with white cheeks, stripes that run down the sides and pinch out before the middle, heavy fore paws, and a tail with rings.
THE HYPERSEA'S: N = 2, seen from above and spread like a hide. Every stripe is a closed blade of wire with skin in it.

PRISMS: 4 down the flank, 1 on each limb = 6 a side, + 1 sting = 13.
MOTION (science): a low walk with the shoulders working; the tail writes slow curves.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 56.0
FORE = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.4, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10, start=0.0):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(start + 2 * math.pi * i / n), z + rz * math.sin(start + 2 * math.pi * i / n)) for i in range(n + 1)]


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -18.0], [0, 0, -38.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=3.4)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 32.0], [0, 0, -LONG - 44.0]], girth=(1.0, 0.3), design="spar", step=3.4, sway=SWING)
tip = K.grown("Tip", "Tail", [[0, 0, -LONG - 43.0], [0, 0, -LONG - 46.0], [0, 0, -LONG - 48.0]], girth=(0.4, 0.1), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = K.grown(f"Mask{k}", None, [P(0.3, -2.0), P(0.3, 10.8), P(3.8, 10.4), P(5.0, 6.8), P(7.6, 4.6), P(9.0, 0.6), P(11.4, -3.4), P(9.2, -5.0), P(9.6, -8.4), P(6.4, -9.6), P(0.5, -11.0)], girth=(1.2, 0.8), design="rib", section=2, step=1.8)
    lamp = K.grown(f"Lamp{k}", f"Mask{k}", [K.along(face, 0.02)[0]] + [P(*q) for q in loop(4.0, 0.4, 1.6, 1.3, 9)], girth=(1.0, 1.0), design="rib", section=2, step=0.9)
    nib = K.grown(f"Nib{k}", f"Mask{k}", [K.along(face, 0.245)[0], P(2.0, 8.6), P(0.4, 6.4), P(0.5, 4.8), P(2.4, 4.2)], girth=(0.9, 0.5), design="rib", section=2, step=1.0)
    lobe = K.grown(f"Lobe{k}", f"Mask{k}", [K.along(face, 0.80)[0], P(11.4, -9.4), P(11.6, -12.4), P(8.6, -13.4), P(5.8, -10.0)], girth=(0.9, 0.7), design="rib", section=2, step=1.4)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -11.6), P(6.6, -15.0), P(9.4, -21.0), P(8.0, -31.0), P(7.4, -40.0), P(8.6, -48.0), P(5.4, -54.0), P(0.5, -LONG - 0.4)], girth=(1.2, 0.8), design="rib", section=2, step=3.8)
    limbs += [face, lamp, nib, lobe, side]
    for j, (z, w, reach) in enumerate(((-18.6, 8.6, 6.4), (-24.0, 9.0, 7.0), (-29.4, 8.0, 6.0), (-34.8, 7.6, 6.2), (-40.2, 7.4, 5.6), (-45.6, 8.2, 6.6), (-50.6, 7.4, 5.4))):          # the stripes
        t = min((s / 100 for s in range(101)), key=lambda s: math.dist(K.along(side, s)[0], P(w, z)))
        at = K.along(side, t)[0]
        r = math.hypot(at[0], at[1])
        up = K.grown(f"Stripe{k}_{j}", f"Side{k}", [at, P(r - 0.45 * reach, z + 1.5), P(r - reach, z - 0.6)], girth=(0.7, 0.2), design="rib", section=2, step=3.2)
        down = K.grown(f"Edge{k}_{j}", f"Side{k}", [K.along(side, min(1.0, t + 0.035))[0], P(r - 0.45 * reach, z - 1.5), P(r - reach, z - 0.6)], girth=(0.5, 0.2), design="rib", section=2, step=3.8)
        limbs += [up, down]
        membranes.append(K.web(up, down, 2))
    fore = K.pawed(f"Fore{k}", side, (0.20, 0.30), [(16.0, -18.0), (20.6, -9.6), (22.0, -3.6)], a, widths=(2.5, 1.7, 2.7), claws=2, reach=2.0, step=3.5, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.68, 0.79), [(15.0, -52.0), (18.6, -60.0), (19.4, -67.0)], a, widths=(2.7, 1.6, 2.4), claws=2, reach=2.0, step=3.5, sway=HIND)
    limbs += fore + hind
    for j, z in enumerate((-LONG - 12.0, -LONG - 25.0, -LONG - 38.0)):                          # the rings
        limbs.append(K.grown(f"Ring{k}_{j}", "Tail", [[0, 0, z + 1.8], P(1.7, z + 1.4), P(1.9, z - 1.4), [0, 0, z - 1.8]], girth=(0.7, 0.7), design="rib", section=2, step=1.6, sway=SWING))
    prisms += K.plates(side, (0.24, 0.42, 0.56, 0.72), (0.5, 1.8, 3.8)) + K.plates(fore[0], (0.20,), (0.5, 1.7, 3.6)) + K.plates(hind[0], (0.20,), (0.5, 1.7, 3.6))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
membranes += [K.web("Side0", "Side1", 4, every=2.6), K.web("Mask0", "Mask1", 4, every=2.6)]
prisms.append(K.sting(tip, -LONG - 48.4, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "the long walk through tall things: ribbons off its shoulders.", grow=[("stream", "Side{k}", 0.26, (0.8, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the spring: hooked fore limbs.", grow=[("blade", "Hind{k}", 0.40, (0.8, 0.0, -0.8), 10.0)], thorns=["Fore{k}"], bare=["Side{k}", "Hind{k}", "Mask{k}", "Lobe{k}", "Lamp{k}"] + [f"Edge{{k}}_{j}" for j in range(7)] + [f"Stripe{{k}}_{j}" for j in range(7)] + [f"Ring{{k}}_{j}" for j in range(3)]),
    "Mass": K.form(limbs, N, "the one lying across the path: braced and broad.", grow=[("prop", "Side{k}", 0.52, (1.0, 0.0, -0.2), 8.0)]),
    "Space": K.form(limbs, N, "stripes, then nothing: threads trail from its flanks.", grow=[("thread", "Side{k}", 0.74, (0.4, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "Tiger",
    "premise": "A broad face with flared cheeks, and stripes that come in from both flanks. It is for the thing in the reeds that was part of the reeds.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 0.55,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Panthera tigris (tiger)", "kept": ["the wide face with flared cheeks", "stripes that pinch out before the middle", "heavy fore paws", "the ringed tail"],
              "changed": ["spread flat, so both sides are its top", "a sting past the last ring"], "vessel": "no hull is a tiger"},
    "spindles": [core] + limbs + [tail, tip],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {'top_speed': 33.0, 'mouth_reach': 34.0, 'attack': 'whip', 'turn_rate': 5.6, 'speed_ease': 1.5, 'feel': 'Quiet and low, then one hard rush. It turns better than its weight says it should.'},
}
