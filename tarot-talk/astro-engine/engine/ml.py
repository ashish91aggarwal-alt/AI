"""
Machine-learning timing model with honest evaluation.

Task: for a person and an event type, rank the months in a +-WIN year window
so that the month the event actually happened comes out on top.

Evaluation (standard practice):
  - split by PERSON, never by row (no leakage between train and test)
  - 30% of people locked away (lockbox) - used once, at the very end
  - 5-fold cross-validation on the other 70%
  - three models on identical rows: AGE ONLY (no astrology), AGE + ASTRO from the
    real chart, AGE + ASTRO from a random birth time on the same day.
    Astrology adds information only if REAL beats RANDOM on unseen people.
  - metric: mean percentile of the true event month within its person-window
    (50 = chance, 100 = always top) + AUC.
"""
from __future__ import annotations

import hashlib, os, random, sys
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from chart import BirthData, SIGN_LORD
from screen import Chart, transit_signs, AREA_HOUSE, KARAKA, SIGNS
from analysis import aspects_of
from vargas import d10
from strength import d7
from chart import navamsa_sign
VARGA = {"marriage": navamsa_sign, "marriage_end": navamsa_sign, "child_birth": d7,
         "job_start": d10, "promotion": d10, "career_end": d10, "degree": d10}

from chart import kp_chart
from kp import EVENTS as KP_EVENTS, significations
from annual import yogini_dasha
from jaimini import jaimini, rashi_aspects
from chart import vedic_chart
KP_SET = {"marriage": KP_EVENTS["marriage"][1], "marriage_end": KP_EVENTS["marriage"][2],
          "child_birth": KP_EVENTS["children"][1], "job_start": KP_EVENTS["job_career"][1],
          "promotion": KP_EVENTS["job_career"][1], "career_end": KP_EVENTS["job_career"][2],
          "degree": KP_EVENTS["education"][1]}
YOGINI_LORDS = ["Moon", "Sun", "Jupiter", "Mars", "Mercury", "Saturn", "Venus", "Rahu"]


class ChartX(Chart):
    """Chart + KP significations + Yogini and Jaimini chara dasha periods."""
    def __init__(self, b):
        super().__init__(b)
        self.sig = significations(kp_chart(b))
        v = vedic_chart(b)
        utc = b.utc()
        self.yog = [(p["start"][:7], p["end"][:7], p["lord"]) for p in yogini_dasha(self.lon["Moon"], utc, "2000-01-01")["periods"]]
        self.chara = [(p["start"][:7], p["end"][:7], SIGNS.index(p["sign"])) for p in jaimini(v, utc, "2000-01-01")["chara_dasha"]]

    @staticmethod
    def _at(periods, ym):
        for s, e, x in periods:
            if s <= ym < e:
                return x
        return None


PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
WIN = 5


def lockbox(pid: str) -> bool:
    return int(hashlib.md5(pid.encode()).hexdigest(), 16) % 10 < 3


def fold(pid: str) -> int:
    return int(hashlib.sha1(pid.encode()).hexdigest(), 16) % 5


def owned(c: Chart, p):
    return {h for h in range(1, 13) if SIGN_LORD[(c.asc + h - 1) % 12] == p}


def feats(c: Chart, area: str, y: int, m: int, birth_year: int):
    md, ad = c.dasha(f"{y:04d}-{m:02d}")
    if ad is None:
        return None
    h = AREA_HOUSE[area]
    hs = (c.asc + h - 1) % 12
    T = transit_signs(y, m)
    f = []
    for lord in (md, ad):
        o = owned(c, lord)
        f += [1 if k in o else 0 for k in range(1, 13)]                  # houses it owns
        f += [1 if c.house_of(lord) == k else 0 for k in range(1, 13)]   # house it sits in
        f += [1 if lord == p else 0 for p in PLANETS]                     # which planet
        f += [1 if h in o else 0, 1 if c.house_of(lord) == h else 0,
              1 if (c.sign[lord] == hs or hs in aspects_of(lord, c.sign[lord])) else 0,
              1 if lord == KARAKA[area] else 0]
    for g in ("Jupiter", "Saturn", "Rahu"):
        s = T[g]
        f += [1 if (s - hs) % 12 == k else 0 for k in range(12)]          # transit counted from the area house
        f += [1 if (s - c.moon) % 12 == k else 0 for k in range(12)]      # transit from Moon
    j = {T["Jupiter"]} | aspects_of("Jupiter", T["Jupiter"])
    sa = {T["Saturn"]} | aspects_of("Saturn", T["Saturn"])
    f += [1 if hs in j and hs in sa else 0]
    vf = VARGA[area]                                      # divisional chart for this area
    vl = vf(c.asc_lon); vh = (vl + h - 1) % 12; vlord = SIGN_LORD[vh]
    for lord in (md, ad):
        vs = vf(c.lon[lord])
        f += [1 if (vs - vl) % 12 == k else 0 for k in range(12)]       # house in the varga
        f += [1 if vs == vh else 0, 1 if lord == vlord else 0,
              1 if vh in aspects_of(lord, vs) else 0,
              1 if vf(c.lon[lord]) == c.sign[lord] else 0]               # vargottama
    ks = KP_SET[area]                                     # KP: dasha lords signify the event houses
    for lord in (md, ad):
        s_ = c.sig[lord]
        f += [len(set(s_["strong"]) & ks), len(set(s_["weak"]) & ks), 1 if h in s_["strong"] else 0]
    ym = f"{y:04d}-{m:02d}"
    yl = ChartX._at(c.yog, ym)                            # Yogini dasha
    f += [1 if yl == p else 0 for p in YOGINI_LORDS]
    f += [1 if yl and yl not in ("Rahu",) and h in owned(c, yl) else 0,
          1 if yl and c.house_of(yl) == h else 0]
    cs = ChartX._at(c.chara, ym)                          # Jaimini chara dasha sign
    f += [1 if cs is not None and (cs - c.asc) % 12 == k else 0 for k in range(12)]
    f += [1 if cs == hs else 0, 1 if cs is not None and hs in rashi_aspects(cs) else 0]
    age = y - birth_year + (m - 6) / 12
    return f, age


def person_rows(args):
    """-> compact numpy block for one person (memory-light)."""
    pid, b, events = args
    rnd = random.Random(pid)
    fake = BirthData(b.year, b.month, b.day, rnd.randint(0, 23), rnd.randint(0, 59), b.tz_hours, b.lat, b.lon)
    try:
        cr, cf = ChartX(b), ChartX(fake)
    except Exception:
        return None
    grp, area, lab, age, Xr, Xf = [], [], [], [], [], []
    for i, ev in enumerate(events):
        a_ = ev["type"]
        if a_ not in AREA_HOUSE:
            continue
        ey, em = int(ev["date"][:4]), int(ev["date"][5:7])
        for y in range(ey - WIN, ey + WIN + 1):
            for m in range(1, 13):
                a = feats(cr, a_, y, m, b.year)
                z = feats(cf, a_, y, m, b.year)
                if a is None or z is None:
                    continue
                grp.append(f"{pid}|{i}"); area.append(a_); lab.append(int(y == ey and m == em))
                age.append(a[1]); Xr.append(a[0]); Xf.append(z[0])
    if not lab:
        return None
    return (np.array([pid] * len(lab)), np.array(grp), np.array(area), np.array(lab, dtype=np.int8),
            np.array(age, dtype=np.float32), np.array(Xr, dtype=np.int8), np.array(Xf, dtype=np.int8))


def build(people, workers=None):
    parts = []
    with Pool(workers or os.cpu_count()) as p:
        for r in p.imap_unordered(person_rows, people, chunksize=8):
            if r is not None:
                parts.append(r)
    cat = [np.concatenate([p[k] for p in parts]) for k in range(7)]
    return dict(pid=cat[0], grp=cat[1], area=cat[2], y=cat[3], age=cat[4], Xr=cat[5], Xf=cat[6])


def age_basis(age):
    """Smooth age curve (so the model can learn 'marriage at 25-30' without astrology)."""
    a = age[:, None]
    knots = np.arange(15, 80, 5)[None, :]
    return np.hstack([a / 50, np.maximum(0, a - knots) / 50]).astype(np.float32)


def percentile_score(pred, grp, y):
    """Mean percentile of the true month inside each person-event window."""
    pcts = []
    order = np.argsort(grp, kind="stable")
    g, p, t = grp[order], pred[order], y[order]
    starts = np.r_[0, np.flatnonzero(g[1:] != g[:-1]) + 1, len(g)]
    for s, e in zip(starts[:-1], starts[1:]):
        tt = t[s:e]
        if tt.sum() != 1:
            continue
        pv = p[s:e]; v = pv[tt == 1][0]
        pcts.append(100 * ((pv < v).sum() + 0.5 * (pv == v).sum() - 0.5) / max(1, len(pv) - 1))
    return float(np.mean(pcts)) if pcts else float("nan"), len(pcts)


def evaluate(D, area, model="logreg", use_lockbox=False):
    from sklearn.linear_model import LogisticRegression
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.metrics import roc_auc_score
    sel = D["area"] == area
    pid = D["pid"][sel]; grp = D["grp"][sel]; y = D["y"][sel]
    A = age_basis(D["age"][sel])
    lock = np.array([lockbox(p) for p in pid]); fo = np.array([fold(p) for p in pid])
    sets = {"age only": A, "age + real chart": np.hstack([A, D["Xr"][sel]]),
            "age + random time": np.hstack([A, D["Xf"][sel]])}
    mk = (lambda: LogisticRegression(C=0.05, max_iter=2000, class_weight="balanced")) if model == "logreg" else \
         (lambda: HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=200, class_weight="balanced"))
    res = {}
    for name, X in sets.items():
        if use_lockbox:   # train on all non-lockbox, test on lockbox once
            tr, te = ~lock, lock
            clf = mk().fit(X[tr], y[tr]); pr = clf.predict_proba(X[te])[:, 1]
            pc, n = percentile_score(pr, grp[te], y[te]); auc = roc_auc_score(y[te], pr)
        else:             # 5-fold CV inside the 70%
            pred = np.zeros(len(y)); dev = ~lock
            for k in range(5):
                tr = dev & (fo != k); te = dev & (fo == k)
                clf = mk().fit(X[tr], y[tr]); pred[te] = clf.predict_proba(X[te])[:, 1]
            pc, n = percentile_score(pred[dev], grp[dev], y[dev]); auc = roc_auc_score(y[dev], pred[dev])
        res[name] = {"percentile": round(pc, 2), "auc": round(float(auc), 4), "events": n}
    return res
