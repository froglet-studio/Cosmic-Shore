"""One slime mould with the core for its first meal: a net of veins, thickest where most of the food flows.

Nine chambers sit where it found food. Hollow arteries leave them, wide enough to fly inside, and fork into runners and
threads that join the next chamber's. Over the thin ends stand its fruit, small caged globes on stalks.
"""
import math

import numpy as np

import detail
import world as W

KEY = "slimemould"
SEED = 21
NAME = "Slime Mould"
DESCRIPTION = "One living net has spread over the whole core in search of food. Fly inside its arteries from chamber to chamber, or skim the web of threads between them."
PARTS = {"nucleus": "Caps", "membrane": "Toadstools", "cytoplasm": ("Toadwood", "streams"),
         "sky": "Colony"}
ORIGIN = {
    "maker": "a slime mould that spread from one spore, kept every vein that carried food and let the rest thin",
    "today": "flora grow outward from a crystal and wither from the tips (ECOSYSTEM 26.10); no plant joins itself again",
    "needs": "a plant that may grow into its own body and thickens the limbs that feed the most prisms",
}
N, HUBS = 330, 9
CHAMBER = 96.0


def shape(D):
    lon, lat = np.arctan2(D[:, 2], D[:, 0]), np.arcsin(np.clip(D[:, 1], -1, 1))
    return D * (735 + 95 * np.sin(2 * lon + 1) * np.cos(2 * lat) + 45 * np.sin(5 * lat))[:, None]


def net():
    """The veins, from the food outward: points, their links, each one's chamber and parent, and how much flows through."""
    rng = np.random.default_rng(SEED)
    D = W.unit(W.fibonacci(N) + rng.normal(size=(N, 3)) * 0.040)
    X = shape(D)
    dist = np.linalg.norm(X[:, None] - X[None], axis=2)
    near = np.argsort(dist, axis=1)[:, 1:10]
    edge = {k: set() for k in range(N)}
    for a in range(N):                                           # relative neighbours: no link that a detour could spare
        for b in near[a]:
            if not np.any(np.maximum(dist[a], dist[b]) < dist[a, b] * 0.985):
                edge[a].add(int(b))
                edge[int(b)].add(a)
    H = []
    for h in W.fibonacci(HUBS):
        H.append(int(np.argmin(np.linalg.norm(D - h, axis=1))))
    best, prev, own = np.full(N, 1e9), np.full(N, -1), np.zeros(N, int)
    for k, h in enumerate(H):
        best[h], own[h] = 0, k
    todo, order = set(range(N)), []
    while todo:
        a = min(todo, key=lambda q: best[q])
        todo.discard(a)
        order.append(a)
        for b in sorted(edge[a]):
            if best[a] + dist[a, b] < best[b]:
                best[b], prev[b], own[b] = best[a] + dist[a, b], a, own[a]
    flow = np.ones(N)
    for a in reversed(order):
        if prev[a] >= 0:
            flow[prev[a]] += flow[a]
    return D, X, edge, H, prev, own, flow, order


NET = net()


def curve(points, n):
    p = np.asarray(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    t = np.linspace(0, len(p) - 3 - 1e-9, n)
    i = t.astype(int)
    f = (t - i)[:, None]
    a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


def arteries():
    """From each chamber, its two fullest veins followed outward while enough still flows in them."""
    _D, X, _e, H, prev, _own, flow, _o = NET
    kids = {k: [] for k in range(N)}
    for a in range(N):
        if prev[a] >= 0:
            kids[prev[a]].append(a)
    out = []
    for h in H:
        for c in sorted(kids[h], key=lambda q: -flow[q])[:2]:
            run = [h, c]
            while kids[run[-1]]:
                q = max(kids[run[-1]], key=lambda z: flow[z])
                run.append(q)
                if flow[q] < 2:
                    break
            if len(run) > 2:
                out.append(run)
    return out


def team(k):
    return W.TEAMS[k % 3]


def tube(w, run, k):
    """A hollow vein: strands that wind slowly round the bore, hooped in blue, with the light coming in between."""
    _D, X, *_ = NET
    flow = NET[6]
    p = curve(X[run], 40 * len(run))
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    size = np.interp(np.linspace(0, len(run) - 1, len(p)), range(len(run)), [min(70, 18 + 14.5 * flow[q] ** 0.5) for q in run])
    size[0:40] = size[40]
    m = int(d[-1] / 37)
    S = np.linspace(CHAMBER * 0.96, d[-1], m)
    at = np.column_stack([np.interp(S, d, p[:, q]) for q in range(3)])
    Z = W.unit(np.gradient(at, axis=0))
    r = np.interp(S, d, size) * (1 + 0.09 * np.sin(S / 44))
    x = W.unit(np.cross(Z, at))
    y = np.cross(Z, x)
    n = max(5, int(round(math.tau * r[0] / 38)))
    for j in range(n):
        a = j * math.tau / n + S / 210
        line = at + (x * np.cos(a)[:, None] + y * np.sin(a)[:, None]) * r[:, None]
        last = m if j % 2 == 0 else max(3, int(np.argmax(r < 34)) or m)          # half the strands stop where it narrows
        for i in range(min(last, m) - 1):
            mid, go = (line[i] + line[i + 1]) / 2, line[i + 1] - line[i]
            o = mid - (at[i] + at[i + 1]) / 2
            w.plate(mid, o, go, (min(19, 1.9 * r[i] * math.sin(math.pi / n)), 3, np.linalg.norm(go) * 0.86), team(k) if j % 4 else team(k + 1))
    for i in range(2, m - 1, 4):
        if r[i] > 26:
            w.ring(at[i], Z[i], r[i] + 8, 7, 4, max(8, int(r[i] / 3.4)), W.BLUE)
        if i % 8 == 2:
            up = W.unit(at[i])
            w.sow(at[i] + up * (r[i] + 14), up, W.LEDGE)
            w.sow(at[i] - up * (r[i] + 14), -up, W.WATER)
            if r[i] > 50:
                w.sow(at[i] - up * (r[i] - 8), up, W.BASKET)


def build(w):
    D, X, edge, H, prev, own, flow, _order = NET
    runs = arteries()
    walls = {tuple(sorted(q)) for r in runs for q in zip(r, r[1:])}
    ends = {h: [W.unit(X[r[1]] - X[h]) for r in runs if r[0] == h] for h in H}
    w.part = "chamber"
    for k, h in enumerate(H):                                    # a round room over each meal, with a door for every artery
        u, v = W.tangent_pair(D[h])
        for b in range(1, 12):                                   # laid in level courses, open at the top
            th = math.pi * b / 12
            if th < 0.42:
                continue
            c = max(5, int(round(math.tau * math.sin(th) * CHAMBER / 28)))
            for j in range(c):
                a = (j + 0.5 * (b % 2)) * math.tau / c
                q = D[h] * math.cos(th) + (u * math.cos(a) + v * math.sin(a)) * math.sin(th)
                if any(q @ e > math.cos(0.74) for e in ends[h]):
                    continue
                w.plate(X[h] + q * CHAMBER, q, np.cross(D[h], q), (21, 4, 23), W.BLUE if b in (2, 7) else team(k))
        for r in (12, 27, 42):
            w.ring(X[h] - D[h] * (20 - r * 0.4), D[h], r, 9, 9, int(r / 2.7), team(k + 1))
        w.sow(X[h] - D[h] * (CHAMBER - 8), D[h], W.CLIMB)
    w.part = "artery"
    for r in runs:
        tube(w, r, own[r[0]])
    w.part = "vein"
    done, loose = set(), []
    for a in range(N):
        for b in sorted(edge[a]):
            e = tuple(sorted((a, b)))
            if e in done or e in walls:
                continue
            done.add(e)
            up = W.unit(X[a] + X[b])
            go = X[b] - X[a]
            side = W.unit(np.cross(up, go))
            tree = prev[a] == b or prev[b] == a
            f = flow[a] if prev[a] == b else flow[b] if prev[b] == a else 0
            strands = 3 if f > 3 else 2 if f > 1 else 1
            dom = team(own[a]) if own[a] == own[b] else W.BLUE
            for s in range(strands):                             # threads twined round one another
                ph = s * math.tau / strands + a
                c = [X[a] + go * q + (side * math.cos(ph + 7 * q) + up * math.sin(ph + 7 * q)) * (8 if strands > 1 else 0)
                     + side * 13 * math.sin(q * math.tau + a) * math.sin(math.pi * q) for q in np.linspace(0.03, 0.97, 14)]
                w.rod(c, 8 if tree else 6, 5, 25, dom, normal=up)
            if not tree:
                loose.append((X[a] + X[b]) / 2)
    w.part = "fruit"
    tips = [a for a in range(N) if flow[a] == 1 and prev[a] >= 0]
    for k, a in enumerate(tips[::5]):                            # stalk, cup and caged globe
        up = W.unit(D[a] + 0.25 * W.unit(X[a] - X[prev[a]]))
        tall = 95 + 55 * ((k * 5) % 7) / 6
        lean = W.tangent_pair(up)[0]
        dom = team(own[a] + 1)
        foot = X[a] + up * 8
        w.rod([foot + up * tall * q + lean * 14 * math.sin(q * 2.6) for q in np.linspace(0, 1, 12)], 6, 6, 20, W.BLUE, taper=lambda q: 1.5 - 0.7 * q)
        c = foot + up * (tall + 30) + lean * 7
        for q in W.fibonacci(28):
            if q @ up < -0.80:
                continue
            w.plate(c + q * 27, q, W.unit(np.cross(q, up) + up * 0.5 - q * float(up @ q) * 0.5), (7, 3, 14), dom)
        w.sow(foot + lean * 24, up, W.BED)
    w.part = "thread"                                            # feelers it sends down to the shore of the core
    for k, p in enumerate(loose[::3]):
        d = W.unit(p)
        x, y = W.tangent_pair(d)
        r0 = np.linalg.norm(p)
        w.rod([d * (r0 - 14 - (r0 - 440) * q) + (x * math.cos(5 * q + k) + y * math.sin(5 * q + k)) * 18 * q for q in np.linspace(0, 0.9, 16)], 8, 6, 24,
              W.TEAMS[k % 3], taper=lambda q: 1.2 - 0.5 * q)
    detail.paint(w, artery=W.TEAMS[2], vein=W.TEAMS[0], thread=W.TEAMS[0], chamber=W.TEAMS[1], fruit=W.TEAMS[1])


def inside(i, s, ahead):
    p = curve(NET[1][arteries()[i]], 400)
    return {"pos": p[int(s * 399)].tolist(), "target": p[int(ahead * 399)].tolist(), "fov": 92}


_long = max(range(len(arteries())), key=lambda q: NET[6][arteries()[q][1]])
_h = NET[3][2]
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 930, "distance": 1.24, "centreOrigin": True, "fov": 88},
    "artery": inside(_long, 0.27, 0.42),
    "chamber": {"pos": (NET[1][_h] + NET[0][_h] * 330 + W.tangent_pair(NET[0][_h])[0] * 220).tolist(), "target": NET[1][_h].tolist(), "fov": 66},
    "skim": {"pos": (NET[1][_h] + NET[0][_h] * 130 + W.tangent_pair(NET[0][_h])[1] * 420).tolist(), "target": (NET[1][_h] - W.tangent_pair(NET[0][_h])[1] * 200).tolist(), "fov": 76},
}
FLORA = [
    {"species": "Trumpet", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.5},
    {"species": "GhostBells", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.2},
    {"species": "Haircap", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.6},
    {"species": "MapLichen", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Earthstar", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.3},
    {"species": "VeilLantern", "element": "Space", "count": 6, "cap": 8, "sites": W.BASKET, "scale": 0.9},
    {"species": "BeardLichen", "element": "Time", "count": 8, "cap": 12, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Spore", "Time"), ("Rootvole", "Mass"), ("Glasscud", "Time"), ("Wisp", "Space"), ("Beetle", "Charge"))]
HIVES = []
