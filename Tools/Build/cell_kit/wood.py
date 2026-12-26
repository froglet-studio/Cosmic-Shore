"""Wood the forest cells share: trunks with bark, boughs that reach for room, roots, leaves. Laid thick parts first.

    reach(rng, start, goals, step)          a tree grown towards `goals` (space colonisation): Wood(P, parent, load, kids)
    limbs(w, wood, width, dom)              its limbs as prisms, each as thick as the twigs it carries
    stem(w, path, radius, n, step, dom)     a hollow trunk: rows of bark staves round a curve, with doors where `skip` says
    leaf(w, at, along, normal, L, wide, dom)    one leaf: two halves folded along the rib
    ground(d, o, t)                         a path over the core's shore

A tree is recognised by how it forks and by what its thickness does, so neither is drawn by hand: a limb carries what
its twigs add up to (`width` of the load), and twigs go where there is light no other twig has taken.
"""
import math
from collections import namedtuple

import numpy as np

import world as W

FLOOR = 426.0
Wood = namedtuple("Wood", "P parent load kids")


def spread(n, seed, rounds=60, jitter=0.5):
    """n directions, uneven as trees stand but none crowded: fibonacci shaken, then pushed apart a little."""
    rng = np.random.default_rng(seed)
    P = W.unit(W.fibonacci(n) + rng.normal(size=(n, 3)) * jitter * math.sqrt(4 / n))
    for _ in range(rounds):
        D = P[:, None] - P[None]
        q = np.maximum((D ** 2).sum(2), 1e-6)
        P = W.unit(P + (D / q[..., None] ** 1.5).sum(1) * 0.25 / n ** 1.5)
    return P


def reach(rng, start, goals, step, kill=1.0, hold=0.0, turns=90, shy=0.7, pull=None):
    """Grow from the polyline `start` until every goal has a twig within `kill` steps. `hold` keeps a limb on its way
    (0 to 1); `pull` is a vector added to every step, for a crown that lifts or weeps."""
    pos = [np.asarray(p, float) for p in start]
    parent = list(range(-1, len(pos) - 1))
    goals = np.asarray(goals, float)
    near = np.full(len(goals), np.inf)
    who = np.zeros(len(goals), int)
    done = 0
    for _ in range(turns):
        P = np.array(pos)
        for i in range(done, len(P)):
            d = np.linalg.norm(goals - P[i], axis=1)
            m = d < near
            near[m], who[m] = d[m], i
        done = len(P)
        live = near > step * kill
        if not live.any():
            break
        grew = False
        for n in np.unique(who[live]):
            v = W.unit(W.unit(goals[live & (who == n)] - P[n]).sum(0) + rng.normal(size=3) * 0.05)
            if hold and parent[n] >= 0:
                v = W.unit(v + hold * W.unit(P[n] - P[parent[n]]))
            if pull is not None:
                v = W.unit(v + pull)
            q = P[n] + v * step
            if np.linalg.norm(np.array(pos) - q, axis=1).min() > step * shy:
                pos.append(q)
                parent.append(int(n))
                grew = True
        if not grew:
            break
    return weigh(np.array(pos), parent)


def weigh(P, parent):
    """What every node carries: the number of twig ends beyond it."""
    kids = np.zeros(len(P), int)
    for p in parent[1:]:
        kids[p] += 1
    load = np.where(kids == 0, 1.0, 0.0)
    for n in range(len(P) - 1, 0, -1):
        load[parent[n]] += load[n]
    return Wood(P, parent, load, kids)


def limbs(w, wood, width, dom, face=None, flat=0.75, fill=0.88, least=0.0, first=1, tip=None):
    """A prism per step, the heaviest first so a twig yields to its bough. `width(load)` is full width; `face(p)` the way
    the flat side looks; `tip` a colour for the last prism of each twig."""
    for n in np.argsort(-wood.load[first:], kind="stable") + first:
        a, b = wood.P[wood.parent[n]], wood.P[n]
        t = width(wood.load[n])
        if t < least:
            continue
        c = (a + b) / 2
        d = tip if tip is not None and wood.kids[n] == 0 else dom(n) if callable(dom) else dom
        w.add(c, W.frame(b - a, face(c) if face else W.unit(c)), (t, t * flat, np.linalg.norm(b - a) * fill), d)


def ends(wood):
    """[(tip, direction)] of every twig."""
    return [(wood.P[n], W.unit(wood.P[n] - wood.P[wood.parent[n]])) for n in range(1, len(wood.P)) if wood.kids[n] == 0]


def frames(path):
    """(points, tangents, x, y) down a curve, turned as little as the curve allows, so bark runs straight."""
    p = np.asarray(path, float)
    t = W.unit(np.gradient(p, axis=0))
    x = np.empty_like(p)
    x[0] = W.tangent_pair(t[0])[0]
    for k in range(1, len(p)):
        x[k] = W.unit(x[k - 1] - t[k] * np.dot(x[k - 1], t[k]))
    return p, t, x, np.cross(t, x)


def stem(w, path, radius, n, step, dom, thick=5.0, twist=0.0, skip=None, furrow=0.0, stagger=0.0, fill=0.86, long=0.88, flute=None, spin=0.0):
    """Bark round a curve. `radius(t)`; n staves a row; `skip(t, a, k, i)` leaves a stave out (a door, a scar); `furrow`
    sets every other stave back; `flute(t, a)` scales the radius round the trunk (a buttressed foot); `dom(k, i)`."""
    path = W.resample(path, step)
    p, _t, x, y = frames(path)
    m = len(p) - 1
    for k in range(m):
        t = (k + 0.5) / m
        r, r2 = radius(k / m), radius((k + 1) / m)
        for i in range(n):
            q = (i + stagger * (k % 2)) * math.tau / n + spin
            a0, a1 = q + twist * k / m, q + twist * (k + 1) / m
            if skip and skip(t, (a0 + a1) / 2 % math.tau, k, i):
                continue
            back = 1 - furrow * (i % 2)
            f0 = flute(k / m, a0) if flute else 1.0
            f1 = flute((k + 1) / m, a1) if flute else 1.0
            u0, u1 = x[k] * math.cos(a0) + y[k] * math.sin(a0), x[k + 1] * math.cos(a1) + y[k + 1] * math.sin(a1)
            a, b = p[k] + u0 * r * f0 * back, p[k + 1] + u1 * r2 * f1 * back
            wide = math.tau * (r + r2) / 2 / n * fill * (0.9 if furrow and i % 2 else 1.0)
            w.add((a + b) / 2, W.frame(b - a, u0 + u1), (wide, thick, np.linalg.norm(b - a) * long), dom(k, i) if callable(dom) else dom)


def leaf(w, at, along, normal, L, wide, dom, fold=0.35, thick=2.0, rib=None):
    """Two halves folded along the rib, the stalk at `at`."""
    along = W.unit(along)
    side = W.unit(np.cross(normal, along))
    up = np.cross(along, side)
    for m in (-1, 1):
        s = side * m * math.cos(fold) + up * math.sin(fold)
        w.plate(at + along * L * 0.5 + s * wide * 0.30, np.cross(along, s) * m, along, (wide * 0.5, thick, L * 0.9), dom if m > 0 or rib is None else rib)


def ground(d, o, reach_, high=0.0):
    """A point on the shore `reach_` units from the foot d along the tangent o."""
    return W.unit(d * FLOOR + o * reach_) * (FLOOR + high)


def round_about(d, a):
    u, v = W.tangent_pair(d)
    return u * math.cos(a) + v * math.sin(a)


def liana(w, a, b, sag, dom, thick=6.0, leaves=0.5, wave=0.0, accent=W.BLUE, step=26):
    """A vine slung between two trees, sagging toward the core, with a pair of leaves every other step."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    side = W.unit(np.cross(a, b))
    p = lambda t: a + (b - a) * t - W.unit(a + b) * sag * 4 * t * (1 - t) + side * wave * math.sin(math.tau * 1.5 * t) * math.sin(math.pi * t)
    path = W.resample([p(t) for t in np.linspace(0, 1, 40)], step)
    w.rod(path, thick, thick * 0.8, step, dom, normal=W.unit, taper=lambda t: 1.2 - 0.6 * math.sin(math.pi * t))
    for k in range(1, len(path) - 1):
        if (k * leaves) % 1 < leaves:
            up = W.unit(path[k])
            go = W.unit(path[k + 1] - path[k - 1])
            o = np.cross(go, up) * (1 if (k % 4 < 2) else -1)
            leaf(w, path[k] - up * thick * 0.6 + o * thick * 0.6, o * 0.8 - up + go * 0.3, W.unit(go + up * 0.3), 26, 17, accent if k % 5 == 0 else dom, fold=0.4)
    return path


def sapling(w, foot, height, dom, whorls=4, spread_=46, lean=None, accent=W.BLUE):
    """A young tree waiting for light: a thin pole and tiers of three boughs, each ending in a leaf."""
    d = W.unit(foot)
    lean = np.zeros(3) if lean is None else lean
    at = lambda t: foot + d * height * t + lean * height * 0.12 * t * t
    w.rod([at(t) for t in np.linspace(0, 1, 9)], 6.5, 6.5, 27, dom, fill=0.9, taper=lambda t: 1.2 - 0.6 * t)
    for j in range(whorls):
        t = 0.42 + 0.54 * j / max(1, whorls - 1)
        L = spread_ * (1.15 - 0.75 * (t - 0.42))
        for i in range(3):
            o = round_about(d, i * math.tau / 3 + j * 1.05 + height)
            g = W.unit(o + d * 0.35)
            w.plate(at(t) + g * (5 + L * 0.25), d, g, (3.6, 2.6, L * 0.46), dom)
            h = W.unit(g - d * 0.25)
            w.plate(at(t) + g * L * 0.52 + h * L * 0.34, d, h, (L * 0.36, 2.4, L * 0.62), accent if (i + j) % 6 == 0 else dom)


def share(weights):
    """A team for each body, the heaviest first, always to the team that has least: no body's size goes with its colour."""
    have, out = dict.fromkeys(W.TEAMS, 0.0), [0] * len(weights)
    for k in sorted(range(len(weights)), key=lambda k: -weights[k]):
        t = min(W.TEAMS, key=have.get)
        have[t] += weights[k]
        out[k] = t
    return out


def after(dom, n=1):
    """The team `n` on from this one."""
    return W.TEAMS[(W.TEAMS.index(dom) + n) % 3]


def sheet(w, f, us, vs, dom, skip=None, thick=5.0, fill=0.93):
    """Any surface as one grid of cells, so nothing overlaps: `f(u, v)` a point of it, `us` and `vs` the grid lines, `v`
    the way the prisms run. `skip(i, j)` leaves a cell out (a window, a tear, a door); `dom` may be a function of (i, j)."""
    P = [[np.asarray(f(u, v), float) for v in vs] for u in us]
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            if skip and skip(i, j):
                continue
            a, b, c, d = P[i][j], P[i][j + 1], P[i + 1][j], P[i + 1][j + 1]
            h, g = (b + d - a - c) / 2, (c + d - a - b) / 2
            n = np.cross(h, g)
            if np.linalg.norm(n) < 40 or np.linalg.norm(h) < 6:
                continue
            h1 = W.unit(h)
            w.plate((a + b + c + d) / 4, W.unit(n), h, (np.linalg.norm(g - h1 * (g @ h1)) * fill, thick, np.linalg.norm(h) * 0.95), dom(i, j) if callable(dom) else dom)


def turned(w, c, up, prof, n, m, dom, skip=None, thick=5.0, k=0.0, flute=None, fill=0.93):
    """A hollow turned body (a gourd, a pod, a ball): `prof(v)` gives (radius, height along `up`) from one end to the
    other, `flute(a)` scales the radius round it, `skip(i, j)` cuts a door. n staves round, m rows along."""
    x, y = W.tangent_pair(up)

    def f(a, v):
        r, h = prof(v)
        return c + (x * math.cos(a + k) + y * math.sin(a + k)) * r * (flute(a) if flute else 1.0) + up * h
    sheet(w, f, [math.tau * i / n for i in range(n + 1)], np.linspace(0, 1, m + 1), dom, skip=skip, thick=thick, fill=fill)
