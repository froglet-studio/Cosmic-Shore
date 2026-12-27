"""The Gymnothorax: two morays in one rock.

THE REAL ANIMAL (Gymnothorax javanicus): the giant moray. It sits in its hole with its mouth opening and closing, and looks
furious, and is breathing. What is worth worrying about is behind the first row of teeth: a second pair of jaws that runs
forward up the throat, takes hold, and pulls. Small shrimps walk in and clean the teeth, and are never eaten.

THE HYPERSEA'S: N = 2. A lump of reef under the heart with a hole in each side, and out of each a thick neck in a bend, a
crest along the back of it, a small lamp, and long jaws wide open with teeth.

PRISMS: 3 round the top of each side of the rock (6) + 3 along each neck (6) + 1 sting = 13.
MOTION (science): the jaws open, and close, and open; the necks lean out and draw back.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 84.0
LURK = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.3, "pow": 1.5}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}

def shape(name, parent, points, girth=(1.4, 1.1), step=2.8, **own):
    """One closed outline, rooted on its parent where its first point falls. K.fill names it afterwards."""
    root = near(parent, points[0]) if parent else points[0]
    return rib(name, parent["name"] if parent else None, [root] + points[1:] + [root], girth, step, **own)



def tube(points, width):
    """The two sides of a tapering tube along points (r, z), width giving the half width at each: there, and back."""
    there, back = [], []
    for i, (r, z) in enumerate(points):
        (r0, z0), (r1, z1) = points[max(0, i - 1)], points[min(len(points) - 1, i + 1)]
        d = math.hypot(r1 - r0, z1 - z0)
        there.append((r - width[i] * (z1 - z0) / d, z + width[i] * (r1 - r0) / d))
        back.append((r + width[i] * (z1 - z0) / d, z - width[i] * (r1 - r0) / d))
    return there, back




def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    rock = rib(f"Reef{k}", None, [P(0.3, -1.8), P(4.0, -9.0), P(9.0, -11.0), P(10.0, -19.0), P(17.0, -23.0), P(18.0, -31.0), P(22.0, -35.0), P(30.0, -55.0), P(41.0, -57.0), P(44.0, -65.0), P(56.0, -69.0), P(60.0, -78.0), P(70.0, -84.0), P(48.0, -87.0), P(24.0, -85.0), P(0.5, -LONG)], (2.0, 1.7), 3.4)
    limbs.append(rock)
    spine = [(12.0, -42.0), (25.0, -44.0), (38.0, -42.0), (51.0, -36.0), (57.0, -26.0), (57.0, -16.0), (64.0, -7.0)]
    there, back = tube(spine, (6.0, 9.4, 10.0, 9.6, 8.8, 8.0, 7.6))
    top = rib(f"Crest{k}", f"Reef{k}", [near(rock, P(*there[1]))] + [P(*q) for q in there[1:]], (1.9, 1.6), 3.0, sway=LURK)
    low = rib(f"Throat{k}", f"Reef{k}", [near(rock, P(*back[1]))] + [P(*q) for q in back[1:]], (1.9, 1.6), 3.0, sway=LURK)
    limbs += [top, low]
    membranes.append(K.web(top, low, 3, every=2.6))
    fin = rib(f"Frill{k}", f"Crest{k}", [K.along(top, 0.10)[0]] + [P(r + dr, z + dz) for (r, z), (dr, dz) in zip(there[2:], ((-2.0, 6.0), (-5.0, 4.6), (-7.0, 1.0), (-6.0, 0.0)))] + [K.along(top, 0.97)[0]], (1.2, 1.0), 3.0, sway=LURK)          # the crest that runs the length of it
    limbs.append(fin)
    membranes.append(K.web(top, fin, 2, every=3.4))
    P = lambda r, z, a=a: K.polar(r - 7.0, a, z + 3.0)
    upper = shape(f"Bite{k}_0", top, [P(64.4, -8.0), P(70.0, 1.0), P(78.0, 5.0), P(88.0, 5.0), P(99.0, 1.6), P(100.0, -1.6), P(90.0, -3.0), P(80.0, -6.0), P(72.0, -13.0)], (1.8, 1.4), 2.8, sway=LURK)
    lower = shape(f"Bite{k}_1", low, [P(77.0, -20.0), P(71.0, -10.0), P(80.0, -11.0), P(89.0, -16.4), P(97.0, -23.6), P(95.6, -28.0), P(86.0, -26.0), P(76.0, -24.0)], (1.8, 1.4), 2.8, sway=LURK)
    limbs += [upper, lower]
    for j, (r, z, w, r1, z1, host) in enumerate(((97.0, -1.4, 1.7, 97.0, -9.0, upper), (90.6, -2.8, 1.8, 89.6, -10.0, upper), (84.0, -4.6, 1.7, 82.6, -10.4, upper), (94.0, -21.0, 1.7, 97.6, -14.6, lower), (87.0, -15.2, 1.7, 90.0, -8.8, lower))):          # teeth, each a solid point
        limbs.append(shape(f"Fang{k}_{j}", host, [P(r - w, z + 0.4), P(r1, z1), P(r + w, z + (0.4 if j < 3 else -1.6))], (1.2, 1.0), 2.4, sway=LURK))
    ring = [P(78.6 + 1.5 * math.cos(t * math.pi / 3), 1.0 + 1.5 * math.sin(t * math.pi / 3)) for t in range(7)]
    limbs.append(rib(f"Lamp{k}", f"Bite{k}_0", [near(upper, ring[1])] + ring[1:] + ring[1:2], (1.1, 1.1), 1.4, sway=LURK))
    P = lambda r, z, a=a: K.polar(r, a, z)
    for j, (share, side) in enumerate(((0.26, 0.35), (0.42, 0.66), (0.58, 0.34), (0.74, 0.66), (0.90, 0.4))):          # its blotches
        p, q = K.along(top, share)[0], K.along(low, share)[0]
        m = [p[c] + side * (q[c] - p[c]) for c in range(3)]
        r, z = math.hypot(m[0], m[1]), m[2]
        ring = [P(r + 2.5 * math.cos(t * math.pi / 3), z + 2.5 * math.sin(t * math.pi / 3)) for t in range(6)]
        host = top if side < 0.5 else low
        limbs.append(rib(f"Spot{k}_{j}", host["name"], [near(host, ring[1])] + ring[1:] + ring[:2], (1.0, 1.0), 2.6, sway=LURK))
    prisms += K.plates(rock, (0.12, 0.25, 0.60), (0.6, 2.2, 4.8)) + K.plates(low, (0.34, 0.56, 0.78), (0.6, 2.0, 4.4))
for k in range(N):
    for part in [f"Bite{k}_0", f"Bite{k}_1"] + [f"Fang{k}_{j}" for j in range(5)] + [f"Spot{k}_{j}" for j in range(5)]:
        K.fill(part, limbs, membranes, prisms, every=3.0)
membranes.append(K.web("Reef0", "Reef1", 5, every=3.4))
K.round_out(membranes, ["WebReef0Reef1"], 0.7)
for k in range(N):          # a body, not a sheet of paper
    K.round_out(membranes, [f"WebCrest{k}Throat{k}", f"WebBite{k}_0Bite{k}_0In", f"WebBite{k}_1Bite{k}_1In"], 0.85)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Frill{k}"] + [f"Spot{{k}}_{j}" for j in range(5)] + [f"Fang{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "open. closed. open.", grow=[("stream", "Crest{k}", 0.50, (0.2, 0.0, 1.0), 16.0)]),
    "Charge": K.form(limbs, N, "a second mouth, further in.", grow=[("blade", "Throat{k}", 0.60, (0.8, 0.3, -0.6), 11.0)], thorns=["Bite{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "mostly rock.", grow=[("prop", "Reef{k}", 0.66, (1.0, 0.0, -0.4), 7.0)]),
    "Space": K.form(limbs, N, "there is more of it in there.", grow=[("thread", "Bite{k}_0", 0.45, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Gymnothorax",
    "premise": "A lump of reef with two holes in it, and out of each a thick neck and an open mouth full of teeth. It is only breathing. It is for minding.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Gymnothorax javanicus (giant moray)", "kept": ["jaws open, with teeth", "a crest from the crown down the back", "only the front of it out of the hole"],
              "changed": ["one rock with two in it, the heart on top"], "vessel": "Serpent"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 26.0, "mouth_reach": 28.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Slow, slow, slow, then the whole length of it at once."},
}
