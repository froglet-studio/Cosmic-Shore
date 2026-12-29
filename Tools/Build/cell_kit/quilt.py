"""QUILT: dress any shape in ordered rows of panes, so a wall can curve, fork and pierce and still look laid by hand.

A shape is a function field(P) of (n,3) points, negative on one side of its surface and positive on the other. `quilt`
spreads points over the surface, combs a direction over them that agrees with its neighbours everywhere it can, then
lets every point agree with its neighbours on ONE grid that follows that direction. Each knot of the grid is a pane.
This is the field-aligned remeshing of Jakob et al. (Instant Meshes, 2015), cut down to what a cell needs.

    q = quilt(field, (30, 44), along=lambda P, N: ...)     # rows of panes 30 wide and 44 long, long side near `along`
    q = kept("gyroid", field, (30, 44), ...)               # the same, read from skins/gyroid.npz when nothing changed
    lay(w, q, thick=4, dom=lambda p, n: ...)               # into a World

The comb is an iteration, so two machines may end a hair apart and disagree on a knot. `kept` therefore writes the
result down, and the file ships with the cell: `cell.py write` and `--check` read it and never comb again. Combing
needs scipy; reading does not.
"""
from __future__ import annotations

import hashlib
import inspect
import os

import numpy as np

import world as W

HERE = os.path.dirname(os.path.abspath(__file__))
SKINS = os.path.join(HERE, "skins")


def gradient(field, P, h=0.5):
    e = np.eye(3) * h
    return np.stack([field(P + e[k]) - field(P - e[k]) for k in range(3)], 1) / (2 * h)


def onto(field, P, rounds=8, most=20.0):
    """Points walked down the gradient to the surface."""
    for _ in range(rounds):
        g = gradient(field, P)
        f = field(P)
        step = -(f / np.maximum((g * g).sum(1), 1e-12))[:, None] * g
        n = np.linalg.norm(step, axis=1, keepdims=True)
        P = P + step * np.minimum(1, most / np.maximum(n, 1e-9))
    return P


def scatter(field, gap, inside, seed, box=1180.0):
    """Points over the whole surface, no two nearer than about `gap`."""
    rng = np.random.default_rng(seed)
    side = gap * 1.6
    k = np.arange(-box, box, side)
    out = []
    for z in k:                                             # a slab at a time, to keep the memory small
        G = np.stack(np.meshgrid(k, k, [z], indexing="ij"), -1).reshape(-1, 3)
        G = G[inside(G, 1.5 * side)]
        if not len(G):
            continue
        f, g = field(G), np.linalg.norm(gradient(field, G), axis=1)
        G = G[np.abs(f) < 1.3 * side * np.maximum(g, 1e-9)]
        for _ in range(4):
            out.append(G + rng.uniform(-0.5, 0.5, G.shape) * side)
    P = onto(field, np.concatenate(out))
    ok = np.isfinite(P).all(1)
    P = P[ok]
    g = np.linalg.norm(gradient(field, P), axis=1)
    P = P[(np.abs(field(P)) < 0.05 * gap * np.maximum(g, 1e-9)) & inside(P, 0.0)]
    return thin(P, gap, rng)


def thin(P, gap, rng):
    """Dart throwing: keep a point only when no kept point is nearer than `gap`."""
    from scipy.spatial import cKDTree
    P = P[rng.permutation(len(P))]
    near = cKDTree(P).query_ball_point(P, gap, workers=4)
    gone, keep = np.zeros(len(P), bool), []
    for i in range(len(P)):
        if not gone[i]:
            keep.append(i)
            gone[near[i]] = True
    return P[keep]


def flat(v, n):
    return W.unit(v - n * (v * n).sum(-1, keepdims=True))


def comb_direction(P, N, O, nb, turns, rounds, rng, pull=None, hold=0.0):
    """Smooth a direction that means the same thing after a half turn (turns=2) or a quarter turn (turns=4)."""
    for r in range(rounds):
        me = np.where(rng.random(len(P)) < 0.6)[0]
        acc, weight = O[me].copy(), 1.0
        n = N[me]
        for k in range(nb.shape[1]):
            o, m = O[nb[me, k]], N[nb[me, k]]
            if turns == 4:
                a, b = acc, np.cross(n, acc)
                c, d = o, np.cross(m, o)
                dots = np.stack([(a * c).sum(1), (a * d).sum(1)], 1)
                best = np.abs(dots).argmax(1)
                pick = np.where(best[:, None] == 0, c, d) * np.sign(dots[np.arange(len(me)), best])[:, None]
            else:
                pick = o * np.where((acc * o).sum(1) < 0, -1, 1)[:, None]
            acc = flat(acc * weight + pick, n)
            weight += 1
        if pull is not None and hold:
            s = (acc * pull[me]).sum(1)
            acc = flat(acc + hold * pull[me] * np.where(s < 0, -1, 1)[:, None], n)
        O[me] = acc
    return O


def comb_grid(P, N, O, K, nb, size, rounds, rng):
    """Let every point agree with its neighbours on where the grid's knots are. K is the knot nearest each point."""
    a, b = size
    for r in range(rounds):
        me = np.where(rng.random(len(P)) < 0.6)[0]
        acc, weight = K[me].copy(), 1.0
        n, o = N[me], O[me]
        t = np.cross(n, o)
        for k in range(nb.shape[1]):
            j = nb[me, k]
            oj, tj = O[j], np.cross(N[j], O[j])
            if a == b:                                      # a quarter turn may stand between the two frames
                swap = np.abs((o * oj).sum(1)) < np.abs((o * tj).sum(1))
                oj, tj = np.where(swap[:, None], tj, oj), np.where(swap[:, None], oj, tj)
            d = acc - K[j]
            q = K[j] + oj * (np.round((d * oj).sum(1) / a) * a)[:, None] + tj * (np.round((d * tj).sum(1) / b) * b)[:, None]
            acc = (acc * weight + q) / (weight + 1)
            weight += 1
        acc = acc - n * ((acc - P[me]) * n).sum(1, keepdims=True)
        d = P[me] - acc
        K[me] = acc + o * (np.round((d * o).sum(1) / a) * a)[:, None] + t * (np.round((d * t).sum(1) / b) * b)[:, None]
    return K


def quilt(field, size, along=None, hold=0.15, inside=None, seed=1, rounds=60, fine=3.4):
    """{pos, normal, along} of the panes. size = (length along the comb, width across it), the pitch of the grid. `along`
    gives the direction wanted (it need not lie in the surface, nor be the same everywhere); `hold` is how hard."""
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(seed)
    low = min(size)
    if inside is None:
        inside = lambda P, slack: (lambda r: (r > 416 - slack) & (r < 1176 + slack))(np.linalg.norm(P, axis=1))
    P0 = scatter(field, low / fine, inside, seed)
    levels = [P0]
    while len(levels) < 4 and len(levels[-1]) > 400:
        levels.append(thin(levels[-1], low / fine * 1.9 ** len(levels), rng))
    O = K = prev = None
    turns = 4 if size[0] == size[1] else 2
    for P in levels[::-1]:
        N = W.unit(gradient(field, P))
        tree = cKDTree(P)
        nb = tree.query(P, 9, workers=4)[1][:, 1:]
        nb = np.minimum(nb, len(P) - 1)
        pull = None
        if along is not None:
            v = np.asarray(along(P, N), float)
            pull = flat(v, N)
            bad = np.linalg.norm(np.cross(N, W.unit(v)), axis=1) < 0.15
            pull[bad] = 0
        if O is None:
            O = flat(rng.normal(size=P.shape), N) if pull is None else np.where(np.abs(pull).sum(1, keepdims=True) > 0, pull, flat(rng.normal(size=P.shape), N))
            O = comb_direction(P, N, O, nb, turns, rounds * 2, rng, pull, hold)
            K = P.copy()
        else:
            j = prev.query(P)[1]
            O = flat(O[j], N)
            K = K[j]
            O = comb_direction(P, N, O, nb, turns, rounds, rng, pull, hold)
            d = P - K
            t = np.cross(N, O)
            K = K + O * (np.round((d * O).sum(1) / size[0]) * size[0])[:, None] + t * (np.round((d * t).sum(1) / size[1]) * size[1])[:, None]
        K = comb_grid(P, N, O, K, nb, size, rounds * (2 if prev is None else 1), rng)
        prev = tree
    # each knot is where many points agree: gather them, the most agreed first
    tree = cKDTree(K)
    near = tree.query_ball_point(K, low * 0.3, workers=4)
    votes = np.array([len(x) for x in near])
    gone, at = np.zeros(len(K), bool), []
    for i in np.argsort(-votes, kind="stable"):
        if not gone[i] and votes[i] >= 3:
            at.append(K[near[i]].mean(0))
            gone[near[i]] = True
    C = onto(field, np.array(at), 4, low * 0.3)
    keep = inside(C, 0.0)
    C = C[keep]
    N1 = W.unit(gradient(field, C))
    D = flat(O[prev.query(C)[1]], N1)
    # two knots nearer than most of a pane are one knot counted twice
    order, gone, keep = np.arange(len(C)), np.zeros(len(C), bool), []
    t = np.cross(N1, D)
    for i, js in enumerate(cKDTree(C).query_ball_point(C, max(size) * 0.8)):
        if gone[i]:
            continue
        keep.append(i)
        for j in js:
            if j > i:
                d = C[j] - C[i]
                if abs(d @ D[i]) < 0.6 * size[0] and abs(d @ t[i]) < 0.6 * size[1]:
                    gone[j] = True
    return {"pos": C[keep], "normal": N1[keep], "along": D[keep], "size": np.array(size, float)}


def plain(x):
    """Numbers to a ten-thousandth, so that two machines' maths libraries give one mark."""
    if isinstance(x, (list, tuple, np.ndarray)):
        return [plain(y) for y in x]
    return round(float(x), 4) + 0.0 if isinstance(x, (float, np.floating)) else x


def kept(key, field, size, **k):
    """`quilt`, written down in skins/<key>.npz with a mark of the field's own source and numbers. Give `mark` whatever
    else the shape depends on (a seed, a list of rooms)."""
    mark = k.pop("mark", "")
    h = hashlib.md5(repr((inspect.getsource(field), plain(mark), size, sorted((a, inspect.getsource(b) if callable(b) else b) for a, b in k.items()))).encode()).hexdigest()
    path = os.path.join(SKINS, key + ".npz")
    if os.path.exists(path):
        with np.load(path) as z:
            if str(z["mark"]) == h:
                return {n: z[n].astype(float) for n in ("pos", "normal", "along", "size")}
    q = quilt(field, size, **k)
    os.makedirs(SKINS, exist_ok=True)
    np.savez_compressed(path, mark=h, **{n: v.astype("<f4") for n, v in q.items()})
    return {n: v.astype("<f4").astype(float) for n, v in q.items()}


def lay(w, q, thick=4.0, dom=W.BLUE, fill=0.86, skip=None, kind=W.PLAIN, lift=0.0, scale=None):
    """The panes as prisms. dom, skip, kind and scale may be functions of (position, normal)."""
    call = lambda f, p, n: f(p, n) if callable(f) else f
    a, b = q["size"]
    n = 0
    for p, m, d in zip(q["pos"], q["normal"], q["along"]):
        if skip and skip(p, m):
            continue
        s = call(scale, p, m) if scale else 1.0
        n += bool(w.plate(p + m * lift, m, d, (b * fill * s, thick, a * fill * s), call(dom, p, m), call(kind, p, m)))
    return n


def lip(w, field, r, width, height, step, dom=W.BLUE, turns=5, fill=0.84, face=None):
    """A line of prisms along the edge a shape leaves on the shell of radius `r`: the rim of a mouth."""
    import ground as G
    for run in G.zero_lines(lambda d: field(np.asarray(d) * r), turns):
        p = run * r
        if np.linalg.norm(np.diff(p, axis=0), axis=1).sum() > 3 * step:
            w.rod(p, width, height, step, dom, normal=face or W.unit, fill=fill)


def lane(starts, clear=84):
    """True for a point in the way of the pilots who start at `starts`, [(pilots, radius, turn)]: arenas.py wants every
    count of pilots to have a clear run, and a folded wall may have to be opened for one. `clear` is from the middle of a pane."""
    import arenas
    T = np.concatenate([arenas.track(arenas.turned(arenas.formation(n), t), r) for n, r, t in starts])
    return lambda p, *_: bool((((T - p) ** 2).sum(1) < clear * clear).any())


def open_lane(w, starts, clear=100):
    """Take out of a finished world whatever stands in the way of `starts`. Call it last in build()."""
    way = lane(starts, clear)
    keep = [i for i, p in enumerate(w.c) if not way(p)]
    for name in ("c", "R", "s", "dom", "kind", "tag"):
        setattr(w, name, [getattr(w, name)[i] for i in keep])


def first(w, *parts):
    """Put these parts ahead of the rest. Where two prisms clip, the later one shrinks or goes, so a thin telling part (a rim,
    a rib, an edge) must be laid before the mass it sits on. Call it last in build()."""
    order = sorted(range(len(w.c)), key=lambda i: w.tag[i] not in parts)
    for name in ("c", "R", "s", "dom", "kind", "tag"):
        setattr(w, name, [getattr(w, name)[i] for i in order])


def spaced(P, gap, want=None, taken=()):
    """Indices of points at least `gap` apart, in the order given; `taken` are places already used."""
    out, have = [], [np.asarray(p, float) for p in taken]
    for i, p in enumerate(P):
        if not have or (np.linalg.norm(np.array(have) - p, axis=1) > gap).all():
            out.append(i)
            have.append(p)
            if want and len(out) >= want:
                break
    return out


# ── shapes to give it: distances, negative inside ──

def smin(a, b, k):
    """The nearer of two shapes, with the crease between them filled over a width of about k."""
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def tube(P, line, radius):
    """Distance to a pipe along a polyline. radius is a number, or one for each point of the line."""
    P, line = np.asarray(P, float), np.asarray(line, float)
    r = np.broadcast_to(radius, len(line)).astype(float)
    out = np.full(len(P), np.inf)
    mid, reach = line.mean(0), np.linalg.norm(line - line.mean(0), axis=1).max() + r.max()
    away = np.linalg.norm(P - mid, axis=1) - reach
    near = away < 260                                          # far points need only know that they are far
    out[~near] = away[~near]
    Q_, best = P[near], np.full(near.sum(), np.inf)
    for a, b, ra, rb in zip(line[:-1], line[1:], r[:-1], r[1:]):
        ab = b - a
        t = np.clip((Q_ - a) @ ab / (ab @ ab), 0, 1)
        best = np.minimum(best, np.linalg.norm(Q_ - a - t[:, None] * ab, axis=1) - (ra + (rb - ra) * t))
    out[near] = best
    return out


def pebble(P, at, F, half):
    """Distance, near enough, to an ellipsoid with half axes `half` along the columns of F."""
    q = (np.asarray(P) - at) @ F
    k0 = np.linalg.norm(q / half, axis=1)
    k1 = np.linalg.norm(q / np.square(half), axis=1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
