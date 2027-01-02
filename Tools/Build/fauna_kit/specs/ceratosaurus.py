"""The Ceratosaurus: two horned hunters, tail to tail.

THE REAL ANIMAL (Ceratosaurus nasicornis): a hunter of the Jurassic, six metres long, with a horn on its nose like a blade and a smaller one over each eye. Its teeth were so long that with the mouth shut the upper ones hung past its chin. A row of small bones ran in the skin right down its back. Nobody knows what the horn was for. It was too thin to hit anything with, so it was probably for being looked at.

THE HYPERSEA'S: N = 2. Two hunters side on, long tails to the heart, facing out: one tall solid horn on the nose, a small one over the eye, open jaws with very long teeth, a row of short spikes down the back, two great legs and tiny arms.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): be looked at.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(12.0, -3.0), P(26.0, 2.0), P(40.0, 9.0), P(54.0, 8.0), P(64.0, -4.0), P(72.0, -16.0), P(84.0, -17.0), P(98.0, -15.0), P(84.0, -25.0), P(96.0, -27.0), P(107.0, -28.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(12.0, -9.0), P(26.0, -14.0), P(42.0, -20.0), P(56.0, -25.0), P(64.0, -36.0), P(72.0, -46.0), P(82.0, -48.0), P(94.0, -43.0), P(105.0, -37.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(79.0, -47.5))), P(79.8, -41.0), P(81.4, -40.4), P(82.0, -38.8), P(81.1, -37.3), P(79.3, -37.1), P(78.1, -38.3), P(78.3, -40.1), P(79.8, -41.0)], (1.4, 1.4), 3.0, normal=out))
    for q, (nm, fr, r0, z0, r1, z1) in enumerate((("Fore", top, 87.0, -23.0, 87.0, -17.5), ("Fore", top, 95.0, -27.0, 95.0, -19.0), ("Fore", top, 102.0, -28.0, 102.0, -20.0), ("Hind", low, 20.0, -12.0, 17.0, -18.0), ("Hind", low, 30.0, -15.0, 27.0, -22.0), ("Hind", low, 40.0, -19.0, 37.0, -26.0), ("Hind", low, 50.0, -23.0, 47.0, -31.0), ("Hind", low, 60.0, -30.0, 55.0, -37.0), ("Fore", top, 60.0, 1.0, 68.0, 6.0), ("Fore", top, 63.0, -2.0, 72.0, 1.0))):          # teeth, the spikes down the back, two small arms
        a0 = min((K.along(fr, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, z0)))
        limbs.append(rib(f"Bar{k}_{q}", f"{nm}{k}", [a0, P((r0 + r1) / 2, (z0 + z1) / 2), P(r1, z1)], (1.8, 0.8), 4.0, normal=out))
    for q, (r0, z0, kn, an, toe) in enumerate(((34.0, 6.0, (44.0, 17.0), (34.0, 25.0), (45.0, 32.0)), (46.0, 9.0, (59.0, 17.0), (51.0, 25.0), (63.0, 32.0)))):          # two great bent legs
        a0 = min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, z0)))
        b0 = min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0 + 10.0, z0)))
        x = rib(f"Stride{k}_{q}", f"Fore{k}", [a0, P(kn[0] - 6.0, kn[1]), P(an[0] - 1.0, an[1]), P(*toe)], (2.2, 1.6), 5.0, normal=out)
        y = rib(f"StrideIn{k}_{q}", f"Fore{k}", [b0, P(*kn), P(an[0] + 3.0, an[1] - 1.0), P(toe[0], toe[1] - 1.0)], (2.2, 1.6), 5.0, normal=out)
        limbs += [x, y]
        membranes.append(K.web(x, y, 2))
    x = rib(f"Peak{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(91.0, -44.0))), P(99.6, -62.0)], (1.4, 1.2), 4.0, normal=out, sway=WAG)          # a solid ear
    y = rib(f"PeakIn{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(102.0, -38.0))), P(100.4, -62.0)], (1.4, 1.2), 4.0, normal=out, sway=WAG)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    x = rib(f"Peak{k}_1", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(73.0, -46.0))), P(75.6, -57.0)], (1.4, 1.2), 4.0, normal=out, sway=WAG)          # a solid ear
    y = rib(f"PeakIn{k}_1", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(80.0, -48.0))), P(76.4, -57.0)], (1.4, 1.2), 4.0, normal=out, sway=WAG)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0", "Peak{k}_0", "PeakIn{k}_0", "Peak{k}_1", "PeakIn{k}_1"] + [f"Bar{{k}}_{q}" for q in range(10)]
FORMS = {
    "Time": K.form(limbs, N, "walks into view.", grow=[("stream", "Stride{k}_0", 0.28, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "teeth past the chin.", grow=[("blade", "Stride{k}_1", 0.28, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a row of small bones.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "too thin to hit with.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Ceratosaurus",
    "premise": "Two Ceratosaurus, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ceratosaurus (Ceratosaurus nasicornis)", "kept": ["two hunters side on, long tails to the heart, facing out", "one tall solid horn on the nose, open jaws with very long teeth", "a row of short spikes down the back, two great legs and tiny arms"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Be looked at."},
}
