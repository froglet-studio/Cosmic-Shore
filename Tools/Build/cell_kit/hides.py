"""Smooth skins for animals: one plate deep, laid as hoops along a body, or over an egg."""
import math

import numpy as np

import world as W


def skin(w, body, n, pane, thick, look):
    """Hoops of plates along a bodies.Body. `look(s, f, i, q)` gives a plate's part and colour, or None to leave it out."""
    for i in range(n):
        s = (i + 0.5) / n
        m = max(5, int(math.tau * math.sqrt((body.wide(s) ** 2 + body.tall(s) ** 2) / 2) / pane))
        L = np.linalg.norm(body.path(min(1, s + 0.5 / n)) - body.path(max(0, s - 0.5 / n)))
        g = W.unit(body.path(min(1, s + 0.01)) - body.path(max(0, s - 0.01)))
        for q in range(m):
            f = ((q + 0.5) / m * math.tau + math.pi) % math.tau - math.pi
            got = look(s, f, i, q)
            p = body.at(s, f, 0)
            if got is None or not 470 < np.linalg.norm(p) < 1140:
                continue
            w.part = got[0]
            w.plate(p, body.out(s, f), g, (np.linalg.norm(body.at(s, f + math.pi / m) - body.at(s, f - math.pi / m)) * 0.90, thick, L * 0.90), got[1])


def ball(w, o, axes, radii, n, size, dom, keep=lambda d: True):
    """An egg of plates. `axes` are its own right, up and forward. `dom` is a colour, or a function of (number, direction)."""
    a, u, k = axes
    for q, d in enumerate(W.fibonacci(n)):
        if keep(d):
            out = W.unit(a * d[0] / radii[0] + u * d[1] / radii[1] + k * d[2] / radii[2])
            w.plate(o + a * d[0] * radii[0] + u * d[1] * radii[1] + k * d[2] * radii[2], out, W.unit(u - out * (u @ out) + a * 1e-3), size, dom(q, d) if callable(dom) else dom)
