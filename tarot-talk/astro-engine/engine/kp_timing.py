"""KP timing: dasha - bhukti - antara windows for an event, and the ruling-planet check for a day.

Method (KP Readers, rules/corpus/kp_reader_*.json):
  - a planet gives the houses of its star lord most strongly, then its own (kp_reader_3_th_1, kp_reader_1_judg_2);
    kp.significations already holds this as strong (star lord's houses) and weak (own houses);
  - its sub lord decides whether the matter turns out favourable (kp_reader_3_th_2);
  - a matter happens in the joint period of planets signifying the event's houses (kp_reader_1_sig_3,
    kp_reader_3_sub_5, kp_reader_4_prom_1), confirmed by the ruling planets at judgment (kp_reader_1_rp_1,
    kp_reader_5_rp_1); a node in a ruling planet's sign stands for it (kp_reader_5_rp_2).
House groups: kp.EVENTS (engine) or kp.EVENTS_READER (variant='kp_reader').

Every window is tentative: the engine's blind tests found no timing method that beat chance (data/public/README.md).
Owner rule: no timing for marriage, children or health in client-facing lines; those outputs are astrologer-only.
"""
from __future__ import annotations

from datetime import datetime, timedelta

import swisseph as swe

from chart import (BirthData, kp_chart, kp_lords, vimshottari, current_dasha, SIGN_LORD, DASHA_ORDER, NAK_SPAN)
import kp as KP

ASTROLOGER_ONLY = {"marriage", "children", "recovery_from_illness"}     # marriage, children, health: no client timing
LEVEL_W = (0.4, 0.35, 0.25)                                             # dasha, bhukti, antara share of a window's score
CAVEAT = "tentative window for preparation, never a dated prediction"


def _groups(event: str, variant: str | None):
    table = KP.EVENTS_READER if variant == "kp_reader" and event in KP.EVENTS_READER else KP.EVENTS
    return table[event]


def lord_ratings(kp: dict, event: str, variant: str | None = None) -> dict:
    """for each planet: houses it signifies (star lord's strong, own weak), its sub lord's verdict, a score and a status
    'signifies' / 'neutral' / 'deny'."""
    _, good, bad = _groups(event, variant)
    sig = KP.significations(kp)
    rows = {r["planet"]: r for r in kp["planets"]}
    hit = lambda s, H: len(H & set(s["strong"])) + 0.5 * len(H & set(s["weak"]))
    out = {}
    for p, s in sig.items():
        g, n = hit(s, good), hit(s, bad)
        sub = rows[p]["sub_lord"]
        sv = hit(sig[sub], good) - hit(sig[sub], bad)
        score = g - n + (0.5 if sv > 0 else -0.5 if sv < 0 else 0)
        out[p] = {"star_lord": rows[p]["star_lord"], "sub_lord": sub, "good_hits": g, "deny_hits": n,
                  "sub_lord_verdict": "favourable" if sv > 0 else "unfavourable" if sv < 0 else "neutral",
                  "score": round(score, 2),
                  "status": "signifies" if g > 0 and score > 0 else "deny" if score < 0 else "neutral"}
    return out


def _kp_dasha(b: BirthData, kp: dict) -> dict:
    moon = next(r for r in kp["planets"] if r["planet"] == "Moon")["longitude"]
    return vimshottari(moon, b.utc(), levels=3)


def kp_windows(b: BirthData, event: str, start: datetime | str, years: int = 10, variant: str | None = None,
               limit: int = 10) -> dict:
    """KP dasha-bhukti-antara windows for `event` from `start` for `years`. An antara qualifies when the bhukti and
    antara lords both signify the event's good houses (net of the deny houses, sub lord included) and the dasha lord
    does not lean to the deny houses. Adjacent qualifying antaras of one bhukti merge into one window. Ranked by the
    weighted lord score (dasha 0.4, bhukti 0.35, antara 0.25)."""
    if event not in KP.EVENTS:
        raise ValueError(f"unknown KP event {event}")
    start = datetime.fromisoformat(start) if isinstance(start, str) else start
    a0, z0 = start.date().isoformat(), (start + timedelta(days=round(years * 365.25))).date().isoformat()
    kp = kp_chart(b)
    R = lord_ratings(kp, event, variant)
    cusp, good, bad = _groups(event, variant)
    windows = []
    for md in _kp_dasha(b, kp)["mahadashas"]:
        if md["end"] <= a0 or md["start"] >= z0 or R[md["lord"]]["status"] == "deny":
            continue
        for ad in md["sub"]:
            if ad["end"] <= a0 or ad["start"] >= z0 or R[ad["lord"]]["status"] != "signifies":
                continue
            cur = None
            for pd in ad["sub"]:
                ok = pd["end"] > a0 and pd["start"] < z0 and R[pd["lord"]]["status"] == "signifies"
                if not ok:
                    cur = None
                    continue
                sc = round(LEVEL_W[0] * R[md["lord"]]["score"] + LEVEL_W[1] * R[ad["lord"]]["score"]
                           + LEVEL_W[2] * R[pd["lord"]]["score"], 3)
                if cur is None:
                    cur = {"dasha": md["lord"], "bhukti": ad["lord"], "antara": [pd["lord"]],
                           "start": max(pd["start"], a0), "end": min(pd["end"], z0), "score": sc}
                    windows.append(cur)
                else:
                    cur["antara"].append(pd["lord"]); cur["end"] = min(pd["end"], z0); cur["score"] = max(cur["score"], sc)
    ranked = sorted(windows, key=lambda w: (-w["score"], w["start"]))
    for i, w in enumerate(ranked, 1):
        w["rank"] = i
        w["tentative"] = True
    client_ok = event not in ASTROLOGER_ONLY
    top = sorted(ranked[:limit], key=lambda w: w["start"])
    lines = []
    for w in top:
        en = (f"KP period {w['dasha']}-{w['bhukti']} (antara {', '.join(w['antara'])}), {w['start']} to {w['end']}: "
              f"its lords signify houses {', '.join(map(str, sorted(good)))} for {event.replace('_', ' ')}; {CAVEAT}")
        lines.append({"en": en if client_ok else "[astrologer only] " + en, "client_ok": client_ok, "rank": w["rank"]})
    return {"event": event, "event_hi": KP.EVENTS_HI[event], "variant": variant or "engine", "cusp": cusp,
            "good_houses": sorted(good), "deny_houses": sorted(bad), "from": a0, "to": z0,
            "lord_ratings": R, "windows": top, "windows_found": len(ranked), "lines": lines,
            "client": "client lines allowed through the report gates" if client_ok else
                      "astrologer only: no timing for marriage, children or health in a client copy",
            "promise": KP.judge(kp, event, variant), "tentative": True, "caveat": CAVEAT,
            "source": "KP Readers 1, 3, 4 (joint period of significators; star lord, sub lord)",
            "status": "KP practice; ranking weights are engineering priors"}


# ------------------------------------------------ ruling planets
def _day_lord(when: datetime, lat: float, lon: float, tz: float) -> str:
    """lord of the Hindu weekday (sunrise to sunrise), as daily.moment does."""
    from daily import panchang
    pc = panchang(datetime(when.year, when.month, when.day), lat, lon, tz)
    if when < pc["sunrise"]:                       # before sunrise the previous day's lord still rules
        d = when - timedelta(days=1)
        pc = panchang(datetime(d.year, d.month, d.day), lat, lon, tz)
    return pc["vara_lord"]


def ruling_planets(when: datetime, lat: float, lon: float, tz: float = 5.5) -> dict:
    """KP ruling planets at a moment (kp_reader_1_rp_1, 5_rp_1): day lord, Moon sign / star / sub lords, lagna sign /
    star / sub lords; Rahu or Ketu join when they sit in a ruling planet's sign (kp_reader_5_rp_2)."""
    u = when - timedelta(hours=tz)
    jd = swe.julday(u.year, u.month, u.day, u.hour + u.minute / 60 + u.second / 3600)
    swe.set_sid_mode(swe.SIDM_KRISHNAMURTI)
    asc = swe.houses_ex(jd, lat, lon, b"P", swe.FLG_SIDEREAL)[1][0] % 360
    fl = swe.FLG_MOSEPH | swe.FLG_SIDEREAL
    moon = swe.calc_ut(jd, swe.MOON, fl)[0][0] % 360
    rahu = swe.calc_ut(jd, swe.MEAN_NODE, fl)[0][0] % 360
    ml, ll = kp_lords(moon), kp_lords(asc)
    rp = {"day_lord": _day_lord(when, lat, lon, tz),
          "moon_sign_lord": ml["sign_lord"], "moon_star_lord": ml["star_lord"], "moon_sub_lord": ml["sub_lord"],
          "lagna_sign_lord": ll["sign_lord"], "lagna_star_lord": ll["star_lord"], "lagna_sub_lord": ll["sub_lord"]}
    core = list(rp.values())
    nodes = {}
    for n, l in (("Rahu", rahu), ("Ketu", (rahu + 180) % 360)):
        if SIGN_LORD[int(l // 30)] in core:
            nodes[n] = f"in the sign of {SIGN_LORD[int(l // 30)]}"
    count = {}
    for p in core + list(nodes):
        count[p] = count.get(p, 0) + 1
    return {"when": when.isoformat(timespec="minutes"), "ruling": rp, "nodes_added": nodes,
            "set": sorted(count, key=lambda p: (-count[p], DASHA_ORDER.index(p))), "repeated": [p for p, k in count.items() if k > 1],
            "source": "KP Reader 1 (ruling planets), Reader 5 (Moon sub, nodes)", "status": "KP practice"}


def rp_check(b: BirthData, event: str, when: datetime, lat: float, lon: float, tz: float = 5.5,
             variant: str | None = None) -> dict:
    """does the day agree? The running dasha-bhukti-antara lords and the event's significators that are also ruling
    planets at `when`. Tentative; marriage, children and health stay astrologer-only."""
    kp = kp_chart(b)
    R = lord_ratings(kp, event, variant)
    rp = ruling_planets(when, lat, lon, tz)
    on = (when - timedelta(hours=tz)).date().isoformat()
    chain = current_dasha(_kp_dasha(b, kp), on)
    rset = set(rp["set"])
    sigs = [p for p, x in R.items() if x["status"] == "signifies"]
    chain_in = [p for p in chain if p in rset]
    sig_in = [p for p in sigs if p in rset]
    agree = bool(chain_in) and bool(sig_in)
    client_ok = event not in ASTROLOGER_ONLY
    en = (f"Ruling planets on {rp['when'][:10]}: {', '.join(rp['set'])}. Running KP period {'-'.join(chain)}; "
          f"{'it is linked to' if agree else 'it is not clearly linked to'} the {event.replace('_', ' ')} significators "
          f"({', '.join(sig_in) or 'none among the ruling planets'}); {CAVEAT}")
    return {"event": event, "variant": variant or "engine", "ruling_planets": rp, "running": chain,
            "running_lords_ruling": chain_in, "significators_ruling": sig_in, "agrees": agree, "tentative": True,
            "line": {"en": en if client_ok else "[astrologer only] " + en, "client_ok": client_ok}}
