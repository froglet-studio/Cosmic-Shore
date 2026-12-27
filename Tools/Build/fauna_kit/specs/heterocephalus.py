"""The Heterocephalus: a naked mole-rat, teeth first.

THE REAL ANIMAL (Heterocephalus glaber): a sausage with teeth. It lives in the dark in a family of eighty with one queen,
as bees do. It digs with its front teeth, which can move apart from each other, and its lips close behind them so it does
not eat the tunnel. It feels no sting from acid, goes eighteen minutes without air, and hardly ages at all.

THE HYPERSEA'S: N = 2, seen from above: a plump body in folds, a broad blunt head, two great front teeth sticking straight
out of it, tiny lamps, small thin limbs and a bare tail.

PRISMS: 4 down each side (8) + 1 on each front limb (2) + 1 on each hind (2) + 1 sting = 13.
MOTION (science): a quick shuffle, forwards or backwards alike.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 64.0
WALK = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
WALKB = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = K.domed(a, -26.0, 60.0, 5.0, droop=0.0)
    side = rib(f"Side{k}", None, [P(0.3, -1.4), P(0.6, 2.0), P(4.6, 1.0), P(9.0, -5.0), P(10.6, -12.0), P(9.4, -18.0), P(12.6, -25.0), P(15.0, -36.0), P(14.4, -48.0), P(10.0, -58.0), P(0.5, -LONG)], (1.8, 1.4), 3.4)
    limbs.append(side)
    limbs.append(rib(f"Tooth{k}_0", f"Side{k}", [P(0.5, 2.0), P(0.7, 7.0), P(0.5, 12.0), P(2.6, 12.4), P(3.3, 10.8), P(3.5, 6.6), near(side, P(3.2, 1.5))], (1.2, 1.1), 2.0))          # the front teeth, a chisel each and a little apart
    nose = [P(1.6 + 0.8 * math.cos(q * math.pi / 3), -1.6 + 0.8 * math.sin(q * math.pi / 3)) for q in range(7)]
    limbs.append(rib(f"Nose{k}", f"Side{k}", [near(side, nose[1])] + nose[1:] + nose[1:2], (0.8, 0.8), 1.2))
    limbs.append(rib(f"Lip{k}", f"Side{k}", [near(side, P(7.6, -2.0)), P(5.4, -3.0), P(3.0, -4.2), P(0.3, -4.6)], (1.2, 1.0), 2.4))          # the lip that closes behind them
    ring = [P(6.0 + 0.8 * math.cos(t * math.pi / 3), -9.4 + 0.8 * math.sin(t * math.pi / 3)) for t in range(7)]
    limbs.append(rib(f"Lamp{k}", f"Side{k}", [near(side, ring[1])] + ring[1:] + ring[1:2], (0.9, 0.9), 1.2))
    for j, (z, w) in enumerate(((-15.0, 10.2), (-20.0, 9.6), (-27.0, 13.0), (-36.0, 15.0), (-46.0, 14.6), (-54.0, 12.0))):          # its folds
        one = rib(f"Band{k}_{j}", "Core", [P(0.3, z), P(0.5 * w, z + 1.0), near(side, P(w, z))], (1.0, 1.0), 3.4)
        two = rib(f"BandIn{k}_{j}", "Core", [P(0.3, z - 0.8), P(0.5 * w, z - 1.0), near(side, P(w, z - 3.0))], (0.9, 0.9), 3.4)
        limbs += [one, two]
        membranes.append(K.web(one, two, 2, every=3.4))
    fore = rib(f"Fore{k}", f"Side{k}", [near(side, P(9.4, -17.0)), P(15.0, -15.0), P(20.0, -9.6), P(22.6, -3.0), P(24.6, -6.4), P(27.4, -3.6), P(27.0, -8.6), P(23.0, -14.0), P(17.0, -20.4), near(side, P(11.2, -22.0))], (1.4, 1.2), 2.6, sway=WALK)
    hind = rib(f"Hind{k}", f"Side{k}", [near(side, P(13.6, -50.0)), P(20.0, -50.0), P(25.0, -55.0), P(28.0, -62.0), P(30.6, -59.0), P(33.0, -62.0), P(30.6, -53.0), P(27.0, -47.6), P(21.0, -44.4), near(side, P(14.8, -43.0))], (1.4, 1.2), 2.6, sway=WALKB)
    limbs += [fore, hind]
    limbs.append(rib(f"Fan{k}", "Core", [P(0.3, -LONG + 3.0), P(1.9, -LONG - 1.0), P(1.2, -LONG - 13.0), P(0.3, -LONG - 15.4)], (1.2, 0.8), 2.6, sway=SWING))
    prisms += K.plates(side, (0.40, 0.52, 0.64, 0.76), (0.6, 2.0, 4.2)) + K.plates(fore, (0.18,), (0.6, 1.7, 3.4)) + K.plates(hind, (0.18,), (0.6, 1.7, 3.4))
for k in range(N):
    for outline in (f"Fore{k}", f"Hind{k}", f"Tooth{k}_0"):
        K.fill(outline, limbs, membranes, prisms)
membranes += [K.web("Side0", "Side1", 3, every=3.0), K.web("Fan0", "Fan1", 2, every=2.6)]
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Lip{k}", "Fan{k}", "Tooth{k}_0", "Nose{k}", "Hind{k}"] + [f"{w}{{k}}_{j}" for w in ("Band", "BandIn") for j in range(6)]
FORMS = {
    "Time": K.form(limbs, N, "thirty years old, and no change.", grow=[("stream", "Side{k}", 0.70, (0.8, 0.0, -1.0), 26.0)]),
    "Charge": K.form(limbs, N, "through the wall.", grow=[("blade", "Side{k}", 0.46, (1.0, 0.3, -0.6), 13.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the queen.", grow=[("prop", "Side{k}", 0.56, (1.0, 0.0, -0.1), 9.0)]),
    "Space": K.form(limbs, N, "eighty more, further down.", grow=[("thread", "Side{k}", 0.62, (1.0, 0.0, 0.3), 28.0)]),
}


SPEC = {
    "species": "Heterocephalus",
    "premise": "A bare plump body in folds, with two great teeth sticking out of the front of it. It is for going through.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 15.4,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Heterocephalus glaber (naked mole-rat)", "kept": ["the front teeth, outside the lips", "a bare body in folds", "tiny lamps", "small thin limbs"],
              "changed": ["the teeth lead the heart", "a sting behind the bare tail"], "vessel": "no hull digs with its teeth"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 28.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 0.9, "feel": "As quick backwards as forwards, in its own opinion."},
}
