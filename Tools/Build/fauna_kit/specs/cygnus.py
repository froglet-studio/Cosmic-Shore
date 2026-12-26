"""The Cygnus: two swans, bill to bill, and what their necks make between them.

THE REAL ANIMAL (Cygnus melancoryphus, the black-necked swan of the south): a white body, a black neck and a great red knob on the bill. They stay together for years. They build on floating weed, and when the young hatch they ride about on their parents' backs, down among the feathers, both parents taking turns, until they are too big to fit. When a pair greets, the necks go up and bow together; and for a moment each time, the two bent necks close and make a shape that everybody knows.
THE HYPERSEA'S: N = 2. Two swans breast to breast, long necks bowed out and in again so that the bills touch, a knob on each bill, wings lifted like sails over their backs, a short pointed tail each.

PRISMS: 3 down the outside of each neck (6) + 2 under each keel (4) + 1 sting = 11.
MOTION (science): bow, and bow. The wings lift a beat behind.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 136.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -106.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

LIFT = {"dir": [0, 0, 1], "amp": 7.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    neck = rib(f"Fore{k}", None, [P(1.8, -1.6), P(10.0, 3.0), P(18.0, 8.4), P(27.0, 5.0), P(32.0, -8.0), P(31.0, -24.0), P(25.0, -40.0), P(19.0, -52.0), P(24.0, -62.0), P(42.0, -64.0), P(64.0, -62.0), P(84.0, -56.0), P(98.0, -48.0)], (2.6, 1.8), 4.4)          # a bill, a knob, a crown, the long bow of a neck, a back, a tail
    limbs.append(neck)
    prisms += K.plates(neck, (0.24, 0.35, 0.46), (0.5, 1.9, 4.6))
    keel = rib(f"Hind{k}", None, [P(1.8, -1.6), P(10.0, -1.6), P(17.0, -1.4), P(22.0, -8.0), P(22.0, -24.0), P(15.0, -40.0), P(6.0, -54.0), P(5.0, -68.0), P(14.0, -82.0), P(34.0, -90.0), P(58.0, -86.0), P(80.0, -70.0), K.along(neck, 0.985)[0]], (2.6, 1.8), 4.4)          # a throat, a breast, a keel on the water
    limbs.append(keel)
    membranes.append(K.web(neck, keel, 2))
    prisms += K.plates(keel, (0.62, 0.74), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(neck, 0.10)[0]] + [P(18.4 - 2.3 * math.cos(q * 2 * math.pi / 6), 3.4 + 2.3 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Knob{k}", f"Fore{k}", [K.along(neck, 0.040)[0], P(7.6, 5.6), P(10.6, 6.8), K.along(neck, 0.062)[0]], (2.2, 2.2), 2.4, normal=out))
    for i, up in enumerate((1.0, -1.0)):          # a wing lifted like a sail, both sides
        e = K.along(neck, 0.62)[0]
        lead = rib(f"Sail{k}_{i}", f"Fore{k}", [e, V(28.0, 9.0 * up, -48.0), V(40.0, 12.0 * up, -34.0), V(58.0, 11.0 * up, -28.0), V(78.0, 8.0 * up, -32.0)], (2.6, 1.0), 5.0, sway=LIFT)
        mid = rib(f"Plume{k}_{i}", f"Fore{k}", [e, V(40.0, 12.0 * up, -50.0), V(62.0, 11.0 * up, -44.0), V(86.0, 7.0 * up, -42.0)], (1.6, 0.8), 6.0, sway=LIFT)
        hem = rib(f"Hem{k}_{i}", f"Fore{k}", [e, V(42.0, 13.0 * up, -68.0), V(64.0, 11.0 * up, -64.0), V(88.0, 5.0 * up, -52.0)], (1.8, 0.8), 6.0, sway=LIFT)
        limbs += [lead, mid, hem]
        membranes += [K.web(lead, mid, 2), K.web(mid, hem, 2)]
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Knob{k}"] + [f"{w}{{k}}_{i}" for w in ("Plume", "Hem") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "bow, and bow.", grow=[("stream", "Sail{k}_0", 0.95, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "both wings up. That is a warning.", grow=[("blade", "Sail{k}_0", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Sail{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "mostly for life.", grow=[("prop", "Hind{k}", 0.7, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "and what the necks make between them.", grow=[("thread", "Sail{k}_1", 0.95, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Cygnus",
    "premise": "Bill to bill, and what their necks make between them.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 22.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Black-necked swans, a pair greeting (Cygnus melancoryphus)", "kept": ["two swans breast to breast, bills touching", "long necks that bow out and in again, a knob on each bill", "wings lifted like sails"],
              "changed": ["the heart is where the bills touch", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Bow, and bow. The wings lift a beat behind."},
}
