"""The sahams of the year-chart texts, and how strong each is (30 Dec 2026).

saham_table(): the fifty of Samjna Tantra 3.5-24 and the further ones of Yadava, Tajikamuktavali and Hillaja, as quoted in
Hayanaratna 4.2-4.3 (critical edition, Gansten 2020). Point = minuend - subtrahend + addend, with the extra sign of
annual.saham_point; most are turned round by night. House points are equal houses from the lagna degree, as in
annual.sahams. saham_reading(): strength by Hayanaratna 4.6 (Romaka, Yadava, Samjna Tantra 3.33).
annual.sahams (17 points) stays what reports use; nothing here is read by a client report yet.
"""
from __future__ import annotations

from annual import SIGN_LORD, SIGNS, saham_point

# name: (meaning, minuend, subtrahend, addend, turned round by night). H = house point, L = lord of the house, SL = lord of the
# sign a planet is in; a number is a fixed degree of the zodiac; another saham's name is that point.
SAHAMS = {
    "Punya": ("fortune", "Moon", "Sun", "Asc", True), "Guru": ("teacher", "Sun", "Moon", "Asc", True),
    "Vidya": ("learning", "Sun", "Moon", "Asc", True), "Yasas": ("good name", "Jupiter", "Punya", "Asc", True),
    "Mitra": ("friends", "Guru", "Punya", "Venus", True), "Mahatmya": ("greatness", "Punya", "Mars", "Asc", True),
    "Asha": ("hopes", "Saturn", "Venus", "Asc", True), "Samartha": ("ability", "Mars", "L1", "Asc", True),
    "Bhratri": ("brothers and sisters", "Jupiter", "Saturn", "Asc", False), "Gaurava": ("honour", "Jupiter", "Moon", "Sun", False),
    "Raja": ("authority", "Saturn", "Sun", "Asc", True), "Pitri": ("father", "Saturn", "Sun", "Asc", True),
    "Matri": ("mother", "Moon", "Venus", "Asc", True), "Putra": ("children", "Jupiter", "Moon", "Asc", False),
    "Jivita": ("life", "Saturn", "Jupiter", "Asc", True), "Ambu": ("water, lustre", "Moon", "Venus", "Asc", True),
    "Karma": ("work", "Mars", "Mercury", "Asc", True), "Roga": ("illness", "Asc", "Moon", "Asc", False),
    "Manmatha": ("desire", "Moon", "L1", "Asc", True), "Kali": ("strife", "Jupiter", "Mars", "Asc", True),
    "Kshama": ("forbearance", "Jupiter", "Mars", "Asc", True), "Shastra": ("sacred study", "Jupiter", "Saturn", "Mercury", True),
    "Bandhu": ("kinsmen", "Mercury", "Moon", "Asc", False), "Vandaka": ("dependence", "Moon", "Mercury", "Asc", True),
    "Mrityu": ("death", "H8", "Moon", "Saturn", False), "Paradesha": ("foreign places", "H9", "L9", "Asc", False),
    "Artha": ("money", "H2", "L2", "Asc", False), "Anyadara": ("another's spouse", "Venus", "Sun", "Asc", False),
    "Anyakarma": ("work for others", "Moon", "Saturn", "Asc", True), "Vanik": ("trade", "Moon", "Mercury", "Asc", False),
    "Karyasiddhi": ("success in undertakings", "Saturn", "Sun", "SL:Sun", False), "Vivaha": ("marriage", "Venus", "Saturn", "Asc", False),
    "Prasava": ("birth", "Jupiter", "Mercury", "Asc", True), "Santapa": ("affliction", "Saturn", "Moon", "H6", False),
    "Shraddha": ("faith", "Venus", "Mars", "Asc", False), "Priti": ("love", "Vidya", "Punya", "Asc", False),
    "Bala": ("force", "Jupiter", "Punya", "Asc", True), "Tanu": ("body", "Jupiter", "Punya", "Asc", True),
    "Jadya": ("dullness", "Mars", "Saturn", "Mercury", True), "Vyapara": ("occupation", "Mars", "Mercury", "Asc", False),
    "Paniyapatana": ("falling into water", "Saturn", "Moon", "Asc", True), "Ripu": ("rivals", "Mars", "Saturn", "Asc", True),
    "Shaurya": ("valour", "Punya", "Mars", "Asc", True), "Upaya": ("means", "Sun", "Jupiter", "Asc", True),
    "Daridra": ("poverty", "Punya", "Mercury", "Mercury", True), "Guruta": ("dignity", 10.0, "Sun", "Asc", False),
    "Jalapatha": ("travel by water", 105.0, "Saturn", "Asc", True), "Bandhana": ("confinement", "Punya", "Saturn", "Asc", True),
    "Kanya": ("daughters", "Venus", "Moon", "Asc", False), "Ashva": ("horses", "Punya", "Sun", "H11", True),
    # further ones: Yadava, Tajikayogasudhanidhi 11.26-31
    "Jaya": ("wife", "L7", "Venus", "H7", False), "Bandhamoksha": ("release", "Saturn", "Punya", "Saturn", False),
    "Duhkha": ("suffering", "Punya", "Jupiter", "Mars", False), "Anga": ("limbs", "Mars", "Saturn", "Asc", True),
    "Klesha": ("pain", "Moon", "Mars", "Sun", True), "Gamagama": ("coming and going", "Sun", "Saturn", "Asc", False),
    "Gaja": ("elephants", "Moon", "Jupiter", "Asc", False), "Sanmati": ("right thinking", "Jupiter", "Sun", "Asc", True),
    "Ghata": ("killing", "Jupiter", "Punya", "Asc", False), "Ushtra": ("camels", 270.0, "Mars", "Asc", False),
    "Chatushpada": ("four-footed animals", "H12", "Ripu", "Asc", True), "Vyasana": ("vice", "Asc", "Saturn", "Asc", False),
    "Krishi": ("ploughing", "Mars", "Saturn", "Asc", False), "Drishti": ("sight", "Moon", "Sun", "Asc", True),
    # Tajikamuktavali 30-32
    "Pitrivya": ("uncles", "Saturn", "Sun", "Asc", True), "Mrigaya": ("hunting", "H6", "L6", "H12", True),
    "Bhritya": ("servants", "Moon", "Mercury", "Asc", True), "Buddhi": ("understanding", "Jupiter", "Sun", "Asc", True),
    # Hillaja: no difference between day and night
    "Labha": ("gains", "H11", "L11", "Asc", False), "Nidhi": ("treasure", "Asc", "L4", "Asc", False),
    "Rina": ("debts", "Saturn", "Venus", "Asc", False), "Garbha": ("pregnancy", "L5", "Asc", "H5", False),
    "Satya": ("truth", "Moon", "Mercury", "Asc", False),
}
# never for a client line: illness, death, danger, children, marriage and intimacy, other people's lives, harsh labels
HELD = {"Pitri", "Matri", "Putra", "Jivita", "Ambu", "Roga", "Manmatha", "Kali", "Vandaka", "Mrityu", "Anyadara", "Vivaha", "Prasava",
        "Santapa", "Priti", "Tanu", "Jadya", "Paniyapatana", "Ripu", "Daridra", "Bandhana", "Kanya", "Jaya", "Bandhamoksha", "Duhkha",
        "Anga", "Klesha", "Ghata", "Vyasana", "Drishti", "Pitrivya", "Mrigaya", "Garbha", "Rina", "Bala", "Shaurya", "Bhratri", "Bandhu"}
# a strong point here means more of the trouble (Samjna Tantra 3.36: poverty, death, illness, rivals, strife; dullness and debts by
# their own lines in Hayanaratna 4.6)
REVERSED = {"Daridra", "Mrityu", "Roga", "Ripu", "Kali", "Jadya", "Rina"}


def saham_table(vc: dict, day: bool, extra_sign: bool = True) -> dict:
    """-> {name: longitude} for every saham of the chart"""
    P = {p["name"]: p["longitude"] for p in vc["planets"]}
    asc = vc["lagna"]["longitude"]
    lord = lambda h: SIGN_LORD[(int(asc // 30) + h - 1) % 12]
    out = {}

    def val(t):
        if isinstance(t, float):
            return t
        if t == "Asc":
            return asc
        if t in P:
            return P[t]
        if t.startswith("SL:"):
            return P[SIGN_LORD[int(P[t[3:]] // 30)]]
        if t[0] in "HL" and t[1:].isdigit():
            return (asc + 30 * (int(t[1:]) - 1)) % 360 if t[0] == "H" else P[lord(int(t[1:]))]
        return point(t)

    def point(name):
        if name in out:
            return out[name]
        _, a, b, add, rev = SAHAMS[name]
        if name == "Samartha" and lord(1) == "Mars":
            a, b, rev = "Jupiter", "Mars", False
        elif name == "Manmatha" and lord(1) == "Moon":
            a, b, rev = "Sun", "Moon", False
        elif name == "Jaya" and lord(7) == "Venus":
            a = "SL:Moon"
        elif not day and name == "Gaurava":
            b, add = "Sun", "Moon"
        elif not day and name == "Karyasiddhi":
            b, add = "Moon", "SL:Moon"
        elif not day and name == "Guruta":
            a, b = 33.0, "Moon"
        if rev and not day:
            a, b = b, a
        out[name] = saham_point(val(a), val(b), val(add), extra_sign)
        return out[name]

    for n in SAHAMS:
        point(n)
    return out


def saham_reading(vc: dict, day: bool, name: str, lon: float | None = None) -> dict:
    """Strength of one saham: helped when its lord or a benefic joins or sees it (Tajika aspects by sign), carried when its
    lord is not combust, fallen or in the 6th, 8th or 12th; both = strong, neither = weak, one = middling (our join: Romaka
    lets either one make it strong, Yadava asks for both). A malefic joined with a benefic seeing it: trouble first, good later; the reverse: good
    first (Samjna Tantra 3.33). In REVERSED sahams a strong point is the hard one."""
    lon = saham_table(vc, day)[name] if lon is None else lon
    s, asc = int(lon // 30), int(vc["lagna"]["longitude"] // 30)
    P = {p["name"]: p for p in vc["planets"]}
    sign = {p: int(x["longitude"] // 30) for p, x in P.items()}
    lord = SIGN_LORD[s]
    waxing = (P["Moon"]["longitude"] - P["Sun"]["longitude"]) % 360 < 180
    ben = {"Jupiter", "Venus", "Mercury"} | ({"Moon"} if waxing else set())
    joined = [p for p in sign if sign[p] == s]
    seen = [p for p in sign if p not in ("Rahu", "Ketu") and (s - sign[p]) % 12 + 1 in (3, 4, 5, 7, 9, 10, 11)]
    good = [p for p in joined + seen if p == lord or p in ben]
    bad = [p for p in joined + seen if p != lord and p not in ben]
    lord_ok = not (P[lord].get("combust") or P[lord].get("dignity") == "debilitated" or (sign[lord] - asc) % 12 + 1 in (6, 8, 12))
    grade = "strong" if good and lord_ok else "middling" if good or lord_ok else "weak"
    j_good, j_bad = [p for p in joined if p in good], [p for p in joined if p in bad]
    s_good, s_bad = [p for p in seen if p in good], [p for p in seen if p in bad]
    order = ("trouble first, good later" if j_bad and not j_good and s_good and not s_bad else
             "good first, trouble later" if j_good and not j_bad and s_bad and not s_good else None)
    return {"saham": name, "meaning": SAHAMS[name][0], "sign": SIGNS[s], "house": (s - asc) % 12 + 1, "lord": lord, "grade": grade,
            "helped_by": good, "hurt_by": bad, "lord_ok": lord_ok, "order": order, "reversed": name in REVERSED, "held_back": name in HELD,
            "source": "Hayanaratna 4.2-4.3, 4.6 (Samjna Tantra 3, Romaka, Yadava); Gansten 2020", "conf": "B: joined rule"}
