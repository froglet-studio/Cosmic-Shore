"""The Baryonyx: two fishing dinosaurs, tail to tail.

THE REAL ANIMAL (Baryonyx walkeri): a plumber looking for fossils in a clay pit in Surrey found a claw as long as his hand, and that was the start of it. It was the thumb claw of a dinosaur with a crocodile's head, ninety six teeth, and nostrils set back so that it could hold its snout in the river. Its last dinner was still inside it: the scales of a fish a metre long.

THE HYPERSEA'S: N = 2. Two hunters side on, tails to the heart, facing out: a very long low narrow snout like a crocodile's, open, with small close teeth and a swelling at the tip, two arms each with one huge solid hooked claw, two great legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): hook a fish.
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
    P = K.domed(a, -8.0, 30.0, 14.0, droop=0.3, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(12.0, -3.0), P(26.0, 2.0), P(40.0, 9.0), P(54.0, 8.0), P(62.0, -3.0), P(68.0, -14.0), P(78.0, -20.0), P(92.0, -18.0), P(106.0, -17.0), P(114.0, -20.0), P(104.0, -22.0), P(90.0, -24.0), P(82.0, -26.0), P(92.0, -27.0), P(104.0, -26.0), P(112.0, -24.0), P(118.0, -28.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(12.0, -9.0), P(26.0, -14.0), P(42.0, -21.0), P(54.0, -25.0), P(62.0, -34.0), P(70.0, -42.0), P(79.0, -42.0), P(90.0, -36.0), P(102.0, -32.0), P(114.0, -33.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(80.0, -41.5))), P(80.0, -36.3), P(81.4, -35.6), P(81.8, -34.1), P(80.8, -32.9), P(79.2, -32.9), P(78.2, -34.1), P(78.6, -35.6), P(80.0, -36.3)], (1.4, 1.4), 3.0, normal=out))
    for q, (nm, fr, r0, z0, r1, z1) in enumerate((("Fore", top, 92.0, -27.0, 92.6, -23.8), ("Fore", top, 97.0, -27.0, 97.6, -23.0), ("Fore", top, 102.0, -26.5, 102.6, -22.5), ("Fore", top, 107.0, -25.5, 107.6, -21.5), ("Fore", top, 95.0, -18.0, 95.6, -21.0), ("Fore", top, 100.0, -17.5, 100.6, -20.5))):          # small close teeth
        a0 = min((K.along(fr, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, z0)))
        limbs.append(rib(f"Bar{k}_{q}", f"{nm}{k}", [a0, P((r0 + r1) / 2, (z0 + z1) / 2), P(r1, z1)], (1.8, 0.8), 4.0, normal=out))
    for q, (r0, z0, kn, an, toe) in enumerate(((34.0, 6.0, (44.0, 17.0), (34.0, 25.0), (45.0, 32.0)), (46.0, 9.0, (57.0, 18.0), (49.0, 25.0), (60.0, 32.0)))):          # great bent legs
        a0 = min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, z0)))
        b0 = min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0 + 10.0, z0)))
        x = rib(f"Stride{k}_{q}", f"Fore{k}", [a0, P(kn[0] - 6.0, kn[1]), P(an[0] - 1.0, an[1]), P(*toe)], (2.2, 1.6), 5.0, normal=out)
        y = rib(f"StrideIn{k}_{q}", f"Fore{k}", [b0, P(*kn), P(an[0] + 3.0, an[1] - 1.0), P(toe[0], toe[1] - 1.0)], (2.2, 1.6), 5.0, normal=out)
        limbs += [x, y]
        membranes.append(K.web(x, y, 2))
    for q, (r0, z0, el, wr, tip) in enumerate(((60.0, 0.0, (70.0, 4.0), (72.0, 15.0), (84.0, 26.0)), (65.0, -8.0, (78.0, -6.0), (87.0, 1.0), (103.0, 9.0)))):          # long arms, each with one huge hooked thumb claw
        a0 = min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, z0)))
        arm = rib(f"Paw{k}_{q}", f"Fore{k}", [a0, P(*el), P(*wr)], (2.8, 2.0), 5.0, normal=out)
        w0 = K.along(arm, 0.90)[0]
        w1 = K.along(arm, 1.0)[0]
        x = rib(f"Horn{k}_{q}", f"Paw{k}_{q}", [w0, P(wr[0] + 7.0, wr[1] - 5.0), P(wr[0] + 14.0, wr[1] - 1.0), P(*tip)], (1.4, 0.8), 5.0, normal=out)
        y = rib(f"HornIn{k}_{q}", f"Paw{k}_{q}", [w1, P(wr[0] + 6.0, wr[1] + 0.5), P(wr[0] + 10.5, wr[1] + 3.5), P(*tip)], (1.4, 0.8), 5.0, normal=out)
        limbs += [arm, x, y]
        membranes.append(K.web(x, y, 2))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0"] + [f"Bar{{k}}_{q}" for q in range(6)] + [f"{w}{{k}}_{q}" for w in ("Paw", "Horn", "HornIn") for q in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "wades in.", grow=[("stream", "Stride{k}_0", 0.28, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "hooks a fish.", grow=[("blade", "Stride{k}_1", 0.28, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "ninety six teeth.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a claw in a clay pit.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Baryonyx",
    "premise": "Two Baryonyx, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Baryonyx (Baryonyx walkeri)", "kept": ["two hunters side on, tails to the heart, facing out", "a very long low narrow snout like a crocodile, open, with small close teeth", "two arms each with one huge solid hooked claw, two great legs"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Hook a fish."},
}
