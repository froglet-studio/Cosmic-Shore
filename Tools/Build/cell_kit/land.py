"""Land the landscape cells share: fields on the unit sphere, and the lines where a field takes one value.

    ball(turns)                    an even mesh of the unit sphere, points and triangles
    lines(values, at)              the lines where `values` (one per point of the ball) equals `at`, as runs of directions
    Waves(seed, fineness, spread)  a train of waves that rolls over the sphere: phase, strength, and lines of one phase
    noise(seed, fineness)          a smooth random field of about -1 to 1
    ferns(roots, goals, step, near) branching figures that share the sphere out between them, as lightning and frost do
    deal(runs, length)             a team for every point of a set of runs, changing hands every `length` radians
"""
import functools
import math

import numpy as np

import world as W


@functools.lru_cache(4)
def ball(turns=6):
    g = (1 + 5 ** 0.5) / 2
    V = W.unit(np.array(((-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g),
                         (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)), float))
    F = np.array(((0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6),
                  (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)))
    for _ in range(turns):
        E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1)
        e, back = np.unique(E, axis=0, return_inverse=True)
        x, y, z = (back.reshape(-1) + len(V)).reshape(3, -1)
        V = np.concatenate([V, W.unit(V[e[:, 0]] + V[e[:, 1]])])
        a, b, c = F.T
        F = np.concatenate([np.stack(t, 1) for t in ((a, x, z), (b, y, x), (c, z, y), (x, y, z))])
    return V, F


def lines(values, at=0.0, where=None, turns=6):
    """Runs of directions, each an (n, 3) array, closed when its ends meet. `where` keeps the points it is true at."""
    V, F = ball(turns)
    f = np.asarray(values) - at
    f = np.where(f == 0, 1e-12, f)
    up = f > 0
    hit = F[(up[F].any(1)) & (~up[F].all(1))]
    if where is not None:
        hit = hit[where[hit].all(1)]
    point, link = {}, {}
    for t in hit.tolist():
        cut = []
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            if up[a] != up[b]:
                k = (a, b) if a < b else (b, a)
                if k not in point:
                    point[k] = W.unit(V[k[0]] + (V[k[1]] - V[k[0]]) * f[k[0]] / (f[k[0]] - f[k[1]]))
                cut.append(k)
        link.setdefault(cut[0], []).append(cut[1])
        link.setdefault(cut[1], []).append(cut[0])
    seen, runs = set(), []
    for start in [k for k in link if len(link[k]) == 1] + list(link):         # open lines from an end, then the closed ones
        if start in seen:
            continue
        run, k = [], start
        while k is not None:
            seen.add(k)
            run.append(point[k])
            last, k = k, next((q for q in link[k] if q not in seen), None)
        if len(run) > 2 and start in link[last]:
            run.append(run[0])
        if len(run) > 2:
            runs.append(np.array(run))
    return runs


def noise(seed, fineness, waves=24):
    rng = np.random.default_rng(seed)
    K = W.unit(rng.normal(size=(waves, 3))) * fineness
    p = rng.uniform(0, math.tau, waves)
    return lambda d: np.cos(np.asarray(d) @ K.T + p).sum(-1) / math.sqrt(waves / 2)


class Waves:
    """Waves that roll one way over the sphere, as wind drives them. Where trains meet, crests fork and end, and round the
    two poles of `axis`, where no wind blows, they close into rings and stars."""

    def __init__(self, seed, fineness, spread=0.3, axis=(0.3, 1, 0.2), waves=14):
        rng = np.random.default_rng(seed)
        self.K = (W.unit(axis) + spread * rng.normal(size=(waves, 3))) * fineness
        self.p = rng.uniform(0, math.tau, waves)

    def train(self, d):
        return np.exp(1j * (np.asarray(d) @ self.K.T + self.p)).sum(-1) / math.sqrt(len(self.p))

    def phase(self, d):
        return (np.angle(self.train(d)) / math.tau) % 1.0

    def strength(self, d):
        return np.abs(self.train(d))

    def lines(self, phase, floor=0.0, turns=6):
        """The lines of one phase (0..1), where the train is stronger than `floor`."""
        V, _F = ball(turns)
        z = self.train(V) * np.exp(-1j * math.tau * phase)
        return lines(z.imag, 0.0, (z.real > 0) & (np.abs(z) > floor), turns)


def deal(runs, length):
    """[(points, team of each point)] for every run: long lines change hands every `length` radians, in turn."""
    out, dealt = [], 0
    for run in sorted(runs, key=lambda r: -span(r)):
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(run, axis=0), axis=1))]
        parts = max(1, round(s[-1] / length))
        k = np.minimum((s / max(s[-1], 1e-9) * parts).astype(int), parts - 1)
        out.append((run, np.array([W.TEAMS[(dealt + j) % 3] for j in k])))
        dealt += parts
    return out


def span(run):
    return float(np.linalg.norm(np.diff(run, axis=0), axis=1).sum())


def even(run, n):
    """The run cut into n even steps: (middles, the way each step runs, the length of each step), directions all."""
    p = W.resample(run, span(run) / max(n, 1))
    go = np.diff(p, axis=0)
    return W.unit(p[1:] + p[:-1]), W.unit(go), np.linalg.norm(go, axis=1)


def first(w, *parts):
    """Put these parts at the head of the world, so that where two prisms clip it is the other one that gives way. For the small telling part
    (a cap, a flame, a sail) that stands on a mass laid before it."""
    rank = {p: i for i, p in enumerate(parts)}
    order = sorted(range(len(w.tag)), key=lambda i: rank.get(w.tag[i], len(parts)))
    for name in ("c", "R", "s", "dom", "kind", "tag"):
        col = getattr(w, name)
        setattr(w, name, [col[i] for i in order])


def tube(w, pts, radius, sides, step, team, thick=7, wrap=0.93, fill=0.92):
    """A hollow pipe along a line: hoops of `sides` panels, one hoop every `step`. `radius(f)` is its half width at a fraction f of the way and
    `team(k, i, n)` the colour of panel i in hoop k of n; a team of None leaves that panel out. The panels do not twist round the line."""
    p = W.resample(np.asarray(pts, float), step)
    n = len(p) - 1
    go = W.unit(np.diff(p, axis=0))
    x = W.tangent_pair(go[0])[0]
    for k in range(n):
        x = W.unit(x - go[k] * (x @ go[k]))
        y = np.cross(go[k], x)
        r0, r1 = radius(k / n), radius((k + 1) / n)
        r = (r0 + r1) / 2
        for i in range(sides):
            e = math.tau * (i + 0.5) / sides
            t = team(k, i, n)
            if t is None:
                continue
            o = x * math.cos(e) + y * math.sin(e)
            run = p[k + 1] - p[k] + o * (r1 - r0)
            w.plate((p[k] + p[k + 1]) / 2 + o * r, np.cross(run, np.cross(o, run)), run, (2 * r * math.tan(math.pi / sides) * wrap, thick, np.linalg.norm(run) * fill), t)


def slices(shape, n):
    """The outline cut into n upright strips: [(x, low, high)], one entry for each run of the shape a strip crosses."""
    P = np.array(shape, float)
    Q = np.roll(P, -1, axis=0)
    x0, x1 = P[:, 0].min(), P[:, 0].max()
    out = []
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        ys = sorted(p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]) for p, q in zip(P, Q) if (p[0] > x) != (q[0] > x))
        out += [(x, lo, hi) for lo, hi in zip(ys[::2], ys[1::2]) if hi - lo > 2]
    return out, (x1 - x0) / n


def grow(w, start, pivot, f):
    """Everything laid since `start`, made f times as large about a point on the ground."""
    for i in range(start, len(w.c)):
        w.c[i] = pivot + (np.asarray(w.c[i]) - pivot) * f
        t = np.asarray(w.s[i], float)
        w.s[i] = tuple(t * f) if isinstance(w.s[i], tuple) else t * f


def ferns(roots, goals, step, near, stop=400):
    """Ferns that spread over the sphere from each root until every goal is reached or another fern has it: the figure
    lightning, frost and rivers draw. `goals` are directions to reach, `step` how far a fern grows at a time and `near`
    how close counts as reached, in radians. Returns (points, parent of each point or -1, root of each, load), where the
    load is how many tips hang from a point, so a branch can be as wide as what it carries."""
    P = [W.unit(r) for r in roots]
    parent, root = [-1] * len(P), list(range(len(P)))
    left = np.asarray(goals)
    tried = set()
    for _ in range(stop):
        N = np.array(P)
        dots = left @ N.T
        best = dots.argmax(1)
        keep = dots[np.arange(len(left)), best] < math.cos(near)
        left, best = left[keep], best[keep]
        grew = False
        for n in np.unique(best):
            pull = left[best == n]
            go = W.unit(pull - N[n] * (pull @ N[n])[:, None]).sum(0)
            go = go - N[n] * (go @ N[n])
            if np.linalg.norm(go) < 1e-6:
                go = pull[0] - N[n] * (pull[0] @ N[n])
            new = W.unit(N[n] + W.unit(go) * math.tan(step))
            key = (int(n), tuple(np.round(new, 4)))
            if key in tried:                                    # pulled evenly from two sides: take the nearer one alone
                q = pull[(pull @ N[n]).argmax()]
                new = W.unit(N[n] + W.unit(q - N[n] * (q @ N[n])) * math.tan(step))
                key = (int(n), tuple(np.round(new, 4)))
                if key in tried:
                    continue
            tried.add(key)
            P.append(new)
            parent.append(int(n))
            root.append(root[n])
            grew = True
        if not grew or not len(left):
            break
    load = np.zeros(len(P))
    has = np.zeros(len(P), bool)
    has[[p for p in parent if p >= 0]] = True
    load[~has] = 1
    for i in range(len(P) - 1, -1, -1):
        if parent[i] >= 0:
            load[parent[i]] += load[i]
    return np.array(P), parent, root, load


def wind(d, centres, turns, reach=0.50):
    """The direction d after the space round each centre has turned: by `turns` radians at the centre, fading over `reach`.
    A tidy straight layout becomes spirals, and lines that did not cross before do not cross after (Tidal Tails)."""
    d = np.asarray(d, float)
    for c, t in zip(centres, turns):
        w = t * math.exp(-(math.acos(np.clip(d @ c, -1, 1)) / reach) ** 1.5)
        d = d * math.cos(w) + np.cross(c, d) * math.sin(w) + c * (c @ d) * (1 - math.cos(w))
    return W.unit(d)
