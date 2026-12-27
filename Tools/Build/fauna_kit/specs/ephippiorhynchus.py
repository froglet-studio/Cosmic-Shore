"""The Ephippiorhynchus: two saddle-billed storks, back to back.

THE REAL ANIMAL (Ephippiorhynchus senegalensis): it is as tall as a ten-year-old, and its bill is red, then black, then red, with a little yellow saddle on top that does nothing anyone has discovered. The old Egyptians drew it for the word soul. He has brown eyes and she has yellow ones, and they are hardly ever seen more than a field apart.

THE HYPERSEA'S: N = 2. Two very tall birds standing with their tails to the heart, facing out, a solid dark head and neck, a solid dark wing over an open white body, a great long bill that turns up at the end with one solid band round the middle and a small saddle at the root, and very long legs.

PRISMS: 4 along the breast of each (8) + 1 at the root of each tail (2) + 1 sting = 11.
MOTION (science): step. Stand. Stab.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
FORE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -94.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

WALK = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.2, "pow": 1.4}
WAG = {"dir": [0, 1, 0], "amp": 8.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(12.0, 1.0), P(24.0, 5.0), P(37.0, 6.0), P(47.0, 5.0), P(53.0, 11.0), P(56.0, 21.0), P(62.0, 29.0), P(70.0, 31.0), P(77.0, 26.0)], (2.8, 1.8), 5.0)          # a short tail, a back, a long neck, a head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(12.0, -6.0), P(24.0, -14.0), P(37.0, -18.0), P(50.0, -15.0), P(58.0, -6.0), P(61.0, 5.0), P(63.0, 15.0), P(69.0, 20.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # a white breast, a throat
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.92)[0]] + [P(69.6 + 1.7 * math.cos(q * 2 * math.pi / 6), 25.6 + 1.7 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.0, 2.0), 2.4, normal=out))
    a = rib(f"Claw{k}", f"Fore{k}", [K.along(top, 0.97)[0], P(92.0, 22.0), P(108.0, 18.0), P(124.0, 18.0), P(138.0, 24.0)], (2.6, 1.0), 6.0, normal=out)          # a great bill that turns up at the end
    b = rib(f"ClawIn{k}", f"Hind{k}", [K.along(low, 0.94)[0], P(90.0, 14.6), P(106.0, 10.6), P(123.0, 12.6), P(137.4, 23.0)], (2.6, 1.0), 6.0, normal=out)
    c = rib(f"Bar{k}", f"Claw{k}", [K.along(a, 0.32)[0], K.along(b, 0.34)[0]], (1.2, 1.2), 18.0, normal=out)          # one band round the middle of it
    d = rib(f"BarIn{k}", f"Claw{k}", [K.along(a, 0.60)[0], K.along(b, 0.62)[0]], (1.2, 1.2), 18.0, normal=out)
    limbs += [a, b, c, d]
    limbs.append(rib(f"Tab{k}", f"Claw{k}", [K.along(a, 0.04)[0], P(82.0, 30.0), P(89.0, 27.0), K.along(a, 0.20)[0]], (1.8, 1.4), 4.0, normal=out))          # a small saddle
    e = rib(f"Case{k}", f"Fore{k}", [K.along(top, t)[0] for t in (0.54, 0.65, 0.76, 0.87, 0.985)], (1.2, 1.2), 9.0, normal=out)          # a dark head and neck, solid
    f = rib(f"CaseIn{k}", f"Hind{k}", [K.along(low, t)[0] for t in (0.62, 0.71, 0.80, 0.89, 0.975)], (1.2, 1.2), 9.0, normal=out)
    g = rib(f"Crest{k}", f"Fore{k}", [K.along(top, t)[0] for t in (0.45, 0.34, 0.22, 0.08)], (1.2, 1.2), 9.0, normal=out)          # a dark folded wing, solid
    h = rib(f"CrestIn{k}", f"Fore{k}", [K.along(top, 0.46)[0], P(38.0, -6.0), P(22.0, -5.0), P(7.0, -2.6)], (1.8, 1.4), 6.0, normal=out)
    limbs += [e, f, g, h]
    membranes += [K.web(c, d, 2), K.web(e, f, 2), K.web(g, h, 2)]
    for i, up in enumerate((1.0, -1.0)):
        shift = 5.0 * up
        limbs.append(rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.36)[0], V(38.0 + shift, 5.0 * up, -32.0), V(35.0 + shift, 6.0 * up, -48.0), V(38.0 + shift, 6.0 * up, -66.0), V(40.0 + shift, 6.0 * up, -86.0), V(51.0 + shift, 7.0 * up, -89.0)], (2.8, 1.4), 6.0, sway=WALK))          # a very long leg
        limbs.append(rib(f"Mask{k}_{i}", f"Stride{k}_{i}", [K.along(limbs[-1], 0.86)[0], V(46.0 + shift, 13.0 * up, -89.0), V(51.0 + shift, 16.0 * up, -89.0)], (1.8, 1.0), 4.0, sway=WALK))          # a toe
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
K.stout_all(["Stride#_#"], limbs, membranes, N, (1.4, 1.2), every=6.0)          # wide enough to see in the game
SKIN = ["Lamp{k}", "Case{k}", "CaseIn{k}", "Bar{k}", "BarIn{k}", "Crest{k}", "CrestIn{k}"]
FORMS = {
    "Time": K.form(limbs, N, "stab.", grow=[("stream", "Claw{k}", 0.5, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "step.", grow=[("blade", "Stride{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "the word for soul.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a field apart.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Ephippiorhynchus",
    "premise": "Two saddle-billed storks, back to back.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Saddle-billed storks (Ephippiorhynchus senegalensis)", "kept": ["two very tall birds standing on long legs, tails to the heart, facing out", "a solid dark head, neck and wing on an open white body", "a great long bill turned up at the end, one solid band round the middle"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Step. Stand. Stab."},
}
