"""
Volunteer data -> validation dataset.

Reads the Google Form responses (CSV download of the sheet, or rows pulled
through a Sheets connector), turns each row into BirthData + dated events,
then runs per-person tests, random baselines and leave-one-out calibration.

Usage:  python3 volunteers.py responses.csv
"""
from __future__ import annotations

import csv
import re
import sys
import unicodedata
from datetime import datetime
from zoneinfo import ZoneInfo

from chart import BirthData
from validate import EVENT_MAP, test_events, baseline, calibrate

# event types the form collects that are not yet mapped to an area/polarity
EXTRA_EVENTS = {
    "engagement": ("marriage_delay", +1), "exam_fail": ("education", -1),
    "business_gain": ("business_loss", +1), "debt_cleared": ("money_debt", +1),
    "vehicle_buy": ("property_home", +1), "relocation": ("property_home", 0),
    "accident": ("health", -1), "father_death": None, "mother_death": None, "spouse_death": None,
}
for k, v in EXTRA_EVENTS.items():
    if v:
        EVENT_MAP.setdefault(k, v)

TIME_TRUST = {"birth certificate": 1.0, "old family record": 0.8, "old family kundli": 0.8, "family memory": 0.5, "rough guess": 0.2}
DATE_RE = re.compile(r"(\d{1,2})\s*/\s*(\d{4})")
TAG_RE = re.compile(r"\[(\w+)\]")
EVENT_TITLES = {
    'Marriage': 'marriage',
    'Engagement': 'engagement',
    'Divorce or separation': 'divorce',
    'Child born': 'child_birth',
    'Degree or major exam passed': 'degree',
    'Exam failed or study break': 'exam_fail',
    'Job started': 'job_start',
    'Promotion or big raise': 'promotion',
    'Job lost': 'job_loss',
    'Business started': 'business_start',
    'Big business profit': 'business_gain',
    'Business loss or closure': 'business_loss',
    'Took big loan or fell into debt': 'debt',
    'Debt fully cleared': 'debt_cleared',
    'Sudden money gain or inheritance': 'windfall',
    'Bought house or land': 'property_buy',
    'Bought vehicle': 'vehicle_buy',
    'Moved to another city': 'relocation',
    'Went abroad to live, study or work': 'foreign_move',
    'Serious illness or surgery': 'illness',
    'Accident or injury': 'accident',
    'Court case, police matter or big dispute': 'court_case',
    'Death of father': 'father_death',
    'Death of mother': 'mother_death',
    'Death of spouse': 'spouse_death',
}


def _norm(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c)).strip()


_CITIES = None


def geocode(city: str, region: str):
    """Offline lookup (GeoNames cities >= 5000 people). Returns (lat, lon, tz_name) or None."""
    global _CITIES
    if _CITIES is None:
        import geonamescache
        _CITIES = {}
        for c in geonamescache.GeonamesCache(min_city_population=5000).get_cities().values():
            for n in {c["name"], *c.get("alternatenames", [])}:
                _CITIES.setdefault(_norm(n), []).append(c)
    country = "IN" if not region or "india" in region.lower() else None
    for part in [city] + re.split(r"[,(/]", city):
        hits = _CITIES.get(_norm(part), [])
        if country:
            hits = [h for h in hits if h["countrycode"] == country] or hits
        if hits:
            h = max(hits, key=lambda x: x["population"])
            return h["latitude"], h["longitude"], h["timezone"]
    return None


def _col(row, *keys):
    for k, v in row.items():
        if any(key.lower() in k.lower() for key in keys):
            return (v or "").strip()
    return ""


def parse_row(row: dict) -> dict:
    """One form response -> {'birth', 'events', 'trust', 'problems'}."""
    problems = []
    dob, tob = _col(row, "Date of birth"), _col(row, "Birth time")
    city, region = _col(row, "Birth city"), _col(row, "state and country")
    try:
        d = None
        for fmt in (("%d/%m/%Y", "%m/%d/%Y") if DAYFIRST else ("%m/%d/%Y", "%d/%m/%Y")) + ("%Y-%m-%d",):
            try:
                d = datetime.strptime(dob, fmt); break
            except ValueError:
                pass
        t = None
        for fmt in ("%I:%M:%S %p", "%H:%M:%S", "%H:%M", "%I:%M %p"):
            try:
                t = datetime.strptime(tob, fmt); break
            except ValueError:
                pass
        if not d or not t:
            raise ValueError(f"could not read date '{dob}' or time '{tob}'")
    except ValueError as e:
        return {"birth": None, "events": [], "problems": [str(e)]}
    g = geocode(city, region)
    if not g:
        return {"birth": None, "events": [], "problems": [f"place not found: {city}, {region}"]}
    lat, lon, tzname = g
    local = datetime(d.year, d.month, d.day, t.hour, t.minute, tzinfo=ZoneInfo(tzname))
    tz = local.utcoffset().total_seconds() / 3600
    b = BirthData(d.year, d.month, d.day, t.hour, t.minute, tz, lat, lon, place=f"{city}, {region}")
    events = []
    for k, v in row.items():
        etype = next((e for t, e in EVENT_TITLES.items() if k and k.strip().startswith(t)), None)
        if not etype or not v:
            continue
        for mm, yy in DATE_RE.findall(v):
            if etype in EVENT_MAP:
                events.append({"type": etype, "date": f"{yy}-{int(mm):02d}-15"})
    src = _col(row, "Where is this birth time from").lower()
    trust = next((w for key, w in TIME_TRUST.items() if key in src), 0.5)
    if not events:
        problems.append("no usable dated events")
    return {"birth": b, "events": events, "trust": trust, "problems": problems,
            "who": _col(row, "initials") or _col(row, "Your name")}


DAYFIRST = True   # Google Sheets in India writes dates as dd/mm/yyyy


def _ts_order(rows):
    """Form timestamps are 'now-ish': the reading that lands in the recent past wins."""
    now = datetime.now()
    votes = 0
    for r in rows:
        m = re.match(r"\s*(\d{1,2})/(\d{1,2})/(\d{4})", _col(r, "Timestamp"))
        if not m:
            continue
        a, b, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        def ok(mo, d):
            try:
                return abs((datetime(y, mo, d) - now).days) < 400
            except ValueError:
                return False
        if ok(b, a) and not ok(a, b):
            votes += 1
        elif ok(a, b) and not ok(b, a):
            votes -= 1
        elif ok(a, b) and ok(b, a):
            da, db = abs((datetime(y, a, b) - now).days), abs((datetime(y, b, a) - now).days)
            votes += 1 if db < da else -1
    return votes


def detect_dayfirst(rows) -> bool:
    """Look at Timestamp and birth-date columns: a first number > 12 means day-first,
    a second number > 12 means month-first. Ties keep the Indian default (day-first)."""
    day, month = 0, 0
    for r in rows:
        for v in (_col(r, "Timestamp"), _col(r, "Date of birth")):
            m = re.match(r"\s*(\d{1,2})/(\d{1,2})/\d{4}", v)
            if m:
                a, b = int(m.group(1)), int(m.group(2))
                day += a > 12
                month += b > 12
    if month != day:
        return not (month > day)
    v = _ts_order(rows)
    return v >= 0


def load_csv(path: str) -> list:
    global DAYFIRST
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    DAYFIRST = detect_dayfirst(rows)
    return [parse_row(r) for r in rows]


def run(people: list, min_events=3) -> str:
    ok = [p for p in people if p["birth"] and len(p["events"]) >= min_events]
    L = [f"VOLUNTEER VALIDATION: {len(people)} responses, {len(ok)} usable "
         f"(>= {min_events} events), {sum(len(p['events']) for p in ok)} events", ""]
    for p in people:
        if p not in ok:
            L.append(f"  skipped {p.get('who', '?')}: {'; '.join(p['problems']) or 'too few events'}")
    beats = 0
    for p in ok:
        bl = baseline(p["birth"], p["events"], n=20)
        win = bl["real_mean_percentile"] > bl["random_mean_percentile"]
        beats += win
        L.append(f"  {p['who'][:20]:20s} events {len(p['events']):2d}  time trust {p['trust']:.1f}  "
                 f"real {bl['real_mean_percentile']:5.1f} vs random {bl['random_mean_percentile']:5.1f}  "
                 f"dir {bl['real']['direction_hit_rate']:.2f}  {'BEATS' if win else 'no'}")
    if ok:
        L.append("")
        L.append(f"Real chart beats random birth times for {beats}/{len(ok)} people (chance level = about half).")
    if len(ok) >= 5:
        c = calibrate([{"birth": p["birth"], "events": p["events"]} for p in ok])
        L.append(f"Calibration held-out mean percentile {c['held_out_mean_percentile']} (50 = chance). "
                 f"Best weights {c['best_weights']}")
    else:
        L.append("Calibration waits for at least 5 usable people (20+ for trustworthy weights).")
    return "\n".join(L)


if __name__ == "__main__":
    print(run(load_csv(sys.argv[1])))


def load_values(values: list) -> list:
    """Rows as returned by the Google Sheets connector (get_values): first row = headers."""
    global DAYFIRST
    if not values:
        return []
    head = values[0]
    rows = [dict(zip(head, r + [""] * (len(head) - len(r)))) for r in values[1:] if any(r)]
    DAYFIRST = detect_dayfirst(rows)
    return [parse_row(r) for r in rows]


def load_json(path: str) -> list:
    import json
    d = json.load(open(path))
    return load_values(d.get("values", d) if isinstance(d, dict) else d)
