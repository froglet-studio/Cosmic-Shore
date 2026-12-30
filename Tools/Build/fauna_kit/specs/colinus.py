"""The Colinus: a nest of three eggs, and they are talking.

THE REAL ANIMAL (Colinus virginianus, the bobwhite quail): two days before it hatches, each chick begins to click inside its egg. The others can feel it. The ones that are behind hurry up and the ones that are ahead wait. So although the eggs were laid a day apart, one after another, they all open in the same hour, and an hour after that there is nobody in the nest at all.
THE HYPERSEA'S: N = 3. A deep round nest wound out of rings with twigs sticking out of it, and in the bowl of it three smooth eggs, laid with their points together.

PRISMS: 1 on each egg (3) + 2 on the rim beside each (6) + 1 sting = 10.
MOTION (science): one egg rocks, then the next. That is the clicking.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 3, 62.0
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -30.0], [0, 0, -40.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

CLICK = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.1, "pow": 1.2}
TWIGS = ((8.0, 0.17, 2.0), (6.0, -0.19, 6.0), (10.0, 0.15, -5.0), (7.0, -0.16, -4.0), (5.0, 0.20, 7.0), (11.0, -0.13, 1.0))
for k, a in enumerate(K.angles(N)):
    t = 2 * math.pi / N
    P = lambda r, off, z, a=a: K.polar(r, a + off * t, z)
    sw = dict(CLICK, phase=k * t)
    floor = rib(f"Root{k}", None, [P(1.8, 0.0, -1.7), P(3.0, 0.0, -30.0), P(16.0, 0.0, -48.0), P(38.0, 0.0, -46.0), P(54.0, 0.0, -30.0), P(62.0, 0.0, -8.0)], (2.0, 2.4), 8.0)          # the bowl
    limbs.append(floor)
    for i, x in enumerate((0.985, 0.88, 0.76, 0.64)):          # wound round and round
        e = K.along(floor, x)[0]
        r0, z0 = K.rz(e)
        ring = rib(f"Ring{k}_{i}", f"Root{k}", [e] + [P(r0 + ((3.0, -2.6, 1.0)[q % 3] if q < 8 else 0.0), q / 8.0, z0 + ((3.0, -1.0, -3.0)[q % 3] if q < 8 else 0.0)) for q in range(1, 9)], (3.0, 3.0), 7.0)
        limbs.append(ring)
        if i == 0:
            prisms += K.plates(ring, (0.32, 0.68), (0.5, 2.0, 5.0))
        for j in range((6, 5, 2, 0)[i]):          # sticks laid along it, any way they would go
            x2 = (j + 0.5) / (6, 5, 2, 0)[i]
            b = K.along(ring, x2)[0]
            r1, z1 = K.rz(b)
            d = TWIGS[(j + 2 * i) % 6]
            limbs.append(rib(f"Twig{k}_{i}{j}", f"Ring{k}_{i}", [b, P(r1 + d[0], x2 + d[1], z1 + d[2])], (1.4, 0.8), 9.0))
    def E(u, v, up, a=a):          # an egg, its point to the middle
        r = 25.0 + u
        return [r * math.cos(a) - v * math.sin(a), r * math.sin(a) + v * math.cos(a), -24.0 + up]
    prop = rib(f"Prop{k}", None, [K.polar(1.8, a, -1.7), K.polar(1.6, a, -14.0), E(-20.0, 0.0, 0.0)], (1.4, 1.4), 8.0)
    limbs.append(prop)
    def half(g, fv, fu, step=9):
        out = []
        for q in range(step + 1):
            w = math.pi * q / step
            u = -20.0 * math.cos(w)
            wide = math.sin(w) * (15.0 + 3.4 * (u / 20.0))
            out.append(E(u, g * wide * fv, g * wide * fu))
        return out
    for nm, g, fv, fu in (("Egg", 1.0, 1.0, 0.0), ("Shell", -1.0, 1.0, 0.0), ("Dome", 1.0, 0.0, 1.0)):          # round, every way
        limbs.append(rib(f"{nm}{k}", f"Prop{k}", half(g, fv, fu), (2.6, 2.6), 5.0, sway=sw))
    membranes.append(K.web(f"Egg{k}", f"Shell{k}", 2))
    prisms += K.plates(next(l for l in limbs if l["name"] == f"Egg{k}"), (0.55,), (0.5, 1.8, 4.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Prop{k}", "Shell{k}", "Dome{k}", "Ring{k}_1", "Ring{k}_2", "Ring{k}_3"] + [f"Twig{{k}}_{i}{j}" for i in range(4) for j in range((6, 5, 2, 0)[i])]
FORMS = {
    "Time": K.form(limbs, N, "one egg rocks, then the next.", grow=[("stream", "Ring{k}_0", 0.9, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "everybody. Now.", grow=[("blade", "Ring{k}_0", 0.9, (1.0, 0.0, -0.3), 6.0)], thorns=["Egg{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "wait for the others.", grow=[("prop", "Egg{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "an hour from now there will be nobody here.", grow=[("thread", "Ring{k}_0", 0.9, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Colinus",
    "premise": "A nest of three eggs, and they are talking.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Bobwhite quail eggs in the nest (Colinus virginianus)", "kept": ["a round nest wound out of rings, with twigs sticking out", "three smooth eggs with their points together"],
              "changed": ["the nest flies, because nobody could agree to stay", "a sting under it"], "vessel": "no hull is a nest"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 9.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "One egg rocks, then the next. Click."},
}
