#!/usr/bin/env python3
"""The critic's half of the loop: build what a critic looks at, and check what it writes back.

    python3 Tools/Build/footage_loop/judge.py packet ITER_DIR           # sheets + prompt.md + judgments.template.json
    python3 Tools/Build/footage_loop/judge.py check ITER_DIR            # validate ITER_DIR/judgments.json
    python3 Tools/Build/footage_loop/judge.py pair DIR_A DIR_B OUT      # blind A/B sheets + key
    python3 Tools/Build/footage_loop/judge.py pair-record OUT           # unblind OUT/answers.json -> OUT/result.json
    python3 Tools/Build/footage_loop/judge.py --self-test

The critic is a Claude session using the footage critique's eye (critique/SKILL.md's ten tests): it reads the sheets
(phone-size frames, never the whole video) and answers each judged criterion in criteria.json on its 0-3 anchors,
with the frame that proves it. Two rules keep the judgment honest:

1. Judge the packet, not the plan. The prompt lists what the frames show and the measured numbers; it never says
   which experiment made the video or what it was meant to fix.
2. Every kept change also wins a BLIND comparison. `pair` puts the old and the new frames side by side at matched
   moments with left and right shuffled per pair, and asks only "which looks more premium, and what looks cheap".
   The key stays in a file the critic does not open until it has answered. This is what catches a change that hit
   its number and made the video look cheaper.
"""
import argparse
import json
import os
import random
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
TW, TH = 400, 225          # a phone-size frame


def frame(video, t, w=TW, h=TH):
    fd, png = tempfile.mkstemp(suffix=".png")
    os.close(fd)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0.0, t):.3f}", "-i", video, "-frames:v", "1",
                    "-vf", f"scale={w}:{h}", png], check=True)
    im = Image.open(png).convert("RGB")
    im.load()
    os.remove(png)
    return im


def label(im, text, xy=(6, 4)):
    d = ImageDraw.Draw(im)
    x, y = xy
    d.rectangle([x - 3, y - 2, x + 7 * len(text) + 3, y + 13], fill=(0, 0, 0))
    d.text((x, y), text, fill=(255, 255, 255))
    return im


def sheet(rows, cols, tiles, path):
    img = Image.new("RGB", (cols * TW, rows * TH), (20, 20, 20))
    for i, t in enumerate(tiles):
        img.paste(t, ((i % cols) * TW, (i // cols) * TH))
    img.save(path, quality=86)
    return path


TAGS = json.load(open(os.path.join(HERE, "taglines.json")))["tags"]["shot"]


def brief_of(root):
    """The tagline brief a loop is cutting for (ROOT/brief.json), or None for the general trailer loop."""
    p = os.path.join(root, "brief.json") if root else None
    return json.load(open(p)) if p and os.path.exists(p) else None


def load_criteria(root=None):
    """criteria.json, and when ROOT has a brief: its weights multiplied in, its slot, and its own tests as judged gates
    (a reel that does not sell its line is not ready, however clean it is)."""
    crit = json.load(open(os.path.join(HERE, "criteria.json")))
    b = brief_of(root)
    if not b:
        return crit
    for c in crit["criteria"]:
        c["weight"] = round(c["weight"] * b.get("weights", {}).get(c["id"], 1.0), 3)
    if b.get("slot"):
        crit["slot"] = dict(crit["slot"], **b["slot"])
    for t in b.get("tests", []):
        crit["criteria"].append({"id": t["id"], "kind": "judged", "gate": True, "weight": 2.0,
                                 "question": t["question"], "anchors": t["anchors"],
                                 "source": f"brief {b['id']}: {b['line']}"})
    crit["criteria"].append({"id": "b_promise", "kind": "judged", "gate": True, "weight": 3.0,
                             "question": f"Would {b['audience']} believe this after one watch: \"{b['promise']}\"?",
                             "anchors": ["0 it sells something else", "1 the line is said, the footage does not prove it",
                                         "2 the footage proves it, a stranger would get it", "3 it sells it: they would click"],
                             "source": f"brief {b['id']}"})
    return crit


# ---------------------------------------------------------------- the packet

def root_of(it_dir):
    return os.path.dirname(os.path.dirname(os.path.abspath(it_dir)))


def packet(it_dir):
    m = json.load(open(os.path.join(it_dir, "measure.json")))
    video = m["video"]
    jd = os.path.join(it_dir, "judge")
    os.makedirs(jd, exist_ok=True)
    sheets = []
    opener = [label(frame(video, t), f"{t:.1f}s") for t in (0.2, 0.7, 1.2, 1.8, 2.4, 2.9)]
    sheets.append(sheet(2, 3, opener, os.path.join(jd, "open.jpg")))
    shots = m["shots"]
    for g in range(0, len(shots), 5):
        tiles = []
        for s in shots[g:g + 5]:
            a, b = s["start"], s["end"]
            for j, t in enumerate((a + 0.25, (a + b) / 2, b - 0.25)):
                tiles.append(label(frame(video, t), f"shot {s['index']} {t:.1f}s" if j == 0 else f"{t:.1f}s"))
        sheets.append(sheet(len(tiles) // 3, 3, tiles, os.path.join(jd, f"shots{g // 5}.jpg")))
    crit = load_criteria(root_of(it_dir))
    b = brief_of(root_of(it_dir))
    judged = [c for c in crit["criteria"] if c["kind"] == "judged"]
    lines = ["# Judge this video", ""]
    if b:
        lines += [f"This reel sells one line: **{b['line']}**", f"- For: {b['audience']}", f"- Promise: {b['promise']}",
                  f"- Beats, in order: " + ", ".join(f"{x['name']} ({'/'.join(x['want'])})" for x in b["beats"]), ""]
    lines += [
             "Read every sheet in this folder (open.jpg is the first 3 s; shotsN.jpg has three frames per shot:",
             "start, middle, end, at phone size). Use the footage critique's ten tests. Answer each question on its",
             "0-3 anchors and name the shot and time that decides it. Do not look up what changed or why.", "",
             "## Calibration (read before scoring)", "",
             "- Score against a shipped trailer, never against our earlier reels. 3 means the frame or beat could sit in",
             "  the Lethal League Blaze, Tetris Effect or Rocket League announce trailer without standing out.",
             "- Be the store reviewer who rejects nine trailers in ten. When torn between two scores, take the lower.",
             "- Any cheap tell visible in a shot caps that shot's per-shot score at 1: pale or unlit hulls, transparent",
             "  shield bubbles hiding the subject, the hex overlay or lattice clutter behind the subject, flat 2D shards,",
             "  a subject under a tenth of the frame, the same shot seen before.",
             "- A moving shot with no fixed point of reference near the subject (shards, prisms, walls, crystals), or a",
             "  camera rolled or seated at a strange angle on the hull (Garrett 2026-12-14, the Orca follow), caps that",
             "  shot at 1: a viewer must see what is not moving to tell how fast things move.",
             "- The game's story outranks pretty frames (Garrett 2026-12-14): it is a galactic adventure where squads of",
             "  different vessels guard their Ark from pirates and fauna, tear down a cell's flora to take it, regrow the",
             "  Ark and sail into a new cell. 'A few Squirrels fly past some prisms' tells none of it (j_game_story 0), and",
             "  cutting to Rhinos or Brittle Stars doing the same thing in another scene is not variety (j_variety 1).",
             "- j_premium is never higher than the weakest third of the shots.",
             "- Known verdicts to anchor on: story-night-2026-11-15 is 'still amateurish' (j_premium 0-1); EVERY TRAIL",
             "  TELLS A TALE 011 (2026-12-12) is 'far from the quality we need' (j_premium 1). Both are Garrett's words.", "",
             "## Shots (from the cut list, with what the measurement saw)", "",
             "| shot | time | kind | empty share | subject area | motion |", "|---|---|---|---|---|---|"]
    for s in shots:
        lines.append(f"| {s['index']} | {s['start']:.1f}-{s['end']:.1f} | {s.get('kind', 'gameplay')} | "
                     f"{s['empty_share']:.2f} | {s['subject_area']:.3f} | {s['motion']:.3f} |")
    lines += ["", "## Questions", ""]
    for c in judged:
        lines.append(f"- **{c['id']}**{' (score every gameplay shot)' if c.get('per_shot') else ''}: {c['question']}")
        lines.append("  " + " / ".join(c["anchors"]))
    lines += ["", "Write `judgments.json` next to this folder from `judgments.template.json`. `tells` lists every",
              "cheap tell you saw as {shot, time, tell}; they feed the problem detector. `elements` tags each shot with",
              "the elements it shows (pvp, maneuvering, destruction, creation), so cuts never drop the only shot of one.",
              "`tags` tags each shot with what else it shows, from: " + ", ".join(TAGS) + ". Briefs cast shots into",
              "their beats by these tags, so tag what is on screen, not what the shot was meant to be."]
    open(os.path.join(jd, "prompt.md"), "w").write("\n".join(lines) + "\n")
    tpl = {"critic": "", "scores": {c["id"]: None for c in judged if not c.get("per_shot")},
           "per_shot": {c["id"]: {str(s["index"]): None for s in shots if s.get("kind") != "card"}
                        for c in judged if c.get("per_shot")},
           "evidence": {c["id"]: "" for c in judged}, "tells": [],
           "elements": {str(s["index"]): [] for s in shots if s.get("kind") != "card"},
           "tags": {str(s["index"]): [] for s in shots if s.get("kind") != "card"}}
    json.dump(tpl, open(os.path.join(it_dir, "judgments.template.json"), "w"), indent=1)
    return sheets


def pool_packet(pool, pd):
    """Sheets of every usable pool shot (three frames each) and a tags template, for the critic to cast from."""
    os.makedirs(pd, exist_ok=True)
    shots = [x for x in pool["shots"] if x.get("kind") != "card" and x.get("use", True)]
    tiles = []
    for x in shots:
        a, b = x["start"], x["end"]
        for j, t in enumerate((a + 0.25, (a + b) / 2, max(a, b - 0.25))):
            tiles.append(label(frame(x["src"], t), x["id"] if j == 0 else f"{t - a:.1f}s"))
    for g in range(0, len(tiles), 15):
        part = tiles[g:g + 15]
        sheet(len(part) // 3, 3, part, os.path.join(pd, f"pool{g // 15}.jpg"))
    tpl = {x["id"]: {"elements": x.get("elements", []), "tags": x.get("tags", []),
                     "j_one_second": x.get("judged", {}).get("j_one_second")} for x in shots}
    json.dump(tpl, open(os.path.join(pd, "tags.template.json"), "w"), indent=1)
    open(os.path.join(pd, "prompt.md"), "w").write(
        "# Tag the footage pool\n\nEach row of poolN.jpg is one pool shot (start, middle, end). For each, write in "
        "tags.json (copy tags.template.json): `elements` from pvp, maneuvering, destruction, creation; `tags` from "
        + ", ".join(TAGS) + "; `j_one_second` 0-3 (does one second of it alone look like a shipped trailer).\n"
        "Tag what is on screen only.\n")
    return f"{len(shots)} shots: read {pd}/prompt.md, write {pd}/tags.json, then `loop.py pool-tags ROOT --apply`"


def check(it_dir):
    crit = load_criteria(root_of(it_dir))
    j = json.load(open(os.path.join(it_dir, "judgments.json")))
    errs = []
    for c in crit["criteria"]:
        if c["kind"] != "judged":
            continue
        if c.get("per_shot"):
            vals = j.get("per_shot", {}).get(c["id"], {})
            if not vals or any(v is None or not 0 <= v <= 3 for v in vals.values()):
                errs.append(f"{c['id']}: every gameplay shot needs a 0-3 score")
        else:
            v = j.get("scores", {}).get(c["id"])
            if v is None or not 0 <= v <= 3:
                errs.append(f"{c['id']}: needs a 0-3 score")
        if not j.get("evidence", {}).get(c["id"]):
            errs.append(f"{c['id']}: name the shot and time that decides it")
    return errs


# ---------------------------------------------------------------- blind pairs

def pair(dir_a, dir_b, out, seed=None):
    ma = json.load(open(os.path.join(dir_a, "measure.json")))
    mb = json.load(open(os.path.join(dir_b, "measure.json")))
    os.makedirs(out, exist_ok=True)
    rng = random.Random(seed)
    key = {"a": dir_a, "b": dir_b, "pairs": []}

    def game_t(m, f):
        g = [s for s in m["shots"] if s.get("kind") != "card"]
        end = g[-1]["end"] if g else m["metrics"]["duration_s"]
        return 0.4 + f * (end - 0.8)

    fracs = [0.0, 0.12, 0.25, 0.38, 0.5, 0.62, 0.75, 0.88, 1.0]
    tiles = []
    for k, f in enumerate(fracs):
        fa, fb = frame(ma["video"], game_t(ma, f), 640, 360), frame(mb["video"], game_t(mb, f), 640, 360)
        left_is_b = rng.random() < 0.5
        L, R = (fb, fa) if left_is_b else (fa, fb)
        im = Image.new("RGB", (1290, 360), (0, 0, 0))
        im.paste(L, (0, 0))
        im.paste(R, (650, 0))
        label(im, f"pair {k}  L", (8, 6))
        label(im, "R", (658, 6))
        tiles.append(im)
        key["pairs"].append({"pair": k, "left_is_b": left_is_b})
    for g in range(0, len(tiles), 3):
        part = tiles[g:g + 3]
        img = Image.new("RGB", (1290, 370 * len(part)), (30, 30, 30))
        for i, t in enumerate(part):
            img.paste(t, (0, i * 370))
        img.save(os.path.join(out, f"pairs{g // 3}.jpg"), quality=86)
    # whole-video strips, X and Y shuffled
    x_is_b = rng.random() < 0.5
    for name, m in (("X", mb if x_is_b else ma), ("Y", ma if x_is_b else mb)):
        d = m["metrics"]["duration_s"]
        strip = [label(frame(m["video"], 0.3 + i * (d - 0.6) / 11), f"{name} {0.3 + i * (d - 0.6) / 11:.1f}s")
                 for i in range(12)]
        sheet(3, 4, strip, os.path.join(out, f"video{name}.jpg"))
    key["x_is_b"] = x_is_b
    json.dump(key, open(os.path.join(out, ".key.json"), "w"), indent=1)
    open(os.path.join(out, "prompt.md"), "w").write(
        "# Blind comparison\n\nTwo versions of the same video. Do not open .key.json.\n\n"
        "1. pairsN.jpg: for each pair, which frame looks more PREMIUM (a shipped trailer) - L, R or = - and name any "
        "cheap tell you see (soft, smeared, banded, crushed, flat, empty, cluttered).\n"
        "2. videoX.jpg and videoY.jpg: twelve frames across each whole video. Which video would you rather show a "
        "stranger, X, Y or =, and why in one line?\n\n"
        "Write answers.json: {\"pairs\": {\"0\": \"L\", ...}, \"tells\": {\"0\": \"...\"}, \"video\": \"X\", "
        "\"why\": \"...\"}\n")
    return out


def pair_record(out):
    key = json.load(open(os.path.join(out, ".key.json")))
    ans = json.load(open(os.path.join(out, "answers.json")))
    b = a = tie = 0
    cheap_b = []
    for p in key["pairs"]:
        v = ans["pairs"].get(str(p["pair"]), "=")
        if v == "=":
            tie += 1
            continue
        picked_b = (v == "L") == p["left_is_b"]
        b, a = b + picked_b, a + (not picked_b)
        tell = ans.get("tells", {}).get(str(p["pair"]))
        side_b = "L" if p["left_is_b"] else "R"
        if tell and (side_b in tell[:2] or not picked_b):
            cheap_b.append(tell)
    v = ans.get("video", "=")
    video_pref = "=" if v == "=" else ("b" if (v == "X") == key["x_is_b"] else "a")
    decided = a + b
    res = {"b_wins": b, "a_wins": a, "ties": tie,
           "b_share": round(b / decided, 3) if decided else 0.5,
           "video_pref": video_pref, "why": ans.get("why", ""), "tells_against_b": cheap_b}
    res["verdict"] = ("cheaper" if (res["b_share"] < 0.4 or video_pref == "a" and res["b_share"] <= 0.5)
                      else "better" if (res["b_share"] > 0.6 or video_pref == "b" and res["b_share"] >= 0.5)
                      else "same")
    json.dump(res, open(os.path.join(out, "result.json"), "w"), indent=1)
    return res


def self_test():
    d = tempfile.mkdtemp(prefix="fl_judge_selftest_")
    sys.path.insert(0, HERE)
    import measure
    vids = []
    for name, src in (("a", "testsrc2"), ("b", "smptebars")):
        v = os.path.join(d, f"{name}.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"{src}=s=640x360:d=6:r=30",
                        "-pix_fmt", "yuv420p", v], check=True)
        it = os.path.join(d, name)
        os.makedirs(it)
        json.dump(measure.measure(v), open(os.path.join(it, "measure.json"), "w"))
        vids.append(it)
    packet(vids[0])
    assert os.path.exists(os.path.join(vids[0], "judge", "prompt.md"))
    out = pair(vids[0], vids[1], os.path.join(d, "pair"), seed=3)
    key = json.load(open(os.path.join(out, ".key.json")))
    pick_b = {str(p["pair"]): ("L" if p["left_is_b"] else "R") for p in key["pairs"]}
    json.dump({"pairs": pick_b, "video": "X" if key["x_is_b"] else "Y"}, open(os.path.join(out, "answers.json"), "w"))
    r = pair_record(out)
    assert r["b_share"] == 1.0 and r["verdict"] == "better", r
    print("judge.py self-test passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?", choices=["packet", "check", "pair", "pair-record"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if a.cmd == "packet":
        print("\n".join(packet(a.args[0])))
    elif a.cmd == "check":
        errs = check(a.args[0])
        print("\n".join(errs) or "judgments.json is complete")
        return 1 if errs else 0
    elif a.cmd == "pair":
        print(pair(*a.args[:3]))
    elif a.cmd == "pair-record":
        print(json.dumps(pair_record(a.args[0]), indent=1))


if __name__ == "__main__":
    sys.exit(main())
