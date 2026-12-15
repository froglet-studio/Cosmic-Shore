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
        out.append({"id": x["id"], "name": x.get("name", x["id"]), "mode": x.get("mode", ""), "game": None, "card": None,
                    "scene": x.get("scene", "Menu_Main"), "intensity": 0, "players": 0, "element": None, "list": None,
                    "seed": int(d.get("seed", 7)), "checks": list(x.get("checks", []))})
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


def render(scenes, out_dir, build=True, config="Release", port=47950, size="1280x720"):
    from amoebius_markers_run import Player, first_run_prompts
    exe = os.path.join(PLAYER, "bin", config, "net10.0", "CosmicShore")
    if build or not os.path.exists(exe):
        subprocess.run(["dotnet", "build", PLAYER, "-c", config, "-v", "q", "-nologo"], check=True)
    sha = subprocess.run(["git", "rev-parse", "--short=9", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    os.makedirs(out_dir, exist_ok=True)
    results = []
    for n, s in enumerate(scenes):
        d = os.path.join(out_dir, s["id"].replace("/", "_"))
        os.makedirs(d, exist_ok=True)
        env = dict(os.environ, COSMIC_SHORE_PROFILE="scenes", COSMIC_SHORE_NET="off", COSMIC_SHORE_AUDIO="off")
        cmd = [exe, "--seed", str(s["seed"]), "--control-port", str(port + n), "--size", size]
        if not os.environ.get("DISPLAY") and shutil.which("xvfb-run"):
            cmd = ["xvfb-run", "-a", "-s", "-screen 0 1920x1080x24"] + cmd
        log = open(os.path.join(d, "player.log"), "w")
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
        json.dump(res, open(os.path.join(d, "scene.json"), "w"), indent=2)
        print(f"{s['id']}: {res['verdict']} ({len(res['shots'])} stills, {len(res['errors'])} errors, {res['seconds']} s)", flush=True)
        results.append(res)
    json.dump({"build": sha, "scenes": results}, open(os.path.join(out_dir, "run.json"), "w"), indent=2)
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
        scenes = find(cat, a.ids) if a.ids else changed_scenes(cat, a.changed, a.max) if a.changed else find(cat, ["SkimRace/I2"])
        if not scenes:
            print("no scene to render for this change")
            return 0
        res = render(scenes, a.out, build=not a.no_build, config=a.config)
        return 1 if any(r["verdict"] != "pass" for r in res) else 0
    elif a.cmd == "summary":
        print(summary(a.out))
    elif a.cmd == "check":
        return check()
    return 0


if __name__ == "__main__":
    sys.exit(main())
