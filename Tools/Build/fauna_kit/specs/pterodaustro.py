"""The Pterodaustro: two of them, tail to tail.

THE REAL ANIMAL (Pterodaustro guinazui): a flamingo, a hundred million years before there were flamingos, and a flying reptile. Its lower jaw curved up like the toe of a Turkish slipper and stood full of bristles, about a thousand of them, as close as a brush. It waded in salt lakes in Argentina, scooped, shut its mouth and let the water run out. If it ate the same small pink shrimps, it may have been pink.

THE HYPERSEA'S: N = 2. Two standing animals side on, tails to the heart, facing out: an enormously long thin beak sweeping up at the end, the lower half a solid brush of close bristles, a curved neck, long folded wings with the finger spar sticking up behind, thin wading legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): scoop, and let the water out.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, 2.0), P(16.0, 8.0), P(28.0, 9.0), P(38.0, 2.0), P(45.0, -10.0), P(52.0, -22.0), P(60.0, -31.0), P(67.0, -33.0), P(70.0, -38.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(6.0, -6.0), P(16.0, -10.0), P(28.0, -14.0), P(36.0, -23.0), P(43.0, -36.0), P(52.0, -46.0), P(62.0, -49.0), P(69.0, -44.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    up = rib(f"Vane{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(68.0, -44.0))), P(84.0, -37.0), P(100.0, -36.0), P(116.0, -44.0), P(128.0, -58.0)], (1.6, 0.9), 5.0, normal=out)          # the thin upper beak
    dn = rib(f"VaneIn{k}", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(65.0, -32.5))), P(82.0, -24.0), P(100.0, -21.0), P(118.0, -28.0), P(131.0, -45.0)], (1.8, 1.0), 5.0, normal=out)          # the lower one, curving up like a slipper
    limbs += [up, dn]
    for q in range(12):          # the brush, bristles standing along the lower jaw
        t0 = 0.20 + 0.066 * q
        a0, b0 = K.along(dn, t0)[0], K.along(up, min(1.0, t0 + 0.02))[0]
        limbs.append(rib(f"Bar{k}_{q}", f"VaneIn{k}", [a0, K.lerp(a0, b0, 0.86)], (0.8, 0.5), 5.0, normal=out))
    x = rib(f"Crest{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(32.0, -18.0))), P(30.0, 6.0), P(36.0, 22.0), P(26.0, 4.0), P(14.0, -20.0), P(4.0, -44.0)], (2.4, 0.8), 5.0, normal=out)          # the folded wing: arm down to the hand, finger up and back
    y = rib(f"CrestIn{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(18.0, -11.0))), P(20.0, -4.0), P(22.0, 0.0), P(16.0, -10.0), P(10.0, -24.0), P(4.0, -43.0)], (1.2, 0.8), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 3))
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(61.0, -49.0))), P(61.8, -41.8), P(63.3, -41.3), P(63.8, -39.8), P(63.0, -38.5), P(61.4, -38.3), P(60.3, -39.4), P(60.5, -41.0), P(61.8, -41.8)], (1.4, 1.4), 3.0, normal=out))
    leg = rib(f"Stride{k}_0", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(16.0, 8.0))), P(17.0, 19.5), P(14.0, 31.0)], (1.8, 1.2), 5.0, normal=out, sway=WALK)
    limbs += [leg, rib(f"Paw{k}_0", f"Stride{k}_0", [K.along(leg, 0.96)[0], P(23.0, 33.0)], (1.4, 0.8), 4.0, normal=out, sway=WALK)]
    leg = rib(f"Stride{k}_1", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(23.0, 9.0))), P(25.5, 20.0), P(24.0, 31.0)], (1.8, 1.2), 5.0, normal=out, sway=WALK)
    limbs += [leg, rib(f"Paw{k}_1", f"Stride{k}_1", [K.along(leg, 0.96)[0], P(33.0, 33.0)], (1.4, 0.8), 4.0, normal=out, sway=WALK)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
K.stout_all(["Vane#", "VaneIn#", "Stride#_#"], limbs, membranes, N, (1.4, 1.2), every=6.0)          # wide enough to see in the game
SKIN = ["Ring{k}_0", "Vane{k}", "VaneIn{k}", "Crest{k}", "CrestIn{k}", "Paw{k}_0", "Paw{k}_1"] + [f"Bar{{k}}_{q}" for q in range(12)]
FORMS = {
    "Time": K.form(limbs, N, "wades.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "lets the water out.", grow=[("blade", "Stride{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "may have been pink.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a thousand bristles.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Pterodaustro",
    "premise": "Two Pterodaustro, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pterodaustro (Pterodaustro guinazui)", "kept": ["two standing flying reptiles side on, tails to the heart, facing out", "an enormously long thin beak sweeping up at the end, its lower half a brush of close bristles", "a curved neck, long folded wings with the finger spar up behind, thin wading legs"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Scoop, and let the water out."},
}
