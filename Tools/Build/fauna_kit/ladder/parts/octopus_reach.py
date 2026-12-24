"""OctopusReach: a further reach of a veil octopus's arm: one full wave of a tapering rope, suckers down both sides.

THE REAL ANIMAL: an octopus arm is a muscular hydrostat: it bends anywhere along its length, and a resting or
swimming octopus holds its arms in loose waves and curls, never straight (from memory, not looked up: Wells 1978,
Octopus; Yekutieli et al. 2005, J. Neurophysiol. 94:1443, on arm bending).
THE HYPERSEA'S: the reach is ONE wave, drawn in a plane: the member's own axis (+z) stands across that plane, so the
same-twice-round-its-axis law (N = 2) turns one half of the wave into the other through the crystal at its middle.
The wave's shape, sin(kx) + sin(2kx) / 2, leaves both ends running straight along the arm, so reaches join end to
end, and the straight webbed root, into one smooth wave however much each is scaled down. The colony lays two of
these behind each root, the second smaller.
"""
import math

from _env import K, member

N = 2
L = 84.0                 # one wave, end to end, along the member's own x
AMP = 9.5                # the wave's height at scale 1 (its crest is 1.3 times this)
PLANE = -4.5             # the wave lies in the plane z = PLANE, behind the crystal's back face (the colony sets it back)
STEPS = 14
prisms, limbs = [], []
curl = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.8, "pow": 1.2}


def wave(x):
    """The rope's offset at x along the reach (x from -L/2 to L/2): odd, so the half-turn maps the wave onto itself."""
    k = 2 * math.pi / L
    return AMP * (math.sin(k * x) + 0.5 * math.sin(2 * k * x))


knot = K.grown("Knot", None, [[0, 0, 2.6], [0, 0, 0.0], [0, 0, -2.0], [0, 0, PLANE]], girth=(1.2, 1.0), design="core", step=1.4,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.4})
limbs.append(knot)
for k, a in enumerate(K.angles(N, phase=0.0)):
    c, s = math.cos(a), math.sin(a)
    rot = lambda x, y, c=c, s=s: [round(x * c - y * s, 6), round(x * s + y * c, 6), PLANE]
    pts = [[0, 0, 0.0], [0, 0, PLANE * 0.5], [0, 0, PLANE]] + [rot(L / 2 * i / STEPS, wave(L / 2 * i / STEPS)) for i in range(1, STEPS + 1)]
    rope = K.grown(f"Rope{k}", None, pts, girth=(5.0, 3.0), design="rib", step=1.6, sway=curl)
    limbs.append(rope)
    for i in range(8):
        x = 6.0 + i * 4.8
        h = 1e-3
        dx, dy = 1.0, (wave(x + h) - wave(x - h)) / (2 * h)
        n = math.hypot(dx, dy)
        nx, ny = -dy / n, dx / n                      # the curve's own normal in its plane: the cups stand both sides
        side = 1 if i % 2 == 0 else -1
        r = 2.8 - 0.06 * i
        at = rot(x + side * nx * r, wave(x) + side * ny * r)
        prisms.append({"name": f"Cup{k}_{i}", "spindle": f"Rope{k}", "kind": "health", "at": at,
                       "size": [1.2, 1.2, 3.0 - 0.1 * i], "axis": rot(dx / n, dy / n)[:2] + [0.0]})

PART = member("OctopusReach", N, limbs, prisms,
              premise="A reach of a veil octopus's arm: one smooth wave of muscle, suckers down both sides.",
              feel="It ripples and curls.", rear=L / 2)
WAVE_L, WAVE_PLANE = L, PLANE      # the colony lays the wave along x, its plane PLANE behind the crystal (colonies/octopus.py)
