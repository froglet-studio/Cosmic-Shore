"""The Threskiornis: two sacred ibises, bill tip to bill tip.

THE REAL ANIMAL (Threskiornis aethiopicus, the sacred ibis): white, with a bare black head and neck and a bill like a sickle. In Egypt it was the bird of Thoth, who invented writing, perhaps because it is always drawing in the mud. The Egyptians buried them, wrapped in linen, in jars, in galleries under the desert: millions and millions of them. In 1798 somebody brought some home and compared them bone by bone with living ones, to see if an animal changes in three thousand years. They were just the same, and it held up the idea of evolution for a good while. Three thousand years is nothing.
THE HYPERSEA'S: N = 2. Two sturdy wading birds facing, long thick sickle bills curving down to touch at the tips, a small bare round head, a bare curved neck, a plump level body, a spray of loose lacy plumes falling over the tail, and strong legs with long toes.

PRISMS: 4 under the body of each (8) + 1 on the wing of each (2) + 1 sting = 11.
MOTION (science): probe. Probe. Write something down.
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

WALK = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.2, "pow": 1.4}
LACE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.4, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5.0, 8.0), P(12.0, 16.0), P(22.0, 20.0), P(28.0, 24.0), P(35.0, 25.0), P(41.0, 20.0), P(42.0, 8.0), P(45.0, -2.0), P(55.0, -4.0), P(69.0, -9.0), P(84.0, -18.0)], (2.0, 1.8), 4.4)          # a sickle bill, a small round head, a bare neck, a level back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(7.0, 6.0), P(14.0, 12.4), P(23.0, 14.4), P(31.0, 13.0), P(34.0, 4.0), P(33.0, -8.0), P(38.0, -21.0), P(50.0, -29.0), P(65.0, -28.0), P(77.0, -23.0), K.along(top, 0.985)[0]], (2.0, 1.8), 4.4)
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.52, 0.62, 0.72, 0.82), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.27)[0]] + [P(31.6 - 1.5 * math.cos(q * 2 * math.pi / 6), 19.6 + 1.5 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Band{k}", f"Hind{k}", [K.along(low, 0.45)[0], P(38.0, -8.0), P(41.0, -5.0), K.along(top, 0.575)[0]], (2.4, 2.4), 4.0, normal=out))          # where the bare black neck ends
    for i, up in enumerate((1.0, -1.0)):
        wing = rib(f"Sail{k}_{i}", f"Fore{k}", [K.along(top, 0.64)[0], V(47.0, 9.0 * up, -8.0), V(60.0, 10.0 * up, -10.0), V(76.0, 5.0 * up, -18.0)], (2.4, 1.0), 5.0)
        hem = rib(f"Hem{k}_{i}", f"Fore{k}", [K.along(top, 0.67)[0], V(47.0, 11.0 * up, -19.0), V(61.0, 11.0 * up, -23.0), V(75.0, 5.6 * up, -20.4)], (1.8, 1.0), 6.0)
        limbs += [wing, hem]
        membranes.append(K.web(wing, hem, 2))
        for q, (t0, r1, z1, r2, z2) in enumerate(((0.90, 86.0, -12.0, 97.0, -30.0), (0.955, 88.0, -22.0, 93.0, -38.0))):          # lacy plumes over the tail
            limbs.append(rib(f"{('Plume', 'PlumeB')[q]}{k}_{i}", f"Fore{k}", [K.along(top, t0)[0], V(r1, 4.0 * up, z1), V(r2, 5.0 * up, z2)], (3.4, 0.6), 5.0, sway=LACE))
        s = 8.0 * up
        leg = rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.68)[0], V(55.0, 4.0 * up, -38.0), V(59.0 - s * 0.6, 4.0 * up, -52.0), V(54.0 - s, 4.0 * up, -74.0)], (3.0, 2.0), 5.0, sway=WALK)
        limbs.append(leg)
        e = K.along(leg, 0.985)[0]
        for w, dr, du in (("Claw", -12.0, 3.4), ("ClawB", -12.0, -3.4), ("Knob", 8.0, 0.0)):          # long toes
            limbs.append(rib(f"{w}{k}_{i}", leg["name"], [e, V(54.0 - s + dr, 4.0 * up + du, -76.0)], (1.8, 0.8), 4.0))
        if i == 0:
            prisms += K.plates(wing, (0.60,), (0.5, 1.7, 4.2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
K.stout_all(["Stride#_#"], limbs, membranes, N, (1.8, 1.4), every=6.0)          # wide enough to see in the game
SKIN = ["Lamp{k}", "Band{k}"] + [f"{w}{{k}}_{i}" for w in ("Hem", "Plume", "PlumeB", "Claw", "ClawB", "Knob") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "probe, probe, step.", grow=[("stream", "Stride{k}_0", 0.7, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "a bill like a sickle.", grow=[("blade", "Stride{k}_0", 0.7, (1.0, 0.0, -0.3), 6.0)], thorns=["Sail{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "millions of them, wrapped in linen.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "always drawing in the mud.", grow=[("thread", "Sail{k}_0", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Threskiornis",
    "premise": "Two sacred ibises, bill tip to bill tip.",
    "role": "predator",
    "symmetry": N,
    "lead": 30.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sacred ibises (Threskiornis aethiopicus)", "kept": ["two sturdy waders, long thick sickle bills curving down to touch at the tips", "a small bare round head and a bare curved neck", "a spray of loose lacy plumes over the tail"],
              "changed": ["the heart is where the bill tips touch", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Probe. Probe. Write something down."},
}
