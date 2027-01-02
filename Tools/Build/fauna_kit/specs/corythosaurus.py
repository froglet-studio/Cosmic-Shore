"""The Corythosaurus: two helmeted duckbills, bill to bill.

THE REAL ANIMAL (Corythosaurus casuarius): a plant eater nine metres long, from the floodplains of Alberta, seventy-six million years ago. It wore a tall thin helmet of bone, round as half a plate, and the helmet was hollow: the pipes of the nose go up into it, round, and down again. It was a horn, in the sense that a band has a horn. A herd of them must have been audible for miles.
THE HYPERSEA'S: N = 2. Two long duckbilled giants facing, flat bills touching at the heart, a round plate of a helmet standing on each head, a bent neck, a high arched back, slim arms, great hind legs, and a long deep tail held level.

PRISMS: 4 along the back and tail of each (8) + 1 under the chest of each (2) + 1 sting = 11.
MOTION (science): browse. Browse. Sound the horn.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, 2.4), P(12.0, 1.0), P(16.0, 3.0), P(16.5, 14.0), P(22.0, 24.0), P(30.0, 26.0), P(36.0, 18.0), P(35.0, 5.0), P(36.0, -1.0), P(46.0, -7.0), P(56.0, -17.0), P(66.0, -20.0), P(78.0, -15.0), P(92.0, -13.0), P(108.0, -18.0), P(130.0, -23.0)], (2.6, 1.8), 5.0)          # a flat bill, a round helmet, a bent neck, a high back, a long tail
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(6.0, -5.4), P(13.0, -5.4), P(22.0, -8.0), P(30.0, -9.0), P(34.0, -12.0), P(43.0, -20.0), P(49.0, -33.0), P(56.0, -45.0), P(69.0, -49.0), P(83.0, -45.0), P(96.0, -36.0), P(112.0, -30.0), K.along(top, 0.985)[0]], (2.6, 1.8), 5.0)          # a jaw, a throat, a deep chest and belly, the root of the tail
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.68, 0.77, 0.86, 0.95), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.52,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.10)[0]] + [P(22.5 - 1.5 * math.cos(q * 2 * math.pi / 6), 0.4 + 1.5 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.56)[0], V(64.0, 13.0 * up, -31.0), V(82.0, 14.0 * up, -30.0), V(100.0, 8.0 * up, -26.0), K.along(top, 0.90)[0]], (2.0, 2.0), 7.0))
        s = 5.0 * up
        for w, c, t, pts, toe in (("Prop", "Claw", 0.51, ((58.0, -60.0), (52.0, -73.0), (54.0, -86.0)), 6.0), ("Stride", "ClawB", 0.72, ((76.0, -63.0), (89.0, -76.0), (84.0, -92.0)), 9.0)):          # a slim arm; a great bent leg
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0]] + [V(r - s * q / 2.0, 9.0 * up, z) for q, (r, z) in enumerate(pts)], (6.0 if w == "Stride" else 3.6, 2.2), 5.0, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.98)[0], V(pts[2][0] - s - toe, 10.0 * up, pts[2][1] - 3.0)], (3.4, 1.6), 3.8))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (6.4, 4.4))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{i}" for w in ("Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "on two legs when it runs.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "a kick like a horse's.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "four tonnes of salad.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a note that carries for miles.", grow=[("thread", "Fore{k}", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Corythosaurus",
    "premise": "Two helmeted duckbills, bill to bill, a plate of bone on each head.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 27.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Corythosaurus (Corythosaurus casuarius)", "kept": ["two long duckbilled giants facing, flat bills touching", "a round plate of a helmet standing on each head", "a high arched back, slim arms, great hind legs, a long deep tail"],
              "changed": ["the heart is between their bills", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Browse. Browse. Sound the horn."},
}
