#!/usr/bin/env python3
"""Render one cut of the loop: the recipe's CUT layer applied to the shot pool, with ffmpeg.

    python3 Tools/Build/footage_loop/cut.py --pool pool.json --recipe recipe.json --out DIR
    python3 Tools/Build/footage_loop/cut.py --self-test

The pool (loop.py keeps it) is every shot the loop can use: the shots of the baseline video and of every clip added
later (re-shoots from Gbox), each with its source file, in/out times and the per-shot numbers measure.py found. The
recipe's `cut` block is what the kept experiments have added up to so far; each key comes from a lever variant in
levers.json:

  drop_empty_over  drop shots whose empty share is over this (keeps at least four)
  order            "best_first": the strongest shot opens the video (open_s long, trimmed to its peak motion)
  slots_bars       bar-aligned shot lengths, in bars of the music (escalation); otherwise each shot keeps its length
  trim             "least_empty": each shot is trimmed to its busiest window (default: centred)
  card_s           end card length
  hole_s           music drops out for this long before the end card
  punch_in         crop in on each shot's subject by this factor (upscaled back with lanczos)
  grade            {contrast, saturation, gamma, vignette}
  deband, grain    deband the picture, then dither with this much grain
  slowmo_shots     "high_motion": the top third of shots by motion play at 1/factor speed (interpolated)
  loudnorm         {I, TP, LRA}: two-pass loudness normalisation of the final mix
  music_source     a song file (repo-relative) to cut to instead of the baseline's own audio

Writes DIR/cut.mp4 and DIR/shots.json (the cut list measure.py reads with --shots, so measurement and judging see
the cuts this tool made). The music bed is the baseline's own audio from 0; re-timed cuts are snapped to its beat grid.
"""
import argparse
import json
import os
import subprocess
import sys
import shutil
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import measure  # noqa: E402

OUT_W, OUT_H, OUT_FPS = 1920, 1080, 60


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(f"ffmpeg failed: {' '.join(cmd)}\n{p.stderr[-2000:]}")
    return p


def window_profile(src, a, b, fn):
    """Score each 0.2 s step inside [a, b] with fn(frame) on analysis-size frames."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", src, "-vf",
                          f"fps=5,scale={measure.W}:{measure.H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    n = len(raw) // (measure.W * measure.H * 3)
    fr = np.frombuffer(raw[: n * measure.W * measure.H * 3], np.uint8).reshape(n, measure.H, measure.W, 3)
    return [fn(f) for f in fr], fr


def best_window(shot, length, mode):
    a, b = shot["start"], shot["end"]
    if b - a <= length + 0.05:
        return a, min(b, a + length)
    if mode == "center":
        m = (a + b) / 2
        return m - length / 2, m + length / 2
    if mode == "least_empty":
        prof, _ = window_profile(shot["src"], a, b, measure.empty_share)
        score = [-p for p in prof]
    else:  # peak motion
        _, fr = window_profile(shot["src"], a, b, lambda f: 0)
        y = np.stack([measure.resize_mean(measure.luma(f), 96, 54) for f in fr])
        score = list(np.concatenate([[0], np.abs(np.diff(y, axis=0)).mean((1, 2))]))
    k = max(1, int(round(length * 5)))
    sums = [sum(score[i:i + k]) for i in range(0, max(1, len(score) - k + 1))]
    i = int(np.argmax(sums))
    start = min(a + i / 5.0, b - length)
    return start, start + length


def quality(shot, med_motion):
    j = shot.get("judged", {}).get("j_one_second")
    q = min(2.0, shot["motion"] / (med_motion or 1e-6)) * (1 - shot.get("empty_share", 0))
    return q * ((j + 1) / 4 if j is not None else 1)


def music_of(recipe):
    """The music bed: the baseline's own audio, or a song file the recipe names (path relative to the repo root),
    with its beat phase fitted from the song's onsets."""
    cut = recipe.get("cut", {})
    music = dict(recipe["music"])
    src = cut.get("music_source")
    if src:
        path = src if os.path.isabs(src) else os.path.join(HERE, "..", "..", "..", src)
        samples, rate = measure.decode_audio(path)
        ons = measure.onsets(samples, rate)
        beat = 60.0 / music["bpm"]
        best, err = 0.0, 1e9
        for i in range(200):
            p = beat * i / 200
            e = sum(min((o - p) % beat, beat - (o - p) % beat) for o in ons)
            if e < err:
                best, err = p, e
        music.update(source=path, phase_s=round(best, 3), duration_s=len(samples) / rate)
    return music


FONT = os.path.join(HERE, "..", "..", "..", "Assets", "_Graphics", "Fonts", "ChakraPetch", "ChakraPetch-SemiBold.ttf")


LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "Assets", "_Graphics", "UI", "Splash",
                    "poster_logo_cosmic_shore.png")


def card_image(text, path, w=1920, h=1080, logo=False):
    """The end card a brief asks for: its line in the game's own face, letter-spaced, white on black. With logo, the
    game's own poster logo leads and the line sits under it (a title card, TG 1.4: title plus one line)."""
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB", (w, h), (0, 0, 0))
    d = ImageDraw.Draw(img)
    if logo and os.path.exists(LOGO):
        lg = Image.open(LOGO).convert("RGBA")
        lw = int(w * 0.42)
        lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
        img.paste(lg, ((w - lw) // 2, int(h * 0.26)), lg)
        size = 54
        while size > 24:
            font = ImageFont.truetype(FONT, size)
            spaced = " ".join(text) if len(text) <= 14 else text
            box = d.textbbox((0, 0), spaced, font=font)
            if box[2] - box[0] <= w * 0.6:
                break
            size -= 4
        x = (w - (box[2] - box[0])) / 2 - box[0]
        d.text((x, int(h * 0.26) + lg.height + int(h * 0.07)), spaced, font=font, fill=(225, 225, 245))
        img.save(path)
        return path
    size = 120
    while size > 30:
        font = ImageFont.truetype(FONT, size)
        spaced = " ".join(text) if len(text) <= 14 else text
        box = d.textbbox((0, 0), spaced, font=font)
        if box[2] - box[0] <= w * 0.8:
            break
        size -= 6
    x = (w - (box[2] - box[0])) / 2 - box[0]
    y = (h - (box[3] - box[1])) / 2 - box[1]
    d.text((x, y), spaced, font=font, fill=(245, 245, 245))
    img.save(path)
    return path


def fit(shot, want):
    have = set(shot.get("elements", [])) | set(shot.get("tags", []))
    return len(have & set(want))


def peak_time(seg, length, lo=0.3):
    """The frame where the picture changes most (an impact, a break), by luma difference, after the first lo s."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", seg, "-vf", "signalstats,metadata=print:key=lavfi.signalstats.YDIF:file=-",
                        "-f", "null", "-"], capture_output=True, text=True).stdout
    best, t, bt = -1.0, None, None
    for line in r.splitlines():
        if line.startswith("frame:"):
            t = float(line.split("pts_time:")[1]) if "pts_time:" in line else None
        elif "YDIF=" in line and t is not None and lo <= t <= length - 0.3:
            v = float(line.split("=")[1])
            if v > best:
                best, bt = v, t
    return bt


def hitstop(seg, length, hold, path):
    """Hit-stop on the impact (Lethal League Blaze, TG 1.6): the impact frame holds for `hold` s with a flash and a
    small zoom kick, then play resumes; the segment keeps its length so the cut stays on the beat."""
    tp = peak_time(seg, length)
    if tp is None:
        return seg
    f1 = 1.0 / OUT_FPS
    fc = (f"[0:v]split=3[a][f][b];[a]trim=0:{tp:.4f},setpts=PTS-STARTPTS,setsar=1[a1];"
          f"[f]trim={tp:.4f}:{tp + f1:.4f},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={hold:.3f},"
          f"scale=iw*1.07:-2,crop={OUT_W}:{OUT_H},setsar=1,eq=brightness=0.18:contrast=1.15[f1];"
          f"[b]trim=start={tp + hold:.4f},setpts=PTS-STARTPTS,setsar=1[b1];[a1][f1][b1]concat=n=3:v=1:a=0,format=yuv420p[v]")
    run(["ffmpeg", "-v", "error", "-y", "-i", seg, "-filter_complex", fc, "-map", "[v]", "-t", f"{length:.3f}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", path])
    return path


def climax_freeze(seg, length, hold, path):
    """The climax STOPS (TG 1.3): the last gameplay shot ends on a held frame with a white flash, so the title lands on
    silence (pair with hole_s). The held frame replaces the shot's tail, keeping the length. 2026-12-13: a desaturated,
    long white fade read as washed out (E008 rejected); the held frame now punches in and gains colour instead."""
    end = max(0.2, length - hold)
    fc = (f"[0:v]split=2[a][f];[a]trim=0:{end:.4f},setpts=PTS-STARTPTS,setsar=1[a1];"
          f"[f]trim={end - 1.0 / OUT_FPS:.4f}:{end:.4f},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={hold:.3f},"
          f"fade=t=in:st=0:d=0.06:color=white,scale=iw*1.04:-2,crop={OUT_W}:{OUT_H},setsar=1,eq=saturation=1.15:contrast=1.08[f1];[a1][f1]concat=n=2:v=1:a=0,format=yuv420p[v]")
    run(["ffmpeg", "-v", "error", "-y", "-i", seg, "-filter_complex", fc, "-map", "[v]", "-t", f"{length:.3f}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", path])
    return path


def has_audio(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0",
                        path], capture_output=True, text=True)
    return bool(r.stdout.strip())


def sfx_segment(shot, a, b, length, src_len, path):
    """The take's own game audio for one cut segment (slowed with the picture), or silence when the take has none.
    Returns (path, had_audio, length). Only a take marked game_audio counts: a shot cut from an earlier reel carries
    that reel's music, and layering it over the new music doubles the track (2026-12-14, iteration 018)."""
    if shot.get("game_audio") and has_audio(shot["src"]):
        slow = length / max(0.001, src_len)
        tempo = []
        r = 1.0 / slow
        while r < 0.5:
            tempo.append("atempo=0.5")
            r /= 0.5
        tempo.append(f"atempo={r:.4f}")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", shot["src"], "-vn",
             "-af", ",".join(tempo + ["aresample=48000", f"apad=whole_dur={length:.3f}"]), "-t", f"{length:.3f}",
             "-ac", "2", "-c:a", "pcm_s16le", path])
        return (path, True, length)
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-t", f"{length:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
         "-c:a", "pcm_s16le", path])
    return (path, False, length)


def cast_score(shot, want, med, beat=None):
    """How well a shot plays a beat: tag fit counts up to two matches, then the critic's one-second score decides,
    so a weak shot with the right tags never beats a strong shot with one fewer (tonight's lesson: casting by tags
    first put a drifting hull in the hook ahead of a breakthrough). A shot the critic tagged with the beat's own name
    (a staged teach or hook shot) gets a bonus: 2026-12-12 the one shot of a trail stopping someone lost the teach
    beat to a prettier pack shot and landed in the payoff, so the promise was never taught."""
    j = shot.get("judged", {}).get("j_one_second")
    q = (j / 3.0) if j is not None else 0.5 * min(1.0, quality(shot, med))
    own = 1.5 if beat and beat in shot.get("tags", []) else 0.0
    return min(fit(shot, want), 2) + own + 2.0 * q - (1.5 if j is not None and j < 2 else 0.0)


def plan_beats(pool, recipe, music):
    """Cast the brief's beats in order: each beat gets its share of the slot, filled with the unused shots whose
    critic tags best match what the beat wants (quality breaks ties); every element still appears somewhere."""
    br, cut = recipe["brief"], recipe.get("cut", {})
    beat = 60.0 / music["bpm"]
    game = [x for x in pool["shots"] if x.get("kind") != "card" and x.get("use", True)]
    med = float(np.median([x["motion"] for x in game])) if game else 1.0
    lo, hi = br.get("slot", {}).get("duration_s", [30, 60])
    card_s = cut.get("card_s", 2.5)
    total = min((lo + hi) / 2, music["duration_s"]) - card_s
    s_lo, s_hi = br.get("pace", {}).get("shot_s", [2.0, 4.0])
    used, items, used_src = set(), [], set()
    for bt in br["beats"]:
        budget = bt["share"] * total
        while budget > s_lo * 0.75:
            cands = [x for x in game if x["id"] not in used and x["end"] - x["start"] >= s_lo]
            if cut.get("one_per_source"):                  # TG 1.4: never the same thing twice; one shot per take
                fresh = [x for x in cands if x["src"] not in used_src]
                cands = fresh or cands
            if not cands:
                break
            pick = max(cands, key=lambda x: cast_score(x, bt["want"], med, bt.get("name")))
            length = min(s_hi, budget, pick["end"] - pick["start"])
            length = max(beat, np.floor(length / beat + 1e-6) * beat)
            used.add(pick["id"])
            used_src.add(pick["src"])
            items.append({"shot": pick, "length": float(length), "beat": bt["name"],
                          "mode": "peak" if (not items or "blast" in bt["want"] or "destruction" in bt["want"]) else "center"})
            budget -= length
    for el in ("pvp", "maneuvering", "destruction", "creation"):       # Garrett's four elements, under every brief
        if any(el in i["shot"].get("elements", []) for i in items):
            continue
        cands = [x for x in game if x["id"] not in used and el in x.get("elements", [])]
        if not cands:
            continue
        pick = max(cands, key=lambda x: quality(x, med))
        used.add(pick["id"])
        at = next((k for k, i in enumerate(items) if el in [w for b in br["beats"] if b["name"] == i["beat"] for w in b["want"]]),
                  max(0, len(items) - 1))
        items.insert(at, {"shot": pick, "length": float(max(beat, np.floor(min(s_lo, pick["end"] - pick["start"]) / beat) * beat)),
                          "beat": "element:" + el, "mode": "center"})
    return items, card_s


def plan(pool, recipe):
    cut = recipe.get("cut", {})
    music = music_of(recipe)
    if cut.get("order") == "beats" and recipe.get("brief"):
        items, card_s = plan_beats(pool, recipe, music)
        return items, None, card_s, 0.0, sum(i["length"] for i in items) + card_s
    bar = 240.0 / music["bpm"]                       # four beats
    game = [s for s in pool["shots"] if s.get("kind") != "card" and s.get("use", True)]
    cards = [s for s in pool["shots"] if s.get("kind") == "card"]
    seq = sorted(game, key=lambda s: s.get("order", 0))
    thr = cut.get("drop_empty_over")
    if thr is not None:
        kept = [s for s in seq if s.get("empty_share", 0) <= thr]
        # never drop the only shot of an element the critic tagged (PvP, maneuvering, destruction, creation)
        for el in sorted({e for s in seq for e in s.get("elements", [])}):
            if not any(el in s.get("elements", []) for s in kept):
                kept.append(min((s for s in seq if el in s.get("elements", [])), key=lambda s: s.get("empty_share", 0)))
        seq = kept if len(kept) >= 4 else sorted(seq, key=lambda s: s.get("empty_share", 0))[:4]
        seq = sorted(seq, key=lambda s: s.get("order", 0))
    med = float(np.median([s["motion"] for s in seq])) if seq else 1.0
    if cut.get("order") == "best_first":
        need = cut.get("open_s", 0) * 0.8
        cands = [s for s in seq if s["end"] - s["start"] >= need] or seq
        best = max(cands, key=lambda s: quality(s, med))
        seq = [best] + [s for s in seq if s is not best]
    slots_bars = cut.get("slots_bars")
    beat = bar / 4
    items = []
    for k, s in enumerate(seq):
        if slots_bars:
            length = slots_bars[min(k, len(slots_bars) - 1)] * bar
        else:
            length = s["end"] - s["start"]
        if k == 0 and cut.get("order") == "best_first" and cut.get("open_s"):
            length = round(cut["open_s"] / beat) * beat
        length = min(length, s["end"] - s["start"])
        if slots_bars or cut.get("order"):
            length = max(beat, np.floor(length / beat + 1e-6) * beat)    # whole beats, so cuts stay on the grid
        mode = "peak" if (k == 0 and cut.get("order") == "best_first") else cut.get("trim", "center")
        items.append({"shot": s, "length": float(length), "mode": mode})
    card = cards[-1] if cards else None
    card_s = min(cut.get("card_s", (card["end"] - card["start"]) if card else 0), (card["end"] - card["start"]) if card else 0)
    # the music bed is the baseline's own audio from 0; when lengths are re-timed, the first shot absorbs the bar
    # phase of the original cuts, so every later boundary (whole beats) lands on the song's grid
    phase = music.get("phase_s", 0.0) % beat
    if items and (slots_bars or cut.get("order")):
        first = items[0]
        l0 = phase + beat * np.floor((first["length"] - phase) / beat + 1e-6)
        if l0 < beat * 0.9:
            l0 += beat
        first["length"] = float(min(l0, first["shot"]["end"] - first["shot"]["start"]))
    total = sum(i["length"] for i in items) + card_s
    avail = music["duration_s"]
    while total > avail + 1e-3 and len(items) > 4:
        total -= items.pop()["length"]
    return items, card, card_s, 0.0, total


def seg_filter(shot, cut, length, src_len):
    f = []
    sm = shot.get("_slowmo", 1)
    if sm > 1:
        f.append(f"setpts={sm}*PTS,minterpolate=fps={OUT_FPS}:mi_mode=mci:mc_mode=aobmc")
    z = cut.get("punch_in")
    if z and shot.get("kind") != "card":
        cx, cy = shot.get("focal", [0.5, 0.5])
        f.append(f"crop=iw/{z}:ih/{z}:'max(0,min(iw-iw/{z},{cx}*iw-iw/{z}/2))':'max(0,min(ih-ih/{z},{cy}*ih-ih/{z}/2))'")
    f.append(f"scale={OUT_W}:{OUT_H}:flags=lanczos,fps={OUT_FPS}")
    g = cut.get("grade")
    if g and shot.get("kind") != "card":
        f.append(f"eq=contrast={g.get('contrast', 1)}:saturation={g.get('saturation', 1)}:gamma={g.get('gamma', 1)}")
        if g.get("vignette"):
            f.append(f"vignette=angle={0.25 + 1.2 * g['vignette']:.3f}")
    if cut.get("deband"):
        f.append("deband=1thr=0.015:2thr=0.015:3thr=0.015:range=16:blur=1")
    if cut.get("grain"):
        f.append(f"noise=alls={cut['grain']}:allf=t")
    f.append("format=yuv420p")
    return ",".join(f)


def render(pool, recipe, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    cut = recipe.get("cut", {})
    items, card, card_s, phase, total = plan(pool, recipe)
    if recipe.get("pinned"):                  # replay an earlier cut's exact shots and windows (finishing levers)
        by = {x["id"]: x for x in pool["shots"]}
        items = [{"shot": by[p["pool_id"]], "length": p["end"] - p["start"], "beat": p.get("beat"),
                  "mode": "pinned", "src_in": p["src_in"]} for p in recipe["pinned"] if p["pool_id"] in by]
    if cut.get("slowmo_shots") == "high_motion":
        motions = sorted((i["shot"]["motion"] for i in items), reverse=True)
        cutoff = motions[max(0, len(motions) // 3 - 1)]
        for i in items:
            if i["shot"]["motion"] >= cutoff:
                i["shot"] = dict(i["shot"], _slowmo=cut.get("factor", 2))
    tmp = tempfile.mkdtemp(prefix="fl_cut_", dir=out_dir)
    segs, shots, t, sfx_segs = [], [], 0.0, []
    for k, it in enumerate(items):
        s = it["shot"]
        src_len = it["length"] / s.get("_slowmo", 1)
        a, b = (it["src_in"], it["src_in"] + src_len) if it["mode"] == "pinned" else best_window(s, src_len, it["mode"])
        seg = os.path.join(tmp, f"seg{k:02d}.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", s["src"],
             "-vf", seg_filter(s, cut, it["length"], src_len), "-t", f"{it['length']:.3f}", "-an",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", seg])
        if cut.get("hitstop") and set(s.get("elements", [])) & {"destruction", "pvp"}:
            seg = hitstop(seg, it["length"], cut["hitstop"], os.path.join(tmp, f"seg{k:02d}h.mp4"))
        if cut.get("climax_freeze") and k == len(items) - 1:
            seg = climax_freeze(seg, it["length"], cut["climax_freeze"], os.path.join(tmp, f"seg{k:02d}c.mp4"))
        segs.append(seg)
        if cut.get("sfx"):
            sfx_segs.append(sfx_segment(s, a, b, it["length"], src_len, os.path.join(tmp, f"sfx{k:02d}.wav")))
        shots.append({"start": round(t, 3), "end": round(t + it["length"], 3), "kind": "gameplay", "beat": it.get("beat"),
                      "pool_id": s["id"], "src_in": round(a, 3), "src_out": round(b, 3)})
        t += it["length"]
    if cut.get("card_text") and card_s > 0:
        png = card_image(cut["card_text"], os.path.join(tmp, "card.png"), logo=bool(cut.get("card_logo")))
        seg = os.path.join(tmp, "card.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "60", "-t", f"{card_s:.3f}", "-i", png,
             "-vf", f"fade=t=in:st=0:d=0.25,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", seg])
        segs.append(seg)
        shots.append({"start": round(t, 3), "end": round(t + card_s, 3), "kind": "card", "pool_id": "card:" + cut["card_text"],
                      "src_in": 0, "src_out": card_s})
        t += card_s
    elif card and card_s > 0:
        seg = os.path.join(tmp, "card.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{card['start']:.3f}", "-t", f"{card_s:.3f}", "-i", card["src"],
             "-vf", seg_filter(card, cut, card_s, card_s), "-an", "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "16", seg])
        segs.append(seg)
        shots.append({"start": round(t, 3), "end": round(t + card_s, 3), "kind": "card", "pool_id": card["id"],
                      "src_in": card["start"], "src_out": card["start"] + card_s})
        t += card_s
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in segs))
    vid = os.path.join(tmp, "video.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid])

    # audio: the bed from the phase offset, a hole before the card, then loudness
    af = []
    card_t = shots[-1]["start"] if shots[-1]["kind"] == "card" else t
    if cut.get("hole_s"):
        h0 = max(0.0, card_t - cut["hole_s"])
        af.append(f"volume=enable='between(t,{h0:.3f},{card_t:.3f})':volume=0.03")
    af.append(f"afade=t=out:st={max(0, t - 1.2):.3f}:d=1.2")
    ln = cut.get("loudnorm")
    music_src = music_of(recipe)["source"]
    if ln:
        probe = subprocess.run(["ffmpeg", "-hide_banner", "-stream_loop", "-1", "-ss", f"{phase:.3f}", "-t", f"{t:.3f}", "-i", music_src,
                                "-vn", "-af", ",".join(af + [f"loudnorm=I={ln['I']}:TP={ln['TP']}:LRA={ln['LRA']}:print_format=json"]),
                                "-f", "null", "-"], capture_output=True, text=True).stderr
        js = json.loads(probe[probe.rfind("{"): probe.rfind("}") + 1])
        af.append(f"loudnorm=I={ln['I']}:TP={ln['TP']}:LRA={ln['LRA']}:measured_I={js['input_i']}:"
                  f"measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:"
                  f"offset={js['target_offset']}:linear=true")
        af.append("aresample=48000")
    out = os.path.join(out_dir, "cut.mp4")
    if sfx_segs and any(x[1] for x in sfx_segs):
        # game sound under the music: the music ducks when the game hits (sidechain), then the mix is mastered.
        # An SFX layer is only as real as the takes: a take with no audio stream contributes silence.
        card_sil = os.path.join(tmp, "sfx_card.wav")
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-t", f"{max(0.01, t - sum(x[2] for x in sfx_segs)):.3f}",
             "-i", "anullsrc=r=48000:cl=stereo", card_sil])
        sl = os.path.join(tmp, "sfx_list.txt")
        open(sl, "w").write("".join(f"file '{x[0]}'\n" for x in sfx_segs) + f"file '{card_sil}'\n")
        sfx = os.path.join(tmp, "sfx.wav")
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", sl, "-c", "pcm_s16le", sfx])
        gain = cut.get("sfx_gain", 1.0)
        # loudness is measured on the finished MIX, not the music alone: the music's numbers applied after ducking
        # left the reel at -17.3 LUFS once most shots carried game sound (2026-12-14, iteration 021)
        pre = [x for x in af if not x.startswith("loudnorm") and not x.startswith("aresample")]
        fc = (f"[1:a]aresample=48000,anull[m];[2:a]volume={gain},asplit=2[s][sk];"
              f"[m][sk]sidechaincompress=threshold=0.05:ratio=4:attack=5:release=250[md];"
              f"[md][s]amix=inputs=2:normalize=0,{','.join(pre)}[a]")
        mix = os.path.join(tmp, "mix.wav")
        run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-ss", f"{phase:.3f}", "-t", f"{t:.3f}", "-i", music_src,
             "-i", sfx, "-filter_complex", fc.replace("[1:a]", "[0:a]").replace("[2:a]", "[1:a]"), "-map", "[a]",
             "-c:a", "pcm_s16le", mix])
        post = []
        if ln:
            probe = subprocess.run(["ffmpeg", "-hide_banner", "-i", mix, "-af",
                                    f"loudnorm=I={ln['I']}:TP={ln['TP']}:LRA={ln['LRA']}:print_format=json",
                                    "-f", "null", "-"], capture_output=True, text=True).stderr
            js = json.loads(probe[probe.rfind("{"): probe.rfind("}") + 1])
            post = [f"loudnorm=I={ln['I']}:TP={ln['TP']}:LRA={ln['LRA']}:measured_I={js['input_i']}:"
                    f"measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
                    f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true", "aresample=48000"]
        run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", mix, "-map", "0:v", "-map", "1:a"]
            + (["-af", ",".join(post)] if post else []) +
            ["-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", out])
    else:
        run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-stream_loop", "-1", "-ss", f"{phase:.3f}", "-t", f"{t:.3f}",
             "-i", music_src,
             "-map", "0:v", "-map", "1:a", "-af", ",".join(af), "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
             "-shortest", out])
    json.dump({"shots": shots, "recipe_cut": cut, "music_phase_s": phase}, open(os.path.join(out_dir, "shots.json"), "w"),
              indent=1)
    shutil.rmtree(tmp, ignore_errors=True)        # the project mount can refuse rmdir; a leftover temp dir is harmless
    return out


def self_test():
    d = tempfile.mkdtemp(prefix="fl_cut_selftest_")
    src = os.path.join(d, "src.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-filter_complex",
         "testsrc2=s=640x360:d=12:r=30,format=yuv420p[v];sine=f=330:d=12[a]", "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-c:a", "aac", src])
    pool = {"shots": [{"id": f"s{k}", "src": src, "start": 2.0 * k, "end": 2.0 * k + 2.0, "kind": "gameplay",
                       "order": k, "motion": 0.01 * (k + 1), "empty_share": 0.1 * k, "focal": [0.5, 0.5]}
                      for k in range(5)] +
                    [{"id": "card", "src": src, "start": 10.0, "end": 12.0, "kind": "card", "order": 9, "motion": 0}]}
    recipe = {"music": {"source": src, "bpm": 120, "phase_s": 0.0, "duration_s": 12.0},
              "cut": {"order": "best_first", "open_s": 1.5, "slots_bars": [1, 0.5], "card_s": 1.5,
                      "loudnorm": {"I": -14, "TP": -1.5, "LRA": 11}, "punch_in": 1.2, "hole_s": 0.5}}
    out = render(pool, recipe, os.path.join(d, "out"))
    sj = json.load(open(os.path.join(d, "out", "shots.json")))
    assert sj["shots"][0]["pool_id"] == "s4", sj["shots"][0]          # most motion opens
    assert sj["shots"][-1]["kind"] == "card"
    dur = measure.probe(out)["duration_s"]
    assert abs(dur - sj["shots"][-1]["end"]) < 0.2, (dur, sj["shots"][-1])
    print("cut.py self-test passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pool")
    ap.add_argument("--recipe")
    ap.add_argument("--out")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    print(render(json.load(open(a.pool)), json.load(open(a.recipe)), a.out))


if __name__ == "__main__":
    sys.exit(main())
