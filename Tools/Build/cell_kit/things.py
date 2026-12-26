"""Shared shapes for a cell full of things everybody knows: bottles, ducks, jars, skulls, flasks.

turned() makes anything that could come off a wheel, hull() any body that is longer than it is round, and choose() finds places for
them that keep clear of each other. See .claude/skills/cell-maker/PLACES.md, "Caves", for what makes such a thing read from afar.
"""
import math

import numpy as np

import world as W


def angle(a, b):
    """The angle between two directions, in radians."""
    return math.acos(float(np.clip(a @ b, -1, 1)))


def turned(w, foot, up, profile, colour, course=46, pane=52, thick=10, skip=None):
    """A thing off a wheel, in courses. profile = [(height, radius)]; colour(t, f) for t up the profile and f round it; skip(p) leaves a hole."""
    p = np.array(profile, float)
    walk = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    u, v = W.tangent_pair(up)
    n = max(2, int(round(walk[-1] / course)))
    for a in range(n):
        t = (a + 0.5) / n
        (h0, r0), (h1, r1), (h, r) = (tuple(np.interp(x * walk[-1], walk, p[:, j]) for j in (0, 1)) for x in (t - 0.5 / n, t + 0.5 / n, t))
        many = max(6, int(round(math.tau * r / pane)))
        for b in range(many):
            f = math.tau * (b + 0.5 * (a % 2)) / many
            o = u * math.cos(f) + v * math.sin(f)
            c = foot + up * h + o * r
            if skip and skip(c):
                continue
            go = W.unit(up * (h1 - h0) + o * (r1 - r0))
            w.plate(c, W.unit(o * (h1 - h0) - up * (r1 - r0)), go, (math.tau * r / many * 0.92, thick, math.hypot(h1 - h0, r1 - r0) * 0.93), colour(t, f))


def hull(w, c, go, up, shape, colour, pane=50, thick=12, skip=None):
    """A body in even courses along `go`. shape = [(along, half height, half width, lift)]."""
    side = np.cross(up, go)
    s = np.array(shape, float)
    span = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(s[:, :2], axis=0), axis=1))])
    n = max(2, int(round(span[-1] / pane)))
    look = lambda t: [float(np.interp(t * span[-1], span, s[:, j])) for j in range(4)]
    for a in range(n):
        x0, h0, w0, l0 = look(a / n)
        x1, h1, w1, l1 = look((a + 1) / n)
        x, h, b, lift = look((a + 0.5) / n)
        many = max(6, int(round(math.pi * (h + b) / pane)))
        for k in range(many):
            f = math.tau * (k + 0.5 * (a % 2)) / many
            q = c + go * x + up * (lift + h * math.cos(f)) + side * b * math.sin(f)
            if skip and skip(q):
                continue
            along = go * (x1 - x0) + up * (l1 - l0 + (h1 - h0) * math.cos(f)) + side * (w1 - w0) * math.sin(f)
            round_ = side * b * math.cos(f) - up * h * math.sin(f)
            w.plate(q, W.unit(np.cross(round_, along)), W.unit(along), (math.tau * np.linalg.norm(round_) / many * 0.92, thick, np.linalg.norm(along) * 0.92), colour)


def choose(want, gap, ok, seed=700):
    """`want` directions at least `gap` apart that pass ok(d)."""
    got = []
    for d in W.fibonacci(seed):
        if ok(d) and all(angle(d, g) > gap for g in got):
            got.append(d)
            if len(got) == want:
                break
    return got


def line(d, f):
    """A direction across the ground at d, turned by f."""
    u, v = W.tangent_pair(d)
    return u * math.cos(f) + v * math.sin(f)


def tube(w, pts, wide, deep, across, colour, course=42, pane=44, thick=11):
    """A hollow cloth tube along a path. `wide` and `deep` give its half sizes at t in 0..1, `across` points along its width."""
    pts = np.array(pts)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    n = max(1, int(round(s[-1] / course)))
    for j in range(n):
        t = (j + 0.5) / n
        c, a, b = (np.array([np.interp(s[-1] * x, s, pts[:, k]) for k in range(3)]) for x in (t, max(0, t - 0.04), min(1, t + 0.04)))
        go = W.unit(b - a)
        x = W.unit(across - go * float(across @ go))
        y = np.cross(go, x)
        A, B = wide(t), deep(t)
        ph = np.linspace(0, math.tau, 181)
        q = np.stack([A * np.cos(ph), B * np.sin(ph)], 1)
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        m = max(5, int(round(L[-1] / pane)))
        for i in range(m):
            f = float(np.interp(L[-1] * (i + 0.5 * (j % 2)) / m, L, ph))
            o = W.unit(x * math.cos(f) / A + y * math.sin(f) / B)
            w.plate(c + x * A * math.cos(f) + y * B * math.sin(f), o, go, (L[-1] / m * 0.92, thick, s[-1] / n * 0.93), colour(t, f))


def local(d, m, go):
    """Where a direction falls on the flat sheet that touches the ball at m: x to the side, y along go. None behind it."""
    z = float(d @ m)
    return (float(d @ np.cross(m, go)) / z, float(d @ go) / z) if z > 0.4 else None


def rim(m, go, inside, reach=0.5, count=120):
    """Directions round the edge of an opening cut at m. `inside(x, y)` says what is hole; every edge must be seen from the middle."""
    side, out = np.cross(m, go), []
    for a in np.linspace(0, math.tau, count + 1)[:-1]:
        o = go * math.sin(a) + side * math.cos(a)
        r = next((r for r in np.linspace(0.005, reach, 300) if not inside(r * math.cos(a), r * math.sin(a))), reach)
        out.append(W.unit(m + o * r))
    return out


def box(w, c, a, b, n, size, colour, cut=()):
    """A box of plates, `size` along a, b and n. `cut` names faces to leave open: (axis, sign)."""
    axes, half = (a, b, n), [s / 2 for s in size]
    for i in range(3):
        j, k = (i + 1) % 3, (i + 2) % 3
        for e in (-1, 1):
            if (i, e) in cut:
                continue
            m, o = (max(1, int(round(size[q] / 48))) for q in (j, k))
            for x in range(m):
                for y in range(o):
                    w.plate(c + axes[i] * e * (half[i] - 6) + axes[j] * ((x + 0.5) / m - 0.5) * (size[j] - 14) + axes[k] * ((y + 0.5) / o - 0.5) * (size[k] - 14),
                            axes[i] * e, axes[j], ((size[k] - 14) / o * 0.92, 10, (size[j] - 14) / m * 0.92), colour)


def polygon(points):
    """A test for an opening drawn as a polygon: `hole(x, y, more)` is true inside it, or within `more` of its edge."""
    P = np.array(points, float)
    Q_ = np.roll(P, -1, 0)

    def hole(x, y, more=0.0):
        up = (P[:, 1] > y) != (Q_[:, 1] > y)
        with np.errstate(divide="ignore", invalid="ignore"):
            across = x < (Q_[:, 0] - P[:, 0]) * (y - P[:, 1]) / (Q_[:, 1] - P[:, 1]) + P[:, 0]
        if np.count_nonzero(up & across) % 2:
            return True
        e = Q_ - P
        t = np.clip(((np.array([x, y]) - P) * e).sum(1) / (e * e).sum(1), 0, 1)[:, None]
        return more > 0 and float(np.min(np.linalg.norm(P + e * t - (x, y), axis=1))) < more
    return hole


def ball(w, c, r, up, colour, pane=30, thick=11, skip=None, tall=1.0):
    """A ball in level courses, which looks sewn where a spiral of points looks smashed. `tall` stretches it along `up`; colour(o) and
    skip(o) take the direction out from its middle."""
    u, v = W.tangent_pair(up)
    rows = max(4, int(round(math.pi * r * (0.5 + tall / 2) / pane)))
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * r / pane)))
        for b in range(n):
            f = math.tau * (b + 0.5 * (a % 2)) / n
            across = v * math.cos(f) - u * math.sin(f)
            side = u * math.cos(f) + v * math.sin(f)
            o = up * math.sin(la) + side * math.cos(la)
            if skip and skip(o):
                continue
            go = side * -math.sin(la) + up * math.cos(la) * tall
            w.plate(c + side * r * math.cos(la) + up * r * tall * math.sin(la), W.unit(np.cross(across, go)), across,
                    (math.pi * r / rows * np.linalg.norm(go) * 0.93, thick, math.tau * math.cos(la) * r / n * 0.93), colour(o) if callable(colour) else colour)


def limb(w, pts, r, colour, step=34, taper=None):
    """A round arm, leg, tail or root along a bent line: short rings, so that every joint shows. `taper(t)` scales it, t in 0..1."""
    p = W.resample(pts, step)
    n = len(p) - 1
    for k, (a, b) in enumerate(zip(p, p[1:])):
        R = r * (taper((k + 0.5) / n) if taper else 1.0)
        w.ring((a + b) / 2, W.unit(b - a), R, float(np.linalg.norm(b - a)) * 0.92, 11, max(5, int(R / 4.4)), colour(k, n) if callable(colour) else colour, fill=0.93)


def loose(c, up, fwd):
    """A frame to draw a thing in: p(forward, up, across), then those three directions."""
    u = W.unit(up)
    f = W.unit(fwd - u * float(np.asarray(fwd) @ u))
    s = np.cross(u, f)
    return (lambda x, y, z=0.0: np.asarray(c, float) + f * x + u * y + s * z), f, u, s


def floor(w, axis, radius, colour, pane=66, thick=8, lift=14):
    """The core's own coat in level courses round `axis`. colour(d) gives a team, or None for the plain ground, which lies `lift` lower."""
    x, y = W.tangent_pair(axis)
    rows = int(round(math.pi * radius / pane))
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * radius / pane)))
        for b in range(n):
            f = math.tau * (b + 0.5 * (a % 2)) / n
            d = axis * math.sin(la) + (x * math.cos(f) + y * math.sin(f)) * math.cos(la)
            team = colour(d)
            if team == -1:
                continue
            w.plate(d * (radius + (0 if team else -lift)), d, W.unit(np.cross(axis, d)),
                    (math.pi * radius / rows * 0.92, 18 if team else thick, math.tau * math.cos(la) * radius / n * 0.93), team or W.BLUE)


class Big:
    """The same drawing, `k` times the size, about the place where it stands. Never `w = Big(w, ...)` inside a loop: each pass grows."""

    def __init__(self, w, o, k):
        self.__dict__.update(w=w, o=np.asarray(o, float), k=k)

    def __setattr__(self, name, v):
        setattr(self.w, name, v)

    def __getattr__(self, name):
        return getattr(self.w, name)

    def at(self, q):
        return self.o + (np.asarray(q, float) - self.o) * self.k

    def add(self, c, R, size, *more, **kw):
        return self.w.add(self.at(c), R, tuple(x * self.k for x in size), *more, **kw)

    def plate(self, c, n, a, size, *more, **kw):
        return self.w.plate(self.at(c), n, a, tuple(x * self.k for x in size), *more, **kw)

    def rod(self, pts, wide, high, step, *more, **kw):
        self.w.rod([self.at(q) for q in pts], wide * self.k, high * self.k, step * self.k, *more, **kw)

    def ring(self, c, axis, radius, long, thick, count, *more, **kw):
        self.w.ring(self.at(c), axis, radius * self.k, long * self.k, thick * self.k, count, *more, **kw)


def mosaic(w, place, rows, px, paint, thick=14, fill=0.92):
    """A picture from rows of letters, a plate to a letter, which is the surest way to a face with a pattern or a thing seen from the
    side. place(x, y) gives (middle, normal, up) for x to the right and y up, in units; paint = {letter: team}, others are left out."""
    wide = max(len(r) for r in rows)
    for a, row in enumerate(rows):
        for b, v in enumerate(row):
            if v in paint:
                c, n, up = place((b - (wide - 1) / 2) * px, ((len(rows) - 1) / 2 - a) * px)
                w.plate(c, n, up, (px * fill, thick, px * fill), paint[v])


def on_wall(d, r, up, round_=0.0, reach=150.0):
    """A `place` for mosaic: wrapped round the inside of a ball of radius r, about the direction d, the right way round from the middle.
    `round_` brings its middle that far forward and turns the plates to suit, so that a face is a face and not a picture of one."""
    d = W.unit(d)
    v = W.unit(up - d * float(up @ d))
    s = np.cross(v, d)                                          # right, because Unity is left-handed

    def place(x, y):
        o = d * math.cos(y / r) + v * math.sin(y / r)
        o = o * math.cos(x / r) + s * math.sin(x / r)
        t = min(1.0, math.hypot(x, y) / reach)
        n = W.unit(o - (s * x + v * y) * 2 * round_ / reach ** 2 * (t < 1))
        return o * (r - round_ * (1 - t * t)), n, W.unit(v - n * float(v @ n))
    return place


def eye(at, to, up=None, fov=84):
    """One entry of SHOTS."""
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def stare(w, front, up, x, y, rings, lift=484.0, lid=None, colour=None):
    """An eye on the core's face, `x` to the side and `y` up in radians from `front`, looking `front`. rings = [(radius, team, wide)]
    from the pupil out, each a little lower than the last; `lid` is how much of it is shut (0 to 1), in `colour`."""
    side = W.unit(np.cross(up, front))
    n = W.unit((front * math.cos(y) + up * math.sin(y)) * math.cos(x) + side * math.sin(x))
    look = W.unit(n + front * 0.8)
    v = W.unit(up - look * float(up @ look))
    s = np.cross(v, look)
    top = rings[-1][0] + rings[-1][2] / 2
    for j, (r, team, wide) in enumerate(rings):
        many = max(5, int(round(math.tau * r / 30)))
        for k in range(many):
            g = math.tau * (k + 0.5 * (j % 2)) / many
            o = s * math.cos(g) + v * math.sin(g)
            shut = lid is not None and r * math.sin(g) > top * (1 - 2 * lid)
            w.plate(n * lift + look * (24 - 7 * j) + o * r, look, o, (math.tau * r / many * 0.9, 20, wide), colour if shut else team)
    return n * lift, look


def arc(w, front, up, points, wide, thick, team, step=34, lift=490.0):
    """A line drawn on the core's face, a mouth or a brow, through (x, y) in radians from `front`."""
    side = W.unit(np.cross(up, front))
    pts = [W.unit((front * math.cos(y) + up * math.sin(y)) * math.cos(x) + side * math.sin(x)) * lift for x, y in points]
    w.rod(pts, wide, thick, step, team, normal=lambda q: W.unit(q), fill=0.93)


def roll(x, y, cols, start):
    """A flat sheet of squares, `cols` to a turn, rolled up round the line of sight and drawn in towards the back, so that a square stays a square.

    Any wallpaper can go on the wall of a cave this way. Gives the way to the place (x, y), its angle from the middle of the back wall, and which
    way is up the sheet; across the sheet is np.cross(up, way), and one square there is radius * sin(angle) * tau / cols wide. `start` is how far
    along the sheet begins: about -1.8 starts it just behind the core, and it is level with the core at 0.
    """
    a = 2 * math.atan(math.exp(start + math.tau / cols * y))
    g = math.tau / cols * x
    back, o = np.array([0, 0, -1.0]), np.array([math.cos(g), math.sin(g), 0.0])
    return back * math.cos(a) + o * math.sin(a), a, o * math.cos(a) - back * math.sin(a)


def seen(x, y, radius=1040.0, door=1060.0, zoom=1.0):
    """Where on the wall of a cave a place in the picture is, for somebody at the door (on +Z, looking at the core).

    x goes right and y goes up in the picture, 1 being 45 degrees off the middle. The core hides everything nearer than 0.46, and there is wall out to
    about 2.4, but the game's own camera takes in only 1.25 to each side and 0.7 up and down: put what matters there, or draw it large and give a zoom
    under 1. Gives the place, how long 1 is there, what a step to the right and a step up are, and the way back to the eye. The two steps get shorter
    than 1 towards the edge, and lean, so that a circle, a square or a straight line in the picture comes out true: lay a plate along W.unit(right * a +
    up * b), and times the length of that when its length matters.
    """
    eye_, ray = np.array([0, 0, door]), np.array([-x * zoom, y * zoom, -1.0])
    a, b, c = ray @ ray, eye_ @ ray, door * door - radius * radius
    t = (-b + math.sqrt(max(0.0, b * b - a * c))) / a
    look = -W.unit(ray)
    right, up = (d - look * (look @ d) for d in (np.array([-1.0, 0, 0]), np.array([0, 1.0, 0])))
    return eye_ + ray * t, t * zoom, right, up, look


def picture(w, what, step=0.08, radius=1040.0, near=0.53, far=2.35, size=0.95, thick=0.03, brick=False, zoom=1.0):
    """Fill the wall round the way in with small squares, so that it makes a picture. what(x, y) says what is there, with x, y as in seen().

    It answers None for a hole, or (part, team), or (part, team, way) to turn the square, or (part, team, way, (wide, long)) in squares for another shape.
    """
    n = int(far / step / zoom) + 1
    for j in range(-n, n + 1):
        for i in range(-n, n + 1):
            x, y = (i + (0.5 if brick and j % 2 else 0)) * step, j * step
            if not near < math.hypot(x, y) * zoom < far:
                continue
            got = what(x, y)
            if got is None:
                continue
            part, team, way, (wide, long) = (*got, 0.0, (1.0, 1.0))[:4] if len(got) == 2 else (*got, (1.0, 1.0))[:4]
            p, one, right, up, look = seen(x, y, radius, zoom=zoom)
            if p[2] > 0.80 * radius:
                continue
            o, q = right * math.cos(way) + up * math.sin(way), up * math.cos(way) - right * math.sin(way)
            w.part = part
            w.plate(p, look, W.unit(o), (step * size * wide * np.linalg.norm(np.cross(W.unit(o), q)) * one, thick * one, step * size * long * np.linalg.norm(o) * one), team)


def near_line(x, y, points):
    """How far a place in a picture is from a line through some points."""
    best, p = 9.0, np.array([x, y])
    for a, b in zip(points, points[1:]):
        a, b = np.array(a, float), np.array(b, float)
        t = min(1.0, max(0.0, (p - a) @ (b - a) / max(1e-9, (b - a) @ (b - a))))
        best = min(best, float(np.linalg.norm(p - a - (b - a) * t)))
    return best
