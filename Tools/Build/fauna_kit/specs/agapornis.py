"""The Agapornis: two lovebirds, side by side and not to be parted.

THE REAL ANIMAL (Agapornis, the lovebirds of Africa): a parrot no longer than your hand with a big hooked bill and a short square tail. They pair for life and spend most of the day pressed together, preening each other's faces, which is the one place a bird cannot reach. She tears strips of leaf for the nest and carries them home tucked into the feathers of her rump. If one is taken away the other goes looking.
THE HYPERSEA'S: N = 2. Two stout little parrots facing, hooked bills touching, heads as wide as the shoulders, wings folded with the tips crossed, a short square tail, two toes forward and two back.

PRISMS: 4 down each back (8) + 1 on each foot (2) + 1 sting = 11.
MOTION (science): a nibble. A nod. A nibble.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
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

NOD = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    back = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, 6.0), P(11.0, 11.0), P(16.0, 18.0), P(27.0, 21.0), P(37.0, 14.0), P(42.0, 1.0), P(48.0, -16.0), P(53.0, -36.0), P(54.0, -58.0), P(56.0, -78.0)], (2.8, 2.0), 4.4, sway=NOD)          # a hooked bill, a round crown, a straight back
    limbs.append(back)
    prisms += K.plates(back, (0.54, 0.65, 0.76, 0.87), (0.5, 1.9, 4.6))
    front = rib(f"Hind{k}", None, [P(1.8, -1.6), P(8.0, 1.0), P(12.0, -3.0), P(13.0, -14.0), P(12.0, -30.0), P(18.0, -46.0), P(32.0, -56.0), P(44.0, -66.0), P(48.0, -80.0)], (2.8, 2.0), 4.4, sway=NOD)          # a cheek, a round breast, a short square tail
    limbs.append(front)
    membranes.append(K.web(back, front, 2))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(back, 0.18)[0]] + [P(22.0 - 3.2 * math.cos(q * 2 * math.pi / 8), 9.0 + 3.2 * math.sin(q * 2 * math.pi / 8)) for q in range(9)], (2.4, 2.4), 2.4, normal=out))
    limbs.append(rib(f"Gill{k}", f"Fore{k}", [K.along(back, 0.10)[0], P(14.0, 7.0), P(13.0, 1.0), K.along(front, 0.10)[0]], (2.4, 2.4), 3.0, normal=out))          # where the bill meets the face
    for i, up in enumerate((1.0, -1.0)):
        lead = rib(f"Sail{k}_{i}", f"Fore{k}", [K.along(back, 0.46)[0], V(32.0, 13.0 * up, -14.0), V(30.0, 15.0 * up, -32.0), V(42.0, 10.0 * up, -54.0), V(56.0, 2.0 * up, -70.0)], (2.4, 1.2), 5.0)          # a folded wing
        mid = rib(f"Hem{k}_{i}", f"Fore{k}", [K.along(back, 0.52)[0], V(44.0, 11.0 * up, -22.0), V(46.0, 11.0 * up, -42.0), V(56.0, 3.0 * up, -68.0)], (1.8, 1.0), 6.0)
        limbs += [lead, mid]
        membranes.append(K.web(lead, mid, 2))
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(back, 0.30)[0], V(28.0, 11.0 * up, 6.0), V(24.0, 12.0 * up, -8.0), V(20.0, 11.0 * up, -28.0), K.along(front, 0.62)[0]], (1.8, 1.8), 7.0))
    foot = rib(f"Stride{k}", f"Hind{k}", [K.along(front, 0.58)[0], P(20.0, -58.0), P(12.0, -63.0)], (3.2, 1.8), 4.0)
    limbs.append(foot)
    prisms += K.plates(foot, (0.5,), (0.5, 1.7, 4.2))
    limbs.append(rib(f"Claw{k}", f"Stride{k}", [K.along(foot, 0.55)[0], P(24.0, -66.0), P(20.0, -70.0)], (2.4, 1.4), 4.0, normal=out))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Gill{k}", "Claw{k}"] + [f"{w}{{k}}_{i}" for w in ("Hem", "Flank") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "if one is taken the other goes looking.", grow=[("stream", "Sail{k}_0", 0.95, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "small, and it bites.", grow=[("blade", "Sail{k}_0", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Sail{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "press up close.", grow=[("prop", "Hind{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "just there. The place I cannot reach.", grow=[("thread", "Sail{k}_1", 0.95, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Agapornis",
    "premise": "Two lovebirds, side by side and not to be parted.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 30.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Lovebirds (Agapornis)", "kept": ["two stout little parrots, hooked bills touching", "heads as wide as the shoulders", "a short square tail"],
              "changed": ["the heart is where the bills touch", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "A nibble. A nod. A nibble."},
}
