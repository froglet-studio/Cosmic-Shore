#!/usr/bin/env python3
"""Measure a video against the footage loop's measured criteria (criteria.json), with ffmpeg and numpy only.

    python3 Tools/Build/footage_loop/measure.py VIDEO --out measure.json [--shots shots.json] [--stills DIR]
    python3 Tools/Build/footage_loop/measure.py --self-test

What it measures, and why each is a number rather than taste:
- the cuts (ffmpeg scdet, then a persistence test so a flash or a blast is not a cut), or the cut list the loop's
  own cutter wrote (--shots), and from them shot lengths, the escalation trend and the end card;
- motion energy per shot (is the opening the most intense moment, or a calm card?);
- empty space: share of the frame that is dark and flat (a small hull on black, Garrett's "only the vessel shows");
- the subject: spectral-residual saliency, its biggest blob's area, its contrast with the ground, and how far the
  focal point jumps across a cut;
- the palette's hue entropy (everything purple-blue reads as one note);
- loudness and true peak (ebur128), musical onsets against the cuts, and the longest quiet hole before the climax;
- frozen picture inside gameplay shots (freezedetect);
- three guards read from a full-resolution still per shot - sharpness, banding and clipping - which catch a change
  that makes the picture cheaper (a punch-in upscale, interpolated slow motion, a crushing grade).

Every number is reported per shot as well, so a critic can see where a video fails, not only that it does.
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

W, H, FPS = 480, 270, 10          # analysis frames: phone-size, 10 per second
SAL_W, SAL_H = 64, 36             # saliency grid


# ---------------------------------------------------------------- decoding

def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "format=duration:stream=codec_type,width,height,r_frame_rate",
                          "-of", "json", path], capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    a = any(s["codec_type"] == "audio" for s in d["streams"])
    num, den = (v["r_frame_rate"].split("/") + ["1"])[:2]
    return {"duration_s": float(d["format"]["duration"]), "width": v["width"], "height": v["height"],
            "fps": round(float(num) / float(den or 1), 3), "has_audio": a}


def decode_frames(path):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={FPS},scale={W}:{H}:flags=area",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(raw) // (W * H * 3)
    return np.frombuffer(raw[: n * W * H * 3], np.uint8).reshape(n, H, W, 3)


def decode_audio(path, rate=11025):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(rate), "-f", "s16le", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0, rate


def still_at(path, t, out_png):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", out_png],
                   check=True)
    return out_png


def read_png_gray_rgb(png):
    from PIL import Image
    im = Image.open(png).convert("RGB")
    return np.asarray(im)


# ---------------------------------------------------------------- picture helpers

def luma(rgb):
    rgb = rgb.astype(np.float32) / 255.0
    return 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]


def hsv(rgb):
    x = rgb.astype(np.float32) / 255.0
    mx, mn = x.max(-1), x.min(-1)
    d = mx - mn + 1e-6
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) / 6.0
    s = np.where(mx > 1e-4, (mx - mn) / (mx + 1e-6), 0)
    return h, s, mx


def resize_mean(a, w, h):
    """Box-downsample a 2D array to (h, w) (sizes need not divide)."""
    ys = np.linspace(0, a.shape[0], h + 1).astype(int)
    xs = np.linspace(0, a.shape[1], w + 1).astype(int)
    c = np.cumsum(np.cumsum(np.pad(a, ((1, 0), (1, 0))), 0), 1)
    return (c[ys[1:]][:, xs[1:]] - c[ys[:-1]][:, xs[1:]] - c[ys[1:]][:, xs[:-1]] + c[ys[:-1]][:, xs[:-1]]) / \
        ((ys[1:] - ys[:-1])[:, None] * (xs[1:] - xs[:-1])[None, :])


def box(a, r):
    k = 2 * r + 1
    p = np.pad(a, r, mode="edge")
    c = np.cumsum(np.cumsum(np.pad(p, ((1, 0), (1, 0))), 0), 1)
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)


def saliency(rgb):
    """Spectral-residual saliency (Hou & Zhang 2007) on luma and saturation, on a 64x36 grid, 0..1."""
    h, s, v = hsv(rgb)
    out = np.zeros((SAL_H, SAL_W), np.float32)
    for ch in (luma(rgb), s * v):
        g = resize_mean(ch, SAL_W, SAL_H)
        f = np.fft.fft2(g)
        la = np.log(np.abs(f) + 1e-8)
        res = la - box(la, 1)
        m = np.abs(np.fft.ifft2(np.exp(res + 1j * np.angle(f)))) ** 2
        m = box(box(m, 1), 1)
        out += m / (m.max() + 1e-9)
    return out / 2


def largest_blob(mask):
    """Area share and centroid (x, y in 0..1) of the largest 4-connected blob in a small boolean grid."""
    hgt, wid = mask.shape
    seen = np.zeros_like(mask, bool)
    best, best_pts = 0, []
    for y0, x0 in zip(*np.nonzero(mask)):
        if seen[y0, x0]:
            continue
        stack, pts = [(y0, x0)], []
        seen[y0, x0] = True
        while stack:
            y, x = stack.pop()
            pts.append((y, x))
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < hgt and 0 <= xx < wid and mask[yy, xx] and not seen[yy, xx]:
                    seen[yy, xx] = True
                    stack.append((yy, xx))
        if len(pts) > best:
            best, best_pts = len(pts), pts
    if not best_pts:
        return 0.0, (0.5, 0.5)
    ys, xs = zip(*best_pts)
    return best / mask.size, ((np.mean(xs) + 0.5) / wid, (np.mean(ys) + 0.5) / hgt)


def subject(rgb):
    sal = saliency(rgb)
    mask = sal > max(3.0 * sal.mean(), 0.15)
    # spectral residual skips large smooth regions, so a hull that fills the frame reads as nothing (Gbox E008,
    # 2026-12-09): a bright, solid region well above the frame's median brightness also counts as the subject
    y = luma(rgb)
    g = resize_mean(y, SAL_W, SAL_H)
    grad = np.zeros_like(y)
    grad[1:-1, 1:-1] = np.abs(y[1:-1, 2:] - y[1:-1, :-2]) + np.abs(y[2:, 1:-1] - y[:-2, 1:-1])
    detail = box(resize_mean(grad, SAL_W, SAL_H), 1)          # a hull has panels and edges; a nebula smear has none
    solid = (box(g, 1) > max(0.32, float(np.median(g)) + 0.18)) & (detail > 0.03)
    mask = mask | solid
    area, cen = largest_blob(mask)
    # one subject, not confetti: weight the biggest blob by its share of everything that stands out, so a frame full
    # of bright trail shards does not read as "a big subject" (Gbox E009, 2026-12-09)
    total = float(mask.mean())
    if total > 0:
        area = area * (area / total)
    big = np.kron(mask, np.ones((math.ceil(H / SAL_H), math.ceil(W / SAL_W)), bool))[:H, :W] \
        if rgb.shape[:2] == (H, W) else None
    contrast = 0.0
    if big is not None and 0 < big.mean() < 1:
        y = luma(rgb)
        x = rgb.astype(np.float32) / 255.0
        cb, cr = x[..., 2] - y, x[..., 0] - y
        contrast = float(abs(y[big].mean() - y[~big].mean()) +
                         0.5 * math.hypot(cb[big].mean() - cb[~big].mean(), cr[big].mean() - cr[~big].mean()))
    return area, cen, contrast


def empty_share(rgb):
    """Share of 16x16 blocks that are dark and flat: nothing in them but black or a smooth smear."""
    y = luma(rgb)
    _, s, v = hsv(rgb)
    bh, bw = H // 16, W // 16
    yb = y[: bh * 16, : bw * 16].reshape(bh, 16, bw, 16)
    mean = yb.mean((1, 3))
    std = yb.std((1, 3))
    return float(((mean < 0.13) & (std < 0.03)).mean())


def sharpness_banding_clip(rgb_full):
    y = (0.2126 * rgb_full[..., 0] + 0.7152 * rgb_full[..., 1] + 0.0722 * rgb_full[..., 2]).astype(np.float32)
    lap = np.abs(4 * y[1:-1, 1:-1] - y[:-2, 1:-1] - y[2:, 1:-1] - y[1:-1, :-2] - y[1:-1, 2:])
    sharp = float(lap.mean())
    yi = np.round(y).astype(np.int16)
    d = np.diff(yi, axis=1)
    flat = (d == 0)
    # an isolated one-level step with at least 4 flat pixels on each side: the tell of a banded gradient
    k = 4
    left = np.ones_like(d, bool)
    right = np.ones_like(d, bool)
    for i in range(1, k + 1):
        left[:, i:] &= flat[:, :-i]
        left[:, :i] = False
        right[:, :-i] &= flat[:, i:]
        right[:, -i:] = False
    step = (np.abs(d) == 1) & left & right
    smooth = flat.sum() + step.sum()
    banding = float(step.sum() / max(smooth, 1) * 100.0)
    clipped = float(((rgb_full >= 250).all(-1) | (rgb_full <= 3).all(-1)).mean())
    return sharp, banding, clipped


# ---------------------------------------------------------------- cuts

def scdet_candidates(path):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-vf", "scale=320:180,scdet=threshold=6",
                        "-an", "-f", "null", "-"], capture_output=True, text=True)
    return [float(t) for t in re.findall(r"lavfi\.scd\.time: ([0-9.]+)", p.stderr)]


def confirm_cuts(frames, cands, min_gap=0.8):
    """Keep a candidate only if the picture after it stays different from the picture before it."""
    small = np.stack([resize_mean(luma(f), 32, 18) for f in frames])
    hs = np.stack([np.histogram(hsv(f[::4, ::4])[0], 12, (0, 1))[0] for f in frames]).astype(np.float32)
    hs /= hs.sum(1, keepdims=True) + 1e-9
    n = len(frames)
    cuts = []
    for t in cands:
        i = int(round(t * FPS))
        a0, a1, b0, b1 = max(0, i - 5), max(0, i - 1), min(n, i + 1), min(n, i + 5)
        if a1 - a0 < 2 or b1 - b0 < 2:
            continue
        pre, post = small[a0:a1].mean(0), small[b0:b1].mean(0)
        cross = np.abs(pre - post).mean() + 0.5 * np.abs(hs[a0:a1].mean(0) - hs[b0:b1].mean(0)).sum()
        intra = max(np.abs(np.diff(small[a0:a1], axis=0)).mean(), np.abs(np.diff(small[b0:b1], axis=0)).mean())
        if cross > max(0.035, 2.5 * intra):
            if cuts and t - cuts[-1] < min_gap:
                continue
            cuts.append(round(t, 3))
    return cuts


# ---------------------------------------------------------------- audio

def loudness(path):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    tail = p.stderr[p.stderr.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[0-9.]+|-inf) LUFS", tail)
    pk = re.search(r"Peak:\s+(-?[0-9.]+|-inf) dBFS", tail)
    f = lambda m: (None if not m or "inf" in m.group(1) else float(m.group(1)))
    return f(i), f(pk)


def onsets(samples, rate, hop=256, win=1024):
    if len(samples) < win * 4:
        return []
    frames = np.lib.stride_tricks.sliding_window_view(samples, win)[::hop] * np.hanning(win)
    mag = np.abs(np.fft.rfft(frames, axis=1))
    flux = np.maximum(np.diff(np.log1p(mag * 10), axis=0), 0).sum(1)
    flux = np.concatenate([[0], flux])
    loc = box(flux[None, :], 0)[0]
    m = np.convolve(flux, np.ones(17) / 17, "same")
    sd = np.sqrt(np.convolve((flux - m) ** 2, np.ones(17) / 17, "same"))
    peak = (flux > m + 1.2 * sd) & (flux >= np.roll(flux, 1)) & (flux >= np.roll(flux, -1))
    return [float(i * hop / rate) for i in np.nonzero(peak)[0]]


def quiet_hole(samples, rate, start_s):
    step = int(rate * 0.1)
    n = len(samples) // step
    if n < 5:
        return 0.0
    rms = np.sqrt((samples[: n * step].reshape(n, step) ** 2).mean(1) + 1e-12)
    db = 20 * np.log10(rms)
    ref = np.median(db)
    quiet = db < ref - 18
    best = run = 0
    for i in range(int(start_s / 0.1), n):
        run = run + 1 if quiet[i] else 0
        best = max(best, run)
    return best * 0.1


# ---------------------------------------------------------------- the measurement

def spearman(xs, ys):
    if len(xs) < 4:
        return None
    rx = np.argsort(np.argsort(xs)).astype(float)
    ry = np.argsort(np.argsort(ys)).astype(float)
    if rx.std() == 0 or ry.std() == 0:
        return 0.0
    return float(np.corrcoef(rx, ry)[0, 1])


def measure(path, shots_json=None, stills_dir=None):
    info = probe(path)
    frames = decode_frames(path)
    n = len(frames)
    dur = info["duration_s"]
    y = np.stack([resize_mean(luma(f), 96, 54) for f in frames])
    motion = np.concatenate([[0], np.abs(np.diff(y, axis=0)).mean((1, 2))])

    if shots_json:
        sj = json.load(open(shots_json))
        cuts = [s["start"] for s in sj["shots"][1:]]
        card_from_list = sj["shots"][-1].get("kind") == "card"
    else:
        level = y.mean((1, 2))
        spikes = [i / FPS for i in range(1, n)
                  if motion[i] > max(0.04, 4 * float(np.median(motion))) or abs(level[i] - level[i - 1]) > 0.06]
        cuts = confirm_cuts(frames, sorted(set(scdet_candidates(path)) | set(spikes)))
        card_from_list = None
    bounds = [0.0] + cuts + [dur]
    for c in cuts:                      # the frame on a cut is not motion
        i = int(round(c * FPS))
        motion[max(0, i - 1): i + 2] = np.nan

    shots = []
    tmp = stills_dir or tempfile.mkdtemp(prefix="fl_stills_")
    os.makedirs(tmp, exist_ok=True)
    for k in range(len(bounds) - 1):
        a, b = bounds[k], bounds[k + 1]
        ia = min(n - 1, int(a * FPS))   # a list that runs past the decoded frames keeps its last frame
        ib = max(ia + 1, min(n, int(b * FPS)))
        mot = float(np.nanmedian(motion[ia:ib])) if np.isfinite(motion[ia:ib]).any() else 0.0
        empt = [empty_share(frames[i]) for i in range(ia, ib, 2)]
        mid = frames[min(n - 1, (ia + ib) // 2)]
        area, cen, con = subject(mid)
        _, cen_first, _ = subject(frames[min(n - 1, ia + 1)])
        _, cen_last, _ = subject(frames[max(ia, ib - 2)])
        png = still_at(path, (a + b) / 2, os.path.join(tmp, f"shot{k:02d}.png"))
        sharp, band, clip = sharpness_banding_clip(read_png_gray_rgb(png))
        shots.append({"index": k, "start": round(a, 3), "end": round(b, 3), "length": round(b - a, 3),
                      "motion": round(mot, 5), "empty_share": round(float(np.mean(empt)), 3),
                      "empty_frames": round(float(np.mean(np.array(empt) > 0.55)), 3),
                      "subject_area": round(area, 4), "subject_contrast": round(con, 4),
                      "focal_first": [round(c, 3) for c in cen_first], "focal_last": [round(c, 3) for c in cen_last],
                      "sharpness": round(sharp, 3), "banding": round(band, 4), "clipped": round(clip, 4),
                      "still": png})

    med_motion = float(np.median([s["motion"] for s in shots])) or 1e-6
    last = shots[-1]
    is_card = card_from_list if card_from_list is not None else \
        (len(shots) > 1 and last["motion"] < 0.25 * med_motion and last["length"] >= 2.0)
    last["kind"] = "card" if is_card else "gameplay"
    game = [s for s in shots if s.get("kind") != "card"]
    gdur = sum(s["length"] for s in game) or 1e-6

    open_mot = float(np.nanmean(motion[: int(3 * FPS)]))
    game_med = float(np.median([s["motion"] for s in game])) or 1e-6
    lengths = [s["length"] for s in game]
    trend = spearman(list(range(len(lengths))), lengths)
    jumps = [math.dist(shots[k]["focal_last"], shots[k + 1]["focal_first"]) / math.sqrt(2)
             for k in range(len(game) - 1)]

    # palette over the whole video
    sample = frames[:: max(1, n // 60)]
    h, s, v = hsv(sample)
    sel = (s > 0.35) & (v > 0.25)
    hist = np.histogram(h[sel], 24, (0, 1))[0].astype(float)
    p = hist / max(hist.sum(), 1)
    ent = float(-(p[p > 0] * np.log(p[p > 0])).sum() / math.log(24)) if hist.sum() else 0.0

    # frozen picture inside gameplay shots
    fz = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-vf", "freezedetect=n=-55dB:d=0.4", "-an",
                         "-f", "null", "-"], capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"freeze_start: ([0-9.]+)", fz)]
    ends = [float(x) for x in re.findall(r"freeze_end: ([0-9.]+)", fz)] + [dur] * 8
    game_end = game[-1]["end"]
    frozen = sum(max(0.0, min(e, game_end) - st) for st, e in zip(starts, ends) if st < game_end)

    m = {"duration_s": round(dur, 3), "width": info["width"], "height": info["height"], "fps": info["fps"],
         "shot_count": len(shots), "first_cut_s": round(bounds[1], 3),
         "open_motion_ratio": round(open_mot / game_med, 3),
         "shot_length_trend": None if trend is None else round(trend, 3),
         "shot_length_spread": round(max(lengths) - min(lengths), 3) if lengths else 0.0,
         "empty_runtime_share": round(sum(s["empty_frames"] * s["length"] for s in game) / gdur, 3),
         "subject_area_median": round(float(np.median([s["subject_area"] for s in game])), 4),
         "subject_contrast_median": round(float(np.median([s["subject_contrast"] for s in game])), 4),
         "focal_jump_mean": round(float(np.mean(jumps)), 3) if jumps else 0.0,
         "hue_entropy": round(ent, 3),
         "frozen_gameplay_s": round(frozen, 2),
         "end_card_share": round(last["length"] / dur, 3) if is_card else 0.0,
         "sharpness_median": round(float(np.median([s["sharpness"] for s in game])), 3),
         "banding_index": round(float(np.median([s["banding"] for s in game])), 4),
         "clipped_share": round(float(np.median([s["clipped"] for s in game])), 4)}

    if info["has_audio"]:
        lufs, peak = loudness(path)
        samples, rate = decode_audio(path)
        ons = onsets(samples, rate)
        on_beat = [c for c in cuts if any(abs(c - o) <= 0.07 for o in ons)]
        m.update({"lufs_integrated": lufs, "true_peak_dbtp": peak,
                  "cuts_on_onset_share": round(len(on_beat) / len(cuts), 3) if cuts else 0.0,
                  "quiet_hole_s": round(quiet_hole(samples, rate, 0.3 * dur), 2)})
    else:
        m.update({"lufs_integrated": None, "true_peak_dbtp": None, "cuts_on_onset_share": 0.0, "quiet_hole_s": 0.0})
    return {"video": os.path.abspath(path), "metrics": m, "shots": shots, "cuts": cuts}


# ---------------------------------------------------------------- self-test

def self_test():
    d = tempfile.mkdtemp(prefix="fl_selftest_")
    v = os.path.join(d, "t.mp4")
    # three shots: a calm dark shot, a busy bright one, a static card; a tone with a silent gap
    flt = ("color=c=0x050508:s=640x360:d=3:r=30,format=yuv420p[a];"
           "testsrc2=s=640x360:d=2:r=30,format=yuv420p[b];"
           "color=c=0x202060:s=640x360:d=2.5:r=30,format=yuv420p[c];"
           "[a][b][c]concat=n=3:v=1:a=0[v];sine=f=220:d=7.5[au]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-filter_complex", flt,
                    "-map", "[v]", "-map", "[au]", "-r", "30",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", v], check=True)
    r = measure(v)
    m = r["metrics"]
    assert 2 <= m["shot_count"] <= 4, m
    assert abs(r["cuts"][0] - 3.0) < 0.25, r["cuts"]
    assert r["shots"][0]["empty_share"] > 0.9, r["shots"][0]
    assert r["shots"][-1]["kind"] == "card", r["shots"][-1]
    assert m["open_motion_ratio"] < 1.0, m
    assert m["lufs_integrated"] is not None
    flat = np.zeros((360, 640, 3), np.uint8)
    flat[:, :320] = 40
    flat[:, 320:] = 41
    assert sharpness_banding_clip(flat)[1] > 0
    print("measure.py self-test passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", nargs="?")
    ap.add_argument("--out")
    ap.add_argument("--shots", help="shots.json from cut.py: use its cut list instead of detecting cuts")
    ap.add_argument("--stills", help="folder for the full-resolution still of each shot")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if not a.video:
        ap.error("a video is needed")
    r = measure(a.video, a.shots, a.stills)
    js = json.dumps(r, indent=1)
    if a.out:
        open(a.out, "w").write(js)
    print(json.dumps(r["metrics"], indent=1))


if __name__ == "__main__":
    sys.exit(main())
