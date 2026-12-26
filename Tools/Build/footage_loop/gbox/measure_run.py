# Runs Tools/Build/footage_loop/measure.py unchanged on a machine with no ffprobe:
# puts the bundled ffmpeg on PATH as ffmpeg.exe and swaps probe() for one that reads `ffmpeg -i`.
import os, re, subprocess, sys
BIN = os.environ.get("FFMPEG_DIR", r"C:\ffmpeg\bin")  # a folder holding ffmpeg.exe
os.environ["PATH"] = BIN + os.pathsep + os.environ["PATH"]
sys.path.insert(0, r"D:\CosmicShoreBuild\loop-latest-wt\Tools\Build\footage_loop")
import measure
def probe(path):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", path], capture_output=True, text=True).stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err).groups()
    w, hh = map(int, re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", err).groups())
    fps = float(re.search(r"([\d.]+) fps", err).group(1))
    return {"duration_s": int(h) * 3600 + int(m) * 60 + float(s), "width": w, "height": hh, "fps": fps,
            "has_audio": "Audio:" in err}
measure.probe = probe
sys.exit(measure.main())
