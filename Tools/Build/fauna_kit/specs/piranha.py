"""The Piranha: three piranhas with their teeth in the middle.

THE REAL ANIMAL (Pygocentrus nattereri, the red-bellied piranha): the shoal is not for hunting; it is for not being eaten, with the big ones outside and the young in the middle. They bark: a small drum of a noise for keep off, another for come and argue. The famous frenzy was arranged for President Roosevelt in 1913, by people who had fenced a river and fed the fish nothing for days. Mostly they eat fins, seeds and whoever was dead already. The teeth lock like a zip, and are all replaced a quarter at a time.
THE HYPERSEA'S: N = 3. Three deep round fish in a ring, all biting at the heart: blunt heads, under-jaws stuck out, triangular teeth, round eyes, bodies like plates, a fin above and a forked tail.

PRISMS: 4 along the middle of each (12) + 1 sting = 13.
MOTION (science): circle. Circle. Bite.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 3, 124.0
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -94.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

WALK = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.2, "pow": 1.4}
WAG = {"dir": [0, 1, 0], "amp": 8.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    Z = lambda r: -3.4 - 0.10 * r
    W = lambda r, up, d=0.0, V=V, Z=Z: V(r, up, Z(r) + d)
    lure = rib(f"Core{k}", None, [P(1.8, -1.6), W(12.0, -1.0), W(25.0, -1.0)], (1.0, 1.4), 5.0)          # from the heart to the corner of the mouth
    root = K.along(lure, 0.985)[0]
    mid = rib(f"Keel{k}", f"Core{k}", [root, W(38.0, 0.0), W(56.0, 1.0), W(74.0, 1.0), W(88.0, 0.6)], (1.4, 1.4), 9.0)
    top = rib(f"Fore{k}", f"Core{k}", [root, W(20.0, 6.0), W(15.0, 11.0), W(17.0, 16.0), W(22.0, 20.0), W(31.0, 23.6), W(42.0, 27.0), W(55.0, 25.6), W(68.0, 17.0), W(79.0, 8.0), W(87.0, 5.0)], (2.2, 2.0), 5.0)          # an upper lip, a blunt brow, a high back
    low = rib(f"Hind{k}", f"Core{k}", [root, W(17.0, -8.0), W(6.6, -13.0), W(8.6, -18.6), W(18.0, -22.0), W(31.0, -25.0), W(43.0, -26.6), W(56.0, -23.6), W(68.0, -14.0), W(79.0, -5.6), W(87.0, -4.0)], (2.2, 2.0), 5.0)          # an under-jaw stuck out, a round belly
    limbs += [lure, mid, top, low]
    membranes += [K.web(top, mid, 2), K.web(mid, low, 2)]
    prisms += K.plates(mid, (0.24, 0.42, 0.60, 0.78), (0.5, 1.9, 4.6))
    for i, (jaw, s, t0) in enumerate(((top, -1.0, 0.012), (low, 1.0, 0.012))):          # teeth, like the edge of a saw
        pts = []
        for q in range(7):
            e = K.along(jaw, t0 + 0.024 * q)[0]
            g = 6.0 * s if q % 2 else 0.0
            pts.append([e[0] - g * math.sin(a), e[1] + g * math.cos(a), e[2]])
        limbs.append(rib(f"Barb{k}_{i}", jaw["name"], pts, (0.9, 0.9), 3.0))
    eye = K.along(top, 0.28)[0]
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [eye] + [W(29.0 - 4.4 * math.cos(q * 2 * math.pi / 5), 13.0 + 4.4 * math.sin(q * 2 * math.pi / 5), 1.4) for q in range(6)], (2.0, 2.0), 3.0))
    fork = []
    for i, up in enumerate((1.0, -1.0)):
        fork.append(rib(f"Wake{k}_{i}", f"Fore{k}" if i == 0 else f"Hind{k}", [K.along(top if i == 0 else low, 0.985)[0], W(94.0, 12.0 * up), W(103.0, 22.0 * up), W(108.0, 25.0 * up)], (2.4, 1.0), 5.0, sway=WAG))          # a forked tail
    limbs += fork
    membranes.append(K.web(fork[0], fork[1], 2))
    limbs.append(rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.50)[0], W(52.0, 36.0), W(60.0, 38.0), W(64.0, 30.0), K.along(top, 0.73)[0]], (2.0, 1.6), 5.0))          # a fin above
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = [f"{w}{{k}}" for w in ("Lamp", "Crest")] + [f"Barb{{k}}_{i}" for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "a forked tail.", grow=[("stream", "Wake{k}_0", 0.6, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "teeth like a zip.", grow=[("blade", "Crest{k}", 0.5, (1.0, 0.0, -0.3), 3.0)], thorns=["Wake{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "a body like a plate.", grow=[("prop", "Hind{k}", 0.5, (1.0, 0.0, -0.2), 6.0)]),
    "Space": K.form(limbs, N, "it barks.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Piranha",
    "premise": "Three piranhas in a ring, all biting at the heart.",
    "role": "predator",
    "symmetry": N,
    "lead": 8.0,
    "sway_hz": 1.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Red-bellied piranhas (Pygocentrus nattereri)", "kept": ["three deep round fish in a ring, all biting at the middle", "blunt heads, under-jaws stuck out, triangular teeth, round eyes", "a fin above, a forked tail"],
              "changed": ["the heart is between their teeth", "a sting below the bite"], "vessel": "no hull is a ring of three"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Circle. Circle. Bite."},
}
