"""Round bodies and jointed limbs for cells that hold an animal, or anything built like one. First drawn for Anywhere but Here (cells/springtail.py).

ball: an egg of loose plates, for small things. hide: a round body in tidy courses from nose to tail, for great ones; pale courses hold its form at a
distance. limb: a hollow jointed limb along a bent line. bend: rounds the corners of that line.
"""
import math

import numpy as np

import world as W


def ball(w, c, axes, R, n, part, dom, pale, thick, cut=None):
    """An egg of plates. axes: three directions with their lengths in R. pale(q) says which plates are left pale."""
    A = np.array([a for a, _ in axes]).T
    L = np.array([l for _, l in axes])
    for i, q in enumerate(W.fibonacci(n)):
        if cut and cut(q):
            continue
        p, nrm = A @ (q * L * R), W.unit(A @ (q / L))
        e = R * float(np.mean(L)) * 3.15 / math.sqrt(n)
        w.part = part
        w.plate(c + p, nrm, W.unit(np.cross(nrm, axes[1][0]) + 1e-6), (e, thick, e), W.BLUE if pale(q) else dom)


def hide(w, c, axes, R, step, part, dom, thick, pale, skip=lambda q: False):
    """A round body in courses from nose to tail, like a drum hooped many times over."""
    (a, la), (u, lu), (s, ls) = axes
    m = int(math.pi * R / step)
    for i in range(m):
        b = math.pi * (i + 0.5) / m
        n = max(5, int(math.tau * R * math.sin(b) / (step * 1.05)))
        for j in range(n):
            f = math.tau * (j + 0.5 * (i % 2)) / n
            q = np.array([math.cos(b), math.sin(b) * math.cos(f), math.sin(b) * math.sin(f)])
            if skip(q):
                continue
            nrm = W.unit(a * q[0] / la + u * q[1] / lu + s * q[2] / ls)
            g = W.unit(np.cross(nrm, np.cross(a, nrm))) if abs(nrm @ a) < 0.999 else u
            w.part = part
            w.plate(c + (a * q[0] * la + u * q[1] * lu + s * q[2] * ls) * R, nrm, g, (math.tau * R * math.sin(b) / n * 0.89, thick, math.pi * R / m * 0.90), W.BLUE if pale(q, i) else dom)


def limb(w, P, radii, sides, step, thick, part, dom, band=4):
    """A hollow jointed limb: rings of staves along a bent line, a pale ring every `band`, thicker at the joints as `radii` says."""
    P = W.resample(np.array(P), step)
    n = len(P) - 1
    for i in range(n):
        g = W.unit(P[i + 1] - P[i])
        x, y = W.tangent_pair(g)
        r = np.interp((i + 0.5) / n, np.linspace(0, 1, len(radii)), radii)
        for j in range(sides):
            a = math.tau * (j + 0.5 * (i % 2)) / sides
            o = x * math.cos(a) + y * math.sin(a)
            w.part = part
            w.plate((P[i] + P[i + 1]) / 2 + o * r, o, g, (max(5, math.tau * r / sides * 0.86), thick, step * 0.90), W.BLUE if band and i % band == band - 1 else dom)


def bend(P, n=9):
    """The same bent line with its corners rounded."""
    P = [np.array(p, float) for p in P]
    out = [P[0]]
    for a, b, c in zip(P[:-2], P[1:-1], P[2:]):
        u, v = b + (a - b) * 0.28, b + (c - b) * 0.28
        out += [u * (1 - t) ** 2 + 2 * b * t * (1 - t) + v * t * t for t in np.linspace(0, 1, n)]
    return out + [P[-1]]
