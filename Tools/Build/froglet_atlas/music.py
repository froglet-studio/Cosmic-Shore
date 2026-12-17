"""The website's soundtrack: the game's own music (Assets/_Audio/Music), made light enough for a web page.

`froglet_atlas build --web` calls `write(app_dir)`, which puts each track in `app/music/` and lists them in
`app/music/tracks.json` for the player in `app/js/audio.js` (web/WEBSITE.md). The game folder stays the one source:
nothing is copied into Docs. With ffmpeg on PATH every track becomes a 96 kbps MP3 (plays in every browser, about
a quarter of the WAV size); without it the game's own MP3 copy is used, then its OGG, and a WAV-only track is left out.

    python Tools/Build/froglet_atlas music DIR   # write DIR/music/ and DIR/music/tracks.json
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import froglet_atlas as fa

SRC = fa.REPO / "Assets" / "_Audio" / "Music"
MP3S = SRC / "Full Quality MP3"
KBPS = 96
# Titles for the file names that do not read as one; every other title is the file name in title case.
TITLES = {
    "cosmic shore 3 chalres": "Cosmic Shore 3",
    "cosmic shore 3 looped 1": "Cosmic Shore 3 (Loop)",
    "End game outro updated": "End Game Outro",
    "I've waited so long": "I've Waited So Long",
}
# The order the player starts in: calm first, the outro last.
FIRST = ["SPACE GLIDING", "SECRET HIDE AWAY", "cosmic shore chill time 3", "I've waited so long", "SKY FIRE",
         "DISORIENTED", "SEVERITY", "COSMIC SHORE 2 TUNE", "cosmic shore 3 chalres", "cosmic shore 3 looped 1",
         "End game outro updated"]


def _slug(stem: str) -> str:
    return "".join(c if c.isalnum() else "-" for c in stem.lower()).strip("-").replace("--", "-")


def _title(stem: str) -> str:
    return TITLES.get(stem) or " ".join(w[:1].upper() + w[1:].lower() for w in stem.split())


def _secs(f: Path) -> float | None:
    if not shutil.which("ffprobe"):
        return None
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                             capture_output=True, text=True, timeout=60, check=True).stdout.strip()
        return round(float(out), 1)
    except (subprocess.SubprocessError, ValueError):
        return None


def tracks() -> list[Path]:
    """The game's music, one file per track: the full-quality MP3 where the game keeps one (its OGGs are 22 kHz),
    otherwise the file at the folder's top level."""
    if not SRC.exists():
        return []
    found = {f.stem: f for f in SRC.iterdir() if f.is_file() and f.suffix.lower() in (".wav", ".ogg", ".mp3")}
    found.update({s: MP3S / f"{s}.mp3" for s in found if (MP3S / f"{s}.mp3").exists()})
    rank = {s: i for i, s in enumerate(FIRST)}
    return [found[s] for s in sorted(found, key=lambda s: (rank.get(s, 99), s.lower()))]


def write(app_dir: Path) -> list[dict]:
    out = app_dir / "music"
    out.mkdir(parents=True, exist_ok=True)
    ff = shutil.which("ffmpeg")
    rows = []
    for src in tracks():
        slug = _slug(src.stem)
        if ff:
            dst = out / f"{slug}.mp3"
            if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
                subprocess.run([ff, "-v", "error", "-y", "-i", str(src), "-map_metadata", "-1", "-ac", "2",
                                "-ar", "44100", "-codec:a", "libmp3lame", "-b:a", f"{KBPS}k", str(dst)],
                               check=True, timeout=600)
        elif (MP3S / f"{src.stem}.mp3").exists():
            dst = out / f"{slug}.mp3"
            shutil.copyfile(MP3S / f"{src.stem}.mp3", dst)
        elif src.suffix.lower() in (".ogg", ".mp3"):
            dst = out / f"{slug}{src.suffix.lower()}"
            shutil.copyfile(src, dst)
        else:
            print(f"music: left out {src.name} (a WAV needs ffmpeg)")
            continue
        rows.append({"file": f"music/{dst.name}", "title": _title(src.stem), "secs": _secs(dst),
                     "src": str(src.relative_to(fa.REPO)).replace("\\", "/")})
    (out / "tracks.json").write_text(json.dumps({"from": "Assets/_Audio/Music", "tracks": rows}, indent=1),
                                     encoding="utf-8")
    print(f"music: {len(rows)} tracks, {sum(f.stat().st_size for f in out.glob('*.*')) / 1e6:.1f} MB")
    return rows


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__)
        return 2
    write(Path(argv[0]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
