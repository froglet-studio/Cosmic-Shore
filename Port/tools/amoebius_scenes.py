#!/usr/bin/env python3
"""
Amoebius test scenes: every arcade and arena card at every intensity it offers, ready to fly from a link or to render
in Amoebius with no Unity, so a person can feel-check and sign off a build on the Froglet Atlas (Tests view >
Amoebius test scenes) and the batch Unity testing has less to catch.

    python3 Port/tools/amoebius_scenes.py list [--json]              # every scene: id, mode, intensity, seats, link
    python3 Port/tools/amoebius_scenes.py link SkimRace/I2            # the amoebius:// link that opens it in Amoebius
    python3 Port/tools/amoebius_scenes.py render SkimRace/I2 Joust/I1 --out out/scenes [--no-build]
    python3 Port/tools/amoebius_scenes.py render --changed origin/bleeding-edge --max 4 --out out/scenes
    python3 Port/tools/amoebius_scenes.py summary out/scenes          # markdown table of a render (CI job summary)
    python3 Port/tools/amoebius_scenes.py render Salvo/I1 --clip 12   # + clip.mp4: 12 s of the player's vessel on autopilot
    python3 Port/tools/amoebius_scenes.py render --atlas --missing --max 6   # the Atlas's clips that are not made yet
    python3 Port/tools/amoebius_scenes.py check                       # the catalogue builds; every card's scene exists

A scene: `<Mode>/I<n>` from the card (Assets/_SO_Assets/Games/ArcadeGame*.asset: Mode, SceneName, Min/MaxIntensity,
MinPlayersAllowed), in the Arcade or Arena list; its checks are the defaults, its element's and its mode's from
Port/tools/amoebius_scenes.yaml. The link `amoebius://play/<Mode>?i=<n>&p=<seats>&seed=<s>&scene=<id>` is opened by
Amoebius.exe (Port/src/CosmicShore.Launcher/TestSceneLink.cs): PLAY from the launcher's workspace with that card
opened at that intensity; the person presses GO and flies.

`render` boots the Amoebius player with a control port (under xvfb when there is no display; software GL, a few
frames per second), answers a throwaway profile's first-run prompts (consent declined, offline, silent), opens the
card as a player would, sets intensity and seats, presses Start and GO, and takes stills over the run. Each scene
writes <out>/<id>/shot-N.png and scene.json: reached (the game scene loaded), errors (exceptions and errors the game
logged), verdict pass/fail. A pass says the scene loads and runs without throwing; how it feels is a person's call.

`--clip SECONDS` also films the scene: the player's own vessel is put on autopilot (`do arcade autopilot`, the game's
ToggleAIPilot, as an AI seat flies), so the clip shows that vessel using its abilities; frames are taken every
CLIP_EVERY game frames and encoded at game speed with ffmpeg (on PATH, or the imageio-ffmpeg package if installed)
to <out>/<id>/clip.mp4 (H.264, 960 px wide, faststart), with poster.jpg its first frame. Without ffmpeg the frames
stay and the scene says so.

`--atlas` writes into the folder the Froglet Atlas reads, Docs/LoopAtlas/previews-out/amoebius/ (not committed; the
Atlas site build restores it from its cache): only the pictures and the clip, the log and scene.json go to
previews-out/amoebius-logs/ (the site publishes the first folder, never the second); it keeps index.json there: {scene id: {clip, shots, build, at}}. The
Atlas's playables.py hands each circle that plays a scene its clip and stills (play.clip, play.shots), and the Hub
and the website draw them in the circle (froglet-tools hub/test/app/world.js gallery). `--atlas` with no ids renders
the scenes the Atlas plays (the gentlest intensity of every card); `--missing` skips those index.json already has a
clip for; `--max` caps one run. Garrett, 2026-12-17: the Atlas "can only show it if we have it but we can create the
process by which it gets systematically generated so we have it."

Reads only: the port never changes the Unity project (Port/CLAUDE.md).
"""
import argparse, json, os, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
PLAYER = os.path.join(REPO, "Port", "src", "CosmicShore.Player")
CONFIG = os.path.join(HERE, "amoebius_scenes.yaml")
sys.path.insert(0, os.path.join(REPO, "Tools", "Analytics", "server"))


def _yaml(path):
    try:
        import yaml
    except ImportError:
        sys.exit("pip install pyyaml")
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def _field(text, key):
    m = re.search(rf"^  {key}: (.*)$", text, re.M)
    return m.group(1).strip().strip("'\"") if m else ""


def _modes():
    text = open(os.path.join(REPO, "Assets/_Scripts/Data/Enums/GameModes.cs"), encoding="utf-8").read()
    return {int(v): k for k, v in re.findall(r"^\s+(\w+)\s*=\s*(\d+)", text, re.M)}


def _list_guids(name):
    p = os.path.join(REPO, "Assets/_SO_Assets/Games/GameLists", name + ".asset")
    return set(re.findall(r"guid: (\w+)", open(p, encoding="utf-8").read())) if os.path.exists(p) else set()


def _elements():
    """Mode -> [primary element, secondary] from the game's own ModeGenre.cs (the analytics server's reader)."""
    try:
        import mode_elements
        g = mode_elements.build()
        return g.get("modes", {}) or {}, set(g.get("party", []) or [])
    except Exception:
        return {}, set()


def catalogue():
    cfg = _yaml(CONFIG)
    d = cfg.get("defaults", {}) or {}
    modes, (elements, party) = _modes(), _elements()
    lists = {n: _list_guids(n) for n in ("ArcadeGames", "ArenaGames")}
    games_dir = os.path.join(REPO, "Assets/_SO_Assets/Games")
    out = []
    for fn in sorted(os.listdir(games_dir)):
        if not (fn.startswith("ArcadeGame") and fn.endswith(".asset")):
            continue
        path = os.path.join(games_dir, fn)
        text = open(path, encoding="utf-8").read()
        meta = path + ".meta"
        guid = re.search(r"^guid: (\w+)", open(meta, encoding="utf-8").read(), re.M).group(1) if os.path.exists(meta) else ""
        in_lists = [k for k, v in lists.items() if guid in v]
        m = re.search(r"^\s+Mode: (\d+)", text, re.M)
        if not in_lists or not m:
            continue
        mode = modes.get(int(m.group(1)))
        if not mode:
            continue
        key = fn[len("ArcadeGame"):-len(".asset")]
        lo, hi = int(_field(text, "MinIntensity") or 1), int(_field(text, "MaxIntensity") or 1)
        seats = max(1, int(_field(text, "MinPlayersAllowed") or 1))
        el = (elements.get(mode) or [None])[0]
        el = "Party" if (mode in party or not el) else el
        checks = list(d.get("checks", [])) + list((cfg.get("element_checks", {}) or {}).get(el, [])) + \
            list((cfg.get("mode_checks", {}) or {}).get(mode, []))
        for i in range(max(1, lo), max(lo, hi) + 1):
            out.append({"id": f"{mode}/I{i}", "name": f"{_field(text, 'DisplayName') or key}, I{i}", "mode": mode,
                        "game": f"G:{key}", "card": os.path.relpath(path, REPO).replace(os.sep, "/"),
                        "scene": _field(text, "SceneName"), "intensity": i, "players": seats, "element": el,
                        "list": in_lists[0], "seed": int(d.get("seed", 7)), "checks": checks})
    for x in cfg.get("extra", []) or []:
        # an extra may play a card's mode for one Atlas circle (`node`, e.g. an ability `A:<Vessel>/<Element>` whose
        # vessel has no game of that element): the circle plays this scene instead of its vessel's games
        el = x.get("element")
        checks = (list(d.get("checks", [])) + list((cfg.get("element_checks", {}) or {}).get(el, [])) +
                  list((cfg.get("mode_checks", {}) or {}).get(x.get("mode"), []))) if x.get("node") else []
        out.append({"id": x["id"], "name": x.get("name", x["id"]), "mode": x.get("mode", ""), "game": x.get("game"),
                    "card": None, "scene": x.get("scene", "Menu_Main"), "intensity": int(x.get("intensity", 0)),
                    "players": int(x.get("players", 0)), "element": el, "list": None, "node": x.get("node"),
                    "seed": int(d.get("seed", 7)), "checks": checks + list(x.get("checks", []))})
    for s in out:
        s["link"] = link(s)
    return out


def link(s):
    if not s.get("mode"):
        return None
    q = [f"i={s['intensity']}"] if s.get("intensity") else []
    q += [f"p={s['players']}"] if s.get("players") else []
    q += [f"seed={s['seed']}", f"scene={s['id']}"]
    return f"amoebius://play/{s['mode']}?" + "&".join(q)


def find(cat, ids):
    by = {s["id"]: s for s in cat}
    miss = [i for i in ids if i not in by]
    if miss:
        sys.exit(f"no scene {', '.join(miss)} (list them: amoebius_scenes.py list)")
    return [by[i] for i in ids]


def changed_scenes(cat, base, cap):
    """Scenes a branch's diff touches: a card, its scene file, or a mode's controller named in a changed path."""
    files = subprocess.run(["git", "diff", "--name-only", f"{base}...HEAD"], cwd=REPO, capture_output=True, text=True).stdout.split()
    hits = []
    for s in cat:
        if not s.get("mode"):
            continue
        names = [s["mode"], s["scene"] or "~", (s["card"] or "~")]
        if any(any(n and n in f for n in names) for f in files) and s["id"] not in [h["id"] for h in hits]:
            hits.append(s)
    # one intensity per mode is enough for a smoke render; the lowest the card offers
    seen, out = set(), []
    for s in hits:
        if s["mode"] not in seen:
            seen.add(s["mode"])
            out.append(s)
    if not out and any(f.startswith(("Assets/_Scripts/", "Port/src/")) for f in files):
        out = [s for s in cat if s["id"] in ("SkimRace/I2",)][:1]   # code changed, no mode named: one reference scene
    return out[:cap]


# ------------------------------------------------------------------------------------------------ rendering in Amoebius
sys.path.insert(0, HERE)


ATLAS_SCENES = os.path.join(REPO, "Docs", "LoopAtlas", "previews-out", "amoebius")


def atlas_index(out_dir=ATLAS_SCENES):
    p = os.path.join(out_dir, "index.json")
    try:
        return json.load(open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def atlas_scenes(cat, missing, cap):
    """The scenes the Atlas plays: each card's gentlest intensity (playables.py scene_for) and every scene made for
    one circle (`node`); with `missing`, only those whose clip is not in the Atlas's index yet."""
    have, seen, out = atlas_index(), set(), []
    for s in cat:
        key = s.get("node") or s.get("mode")
        if not key or key in seen:
            continue
        seen.add(key)
        if missing and (have.get(s["id"]) or {}).get("clip"):
            continue
        out.append(s)
    return out[:cap]


def _ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def encode_clip(d, fps):
    """<d>/clip-frames/f%05d.png -> <d>/clip.mp4 and poster.jpg; returns the clip's file name or None."""
    ff = _ffmpeg()
    if not ff:
        return None
    src = os.path.join(d, "clip-frames", "f%05d.png")
    out = os.path.join(d, "clip.mp4")
    r = subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", f"{fps:.3f}", "-i", src, "-vf",
                        "scale=960:-2:flags=lanczos", "-r", "15", "-c:v", "libx264", "-crf", "30", "-preset", "slow",
                        "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", out], capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(out):
        print(f"  ffmpeg: {r.stderr.strip()[:300]}", flush=True)
        return None
    frames = sorted(f for f in os.listdir(os.path.join(d, "clip-frames")) if f.endswith(".png"))
    poster = frames[len(frames) // 3] if frames else "f00000.png"  # past the mode's intro card
    subprocess.run([ff, "-y", "-loglevel", "error", "-i", os.path.join(d, "clip-frames", poster), "-vf",
                    "scale=640:-2", "-q:v", "4", os.path.join(d, "poster.jpg")], capture_output=True)
    for i, q in enumerate((0.2, 0.5, 0.8)):  # stills of the play itself, for the gallery
        if frames:
            subprocess.run([ff, "-y", "-loglevel", "error", "-i", os.path.join(d, "clip-frames", frames[int(len(frames) * q)]),
                            "-vf", "scale=960:-2", "-q:v", "4", os.path.join(d, f"still-{i}.jpg")], capture_output=True)
    shutil.rmtree(os.path.join(d, "clip-frames"), ignore_errors=True)
    return "clip.mp4"


def publish(out_dir, results):
    """Adds the scenes rendered into the Atlas's folder to its index.json (paths relative to previews-out/)."""
    idx = atlas_index(out_dir)
    for r in results:
        if not r.get("reached"):  # a scene that ran is worth showing; its errors stay in scene.json's verdict
            continue
        rel = "amoebius/" + r["id"].replace("/", "_")
        stills = sorted(f for f in os.listdir(os.path.join(out_dir, r["id"].replace("/", "_"))) if f.startswith("still-"))
        e = {"shots": [f"{rel}/{f}" for f in (stills if r.get("clip") and stills else r["shots"])], "build": r["build"], "at": r["at"]}
        if r.get("clip"):
            e["clip"] = f"{rel}/{r['clip']}"
            e["poster"] = f"{rel}/poster.jpg"
        idx[r["id"]] = e
    json.dump(idx, open(os.path.join(out_dir, "index.json"), "w", encoding="utf-8"), indent=1, sort_keys=True)
    return idx


def render(scenes, out_dir, build=True, config="Release", port=47950, size="1280x720", clip=0):
    from amoebius_markers_run import Player, first_run_prompts
    exe = os.path.join(PLAYER, "bin", config, "net10.0", "CosmicShore" + (".exe" if os.name == "nt" else ""))
    if build or not os.path.exists(exe):
        subprocess.run(["dotnet", "build", PLAYER, "-c", config, "-v", "q", "-nologo"], check=True)
    sha = subprocess.run(["git", "rev-parse", "--short=9", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    os.makedirs(out_dir, exist_ok=True)
    results = []
    for n, s in enumerate(scenes):
        d = os.path.join(out_dir, s["id"].replace("/", "_"))
        os.makedirs(d, exist_ok=True)
        # for the Atlas the folder holds only what it publishes; the log and the verdict sit beside it
        logd = os.path.join(out_dir + "-logs", s["id"].replace("/", "_")) if out_dir == ATLAS_SCENES else d
        os.makedirs(logd, exist_ok=True)
        env = dict(os.environ, COSMIC_SHORE_PROFILE="scenes", COSMIC_SHORE_NET="off", COSMIC_SHORE_AUDIO="off")
        cmd = [exe, "--seed", str(s["seed"]), "--control-port", str(port + n), "--size", size]
        if not os.environ.get("DISPLAY") and shutil.which("xvfb-run"):
            cmd = ["xvfb-run", "-a", "-s", "-screen 0 1920x1080x24"] + cmd
        log = open(os.path.join(logd, "player.log"), "w")
        proc = subprocess.Popen(cmd, env=env, stdout=log, stderr=subprocess.STDOUT)
        p, res = Player(port + n), {"id": s["id"], "mode": s["mode"], "intensity": s["intensity"], "build": sha,
                                     "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "shots": [], "reached": False}
        t0 = time.time()
        try:
            p.wait_scene({"Authentication", "Menu_Main"}, 600)
            first_run_prompts(p)
            p.wait_scene({"Menu_Main"}, 600)
            p.wait(60)
            if s["mode"]:
                p.do(f"arcade {s['mode']}")
                p.wait(30)
                if s["intensity"]:
                    p.do(f"arcade intensity {s['intensity']}")
                if s["players"]:
                    p.do(f"arcade players {s['players']}")
                p.wait(10)
                p.do("arcade start")
                p.wait_scene({s["scene"] or f"Minigame{s['mode']}"}, 900)
                p.wait(90)
                p.do("arcade ready")
            res["reached"] = True
            shots = int(os.environ.get("AMOEBIUS_SCENE_SHOTS", 4))
            frames = int(os.environ.get("AMOEBIUS_SCENE_FRAMES", 480))
            for k in range(shots):
                p.wait(max(1, frames // shots))
                f = os.path.join(d, f"shot-{k}.png")
                p.cmd("screenshot", f)
                if os.path.exists(f):
                    res["shots"].append(os.path.basename(f))
            if clip:
                # past the mode's intro cinematic (the HUD's own skip button, MiniGameHUD), then the player's own
                # vessel flies itself, so the clip shows it using its abilities
                for _ in range(4):
                    if p.click("SkipCinematicButton"):
                        break
                    p.wait(30)
                p.wait(60)
                p.do("arcade autopilot")
                every = int(os.environ.get("AMOEBIUS_CLIP_EVERY", 4))
                fd = os.path.join(d, "clip-frames")
                os.makedirs(fd, exist_ok=True)
                t0g = p.cmd("state").get("time")
                n = 0
                for n in range(int(clip * 60 / every) * 3):  # until SECONDS of game have passed (a picture costs frames)
                    p.wait(every)
                    p.cmd("screenshot", os.path.join(fd, f"f{n:05d}.png"))
                    if n % 10 == 9 and isinstance(t0g, (int, float)) and (p.cmd("state").get("time") or 0) - t0g >= clip:
                        break
                t1g = p.cmd("state").get("time")
                # a screenshot costs the loop frames of its own: play the clip at game speed, timed by the game's clock
                ok = isinstance(t0g, (int, float)) and isinstance(t1g, (int, float)) and t1g > t0g
                game_s = (t1g - t0g) if ok else (n + 1) * (every + 2.9) / 60
                name = encode_clip(d, (n + 1) / game_s)
                if name:
                    res["clip"], res["clip_seconds"] = name, round(game_s, 1)
                else:
                    res["errors"] = res.get("errors", []) + ["clip: no ffmpeg (on PATH, or pip install imageio-ffmpeg); the frames are in clip-frames/"]
            logs = p.cmd("logs", "400").get("output", "")
            res["errors"] = sorted({l.strip()[:300] for l in logs.splitlines()
                                    if re.search(r"\b(Exception|\[error\]|ERROR)\b", l)})[:30]
        except (SystemExit, Exception) as e:
            res["errors"] = res.get("errors", []) + [f"run: {e}"[:300]]
        finally:
            try:
                p.cmd("quit", timeout=10)
            except Exception:
                pass
            try:
                proc.wait(30)
            except subprocess.TimeoutExpired:
                proc.kill()
        res["seconds"] = round(time.time() - t0)
        res["verdict"] = "pass" if res["reached"] and not res["errors"] else "fail"
        json.dump(res, open(os.path.join(logd, "scene.json"), "w"), indent=2)
        print(f"{s['id']}: {res['verdict']} ({len(res['shots'])} stills{', a ' + str(res['clip_seconds']) + ' s clip' if res.get('clip') else ''}, {len(res['errors'])} errors, {res['seconds']} s)", flush=True)
        results.append(res)
    json.dump({"build": sha, "scenes": results}, open(os.path.join(out_dir + "-logs" if out_dir == ATLAS_SCENES else out_dir, "run.json"), "w"), indent=2)
    return results


def summary(out_dir):
    run = json.load(open(os.path.join(out_dir, "run.json")))
    cat = {s["id"]: s for s in catalogue()}
    lines = [f"### Amoebius test scenes on `{run['build']}`", "",
             "Stills are in the run's `amoebius-scenes` artifact. A pass means the scene loaded and ran without throwing; "
             "fly it from the link and sign it off on the Froglet Atlas (Tests view) for the feel.", "",
             "| Scene | Verdict | Stills | Errors | Fly it |", "|---|---|---|---|---|"]
    for r in run["scenes"]:
        s = cat.get(r["id"], {})
        lines.append(f"| {s.get('name', r['id'])} | {'✅ pass' if r['verdict'] == 'pass' else '❌ fail'} | {len(r['shots'])} | "
                     f"{len(r.get('errors', []))} | `{s.get('link') or '-'}` |")
    for r in run["scenes"]:
        if r.get("errors"):
            lines += ["", f"**{r['id']}**", "```", *r["errors"][:10], "```"]
    return "\n".join(lines)


def check():
    cat = catalogue()
    bad = [s["id"] for s in cat if s["mode"] and s["scene"] and not os.path.exists(os.path.join(REPO, "Assets/_Scenes", s["scene"] + ".unity"))
           and not any(f == s["scene"] + ".unity" for _, _, fs in os.walk(os.path.join(REPO, "Assets/_Scenes")) for f in fs)]
    ids = [s["id"] for s in cat]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    print(f"{len(cat)} test scenes over {len({s['mode'] for s in cat if s['mode']})} modes")
    for i in bad:
        print(f"  no scene file for {i}")
    for i in dup:
        print(f"  duplicate id {i}")
    return 1 if dup else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("list"); a.add_argument("--json", action="store_true")
    a = sub.add_parser("link"); a.add_argument("id")
    a = sub.add_parser("render"); a.add_argument("ids", nargs="*"); a.add_argument("--out", default="out/scenes")
    a.add_argument("--changed", metavar="BASE"); a.add_argument("--max", type=int, default=4)
    a.add_argument("--no-build", action="store_true"); a.add_argument("--config", default="Release")
    a.add_argument("--clip", type=float, default=0, metavar="SECONDS", help="also film SECONDS of the vessel on autopilot")
    a.add_argument("--atlas", action="store_true", help="write into the Atlas's previews-out/scenes and its index")
    a.add_argument("--missing", action="store_true", help="with --atlas: only scenes the Atlas has no clip for")
    a = sub.add_parser("summary"); a.add_argument("out")
    sub.add_parser("check")
    a = ap.parse_args()
    if a.cmd == "list":
        cat = catalogue()
        if a.json:
            print(json.dumps(cat, indent=1))
        else:
            for s in cat:
                print(f"{s['id']:<28} {s['name'][:40]:<40} {s['link'] or ''}")
    elif a.cmd == "link":
        print(find(catalogue(), [a.id])[0]["link"] or "(no link: this scene has no arcade mode)")
    elif a.cmd == "render":
        cat = catalogue()
        scenes = (find(cat, a.ids) if a.ids else changed_scenes(cat, a.changed, a.max) if a.changed
                  else atlas_scenes(cat, a.missing, a.max) if a.atlas else find(cat, ["SkimRace/I2"]))
        if not scenes:
            print("no scene to render" + (" (the Atlas has every clip)" if a.atlas else " for this change"))
            return 0
        out = ATLAS_SCENES if a.atlas else a.out
        clip = a.clip or (12 if a.atlas else 0)
        res = render(scenes, out, build=not a.no_build, config=a.config, clip=clip)
        if a.atlas:
            idx = publish(out, res)
            print(f"the Atlas's scenes: {sum(1 for e in idx.values() if e.get('clip'))} with a clip ({out}/index.json)")
        return 1 if any(r["verdict"] != "pass" for r in res) else 0
    elif a.cmd == "summary":
        print(summary(a.out))
    elif a.cmd == "check":
        return check()
    return 0


if __name__ == "__main__":
    sys.exit(main())
