"""Gbox night turn-taking: the phone bench and the video production job share Gbox from 02:00 to 08:00.

Garrett, 2026-12-11: automated work uses his PC only at night, 02:00-08:00, and the bench and the video project share
that window. Video work beside a benchmark ruins the numbers, so the two take TURNS, one unit of work at a time; while
one holds the PC, the other's cloud session analyses its last results. Protocol: C:\\GboxNight\\PROTOCOL.md (the
same text is in Docs/perf/PHONE_BENCH.md section 6).

    with turn("phone-bench", minutes=20, what="sim step 2 S5"):
        ...one unit of PC-heavy work...

turn() waits for the lock, holds it for the unit, releases it, and if another job is waiting, gives it the next turn.
It raises NightOver when the unit could not finish inside the window. PHONE_BENCH_NO_TURN=1 skips all of this (a
person running the bench by hand in the daytime).
"""
import contextlib, datetime as dt, glob, json, os, subprocess, time

ROOT = os.environ.get("GBOX_NIGHT_DIR", r"C:\GboxNight")
LOCK = os.path.join(ROOT, "turn.lock")
WAITING = os.path.join(ROOT, "waiting")
WINDOW = (2, 8)                 # local hours [start, end)
STALE_GRACE_MIN = 15            # a lock is stale once its pid is dead or expected_end + 15 min has passed
HANDOFF_WAIT_S = 600            # after releasing, wait up to 10 min for a waiting job to take its turn
# Until the video job takes the lock itself, the bench also yields to its processes (read 2026-12-11 on Gbox: it runs
# Unity on worktrees under D:\FlywheelGbox*, D:\ReelNight, D:\StoryWork and encodes with ffmpeg).
VIDEO_MARKERS = ("\\flywheelgbox", "/flywheelgbox", "\\reelnight", "/reelnight", "\\storywork", "/storywork")
VIDEO_EXES = ("ffmpeg.exe", "obs64.exe")


class NightOver(Exception):
    """The unit would run past the end of the night window (or the window is closed)."""


def _log(msg):
    print(time.strftime("%H:%M:%S"), "[turn]", msg, flush=True)


def _now():
    return dt.datetime.now()


def _window_end(now):
    return now.replace(hour=WINDOW[1], minute=0, second=0, microsecond=0)


def check_window(minutes):
    now = _now()
    if not (WINDOW[0] <= now.hour < WINDOW[1]):
        raise NightOver(f"outside the night window {WINDOW[0]:02}:00-{WINDOW[1]:02}:00")
    if now + dt.timedelta(minutes=minutes) > _window_end(now):
        raise NightOver(f"a {minutes}-minute unit cannot finish before {WINDOW[1]:02}:00")


def _pid_alive(pid):
    if not pid:
        return False
    r = subprocess.run(["tasklist", "/FI", f"PID eq {int(pid)}", "/NH"], capture_output=True, text=True)
    return str(int(pid)) in r.stdout


def _read():
    try:
        with open(LOCK, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _stale(lock):
    try:
        end = dt.datetime.fromisoformat(lock["expected_end"])
    except (KeyError, TypeError, ValueError):
        return True
    return not _pid_alive(lock.get("pid")) or _now() > end + dt.timedelta(minutes=STALE_GRACE_MIN)


def video_busy():
    """The video job's own processes, for as long as it does not take the lock itself."""
    try:
        out = subprocess.run(["wmic", "process", "get", "Name,CommandLine", "/format:list"],
                             capture_output=True, text=True, timeout=60).stdout.lower()
    except (OSError, subprocess.SubprocessError):
        return None
    for block in out.split("\n\n"):
        if "unity.exe" in block and any(m in block for m in VIDEO_MARKERS):
            return "video Unity"
        if any(f"name={x}" in block for x in VIDEO_EXES):
            return "video encoder"
    return None


def _others_waiting(owner):
    return [os.path.basename(p) for p in glob.glob(os.path.join(WAITING, "*")) if os.path.basename(p) != owner]


def _try_take(owner, minutes, what):
    os.makedirs(ROOT, exist_ok=True)
    held = _read()
    if held:
        if not _stale(held):
            return held.get("owner", "unknown")
        _log(f"removing a stale lock ({held.get('owner')}, pid {held.get('pid')}, expected end {held.get('expected_end')})")
        with contextlib.suppress(OSError):
            os.remove(LOCK)
    now = _now()
    body = {"owner": owner, "pid": os.getpid(), "started": now.isoformat(timespec="seconds"),
            "expected_end": (now + dt.timedelta(minutes=minutes)).isoformat(timespec="seconds"), "what": what}
    try:
        with open(LOCK, "x", encoding="utf-8") as f:
            json.dump(body, f)
        return None
    except FileExistsError:
        return (_read() or {}).get("owner", "unknown")


@contextlib.contextmanager
def turn(owner, minutes, what=""):
    if os.environ.get("PHONE_BENCH_NO_TURN") == "1":
        yield
        return
    os.makedirs(WAITING, exist_ok=True)
    flag = os.path.join(WAITING, owner)
    said = None
    try:
        while True:
            check_window(minutes)
            other = _try_take(owner, minutes, what)
            if other is None:
                busy = video_busy()
                if not busy:
                    break
                other = busy
                with contextlib.suppress(OSError):
                    os.remove(LOCK)
            if other != said:
                _log(f"waiting: Gbox is in use by {other}")
                said = other
            with open(flag, "w") as f:
                f.write(_now().isoformat(timespec="seconds"))
            time.sleep(60)
    finally:
        with contextlib.suppress(OSError):
            os.remove(flag)
    _log(f"took Gbox for {what or 'a unit'} (~{minutes} min)")
    try:
        yield
    finally:
        held = _read()
        if held and held.get("owner") == owner and held.get("pid") == os.getpid():
            with contextlib.suppress(OSError):
                os.remove(LOCK)
        waiting = _others_waiting(owner)
        if waiting:  # alternate: let the waiting job take the next turn
            _log(f"released; {', '.join(waiting)} is waiting: giving it the next turn")
            limit = time.time() + HANDOFF_WAIT_S
            while time.time() < limit and _others_waiting(owner) and not _read():
                time.sleep(10)
