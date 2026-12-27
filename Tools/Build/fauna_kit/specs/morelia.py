"""The Morelia: put down like a coil of rope.

THE REAL ANIMAL (Morelia viridis): the green tree python of New Guinea, leaf green with a broken line of white scales down its
back. By day it hangs its coils over one branch, exactly the same way each time, with its head in the middle. By night it lets
the front down and wags the end of its tail like a grub, and waits. It hatches bright yellow, or brick red, and turns green in a
week or two when it is about a year old. A boa on the other side of the world looks and lives the same and is no relation.

THE HYPERSEA'S: N = 2, one python from in front, at home: coil inside coil round the bough, white marks across
each, and the blunt head in the middle looking down at you.

PRISMS: 3 on each side of the outer coil (6) + 2 on each side of the inner (4) + 1 on each side of the bough (2) + 1 sting = 13.
MOTION (science): the head comes down a little. The rest does not.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 80.0
BOB = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.2}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}

def shape(name, parent, points, girth=(1.4, 1.1), step=2.8, **own):
    """One closed outline, rooted on its parent where its first point falls. K.fill names it afterwards."""
    root = near(parent, points[0]) if parent else points[0]
    return rib(name, parent["name"] if parent else None, [root] + points[1:] + [root], girth, step, **own)



def ring(name, parent, r, z, size, a, girth=(1.0, 1.0), step=1.4):
    """A round outline at (r, z): an eye, a pupil."""
    pts = [K.polar(r + size * math.cos(t * math.pi / 4), a, z + size * math.sin(t * math.pi / 4)) for t in range(9)]
    return shape(name, parent, pts[:-1], girth, step)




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
    # coil inside coil, all of it let down over the wood
    for j, (name, w, top, low, thick) in enumerate((("Side", 45.0, 0.0, -70.0, 10.0), ("Fore", 32.0, -12.4, -58.0, 9.0))):
        ov = lambda s, d, w=w, top=top, low=low: P(max(0.0, (w - d) * math.sin(s) ** 0.8), (top + low) / 2 + ((top - low) / 2 - d) * math.cos(s))
        ts = [0.02 + 3.10 * i / 11 for i in range(12)]
        out = rib(f"{name}{k}", "Core", [near(core, ov(0.0, 0.0))] + [ov(s, 0.0) for s in ts[1:]], (2.1, 1.7), 3.4, sway=BOB)
        inn = rib(f"{name}In{k}", "Core", [near(core, ov(0.0, thick))] + [ov(s, thick) for s in ts[1:]], (1.8, 1.4), 3.4, sway=BOB)
        limbs += [out, inn]
        membranes.append(K.web(out, inn, 2, every=3.4))
        for i, s in enumerate((0.95, 1.45, 1.95, 2.45)):          # lightning, half way in
            limbs.append(shape(f"Band{k}_{j}_{i}", out, [near(out, ov(s - 0.10, 0.0)), ov(s - 0.03, thick * 0.4), ov(s + 0.02, thick * 0.8), ov(s + 0.08, thick * 0.4), near(out, ov(s + 0.16, 0.0))], (3.0, 2.4), 2.0))
        prisms += K.plates(out, (0.36, 0.52, 0.68) if j == 0 else (0.44, 0.62), (0.6, 2.0, 4.2))
        if j == 0: host = out
    head = shape(f"Pad{k}", core, [P(0.4, -23.0), P(5.0, -23.4), P(10.0, -26.0), P(15.6, -31.6), P(15.0, -37.0), P(10.0, -42.0), P(7.0, -48.0), P(0.4, -50.0)], (2.1, 1.7), 2.2, sway=BOB)          # blunt, and in the middle
    limbs.append(head)
    limbs.append(ring(f"Lamp{k}", head, 9.6, -35.0, 1.6, a, (1.7, 1.7), step=1.0))
    for j, (r, z) in enumerate(((5.6, -48.6), (8.0, -45.0))):          # the pits along its lip
        limbs.append(rib(f"Pit{k}_{j}", f"Pad{k}", [near(head, P(r, z)), P(r - 1.4, z + 2.4), P(r - 1.0, z + 4.0)], (2.8, 2.2), 1.6))
    bough = shape(f"Bough{k}", host, [near(host, P(39.0, -13.0)), P(48.0, -13.0), P(62.0, -11.0), P(80.0, -13.0), P(80.0, -23.0), P(64.0, -23.0), P(52.0, -26.0), near(host, P(45.0, -28.0))], (2.0, 1.6), 3.2)          # the wood goes through
    limbs.append(bough)
    prisms += K.plates(bough, (0.40,), (0.6, 2.0, 4.0))
for k in range(N):
    for part in [f"Pad{k}", f"Bough{k}"] + [f"Band{k}_{j}_{i}" for j in range(2) for i in range(4)]:
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Pad{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the head comes down a little.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "very long teeth.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Bough{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "another coil.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "half of it, let down.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Morelia",
    "premise": "A thick green snake hung over a branch in loops, the same way every day, with its head in the middle. It is waiting for it to get dark.",
    "role": "predator",
    "symmetry": N,
    "lead": 6.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Morelia viridis (green tree python)", "kept": ["coils hung over a branch", "white marks like lightning", "the head in the middle"],
              "changed": ["the heart where the branch goes through", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 3.4, "speed_ease": 2.8, "feel": "Heavy, still, and then very quick."},
}
