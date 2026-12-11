import sys, json
sys.path.insert(0, "/home/user/Cosmic-Shore/Tools/Compute/evaluators")
import regatta_judge as rj
ov = json.loads(sys.argv[1]) or None
r = rj.judge({"version": 1, "intensity": 1}, ["Meerkat"], [1], overrides=ov, trace=True, mode="Warpline", intensity=1, workers=1)
s = r["races"][0]["seats"][0]
cols = s["trace_columns"].split(","); n = len(cols); tr = s["trace"]
rows = [tr[i:i+n] for i in range(0, len(tr), n)]
print("finish", s.get("finish_s"), "gate_s", [round(g) for g in s.get("gate_s", [])])
last = None
for row in rows[::8]:
    d = dict(zip(cols, row))
    print(f"t={d['t']:6.1f} v={d['speed']:6.1f} ring={d['ring']:.0f} phase={d['phase']:.0f} pos=({d['x']:.0f},{d['y']:.0f},{d['z']:.0f})")
