#!/usr/bin/env python3
"""The unattended phone bench (Docs/perf/PHONE_BENCH.md). Runs on the PC the phone is plugged into (Gbox).

The person plugs the reference phone (Galaxy Z Fold 8) in; nothing else. Order, per queue item:
  1. build   - a development APK of the item's branch (androidbuild.ps1), unless one exists
  2. sim     - the SAME job, step by step, in the Unity editor on this PC (PhoneBenchSimLauncher). Must pass first.
  3. device  - when a phone is attached: install, run each step unattended (PhoneBenchRunner), pull the results
  4. report  - the frame budget and every A/B in the batch, phone beside simulation, pass/fail against the budget
  5. ingest  - android_logs_report.py ingest carries captures, A/Bs and step results to bugledger-android/<user>

  python Tools/Perf/phone_bench/phone_bench.py watch            # the scheduled task: waits for the phone, runs the queue
  python Tools/Perf/phone_bench/phone_bench.py sim  --item ID   # simulation pass only
  python Tools/Perf/phone_bench/phone_bench.py device --item ID # hardware pass only (needs a sim pass unless --force)
  python Tools/Perf/phone_bench/phone_bench.py report DIR       # rebuild a report from pulled results
  python Tools/Perf/phone_bench/phone_bench.py status

Local state (which items passed which stage, where results are) lives in Logs/PhoneBench/state.json, never in git.
"""
import argparse, glob, json, os, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "Tools", "Perf"))
from android_logs_report import find_adb, PKG_DEFAULT  # noqa: E402
sys.path.insert(0, HERE)
from gbox_turn import turn, NightOver  # noqa: E402  the shared night on Gbox (C:\GboxNight\PROTOCOL.md)

TURN_OWNER = "phone-bench"

QUEUE = os.path.join(HERE, "queue.json")
LOGS = os.path.join(REPO, "Logs", "PhoneBench")
STATE = os.path.join(LOGS, "state.json")
JOB_ON_PHONE = "phone_bench_job.json"
DIAG_DIR = "CosmicShore Diagnostics"
REFERENCE_MODELS = ("SM-F97",)   # Galaxy Z Fold 8 model numbers start SM-F97x; any phone runs, the report names it
APK_DIR = os.environ.get("PHONE_BENCH_APK_DIR", os.path.join(os.path.expanduser("~"), "My Drive", "Cosmic Shore Builds"))
BUILD_WT = os.environ.get("PHONE_BENCH_WORKTREE", r"C:\CosmicShoreBuild\worktree")
UNITY = os.environ.get("PHONE_BENCH_UNITY")      # editor exe; found from ProjectVersion.txt when unset
USER = os.environ.get("PHONE_BENCH_USER", "gradi")


def log(msg):
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    try:  # the wrapper keeps only the tail of stdout; this file keeps the whole night
        os.makedirs(LOGS, exist_ok=True)
        with open(os.path.join(LOGS, "bench.log"), "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass


def tonight():
    """The bench night a stamp belongs to (the 2-8 AM window falls on one calendar date)."""
    return time.strftime("%Y%m%d")


def install(serial, apk, s, st):
    """Installs over the phone's copy; a refusal (a copy signed with another key) waits for a person's yes to
    uninstall, and is not retried the same night."""
    try:
        adb(serial, "install", "-r", apk, check=True, timeout=900)
        return True
    except RuntimeError as e:
        why = str(e)
        s.update(status="install refused" + (" (the phone's copy is signed with another key: uninstall needs a person's yes)"
                                             if "SIGNATURE" in why.upper() or "UPDATE_INCOMPATIBLE" in why.upper() else f": {why}"),
                 failedAt=time.strftime("%Y%m%d_%H%M%S"))
        save(STATE, st)
        log(f"  {s['status']}")
        return False


def load(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def save(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def state():
    return load(STATE, {"items": {}})


def item_state(st, item_id):
    return st["items"].setdefault(item_id, {})


def queue_items():
    return load(QUEUE, {"items": []})["items"]


# ── adb ─────────────────────────────────────────────────────────────────────────
def adb(serial, *args, check=False, timeout=600):
    cmd = [find_adb()] + (["-s", serial] if serial else []) + list(args)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if check and r.returncode != 0:
        raise RuntimeError(f"adb {' '.join(args)}: {r.stderr.strip() or r.stdout.strip()}")
    return r.stdout


def devices():
    out = []
    for line in adb(None, "devices", "-l").splitlines()[1:]:
        parts = line.split()
        if len(parts) >= 2 and parts[1] == "device":
            model = next((p.split(":", 1)[1] for p in parts if p.startswith("model:")), "?")
            out.append((parts[0], model))
    return out


def pick_device():
    devs = devices()
    ref = [d for d in devs if any(d[1].startswith(m.replace("-", "_")) or d[1].startswith(m) for m in REFERENCE_MODELS)]
    return (ref or devs or [None])[0]


def files_dir(pkg):
    return f"/sdcard/Android/data/{pkg}/files"


def wake(serial):
    adb(serial, "shell", "svc", "power", "stayon", "usb")
    adb(serial, "shell", "input", "keyevent", "KEYCODE_WAKEUP")
    adb(serial, "shell", "wm", "dismiss-keyguard")


def remote_exists(serial, path):
    return adb(serial, "shell", f'ls "{path}" 2>/dev/null').strip() != ""


def running(serial, pkg):
    return adb(serial, "shell", "pidof", pkg).strip() != ""


# ── one step on the phone ───────────────────────────────────────────────────────
def device_job(serial, pkg, job_path, outdir):
    job = load(job_path)
    os.makedirs(outdir, exist_ok=True)
    results = []
    for i, step in enumerate(job["steps"]):
        job["step"] = i
        tmp = os.path.join(outdir, f"job_step{i}.json")
        save(tmp, job)
        diag = f"{files_dir(pkg)}/{DIAG_DIR}"
        res_remote = f"{diag}/phone_bench_step{i}.json"
        adb(serial, "shell", "am", "force-stop", pkg)
        adb(serial, "shell", f'rm -f "{res_remote}"')
        adb(serial, "push", tmp, f"{files_dir(pkg)}/{JOB_ON_PHONE}", check=True)
        wake(serial)
        adb(serial, "shell", "monkey", "-p", pkg, "-c", "android.intent.category.LAUNCHER", "1")
        log(f"  step {i} {step.get('label')} launched")
        limit = time.time() + job.get("timeoutSeconds", 1500) + 300
        while time.time() < limit and not remote_exists(serial, res_remote):
            if not running(serial, pkg) and time.time() > limit - job.get("timeoutSeconds", 1500):
                break  # the app died before writing its result
            time.sleep(10)
        for _ in range(30):  # let it quit by itself
            if not running(serial, pkg):
                break
            time.sleep(2)
        local = os.path.join(outdir, f"phone_bench_step{i}.json")
        adb(serial, "pull", res_remote, local)
        res = load(local)
        if not res:
            res = {"step": i, "label": step.get("label"), "ok": False, "fault": "no result: the app crashed, hung or never started"}
            save(local, res)
        pulls = [res.get("capture")] + [p for ab in (res.get("ab") or []) if ab for p in (ab, ab[:-5] + ".txt")]
        for src in filter(None, pulls):
            src = src.replace("\\", "/")
            adb(serial, "pull", src, os.path.join(outdir, src.rsplit("/", 1)[-1]))
        log(f"  step {i}: {'ok' if res.get('ok') else 'FAILED ' + str(res.get('fault'))}")
        results.append(res)
    adb(serial, "shell", "am", "force-stop", pkg)
    return results


def device_bench(serial, pkg, outdir):
    """ProvenWinDeviceBench: it runs every spec pair itself and writes provenwin_report.json, then quits."""
    os.makedirs(outdir, exist_ok=True)
    remote = f"{files_dir(pkg)}/provenwin_report.json"
    adb(serial, "shell", f'rm -f "{remote}"')
    wake(serial)
    adb(serial, "shell", "monkey", "-p", pkg, "-c", "android.intent.category.LAUNCHER", "1")
    limit = time.time() + 3600
    while time.time() < limit and not remote_exists(serial, remote):
        time.sleep(15)
    adb(serial, "pull", remote, os.path.join(outdir, "provenwin_report.json"))
    adb(serial, "shell", "am", "force-stop", pkg)
    return load(os.path.join(outdir, "provenwin_report.json"))


# ── simulation (the editor on this PC) ──────────────────────────────────────────
def unity_exe(project):
    if UNITY:
        return UNITY
    ver = open(os.path.join(project, "ProjectSettings", "ProjectVersion.txt")).read().split("m_EditorVersion:")[1].split()[0]
    for root in (r"C:\Unity", r"C:\Program Files\Unity\Hub\Editor", r"D:\Unity"):
        exe = os.path.join(root, ver, "Editor", "Unity.exe")
        if os.path.exists(exe):
            return exe
    raise RuntimeError(f"no Unity {ver} found; set PHONE_BENCH_UNITY")


def step_minutes(step):
    """Expected wall time of one step in the editor: boot ~4 min, settle, capture, each A/B (2 arms x rounds, +17%)."""
    s = 240 + step.get("settleSeconds", 0) + step.get("captureSeconds", 0)
    s += sum(ab.get("seconds", 20) * ab.get("rounds", 6) * 2 * 1.17 for ab in step.get("ab") or [])
    return int(s // 60) + 1


def sim_job(job_path, project, outdir):
    job = load(job_path)
    os.makedirs(outdir, exist_ok=True)
    diag = os.path.join(os.path.expanduser("~"), "Documents", DIAG_DIR)
    # The first editor launch of a run imports and compiles before it can enter Play and has quit or hung there
    # (2 of 2 runs, 2026-12-10): open the project once, headless, before step 0.
    log("  sim warm-up (import + compile)")
    with turn(TURN_OWNER, 20, "sim warm-up"):  # one unit of the shared night (gbox_turn.py)
        subprocess.run([unity_exe(project), "-batchmode", "-quit", "-projectPath", project, "-buildTarget", "Android",
                        "-logFile", os.path.join(outdir, "sim_warmup.log")], timeout=3 * 3600)
    results = []
    for i, step in enumerate(job["steps"]):
        job["step"] = i
        tmp = os.path.join(outdir, f"job_step{i}.json")
        save(tmp, job)
        res_path = os.path.join(diag, f"phone_bench_step{i}.json")
        if os.path.exists(res_path):
            os.remove(res_path)
        log(f"  sim step {i} {step.get('label')}")
        est = step_minutes(step)
        # A launch that hangs (2026-12-10: at licensing, before any scene) is cut off at twice the step's expected
        # length, not the job's 40-minute ceiling: the night is shared with the video job.
        hang_s = min(job.get("timeoutSeconds", 1500) + 900, max(2 * est, 25) * 60)
        for attempt in range(2):  # one retry: a launch that never entered Play leaves no result
            with turn(TURN_OWNER, hang_s // 60 + 5, f"sim step {i} {step.get('label')} try {attempt}"):
                proc = subprocess.Popen([unity_exe(project), "-projectPath", project, "-buildTarget", "Android",
                                         "-executeMethod", "CosmicShore.Editor.PhoneBenchSimLauncher.Run",
                                         "-phoneBenchJob", tmp, "-logFile", os.path.join(outdir, f"sim_step{i}_try{attempt}.log")])
                try:
                    proc.wait(timeout=hang_s)
                except subprocess.TimeoutExpired:
                    log(f"  sim step {i} try {attempt}: editor timed out")
                    # Only the editor this run started (and its import workers): never /IM Unity.exe, which also kills
                    # a person's own editor open on another checkout of the same machine.
                    subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)
                    proc.wait()
                if os.path.exists(res_path):
                    break
        res = load(res_path) or {"step": i, "label": step.get("label"), "ok": False, "fault": "no result from the editor run (see sim log)"}
        save(os.path.join(outdir, f"phone_bench_step{i}.json"), res)
        for src in [res.get("capture")] + list(res.get("ab") or []):
            if src and os.path.exists(src):
                shutil.copy2(src, outdir)
                if src.endswith(".json") and os.path.exists(src[:-5] + ".txt"):
                    shutil.copy2(src[:-5] + ".txt", outdir)
        log(f"  sim step {i}: {'ok' if res.get('ok') else 'FAILED ' + str(res.get('fault'))}")
        results.append(res)
    return results


# ── the report: frame budget + every A/B in the batch ───────────────────────────
def arm_level(ab, arm):
    """One arm's own level over its recordings (a delta alone cannot say what a setting costs): its GPU and CPU ms,
    and what its command answered (gfxbench names the screen, render scale and AA there)."""
    recs = [r for r in ab.get("recordings") or [] if r.get("arm") == arm]
    mean = lambda k: sum(r.get(k) or 0 for r in recs) / len(recs) if recs else None
    return {"command": ab.get("commandA" if arm == "A" else "commandB"), "gpuMs": mean("avgGpuMs"),
            "cpuBusyMs": mean("avgBusyCpuMs"), "answer": recs[0].get("commandResult") if recs else None}


def summarize(outdir, budget):
    rows, abs_ = [], []
    for res_path in sorted(glob.glob(os.path.join(outdir, "phone_bench_step*.json"))):
        res = load(res_path) or {}
        cap = load(os.path.join(outdir, os.path.basename(res.get("capture") or "")), {}) if res.get("capture") else {}
        d = (cap or {}).get("diag") or {}
        markers = sorted([m for m in d.get("markers", []) if m.get("found") and m.get("name") != "PlayerLoop"],
                         key=lambda m: -(m.get("avgMs") or 0))[:6]
        p95 = d.get("p95FrameMs")
        passed = bool(res.get("ok")) and p95 is not None and p95 <= budget.get("p95FrameMs", 1e9)
        rows.append({"step": res.get("step"), "label": res.get("label"), "ok": res.get("ok"), "fault": res.get("fault"),
                     "device": res.get("device"), "gpu": res.get("gpu"), "api": res.get("graphicsApi"),
                     "screen": f"{res.get('screenW')}x{res.get('screenH')}",
                     "fps": d.get("avgFps"), "p95Ms": p95, "cpuBusyMs": d.get("avgCpuBusyMs"), "gpuMs": d.get("avgGpuMs"),
                     "bound": d.get("boundVerdict"), "draws": d.get("avgDraws"), "setPass": d.get("avgSetPass"),
                     "tris": d.get("tris"), "top": [(m["name"], round(m.get("avgMs") or 0, 3)) for m in markers],
                     "pass": passed})
        for ab_path in res.get("ab") or []:
            r = load(os.path.join(outdir, os.path.basename(ab_path or ""))) if ab_path else None
            if r:
                abs_.append({"label": res.get("label"), "a": r.get("commandA"), "b": r.get("commandB"),
                             "gpuDelta": r.get("gpuDelta"), "gpuSE": r.get("gpuStdErr"),
                             "cpuBusyDelta": r.get("cpuBusyDelta"), "cpuSE": r.get("cpuBusyStdErr"),
                             "frameDelta": r.get("frameDelta"), "frameSE": r.get("frameStdErr"),
                             "completed": r.get("completed"), "summary": r.get("summary"),
                             "arms": [arm_level(r, "A"), arm_level(r, "B")]})
    return {"steps": rows, "ab": abs_, "allOk": all(r["ok"] for r in rows) and bool(rows),
            "budgetPass": all(r["pass"] for r in rows) and bool(rows)}


def fmt(v, n=2):
    return "-" if v is None else (f"{v:.{n}f}" if isinstance(v, float) else str(v))


def write_report(item_id, sim_dir, dev_dir, budget):
    sim = summarize(sim_dir, budget) if sim_dir and os.path.isdir(sim_dir) else None
    dev = summarize(dev_dir, budget) if dev_dir and os.path.isdir(dev_dir) else None
    lines = [f"# Phone bench: {item_id}", "",
             f"Budget: p95 frame <= {budget.get('p95FrameMs')} ms (target {budget.get('targetFps')} fps).", ""]
    for name, s in (("Simulation (editor on the PC)", sim), ("Hardware (phone)", dev)):
        if not s:
            continue
        dev0 = next((r for r in s["steps"] if r.get("device")), {})
        lines += [f"## {name}: {'PASS' if s['budgetPass'] else ('RAN, over budget' if s['allOk'] else 'FAILED')}",
                  f"{dev0.get('device')} · {dev0.get('gpu')} · {dev0.get('api')} · {dev0.get('screen')}", "",
                  "| step | ok | fps | p95 ms | CPU busy ms | GPU ms | bound | draws | SetPass | tris | top markers (ms) |",
                  "|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in s["steps"]:
            top = ", ".join(f"{n} {v}" for n, v in r["top"][:4])
            ok = "yes" if r["ok"] else f"NO: {r['fault']}"
            lines.append(f"| {r['label']} | {ok} | {fmt(r['fps'],1)} | {fmt(r['p95Ms'])} | {fmt(r['cpuBusyMs'])} | "
                         f"{fmt(r['gpuMs'])} | {r['bound'] or '-'} | {fmt(r['draws'],0)} | {fmt(r['setPass'],0)} | {fmt(r['tris'])} | {top} |")
        if s["ab"]:
            lines += ["", "| A/B in the batch (B - A) | GPU ms | CPU busy ms | frame ms | verdict |", "|---|---|---|---|---|"]
            for a in s["ab"]:
                lines.append(f"| {a['label']}: {a['a']} -> {a['b']} | {fmt(a['gpuDelta'],3)} ± {fmt(a['gpuSE'],3)} | "
                             f"{fmt(a['cpuBusyDelta'],3)} ± {fmt(a['cpuSE'],3)} | {fmt(a['frameDelta'],3)} ± {fmt(a['frameSE'],3)} | "
                             f"{a['summary'] or ('incomplete' if not a['completed'] else '')} |")
            lines += ["", "| each arm by itself | GPU ms | CPU busy ms | drawn with |", "|---|---|---|---|"]
            for arm in (arm for a in s["ab"] for arm in a["arms"]):
                lines.append(f"| {arm['command']} | {fmt(arm['gpuMs'])} | {fmt(arm['cpuBusyMs'])} | {arm['answer'] or '-'} |")
        lines.append("")
    path = os.path.join(LOGS, item_id, "REPORT.md")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    save(os.path.join(LOGS, item_id, "report.json"), {"sim": sim, "device": dev, "budget": budget})
    return path, sim, dev


# ── the queue ───────────────────────────────────────────────────────────────────
def find_apk(item):
    pattern = os.path.join(APK_DIR, f"CosmicShore-{item['branch'].replace('/', '-')}-*-dev.apk")
    apks = sorted(glob.glob(pattern), key=os.path.getmtime)
    return apks[-1] if apks else None


def clear_stale_git_lock(wt):
    """A build stopped mid-stash leaves index.lock behind and every later checkout fails (night 2, 2026-12-12).
    Moves it aside only when no git process is running."""
    try:
        gitdir = subprocess.run(["git", "-C", wt, "rev-parse", "--git-dir"], capture_output=True, text=True).stdout.strip()
    except OSError:
        return
    lock = os.path.join(wt, gitdir, "index.lock") if gitdir and not os.path.isabs(gitdir) else os.path.join(gitdir or "", "index.lock")
    if not os.path.exists(lock):
        return
    running = subprocess.run(["tasklist", "/FI", "IMAGENAME eq git.exe"], capture_output=True, text=True).stdout
    if "git.exe" in running.lower():
        log(f"  {lock} exists and git is running: leaving it")
        return
    moved = lock + time.strftime(".stale_%Y%m%d_%H%M%S")
    os.replace(lock, moved)
    log(f"  moved a stale git lock aside: {moved}")


BUILD_OUT = os.environ.get("PHONE_BENCH_OUT", r"C:\CosmicShoreBuild\out")


def drop_symbol_backups():
    """Unity writes a ~1.6 GB IL2CPP symbols backup beside every APK; bench dev builds never need it, and 14 of them
    filled C: on night 3 (Garrett OK'd deleting them, 2026-12-13)."""
    for d in glob.glob(os.path.join(BUILD_OUT, "*_BackUpThisFolder_ButDontShipItWithYourGame")):
        if os.path.isdir(d):
            shutil.rmtree(d, ignore_errors=True)
            log(f"  deleted symbols backup {os.path.basename(d)}")


def build(item):
    ps = os.path.join(REPO, ".claude", "skills", "androidbuild", "androidbuild.ps1")
    log(f"build {item['id']}: {item['branch']}")
    clear_stale_git_lock(BUILD_WT)
    with turn(TURN_OWNER, 90, f"APK build {item['branch']}"):  # ~45-50 min on Gbox
        r = subprocess.run(["powershell", "-ExecutionPolicy", "Bypass", "-File", ps, "-Branch", item["branch"]],
                           capture_output=True, text=True, timeout=3 * 3600)
    drop_symbol_backups()
    last = (r.stdout.strip().splitlines() or ["FAIL no output"])[-1]
    log(f"  {last}")
    return find_apk(item) if last.startswith("RESULT") else None


def run_item(item, serial, force=False):
    st = state()
    s = item_state(st, item["id"])
    stamp = time.strftime("%Y%m%d_%H%M%S")
    if item["kind"] == "build":
        apk = item.get("apk") or find_apk(item) or build(item)
        if not apk:  # a failed build waits for the next night instead of retrying every 30 s
            s.update(status="build failed", failedAt=stamp); save(STATE, st); return
        job = os.path.join(REPO, item["job"])
        budget = load(job).get("budget", {})
        if not s.get("simPass") or force:
            sim_dir = os.path.join(LOGS, item["id"], f"sim_{stamp}")
            sim_job(job, BUILD_WT, sim_dir)
            ok = summarize(sim_dir, budget)["allOk"]
            s.update(simDir=sim_dir, simPass=ok, simAt=stamp)
            save(STATE, st)
            if not ok:
                s["status"] = "simulation failed: not sent to the phone"
                write_report(item["id"], sim_dir, None, budget); save(STATE, st); return
            s["report"] = write_report(item["id"], sim_dir, None, budget)[0]  # the report shows tonight's sim, not an old one
        if not serial:
            s["status"] = "simulation passed: waiting for the phone"; save(STATE, st); return
        if not install(serial, apk, s, st):
            return
        dev_dir = os.path.join(LOGS, item["id"], f"device_{stamp}")
        device_job(serial, PKG_DEFAULT, job, dev_dir)
        path, _, dev = write_report(item["id"], s["simDir"], dev_dir, budget)
        s.update(deviceDir=dev_dir, report=path, status="hardware " + ("PASS" if dev["budgetPass"] else "ran, see report"))
    elif item["kind"] == "device-bench":
        if not serial:
            s["status"] = "waiting for the phone"; save(STATE, st); return
        apk = item.get("apk") or s.get("apk")
        if not apk:
            apk = os.path.join(LOGS, item["id"], "provenwin_bench.apk")
            specs = ";".join(os.path.join(REPO, p) for p in item["specs"])
            with turn(TURN_OWNER, 90, "shader A/B APK build"):
                subprocess.run([unity_exe(BUILD_WT), "-batchmode", "-quit", "-projectPath", BUILD_WT, "-buildTarget", "Android",
                                "-executeMethod", "CosmicShore.Editor.ProvenWin.ProvenWinDeviceBenchBuilder.Build",
                                "-abSpec", specs, "-apk", apk, "-logFile", os.path.join(LOGS, item["id"], "device_build.log")],
                               timeout=3 * 3600)
            if not os.path.exists(apk):
                s.update(status="device bench build failed", failedAt=stamp); save(STATE, st); return
            s["apk"] = apk
        if not install(serial, apk, s, st):
            return
        pkg = item.get("package") or PKG_DEFAULT
        rep = device_bench(serial, pkg, os.path.join(LOGS, item["id"], f"device_{stamp}"))
        s.update(status="hardware ran" if rep else "no report from the phone", deviceAt=stamp)
    save(STATE, st)
    subprocess.run([sys.executable, os.path.join(REPO, "Tools", "Perf", "android_logs_report.py"), "ingest", "--user", USER]
                   + (["--serial", serial] if serial else []))


def pending(st):
    """Queued items not yet run on the phone, minus any that failed a build or an install tonight (next night)."""
    return [i for i in queue_items() if i.get("status") == "queued" and not item_state(st, i["id"]).get("deviceDir")
            and not item_state(st, i["id"]).get("deviceAt")
            and item_state(st, i["id"]).get("failedAt", "")[:8] != tonight()]


def cmd_watch(args):
    log("watching for the phone (Ctrl+C to stop)")
    try:
        _watch(args)
    except NightOver as e:  # the shared night window (gbox_turn.py) is over or too short for the next unit
        log(f"stopping: {e}; what did not finish runs again next night")


def _sim_due(s):
    """A sim that never ran, or one that failed on an earlier night (a flaky launch gets a fresh try each night)."""
    return not s.get("simPass") and (not s.get("simAt") or s["simAt"][:8] != tonight())


def _watch(args):
    while True:
        st = state()
        todo = pending(st)
        # Simulation needs no phone: do it as soon as an item is queued, so the phone's time is spent only on passes.
        for item in todo:
            if item["kind"] == "build" and _sim_due(item_state(st, item["id"])):
                run_item(item, None, force=True)
        dev = pick_device()
        if dev and todo:
            log(f"phone attached: {dev[1]} ({dev[0]})")
            for item in pending(state()):
                if item["kind"] == "build" and not item_state(state(), item["id"]).get("simPass"):
                    continue
                run_item(item, dev[0])
        if args.once:
            return
        time.sleep(30)


def cmd_sim(args):
    item = next(i for i in queue_items() if i["id"] == args.item)
    run_item(item, None, force=True)


def cmd_device(args):
    item = next(i for i in queue_items() if i["id"] == args.item)
    st = state()
    if item["kind"] == "build" and not item_state(st, item["id"]).get("simPass") and not args.force:
        sys.exit(f"{item['id']}: the simulation has not passed; run 'sim' first or pass --force")
    dev = pick_device()
    if not dev:
        sys.exit("no phone attached")
    run_item(item, dev[0])


def cmd_report(args):
    print(write_report(os.path.basename(os.path.normpath(args.dir)), None, args.dir, {"p95FrameMs": 20.0, "targetFps": 60})[0])


def cmd_status(_):
    st = state()
    for i in queue_items():
        s = item_state(st, i["id"])
        print(f"{i['id']:32} {i['kind']:12} {s.get('status', i.get('status'))}  {s.get('report', '')}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("watch"); w.add_argument("--once", action="store_true"); w.set_defaults(f=cmd_watch)
    s = sub.add_parser("sim"); s.add_argument("--item", required=True); s.set_defaults(f=cmd_sim)
    d = sub.add_parser("device"); d.add_argument("--item", required=True); d.add_argument("--force", action="store_true"); d.set_defaults(f=cmd_device)
    r = sub.add_parser("report"); r.add_argument("dir"); r.set_defaults(f=cmd_report)
    sub.add_parser("status").set_defaults(f=cmd_status)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
