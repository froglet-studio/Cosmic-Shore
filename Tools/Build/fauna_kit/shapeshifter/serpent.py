#!/usr/bin/env python3
"""A SERPENT COLONY'S PATH: a body that swims along its own shape, every member tracing the head's trail.

A colony whose motion has a "path" block (the dragon: a wingless eastern dragon) does not carry its S in its station
places. Its body is drawn STRAIGHT (each member at z = -d, d its distance along the spine behind the head, and x, y and
its facing in the spine's own frame there) and the S is moved into the PATH the head swims, which is fixed in space:

    orbit circle round the cell          (ShapeshifterOrbit: radius R, a tilted plane)
      + a SWELL, a long slow 3D wave      (swell_wave of the body's S wavelength; up and outward)
        + the BODY'S S, the authored one  (fitted to the layout's own spine: its wavelength, rise and weave)
          + the members' own small waves  (the limbs paddle, the whiskers stream: the colony's motion formula)

Every member sits on the path at its distance d behind the head, so a member is where the head was d / speed seconds
ago: the humps stay where they are in space and the body slides through them, and the body's shape at any moment is
the authored S (the geometry and the motion are one thing). Garrett, 2026-12-13: "it is a wingless eastern dragon
... a 3d hierarchical sinusoidal pattern ... the motion and animation must lock up with the geometry so the dragon
traces through its own path."

This file is the lab's reference for ShapeshifterSerpent.cs (pure C#): unity_export.py writes what it makes into the
library and the harness's reference, and the harness holds the C# to it.
"""
import math

import numpy as np


# ------------------------------------------------------------------ straightening a layout

def _norm(v):
    v = np.asarray(v, float)
    n = float(np.linalg.norm(v))
    return v / n if n > 1e-12 else v


def _frame(t):
    """The spine's frame where its travel is t: (x side, y up, z travel), y the body's up with its part along t taken
    out. The same rule ShapeshifterSerpent.Frame uses on the path."""
    z = _norm(t)
    up = np.array([0.0, 1.0, 0.0])
    y = up - z * float(up @ z)
    if np.linalg.norm(y) < 1e-6:
        y = np.array([0.0, 0.0, -1.0]) - z * float(-z[2])
    y = _norm(y)
    x = np.cross(y, z)
    return np.stack([x, y, z], axis=1)          # columns x, y, z


def _mat_quat(m):
    t = m[0, 0] + m[1, 1] + m[2, 2]
    if t > 0:
        s = math.sqrt(t + 1.0) * 2
        return [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, 0.25 * s]
    if m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = math.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2]) * 2
        return [0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s, (m[2, 1] - m[1, 2]) / s]
    if m[1, 1] > m[2, 2]:
        s = math.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2]) * 2
        return [(m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s, (m[0, 2] - m[2, 0]) / s]
    s = math.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1]) * 2
    return [(m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s, (m[1, 0] - m[0, 1]) / s]


def _quat_mat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def _canon(q):
    q = [float(v) for v in q]
    n = math.sqrt(sum(v * v for v in q)) or 1.0
    q = [v / n for v in q]
    return [-v for v in q] if q[3] < 0 else q


def straighten(sts, mo):
    """(stations, motion) of a layout with its S taken out: each spine member at (0, 0, -d), every other member at its
    place in the frame of the spine member it hangs from (the nearest to its chain's root), at that member's d. A
    member's wave keeps only what is its own (a limb's paddle, a whisker's stream): the spine's rise and fall is the
    path's now."""
    spine = [s for s in sts if s["chain"] == "spine"]
    P = [np.asarray(s["p"], float) for s in spine]
    d, frames = [0.0], []
    for i in range(1, len(P)):
        d.append(d[-1] + float(np.linalg.norm(P[i] - P[i - 1])))
    for i in range(len(P)):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]
        frames.append(_frame(a - b if len(P) > 1 else np.array([0.0, 0.0, 1.0])))
    sp_i = {s["id"]: i for i, s in enumerate(spine)}
    roots = {}
    for s in sts:
        if s["chain"] != "spine" and s["chain"] not in roots:
            p = np.asarray(s["p"], float)
            roots[s["chain"]] = min(range(len(P)), key=lambda i: float(np.linalg.norm(P[i] - p)))
    out_s, out_m = [], {}
    for s in sts:
        m = mo[s["id"]]
        k = sp_i.get(s["id"], roots.get(s["chain"], 0))
        F = frames[k]
        anchor = mo[spine[k]["id"]]
        local = F.T @ (np.asarray(s["p"], float) - P[k])
        if s["id"] in sp_i:
            local = np.zeros(3)
        p = [float(local[0]), float(local[1]), float(local[2] - d[k])]
        q = _canon(_mat_quat(F.T @ _quat_mat(s["q"])))
        out_s.append(dict(s, p=p, q=q))
        if s["id"] in sp_i:
            out_m[s["id"]] = dict(m, a=[0.0, 0.0, 0.0], tilt=0.0, hinge=[1.0, 0.0, 0.0])
            continue
        a = F.T @ (np.asarray(m["a"], float) - np.asarray(anchor["a"], float))
        same_tilt = abs(m["tilt"] - anchor["tilt"]) < 1e-9 and np.allclose(m["hinge"], anchor["hinge"])
        h = F.T @ np.asarray(m["hinge"], float)
        out_m[s["id"]] = dict(m, a=[round(float(v), 3) for v in a], tilt=0.0 if same_tilt else m["tilt"],
                              hinge=[round(float(v), 4) for v in _norm(h)])
    return out_s, out_m


# ------------------------------------------------------------------ the body's S, fitted

def fit_shape(sts):
    """The body's S as a wave along its travel: (wave, ax, ay, phase_x, phase_y), from the layout's own spine. x(z) =
    ax sin(2 pi z / wave + phase_x) and y(z) = ay sin(2 pi z / wave + phase_y), z along the body (0 at the head). The
    wavelength is the one that fits the rise best; the weave shares it."""
    spine = [s for s in sts if s["chain"] == "spine"]
    z = np.array([s["p"][2] for s in spine])
    x = np.array([s["p"][0] for s in spine])
    y = np.array([s["p"][1] for s in spine])
    span = float(z.max() - z.min()) or 1.0

    def fit(k, v):
        A = np.stack([np.sin(k * z), np.cos(k * z), np.ones_like(z)], 1)
        c, *_ = np.linalg.lstsq(A, v, rcond=None)
        return c, float(((A @ c - v) ** 2).sum())
    best = None
    for wave in np.linspace(span / 3.0, span * 3.0, 541):
        k = 2 * math.pi / wave
        _, r = fit(k, y)
        if best is None or r < best[0]:
            best = (r, wave)
    wave = best[1]
    k = 2 * math.pi / wave
    cy, _ = fit(k, y)
    cx, _ = fit(k, x)
    ay, py = math.hypot(cy[0], cy[1]), math.atan2(cy[1], cy[0])
    ax, px = math.hypot(cx[0], cx[1]), math.atan2(cx[1], cx[0])
    return [round(float(v), 4) for v in (wave, ax, ay, px, py)]


# ------------------------------------------------------------------ the path (the C#'s reference)

def offset(shape, swell, s):
    """The path's offset at carrier length s: (inward, along the orbit's axis), and their rates d/ds."""
    wave, ax, ay, px, py = shape
    sw, up, out = swell
    k = 2 * math.pi / wave
    x = ax * math.sin(k * s + px)
    y = ay * math.sin(k * s + py)
    dx = ax * k * math.cos(k * s + px)
    dy = ay * k * math.cos(k * s + py)
    if sw > 0:
        K = 2 * math.pi / sw
        y += up * math.sin(K * s)
        dy += up * K * math.cos(K * s)
        x += -out * 0.5 * (1.0 + math.cos(K * s))         # outward only: never toward the membrane
        dx += out * 0.5 * K * math.sin(K * s)
    return x, y, dx, dy


def point(orbit, shape, swell, s):
    """The path's point and travel (not unit) at carrier length s. orbit = (centre, u, v, n, R)."""
    C, U, V, N, R = orbit
    x, y, dx, dy = offset(shape, swell, s)
    phi = s / R
    o = math.cos(phi) * U + math.sin(phi) * V
    t = -math.sin(phi) * U + math.cos(phi) * V
    r = R - x
    return C + r * o + y * N, -dx * o + (r / R) * t + dy * N


def place(orbit, shape, swell, head, x, y, z, step):
    """A body-frame point (x, y, z) of a body whose head is at carrier length `head`: on the path at its arc length -z
    behind the head, offset by x and y in the path's frame. Walks the path in steps of `step` carrier units, as the C#
    does. Returns (place, frame matrix)."""
    want = -z
    s, arc = head, 0.0
    sign = 1.0 if want >= 0 else -1.0
    P0, _ = point(orbit, shape, swell, s)
    while True:
        P1, _ = point(orbit, shape, swell, s - sign * step)
        seg = float(np.linalg.norm(P1 - P0))
        if (arc + seg) * sign * sign >= abs(want) or seg <= 0:
            f = (abs(want) - arc) / seg if seg > 0 else 0.0
            s = s - sign * step * f
            break
        arc += seg
        s -= sign * step
        P0 = P1
    P, T = point(orbit, shape, swell, s)
    C, U, V, N, R = orbit
    Z = _norm(T)
    Y = _norm(N - Z * float(N @ Z))
    X = np.cross(Y, Z)
    return P + X * x + Y * y, np.stack([X, Y, Z], axis=1)
