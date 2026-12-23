"""Makes the 26 made-up people of the practice book (people.json). The birth data are random with a fixed seed, and a birth close to a border is not taken."""
import sys, os, json, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.argv = ["x"]
import gen as G
NAMES = "aditi bhavna chetan deepa ekta farhan gauri hitesh ila jatin komal lalit madhu naveen ojas pallavi rakesh seema tushar uma varun yamini zoya amit bela charu".split()
R = random.Random(27); used = []; out = {"_today": "2026-12-22"}; C = list(G.PL)
for i, n in enumerate(NAMES):
    while True:
        y, m, d, H, M = R.randint(1966, 2004), R.randint(1, 12), R.randint(1, 28), R.randint(0, 23), R.randrange(0, 60, 5); c = C[(i * 7 + R.randint(0, 3)) % len(C)]
        x = G.moment(f"{y}-{m:02d}-{d:02d}", f"{H:02d}:{M:02d}", c); mo, su = x["pl"]["Moon"][0], x["pl"]["Sun"][0]; el = (mo - su) % 360
        near = lambda v, s: min(v % s, s - v % s)
        if near(mo, 40 / 3) < 1.2 or near(mo, 30) < 1.2 or near(el, 6) < .6 or near((mo + su) % 360, 40 / 3) < 1 or near(x["lagna"], 30) < 2: continue
        if used.count(x["nakshatra"]): continue
        used.append(x["nakshatra"]); la, lo = G.PL[c]; out[n] = [y, m, d, H, M, la, lo, c]; break
if __name__ == "__main__":
    s = json.dumps(out); open(os.path.join(HERE, "people.json"), "w").write("{\n" + ",\n".join(json.dumps(k) + ": " + json.dumps(v) for k, v in out.items()) + "\n}\n"); print(len(out) - 1)
