#!/usr/bin/env python3
"""The motion lab: draw a creature swimming the way the game moves it, so a person can judge the motion by eye.

    python3 animate.py octopus --out /tmp/octopus.gif              # its own swim: moods + the stroke-locked surge
    python3 animate.py octopus --before --out /tmp/before.gif      # the old swim: a steady stroke, a steady speed
    python3 animate.py octopus --triggers --out /tmp/trig.gif      # the Jewel Wasp's triggers: boost, then attack
    python3 animate.py octopus --metrics                           # the numbers only (lock, smoothness, variance)

What it draws is the game's arithmetic, not a likeness of it (gait.py is FaunaGait.cs and FaunaMood.cs line for line):
- the body's wave is the spindle shader's (SpindleGrownSway.hlsl): every vertex rides S sin t + C cos t, t = clock x
  rate x beat + phase, scaled by the sweep; the prisms ride the same wave (GrownLimbDriver.CarryRiders);
- its speed is GrownFauna.SwimThisFrame's: the mood's speed x, for a pulse swimmer, the stroke's thrust at the
  power-stroke phase the driver reads off its riders (GrownLimbDriver.FindTheStroke);
- a change of beat moves the phase with it (FaunaGait.Retime), so the wave never skips;
- the triggers are FaunaAttackDriver's envelopes (wind-up, strike at 0.35, recoil; tuck, strokes, release). The limbs'
  fold and whip are drawn as a turn of each point about the heart in its own plane through the axis: the game turns
  joints (the shape of the move is the same, the joint-by-joint bend is the game's).

Below the creature a strip shows the stroke (the arms' mean reach) and the speed against time, with the moods named:
the surge must sit on the closing of the arms. The motion skill (.claude/skills/fauna-motion) says what to look for.
"""
import argparse
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, KIT)
import gait as G  # noqa: E402

BG = (14, 18, 30)
WIRE = (95, 135, 195)
PRISM = (235, 240, 250)
DANGER = (255, 80, 100)
HEART = (90, 230, 255)
TRAIL = (120, 200, 160)
MOOD_COLOUR = {0: (120, 150, 200), 1: (110, 190, 170), 2: (250, 190, 90), 3: (170, 140, 210)}


def load_body(key, element=None):
    import body as B
    import celestial as C
    spec = C.load(key)
    if element:
        import elements as EL
        spec = EL.form(spec, element)
    b = B.from_spec(spec)
    verts, sways, edges = [], [], []
    for w in b["wires"]:
        base = len(verts)
        verts += w["verts"]
        sways += w["sway"] if w.get("sway") else [[0.0] * 6] * len(w["verts"])
        edges += [(base + a, base + c) for a, c in (w.get("edges") or [])]
    prisms = b["prisms"]
    return {
        "spec": spec,
        "V": np.asarray(verts, float), "S": np.asarray(sways, float)[:, :3], "C": np.asarray(sways, float)[:, 3:],
        "E": np.asarray(edges, int).reshape(-1, 2),
        "P": np.asarray([p["at"] for p in prisms], float),
        "PS": np.asarray([(p.get("sway") or [0.0] * 6)[:3] for p in prisms], float),
        "PC": np.asarray([(p.get("sway") or [0.0] * 6)[3:] for p in prisms], float),
        "PK": [p["kind"] for p in prisms],
        "hz": float(spec.get("sway_hz", 0.5)),
        "pulse": (spec.get("possession", {}).get("motion") or {}).get("kind") == "pulse",
        "glide": float((spec.get("possession", {}).get("motion") or {}).get("glide", 0.55)),
        "speed": float(spec.get("possession", {}).get("top_speed", 20.0)) * 0.8,
    }


def thrust_phase(body):
    """GrownLimbDriver.FindTheStroke: the riders' radial wave, A sin t + B cos t; the power stroke closes fastest."""
    a = b = scale = 0.0
    for p, s, c in zip(body["P"], body["PS"], body["PC"]):
        o = np.array([p[0], p[1]])
        n = np.linalg.norm(o)
        if n < 1e-3:
            continue
        o /= n
        a += s[0] * o[0] + s[1] * o[1]
        b += c[0] * o[0] + c[1] * o[1]
        scale += np.linalg.norm(s) + np.linalg.norm(c)
    if scale <= 1e-5 or math.hypot(a, b) < 0.1 * scale:
        return None
    return G.closing_phase(a, b)


def radial_reach(body, t, sweep):
    """The arms' mean reach from the axis at wave angle t (what the strip draws as 'stroke')."""
    V = body["V"] + sweep * (body["S"] * math.sin(t) + body["C"] * math.cos(t))
    r = np.hypot(V[:, 0], V[:, 1])
    return float(r.mean())


class Swimmer:
    """One creature's clock, mood, stroke and path, stepped the game's way."""

    def __init__(self, body, seed, before=False):
        self.body, self.before = body, before
        self.mood = G.Mood(seed)
        self.w0 = body["hz"] * G.TWO_PI
        self.beat, self.sweep, self.offset = 1.0, 1.0, (seed % 997) * 0.37
        self.thrust = thrust_phase(body) if body["pulse"] else None
        self.pos = np.zeros(3)
        self.clock = 0.0
        self.heading_t = (seed % 101) * 0.11
        self.log = []

    def wave_angle(self):
        return self.clock * self.w0 * self.beat + self.offset

    def heading(self):
        # a gently wandering 3D course: yaw and pitch each a hierarchy of golden-ratio sines (never repeats)
        yaw = 0.9 * G.hierarchical(self.heading_t * 0.21, 3, 0.5, 1.3)
        pitch = 0.45 * G.hierarchical(self.heading_t * 0.17, 3, 0.5, 2.9)
        return np.array([math.sin(yaw) * math.cos(pitch), math.sin(pitch), math.cos(yaw) * math.cos(pitch)])

    def step(self, dt, surge=(1.0, 1.0)):
        self.clock += dt
        self.heading_t += dt
        if self.before:
            beat, sweep, speed = 1.0, 1.0, 1.0
        else:
            self.mood.tick(dt)
            beat, sweep, speed = self.mood.beat * surge[0], self.mood.sweep * surge[1], self.mood.speed
        # GrownLimbDriver.AdvanceGait: ease the drawn beat and move the phase with it
        nb = G.ease(self.beat, beat, 3.0, dt)
        self.offset = G.retime(self.clock, self.w0 * self.beat, self.w0 * nb, self.offset)
        self.beat = nb
        self.sweep = G.ease(self.sweep, sweep, 3.0, dt)
        t = self.wave_angle()
        thrust = 1.0
        if self.thrust is not None and not self.before:
            thrust = G.stroke_thrust(t - self.thrust, 0.0, self.body["glide"], 2)
        v = self.body["speed"] * speed * thrust
        self.pos = self.pos + self.heading() * v * dt
        self.log.append({"t": self.clock, "speed": v, "reach": radial_reach(self.body, t, self.sweep),
                         "mood": 0 if self.before else self.mood.kind})
        return t


def rot_to(fwd):
    """Body frame (z ahead) to world, facing fwd, no roll."""
    f = fwd / np.linalg.norm(fwd)
    up = np.array([0.0, 1.0, 0.0])
    r = np.cross(up, f)
    if np.linalg.norm(r) < 1e-6:
        r = np.array([1.0, 0.0, 0.0])
    r /= np.linalg.norm(r)
    u = np.cross(f, r)
    return np.stack([r, u, f], axis=1)


def view(yaw=72.0, pitch=22.0):
    y, p = math.radians(yaw), math.radians(pitch)
    Ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    Rx = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
    return Rx @ Ry


def fold(points, amount):
    """Turn every point about the heart in its own plane through the axis by `amount` radians x its reach share:
    positive sweeps the limbs back toward the tail, negative forward (the attack's whip toward a target ahead)."""
    if abs(amount) < 1e-5:
        return points
    r = np.hypot(points[:, 0], points[:, 1])
    rmax = max(r.max(), 1e-6)
    ang = amount * (r / rmax)
    z = points[:, 2]
    # in each point's own (r, z) plane: (r, z) turned toward -z by ang
    nr = r * np.cos(ang) + z * np.sin(ang)
    nz = z * np.cos(ang) - r * np.sin(ang)
    k = np.where(r > 1e-6, nr / np.maximum(r, 1e-6), 1.0)
    out = points.copy()
    out[:, 0] *= k
    out[:, 1] *= k
    out[:, 2] = nz
    return out


def draw_frame(img_size, body, sw, t, R, Vw_extra=None, title="", sub="", strip=None, stretch=0.0, lunge=0.0, foldang=0.0):
    from PIL import Image, ImageDraw
    W, H = img_size
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    V = body["V"] + sw.sweep * (body["S"] * math.sin(t) + body["C"] * math.cos(t))
    P = body["P"] + sw.sweep * (body["PS"] * math.sin(t) + body["PC"] * math.cos(t))
    if foldang:
        V, P = fold(V, foldang), fold(P, foldang)
    if stretch:
        along = max(0.3, 1.0 + stretch)
        across = 1.0 / math.sqrt(along)
        V = V * [across, across, along]
        P = P * [across, across, along]
    if lunge:
        V = V + [0.0, 0.0, lunge]
        P = P + [0.0, 0.0, lunge]
    Mv = view()
    Rb = rot_to(sw.heading())
    span = 170.0
    k = (min(W, H * 0.72) - 40) / span
    cx, cy = W / 2, H * 0.36

    def proj(pts):
        q = (Mv @ (Rb @ pts.T)).T
        return np.c_[cx + q[:, 0] * k, cy - q[:, 1] * k]

    # the heart's trail: where it has been, spaced by how fast it went
    if sw.trail:
        tr = np.asarray(sw.trail) - sw.pos
        q = proj_world(tr, Mv, cx, cy, k)
        for i, (x, y) in enumerate(q):
            a = i / len(q)
            c = tuple(int(BG[j] + (TRAIL[j] - BG[j]) * a) for j in range(3))
            d.ellipse([x - 2.2, y - 2.2, x + 2.2, y + 2.2], fill=c)
    q = proj(V)
    for a_, b_ in body["E"]:
        d.line([tuple(q[a_]), tuple(q[b_])], fill=WIRE, width=1)
    qp = proj(P)
    for (x, y), kind in zip(qp, body["PK"]):
        c = DANGER if kind == "danger" else PRISM
        d.rectangle([x - 2.5, y - 2.5, x + 2.5, y + 2.5], outline=c, width=2)
    h = proj(np.zeros((1, 3)))[0]
    d.ellipse([h[0] - 5, h[1] - 5, h[0] + 5, h[1] + 5], outline=HEART, width=2)
    d.text((12, 10), title, fill=(220, 225, 235))
    d.text((12, 28), sub, fill=(150, 160, 180))
    if strip:
        draw_strip(d, W, H, strip)
    return img


def proj_world(pts, Mv, cx, cy, k):
    q = (Mv @ pts.T).T
    return np.c_[cx + q[:, 0] * k, cy - q[:, 1] * k]


def draw_strip(d, W, H, strip):
    log, now, window = strip
    y0, y1 = int(H * 0.74), H - 14
    x0, x1 = 50, W - 14
    d.rectangle([x0, y0, x1, y1], outline=(50, 58, 80))
    d.text((8, y0 + 4), "stroke", fill=(150, 180, 230))
    d.text((8, y0 + 40), "speed", fill=TRAIL)
    seen = [e for e in log if now - window <= e["t"] <= now]
    if len(seen) < 2:
        return
    rs = [e["reach"] for e in log]
    ss = [e["speed"] for e in log]
    rlo, rhi = min(rs), max(rs) + 1e-6
    shi = max(ss) + 1e-6

    def X(t):
        return x0 + (t - (now - window)) / window * (x1 - x0)

    for e0, e1 in zip(seen, seen[1:]):
        c = MOOD_COLOUR[e0["mood"]]
        d.rectangle([X(e0["t"]), y1 - 6, X(e1["t"]), y1 - 1], fill=c)
    mid = (y0 + y1 - 8) / 2
    for key, lo, hi, col, top, bot in (("reach", rlo, rhi, (150, 180, 230), y0 + 4, mid - 2), ("speed", 0.0, shi, TRAIL, mid + 2, y1 - 9)):
        pts = [(X(e["t"]), bot - (e[key] - lo) / (hi - lo) * (bot - top)) for e in seen]
        d.line(pts, fill=col, width=2)
    d.text((x1 - 300, y1 - 22), "moods: cruise / glide / dart / hover", fill=(140, 150, 170))


def run(key, out, seconds, before=False, triggers=False, seed=7, fps=15, size=(640, 520), label=None):
    from PIL import Image  # noqa: F401
    body = load_body(key)
    sw = Swimmer(body, seed, before=before)
    sw.trail = []
    frames = []
    dt = 1.0 / fps
    sub_steps = 4
    n = int(seconds * fps)
    name = label or body["spec"]["species"]
    boost_at, boost_len = 1.0, 2.6
    attack_at, attack_len = 4.6, 1.4
    for i in range(n):
        tnow = i * dt
        surge, stretch, lunge, foldang, phase = (1.0, 1.0), 0.0, 0.0, 0.0, ""
        if triggers:
            tuck = G.boost_tuck(tnow - boost_at, boost_len, 0.15, 0.45)
            if tuck > 0:
                surge = (1.0 + 0.8 * tuck, 1.0 + 0.2 * tuck)
                strokeosc = math.sin((tnow - boost_at) * 2.6 * G.TWO_PI)
                foldang = math.radians(40.0) * tuck + math.radians(12.0) * tuck * strokeosc * 0.5
                phase = "LT boost: arms fold back and stroke fast, the wave beats x1.8"
            if 0 <= tnow - attack_at <= attack_len:
                reach = G.attack_reach((tnow - attack_at) / attack_len, 0.35, 0.25, 0.18)
                foldang = -math.radians(65.0) * reach
                phase = "RT attack: wind-up, strike at 0.35, recoil" if reach > -0.3 else phase
        for _ in range(sub_steps):
            t = sw.step(dt / sub_steps, surge)
        sw.trail.append(sw.pos.copy())
        sw.trail = sw.trail[-90:]
        mood = ["cruise", "glide", "dart", "hover"][sw.log[-1]["mood"]]
        sub = ("BEFORE: steady stroke, steady speed" if before else
               f"mood: {mood}   beat x{sw.beat:.2f}   sweep x{sw.sweep:.2f}   speed {sw.log[-1]['speed']:.1f} u/s")
        if phase:
            sub = phase
        frames.append(draw_frame(size, body, sw, t, None, title=f"{name}: {'before' if before else 'motion lab'}",
                                 sub=sub, strip=(sw.log, sw.clock, 8.0), stretch=stretch, lunge=lunge, foldang=foldang))
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=int(1000 / fps), loop=0, optimize=True)
    return sw


def metrics(key, seconds=120.0, seeds=(1, 7, 42, 12345)):
    """LOCK: the share of the distance swum on the power stroke (cos > 0; 0.5 means no lock). SMOOTH: the largest
    frame-to-frame change of speed over the mean speed (a snap shows as a spike). VARIANCE: how differently the
    seeds spend their time (the spread of their mood shares)."""
    body = load_body(key)
    th = thrust_phase(body) if body["pulse"] else None
    rows = []
    for s in seeds:
        sw = Swimmer(body, s)
        dt = 1.0 / 60.0
        on = total = 0.0
        last, jump = None, 0.0
        share = [0.0] * 4
        for _ in range(int(seconds / dt)):
            t = sw.step(dt)
            v = sw.log[-1]["speed"]
            total += v * dt
            if th is not None and math.cos(t - th) > 0:
                on += v * dt
            if last is not None:
                jump = max(jump, abs(v - last))
            last = v
            share[sw.log[-1]["mood"]] += dt
        mean = total / seconds
        rows.append({"seed": s, "lock": on / total if th is not None else None, "smooth": jump / max(mean, 1e-6),
                     "mean_speed": mean / body["speed"], "shares": [x / seconds for x in share]})
    spread = float(np.std(np.asarray([r["shares"] for r in rows]), axis=0).mean())
    return rows, spread, th


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("key")
    ap.add_argument("--out")
    ap.add_argument("--seconds", type=float, default=12.0)
    ap.add_argument("--before", action="store_true")
    ap.add_argument("--triggers", action="store_true")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--metrics", action="store_true")
    a = ap.parse_args(argv)
    if a.metrics:
        rows, spread, th = metrics(a.key)
        print(f"{a.key}: power stroke at {th if th is None else round(th, 3)} rad")
        for r in rows:
            lock = "n/a" if r["lock"] is None else f"{r['lock']:.2f}"
            print(f"  seed {r['seed']:6d}: lock {lock}  smooth {r['smooth']:.3f}/frame  mean speed x{r['mean_speed']:.3f}  "
                  f"moods {' '.join(f'{x:.2f}' for x in r['shares'])}")
        print(f"  variance between seeds (mean spread of mood shares): {spread:.3f}")
        return 0
    sw = run(a.key, a.out, a.seconds, before=a.before, triggers=a.triggers, seed=a.seed)
    print("wrote", a.out, len(sw.log), "steps")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
