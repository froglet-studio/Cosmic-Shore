import sys, json
sys.path.insert(0, "/home/user/Cosmic-Shore/Tools/Compute/evaluators")
import regatta_judge as rj
name, course, ov = sys.argv[1], sys.argv[2], json.loads(sys.argv[3]) or None
g = rj.shipped_courses(course)[0][1]
r = rj.judge(g, ["Meerkat"], [1], overrides=ov, trace=True, workers=1)
s = r["races"][0]["seats"][0]
cols = s["trace_columns"].split(","); n = len(cols); tr = s["trace"]
rows = [tr[i:i+n] for i in range(0, len(tr), n)]
sp = [row[cols.index("speed")] for row in rows]
dt = 0.25
bins = {"<55": 0, "55-65 cruise": 0, "65-90": 0, "90-150": 0, "150-250": 0, ">250": 0}
for v in sp:
    k = "<55" if v < 55 else "55-65 cruise" if v < 65 else "65-90" if v < 90 else "90-150" if v < 150 else "150-250" if v < 250 else ">250"
    bins[k] += dt
dist = sum(v * dt for v in sp)
print(json.dumps({"name": name, "course": course, "finish": s.get("finish_s"), "time_by_speed_s": bins,
                  "mean_speed": round(dist / (len(sp) * dt), 1), "path_u": round(dist)}))
