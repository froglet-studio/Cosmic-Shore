"""gen_ass.py OUT.ass SPEED  LOG_B T0_B LEFT_B TITLE_B  LOG_A T0_A LEFT_A TITLE_A
Burned-in labels for the fix04 side by side (1920x540, two 960 panels). Each panel: title, seconds since the squad
left, the phase, and the two measures the build's rule reads against its exit lines (BEFORE: whole-cell count and
volume; AFTER: count and volume with the Ark's hull taken out), plus whether the Ark is in the cell.
T0 = game time at video 0; SPEED = game seconds per video second; LEFT = game time the squad left."""
import re, sys
out, speed = sys.argv[1], float(sys.argv[2])
panels = [sys.argv[3:7], sys.argv[7:11]]
KEYS = 'phase vol blocks ships arkIn measV measN'.split()
def load(log, after):
    rows = {}
    for line in open(log, encoding='utf-8', errors='replace'):
        if 'Scarab' not in line: continue
        m = re.search(r' (FT|FX) t ([\d.]+) ', line)
        if not m: continue
        t = float(m.group(2)); d = rows.setdefault(t, {})
        for k in KEYS:
            mm = re.search(r'(?<![\w])' + k + r' (\S+)', line)
            if mm and k not in d: d[k] = mm.group(1)
        mm = re.search(r'exitN (\d+) enterN (\d+) exitV (\d+) enterV (\d+)', line)
        if mm: d.update(exitN=int(mm.group(1)), exitV=int(mm.group(3)))
    return sorted((t, d) for t, d in rows.items() if 'measV' in d and 'exitN' in d)
def at(rows, t):
    best = rows[0]
    for r in rows:
        if r[0] <= t: best = r
        else: break
    return best[1]
def ts(s): h = int(s // 3600); m = int(s % 3600 // 60); return f"{h}:{m:02d}:{s % 60:05.2f}"
hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 540

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: T,Arial,24,&H00FFFFFF,&H00FFFFFF,&H99000000,&H99000000,1,0,0,0,100,100,0,0,3,8,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = []
dur = 60.0; step = 0.5
for i, (log, t0, left, title) in enumerate(panels):
    after = i == 1
    rows = load(log, after); t0 = float(t0); left = float(left); x = 20 + 960 * i
    lift = None
    for t, d in rows:
        if t >= left and d['phase'] != 'Frenzy' and lift is None and any(r[1]['phase'] == 'Frenzy' for r in rows if left - 30 <= r[0] <= t):
            lift = t
    k = 0.0
    while k < dur:
        g = t0 + k * speed; d = at(rows, g)
        since = g - left
        ph = d['phase']
        col = '&H005050FF' if ph == 'Frenzy' else '&H00D0FF7D'
        n = int(d['measN'] if after else d['blocks']); v = float(d['measV'] if after else d['vol'])
        top = f"{{\\pos({x},16)}}{title}\\N+{since:.0f} s since the squad left"
        mid = (f"{{\\pos({x},400)\\fs22}}prisms the rule counts {n:,}   (exit under {d['exitN']:,})\\N"
               f"volume the rule reads {v:,.0f}   (exit under {d['exitV']:,})\\N"
               f"Ark in the cell: {'yes' if d['arkIn'] == '1' else 'no'}" + ("   (its hull is left out)" if after and d['arkIn'] == '1' else ""))
        tag = ph.upper() if ph != 'Calm' else 'CALM'
        if lift is not None and g >= lift: tag += f"   (Frenzy lifted at +{lift - left:.1f} s)"
        if after and lift is None: tag += '   (no Frenzy: never reached the line)'
        bot = f"{{\\pos({x},350)\\fs30\\c{col}}}{tag}"
        for txt in (top, mid, bot):
            ev.append(f"Dialogue: 0,{ts(k)},{ts(k + step)},T,,0,0,0,,{txt}")
        k += step
open(out, 'w', encoding='utf-8').write(hdr + "\n".join(ev) + "\n")
print("wrote", out, len(ev), "events")
