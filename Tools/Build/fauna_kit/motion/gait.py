#!/usr/bin/env python3
"""FaunaGait.cs and FaunaMood.cs, line for line: the arithmetic of a creature's motion, for the lab that draws it.

    python3 gait.py --check     # every function against golden.json (the same numbers FaunaGaitTests.cs asserts)
    python3 gait.py --golden    # rewrite golden.json (only when the C# changed the same way; say so in the commit)
    python3 gait.py --mood      # a minute of moods for a few seeds: the long-run speed must be 1

The C# is the truth the game runs; this file is held to it by golden.json, which the edit-mode test
(Assets/_Scripts/Tests/Editor/FaunaGaitTests.cs) reads the same numbers from. Change both or neither.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TWO_PI = math.pi * 2.0
PHI = 1.6180340
GOLDEN = os.path.join(HERE, "golden.json")
M32 = 0xFFFFFFFF


def clamp01(x):
    return min(1.0, max(0.0, x))


def smoothstep(a, b, t):
    t = clamp01(t)
    t = t * t * (3.0 - 2.0 * t)
    return a + (b - a) * t


def repeat(x, length):
    return x - math.floor(x / length) * length


def lobe_mean(p):
    p = min(4, max(1, p))
    return {1: 1.0 / math.pi, 2: 0.25, 3: 2.0 / (3.0 * math.pi), 4: 3.0 / 16.0}[p]


def stroke_thrust(phase, thrust_phase, glide, sharpness):
    glide = clamp01(glide)
    c = math.cos(phase - thrust_phase)
    if c <= 0.0:
        return glide
    p = min(4, max(1, sharpness))
    return glide + (1.0 - glide) * c ** p / lobe_mean(p)


def closing_phase(sin_part, cos_part):
    return repeat(math.pi - math.atan2(cos_part, sin_part), TWO_PI)


def retime(clock, old_rate, new_rate, offset):
    return repeat(offset + clock * (old_rate - new_rate), TWO_PI)


def wrap(r):
    r = repeat(r + math.pi, TWO_PI) - math.pi
    return r + TWO_PI if r <= -math.pi else r


def hierarchical(t, levels, falloff, seed):
    s = n = 0.0
    f = a = 1.0
    for k in range(levels):
        s += a * math.sin(t * f + seed * (k + 1) * 2.3999632)
        n += a
        f *= PHI
        a *= falloff
    return s / n if n > 0 else 0.0


def spring(x, v, target, hz, damping, dt):
    w = max(0.01, hz) * TWO_PI
    while dt > 0.0:
        h = min(dt, 1.0 / 60.0)
        v += (w * w * (target - x) - 2.0 * damping * w * v) * h
        x += v * h
        dt -= h
    return x, v


def ease(x, target, rate, dt):
    return x + (target - x) * (1.0 - math.exp(-max(0.0, rate) * dt))


def hash01(seed, n):
    """FaunaGait.Hash01: uint arithmetic, wrapping at 32 bits (C# unchecked)."""
    h = ((seed * 0x9E3779B1) & M32) ^ (((n + 0x7F4A7C15) & M32) * 0x85EBCA77 & M32)
    h &= M32
    h ^= h >> 15
    h = (h * 0x2C1B3C6D) & M32
    h ^= h >> 12
    h = (h * 0x297A2D39) & M32
    h ^= h >> 15
    return (h & 0x00FFFFFF) / 16777216.0


def hash_range(seed, n, lo, hi):
    return lo + (hi - lo) * hash01(seed, n)


WIND_UP_SHARE = 0.15
RECOIL_DEPTH = 0.1776634


def attack_reach(t, strike_at, wind_up, overshoot):
    t = clamp01(t)
    wind = min(WIND_UP_SHARE, strike_at * 0.6)
    if t < wind:
        return -wind_up * smoothstep(0.0, 1.0, t / wind)
    if t < strike_at:
        s = (t - wind) / (strike_at - wind)
        return -wind_up + (1.0 + wind_up) * s * s
    r = (t - strike_at) / (1.0 - strike_at)
    tail = math.cos(r * math.pi * 1.5) * (1.0 - r) * (1.0 - r)
    return tail if tail >= 0.0 else tail * (overshoot / RECOIL_DEPTH)


def boost_tuck(elapsed, seconds, tuck_in, release):
    if elapsed <= 0.0 or elapsed >= seconds:
        return 0.0
    i = clamp01(elapsed / tuck_in) if tuck_in > 0 else 1.0
    o = clamp01((seconds - elapsed) / release) if release > 0 else 1.0
    return smoothstep(0.0, 1.0, min(i, o))


# ---------------------------------------------------------------- FaunaMood
WEIGHT = [0.55, 0.20, 0.15, 0.10]
MIN_S = [6.0, 3.0, 0.8, 2.0]
MAX_S = [14.0, 6.0, 1.6, 4.0]
SPEED = [1.00, 0.70, 1.80, 0.45]
BEAT = [1.00, 0.55, 1.70, 0.75]
SWEEP = [1.00, 0.45, 1.25, 0.65]
KINDS = ["cruise", "glide", "dart", "hover"]


def weight_of(i, dart_bias):
    return WEIGHT[i] * dart_bias if i == 2 else WEIGHT[i]


def long_run_speed(dart_bias):
    time = dist = 0.0
    for i in range(4):
        share = weight_of(i, dart_bias) * 0.5 * (MIN_S[i] + MAX_S[i])
        time += share
        dist += share * SPEED[i]
    return dist / time if time > 0 else 1.0


class Mood:
    def __init__(self, seed):
        self.seed = seed or 1
        self.draws = 0
        self.dwell = hash_range(self.seed, 1001, 0.75, 1.25)
        self.dart_bias = hash_range(self.seed, 1002, 0.6, 1.5)
        self.beat_trait = hash_range(self.seed, 1003, 0.92, 1.08)
        self.sweep_trait = hash_range(self.seed, 1004, 0.90, 1.10)
        self.mean = long_run_speed(self.dart_bias)
        self.kind = 0
        self.left = hash_range(self.seed, 1005, 0.1, 1.0) * MAX_S[0] * self.dwell
        self.speed, self.beat, self.sweep = SPEED[0] / self.mean, self.beat_trait, self.sweep_trait
        self.sv = self.bv = self.wv = 0.0

    def draw(self):
        total = sum(weight_of(i, self.dart_bias) for i in range(4))
        pick = hash01(self.seed, 2000 + self.draws) * total
        nxt = 0
        for i in range(4):
            pick -= weight_of(i, self.dart_bias)
            if pick <= 0:
                nxt = i
                break
        self.kind = nxt
        self.left = hash_range(self.seed, 3000 + self.draws, MIN_S[nxt], MAX_S[nxt]) * self.dwell
        self.draws += 1

    def tick(self, dt, calm=False):
        if dt <= 0:
            return
        self.left -= dt
        if calm and self.kind != 0:
            self.kind, self.left = 0, MIN_S[0] * self.dwell
        elif self.left <= 0:
            self.draw()
        k = self.kind
        hz = 1.6 if k == 2 else 0.6
        self.speed, self.sv = spring(self.speed, self.sv, SPEED[k] / self.mean, hz, 1.0, dt)
        self.beat, self.bv = spring(self.beat, self.bv, BEAT[k] * self.beat_trait, hz, 1.0, dt)
        self.sweep, self.wv = spring(self.sweep, self.wv, SWEEP[k] * self.sweep_trait, hz * 0.8, 1.0, dt)


# ---------------------------------------------------------------- golden numbers
def golden():
    m = Mood(12345)
    for _ in range(600):
        m.tick(1.0 / 30.0)
    return {
        "stroke_thrust": [[p, th, g, s, stroke_thrust(p, th, g, s)] for p, th, g, s in
                          [(0.0, 0.0, 0.45, 2), (1.0, 0.3, 0.5, 1), (2.5, 0.0, 0.55, 2), (-0.4, 0.2, 0.3, 4), (0.7, 0.0, 0.0, 3)]],
        "closing_phase": [[a, b, closing_phase(a, b)] for a, b in [(1.0, 0.0), (0.0, 1.0), (-2.0, 0.5), (0.3, -0.7)]],
        "retime": [[c, o, n, f, retime(c, o, n, f)] for c, o, n, f in [(10.0, 3.0, 4.5, 0.2), (1234.5, 3.14159, 2.0, 5.0)]],
        "wrap": [[r, wrap(r)] for r in [0.0, 3.5, -3.5, 7.0, -12.0]],
        "hierarchical": [[t, lv, fo, sd, hierarchical(t, lv, fo, sd)] for t, lv, fo, sd in [(0.0, 3, 0.5, 1.0), (2.7, 3, 0.45, 0.3), (11.0, 4, 0.6, 2.0)]],
        "spring": [[x, v, tg, hz, d, dt, *spring(x, v, tg, hz, d, dt)] for x, v, tg, hz, d, dt in
                   [(0.0, 0.0, 1.0, 1.0, 1.0, 0.1), (0.5, 2.0, 0.0, 2.0, 0.4, 0.25)]],
        "hash01": [[s, n, hash01(s, n)] for s, n in [(1, 0), (12345, 1001), (4000000000, 77), (2654435761, 2000)]],
        "attack_reach": [[t, attack_reach(t, 0.35, 0.25, 0.18)] for t in [0.0, 0.07, 0.15, 0.25, 0.35, 0.5, 0.6, 0.8, 1.0]],
        "boost_tuck": [[e, boost_tuck(e, 1.5, 0.15, 0.45)] for e in [0.0, 0.05, 0.15, 0.8, 1.2, 1.5]],
        "long_run_speed": [[b, long_run_speed(b)] for b in [0.6, 1.0, 1.5]],
        "mood_12345_after_20s": {"kind": m.kind, "speed": m.speed, "beat": m.beat, "sweep": m.sweep, "draws": m.draws},
    }


def _close(a, b, tol=1e-4):
    if isinstance(a, dict):
        return all(_close(a[k], b[k], tol) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(_close(x, y, tol) for x, y in zip(a, b))
    return abs(a - b) <= tol * max(1.0, abs(a))


def mood_report(seconds=600.0, seeds=(1, 7, 42, 12345, 99991)):
    out = []
    for s in seeds:
        m = Mood(s)
        dt, d, t = 1.0 / 30.0, 0.0, 0.0
        while t < seconds:
            m.tick(dt)
            d += m.speed * dt
            t += dt
        out.append((s, d / seconds, m.draws, m.beat_trait, m.sweep_trait, m.dart_bias))
    return out


def main(argv):
    if "--golden" in argv:
        json.dump(golden(), open(GOLDEN, "w"), indent=1)
        print("wrote", GOLDEN)
        return 0
    if "--mood" in argv:
        for s, mean, draws, bt, st, db in mood_report():
            print(f"seed {s:6d}: mean speed {mean:.3f} over 10 min, {draws} moods, beat x{bt:.3f}, sweep x{st:.3f}, spurts x{db:.2f}")
        return 0
    want = json.load(open(GOLDEN))
    have = golden()
    bad = [k for k in want if not _close(want[k], have[k])]
    means = [m for _s, m, *_ in mood_report()]
    ok_mean = all(abs(m - 1.0) < 0.06 for m in means)
    print(f"golden: {len(want) - len(bad)}/{len(want)} match" + (f"; DRIFTED: {bad}" if bad else ""))
    print(f"mood: long-run mean speed {min(means):.3f} .. {max(means):.3f} (bar: within 0.06 of 1)")
    return 0 if not bad and ok_mean else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
