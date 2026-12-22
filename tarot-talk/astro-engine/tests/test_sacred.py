"""Sacred reading (engine/sacred.py, sacred/sacred_report.py): private, complete, honest about what it tested."""
import json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.join(HERE, ".."); TT = os.path.join(ENG, "..")
for p in ("engine", "rules"): sys.path.insert(0, os.path.join(ENG, p))
sys.path.insert(0, os.path.join(TT, "sacred"))
import sacred as S, sacred_report as SR, corpus_loader as CL, coded_eval as CE   # noqa: E402
from chart import BirthData   # noqa: E402
fails = []
def check(n, ok, d=""):
    if not ok: fails.append(f"{n}: {str(d)[:300]}")

b, ON = BirthData(1991, 7, 4, 14, 35, 5.5, 23.03, 72.58), "2026-12-22"      # fictional
R = S.read(b, ON, gender="male")
H = S.held()
# 1 everything printed is private and held back, or is the client-safe other side
check("private", R["private"] and not R["for_clients"])
check("held only", all(S.CW.base_id(i) in H for i in R["held_ids"]) and R["held_ids"])
check("why held", all(R["lines"][i]["why_held"] and R["lines"][i]["cause"] and R["lines"][i]["ref"] for i in R["held_ids"]))
# 2 nothing is lost: the coverage table adds up to all held-back rules
check("coverage adds up", sum(R["coverage"]["where"].values()) == len(CL.sacred_reading()) == R["coverage"]["held_back_total"], R["coverage"])
# 3 rules with a part nobody tested are never read
E = CE.coded()
check("no empty condition", all(S.testable(E[i]) for i in R["held_ids"]))
check("empty condition refused", not S.testable({"domain": "natal", "cond": {"all": []}}) and not S.testable({"domain": "natal", "cond": [{"lagna": "Aries"}], "bala": {"planet": "Sun"}}))
lk = S.full_condition({"domain": "lal_kitab", "planet": "Moon", "house": 5, "cond": [{"malefic_in": 2}]})
check("lal kitab house kept", lk["cond"][0] == {"in_house": ["Moon", 5]}, lk)
# 4 weighing
check("base current (run engine/sacred.py --base)", R["gates"]["base_current"])
for f in R["findings"]:
    if f["level"] != "usual": check("marked needs two books", len(f["books"]) >= 2 and f["pct"] >= S.MARKED, f["key"])
T = {("happy", "+"): 1, ("low_mood", "-"): 1, ("happy", "-"): 1, ("worrier", "-"): 1}
check("opposites of good", set(S._opposites("happy", "+", T)) == {("happy", "-"), ("low_mood", "-"), ("worrier", "-")}, S._opposites("happy", "+", T))
check("opposites of hard", S._opposites("low_mood", "-", T) == [("happy", "+")], S._opposites("low_mood", "-", T))
for k, t in {"skin_trouble": "health", "unclear_speech": "health", "enemy_trouble": "rivals", "hard_hearted": "character", "child_loss": "children", "fear_of_king": "life_span"}.items():
    check("theme " + k, S.theme_of(k) == t, S.theme_of(k))
# 5 deterministic
check("deterministic", json.dumps(R, sort_keys=True, default=str) == json.dumps(S.read(b, ON, gender="male"), sort_keys=True, default=str))
# 6 the report: banner, no undated line under a dated period, no harmful remedy steps
md, ap = SR.report(R, "Test"), SR.appendix(R, "Test")
check("banner", all(t.count("PRIVATE. For Ashish and Sakshi only") == 1 for t in (md, ap)))
und = {l["id"] for p in R["periods"] for l in p["undated"]}
check("undated kept apart", und and not und & {l["id"] for p in R["periods"] for l in p["lines"] + p["main_period_lines"]})
part3 = md.split("## 3. Periods")[1].split("## 4.")[0]
check("no death in dated periods", not re.search(r"\b(death|dies|dead|fatal)\b", part3, re.I), re.findall(r".*\b(?:death|dies|dead|fatal)\b.*", part3, re.I)[:2])
check("unsafe remedies not printed", not any(S.UNSAFE.search(r["text"]) for r in R["remedies"]["rows"]))
check("every held rule is in the full list", all(R["lines"][i]["text"].strip() in ap for i in R["held_ids"]))
check("no raw atoms", not re.search(r"\b(from planet|lord in|in varga|house from karakamsa): ", md + ap))
check("no harm to a relative in dated periods", not any(S.KIN_HARM.search(l["text"]) for p in R["periods"] for l in p["lines"] + p["main_period_lines"]))
check("rarity only where measured", all(l["share"] is None for p in R["periods"] for l in p["lines"]) and all(l["share"] is None for l in R["lines"].values() if not l["held"]))
# 6b the readable report: the gate stops notes, invented steps, wrong rules and skipped findings
import readable as RD   # noqa: E402
D = json.loads(json.dumps(R, default=str)); mk = RD.marked(D); f0 = mk[0]; pl = next(iter(D["steps"]))
good = "This is a complete sentence that explains the point in plain words for a reader."
item = {"part": "A", "title": "T", "trust": "mind", "covers": [f0["key"]], "rules": [f0["rules"][0]], "other": [], **{k: good for k in RD.FIELDS},
        "step": {"planet": pl, "text": D["steps"][pl]["steps"][0]["text"]}}
C = {"name": "Test", "on": D["on"], "lagna": D["gates"]["lagna"], "short": [good], "parts": ["A"], "items": [item], "aside": {f["key"]: good for f in mk[1:]}}
check("gate passes a clean reading", RD.check(D, C) == [], RD.check(D, C)[:3])
txt = RD.render(D, C)
check("readable banner", txt.count("PRIVATE. For Ashish and Sakshi only") == 1 and "Do not" in " ".join(RD.TRUST.values()))
for n, ch in {"fragment": {"says": "Cruel lord: without kin; no sons"}, "verse number": {"says": good + " See the verse numbered 3.12 for more."}, "invented step": {"step": {"planet": pl, "text": "Wear a ruby on Sunday."}},
              "wrong rule": {"rules": ["no_such_rule"]}, "age beside death": {"says": good + " The books say death comes at age 60 here."}}.items():
    check("gate stops " + n, RD.check(D, dict(C, items=[dict(item, **ch)])))
check("gate stops a skipped finding", RD.check(D, dict(C, aside={})))
# 7 never inside the public repo, never in client code
check("refuses the repo", subprocess.run([sys.executable, os.path.join(TT, "sacred", "sacred_report.py"), "--name", "x", "--date", "1991-07-04", "--time", "14:35", "--lat", "23", "--lon", "72",
      "--today", ON, "--out", os.path.join(TT, "sacred", "out")], capture_output=True).returncode != 0)
check("nothing written", not os.path.exists(os.path.join(TT, "sacred", "out")))
ALLOWED = {"sacred.py", "sacred_report.py", "readable.py", "test_sacred.py", "remedy_texts.py"}
users = []
for root, dirs, files in os.walk(TT):
    dirs[:] = [d for d in dirs if d not in ("node_modules", "__pycache__", "dist", "videos")]
    for f in files:
        if f.endswith((".py", ".js")) and f not in ALLOWED:
            t = open(os.path.join(root, f), encoding="utf-8", errors="ignore").read()
            if re.search(r"^\s*(import sacred\b|from sacred\b)|require\([^)]*sacred|sacred_base_rate", t, re.M): users.append(f)
check("no client code uses it", not users, users)
print("test_sacred:", "OK" if not fails else "FAILED"); [print(" -", f) for f in fails]
sys.exit(bool(fails))
