"""The Phoenicopterus: two flamingos, bills together, necks like a drawing of a heart.

THE REAL ANIMAL (Phoenicopterus roseus, the greater flamingo): it eats with its head upside down, pumping mud through its bill with its tongue and keeping the brine shrimp, and the shrimp turn it pink. The chicks are grey. It courts in crowds: hundreds march one way with their necks up, turn all at once, and march back, and out of this each finds another. They keep friends for years, and they keep clear of the ones they do not like.
THE HYPERSEA'S: N = 2. Two flamingos facing, the bent bills touching, very long necks bowed out and in again, a small high body with the wings folded, and legs longer than the rest of it, one of them tucked up.

PRISMS: 3 down the outside of each neck (6) + 1 under each body (2) + 1 on each long leg (2) + 1 sting = 11.
MOTION (science): march. Turn all at once. March back.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 140.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -110.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

STEP = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, 7.0), P(13.0, 14.0), P(22.0, 17.0), P(30.0, 12.0), P(35.0, -2.0), P(33.0, -18.0), P(26.0, -32.0), P(24.0, -42.0), P(32.0, -49.0), P(48.0, -49.0), P(64.0, -54.0), P(78.0, -62.0)], (2.4, 1.8), 4.4)          # a bent bill, a small head, a very long neck, a back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(10.0, 3.0), P(16.0, 8.0), P(22.0, 11.0), P(27.0, 8.0), P(30.4, -3.0), P(28.4, -17.0), P(21.0, -31.0), P(17.0, -44.0), P(21.0, -56.0), P(36.0, -65.0), P(54.0, -67.0), K.along(top, 0.985)[0]], (2.4, 1.8), 4.4)
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.39, 0.49, 0.59), (0.5, 1.7, 4.4))
    prisms += K.plates(low, (0.78,), (0.5, 1.8, 4.4))
    for i, up in enumerate((1.0, -1.0)):
        lead = rib(f"Sail{k}_{i}", f"Fore{k}", [K.along(top, 0.70)[0], V(40.0, 11.0 * up, -50.0), V(58.0, 10.0 * up, -56.0), V(80.0, 3.0 * up, -66.0)], (2.2, 1.2), 5.0)          # a folded wing
        hem = rib(f"Hem{k}_{i}", f"Fore{k}", [K.along(top, 0.74)[0], V(40.0, 12.0 * up, -60.0), V(58.0, 10.0 * up, -64.0), V(76.0, 4.0 * up, -68.0)], (1.8, 1.0), 6.0)
        limbs += [lead, hem]
        membranes.append(K.web(lead, hem, 2))
    e = K.along(low, 0.82)[0]
    leg = rib(f"Stride{k}", f"Hind{k}", [e, V(41.0, 3.0, -94.0), V(40.0, 3.0, -126.0)], (2.4, 2.0), 6.0, sway=STEP)          # one leg down
    tuck = rib(f"Prop{k}", f"Hind{k}", [K.along(low, 0.87)[0], V(48.0, -3.0, -88.0), V(64.0, -3.0, -82.0), V(72.0, -3.0, -88.0)], (2.4, 1.6), 5.0, sway=STEP)          # and one tucked up
    limbs += [leg, tuck]
    prisms += K.plates(leg, (0.45,), (0.5, 1.7, 4.2))
    e = K.along(leg, 0.985)[0]
    toes = [rib(f"Claw{k}_{i}", f"Stride{k}", [e, V(r1, 3.0, z1)], (2.0, 1.2), 4.6, normal=out) for i, (r1, z1) in enumerate(((27.0, -130.0), (30.0, -134.0)))]
    limbs += toes
    membranes.append(K.web(toes[0], toes[1], 2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
K.stout_all(["Stride#", "Prop#"], limbs, membranes, N, (1.8, 1.4), every=6.0)          # wide enough to see in the game
SKIN = [f"{w}{{k}}_{i}" for w in ("Hem", "Claw") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "hundreds of them, all turning at once.", grow=[("stream", "Sail{k}_0", 0.95, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "both wings open, once, to show the red.", grow=[("blade", "Sail{k}_0", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Sail{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "one leg. It is no trouble.", grow=[("prop", "Hind{k}", 0.78, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "head down, and eat the lake.", grow=[("thread", "Prop{k}", 0.95, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Phoenicopterus",
    "premise": "Two flamingos, bills together, necks like a drawing of a heart.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 30.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Greater flamingos, courting (Phoenicopterus roseus)", "kept": ["two flamingos facing, bent bills touching", "very long necks bowed out and in", "legs longer than the rest, one tucked up"],
              "changed": ["the heart is where the bills touch", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "March. Turn all at once. March back."},
}
