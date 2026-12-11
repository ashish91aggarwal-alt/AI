"""Third batch: every remaining named yoga in the outside checklist, sensitive ones included.

Each rule returns present / not present for a chart. Every rule carries:
  group       raja, wealth, chandra, surya, bhava, property, marriage, children, family, mind, body, longevity, jaimini, curse ...
  sensitive   True for longevity, death, illness, divorce, adultery, child loss, curses, prison, character:
              computed and stored; shown only in the astrologer view unless the owner turns it on for a report
  conf        "classical" (standard textbook form), "simplified" (core condition only), "uncertain" (definitions differ between
              books; outside check pending). Never shown as certain.
Sources: BPHS (Santhanam numbering), Phaladeepika 6 (bhava yogas), Jataka Parijata 7-15, Saravali 13-35. Ideas only, no text copied.
"""
from __future__ import annotations
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from chart import BirthData, vedic_chart, SIGNS, SIGN_LORD
from analysis import analyse, aspects_of

SEVEN = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
NINE = SEVEN + ["Rahu", "Ketu"]
EXALT = {"Sun": 0, "Moon": 1, "Mars": 9, "Mercury": 5, "Jupiter": 3, "Venus": 11, "Saturn": 6}
DEBIL = {p: (s + 6) % 12 for p, s in EXALT.items()}
KENDRA, KONA, DUS, UPA = {1, 4, 7, 10}, {1, 5, 9}, {6, 8, 12}, {3, 6, 10, 11}
MOVABLE, FIXED, DUAL = {0, 3, 6, 9}, {1, 4, 7, 10}, {2, 5, 8, 11}
WATERY = {3, 7, 11}


class C:
    """chart context with small helpers, so each rule reads like the verse it encodes."""
    def __init__(self, b: BirthData, on: str):
        v = vedic_chart(b); r = analyse(b, on)
        self.b, self.v, self.r, self.P = b, v, r, r["planets"]
        self.asc = SIGNS.index(v["lagna"]["sign"])
        self.lon = {p["name"]: p["longitude"] for p in v["planets"]}; self.lon["Asc"] = v["lagna"]["longitude"]
        self.s = {p: int(l // 30) for p, l in self.lon.items()}
        self.h = {p: (self.s[p] - self.asc) % 12 + 1 for p in self.s}
        self.nav = {p["name"]: SIGNS.index(p["navamsa"]) for p in v["planets"]}
        self.L = {k: SIGN_LORD[(self.asc + k - 1) % 12] for k in range(1, 13)}
        ph = (self.lon["Moon"] - self.lon["Sun"]) % 360
        self.waxing = ph < 180
        self.ben = {"Jupiter", "Venus"} | ({"Moon"} if 90 <= ph <= 270 else set()) | ({"Mercury"} if not self.with_any("Mercury", {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}) else set())
        self.mal = set(NINE) - self.ben
    def sign_of_house(self, k): return (self.asc + k - 1) % 12
    def occ(self, k): return [p for p in NINE if self.h[p] == k]
    def with_any(self, p, group): return any(q != p and self.s[q] == self.s[p] for q in group)
    def aspects(self, a, sign): return a in self.s and sign in aspects_of(a, self.s[a]) and sign != self.s[a]
    def sees(self, a, b): return self.aspects(a, self.s[b])
    def link(self, a, b): return a == b or self.s[a] == self.s[b] or (self.sees(a, b) and self.sees(b, a)) or (SIGN_LORD[self.s[a]] == b and SIGN_LORD[self.s[b]] == a)
    def dig(self, p): return self.P[p].get("dignity") if p in self.P else None
    def strong(self, p): return p in self.P and (self.dig(p) in ("exalted", "own", "moolatrikona_sign") or self.P[p]["S"] >= 1.1) and self.dig(p) != "debilitated"
    def badly(self, p): return p in self.P and ((self.dig(p) == "debilitated" and not self.P[p].get("neecha_bhanga")) or "combust" in self.P[p].get("strength_notes", []))
    def weak(self, p): return p in self.P and ((self.dig(p) == "debilitated" and not self.P[p].get("neecha_bhanga")) or self.P[p]["S"] < 0.8 or "combust" in self.P[p].get("strength_notes", []))
    def ben_on(self, k): sg = self.sign_of_house(k); return [p for p in self.ben if self.s[p] == sg or self.aspects(p, sg)]
    def mal_on(self, k): sg = self.sign_of_house(k); return [p for p in self.mal if self.s[p] == sg or self.aspects(p, sg)]
    def from_(self, ref_sign, k): return (ref_sign + k - 1) % 12
    def in_kk(self, p): return self.h[p] in KENDRA | KONA


RULES = []


def rule(name, group, conf="classical", sensitive=False, src=""):
    def deco(fn):
        RULES.append({"name": name, "group": group, "conf": conf, "sensitive": sensitive, "src": src, "fn": fn}); return fn
    return deco


# ---------------- raja and status
@rule("Lagnesha Lagna Drishti Raja", "raja", "simplified", src="BPHS 34")
def _(c): l = c.L[1]; return (c.h[l] == 1 or c.aspects(l, c.asc)) and c.strong(l), [l], "lagna lord in or aspecting the lagna, strong"
@rule("Rajapujya", "raja", "uncertain", src="Jataka Parijata 7")
def _(c): l = c.L[10]; return c.dig(l) in ("exalted", "own") and c.h[l] in KENDRA and c.sees("Jupiter", l), [l, "Jupiter"], "10th lord dignified in a kendra, seen by Jupiter"
@rule("Rajamantri", "raja", "uncertain", src="Jataka Parijata 7")
def _(c): return c.strong("Mercury") and c.strong("Jupiter") and (c.link("Mercury", c.L[10]) or c.link("Jupiter", c.L[10])), ["Mercury", "Jupiter", c.L[10]], "strong Mercury and Jupiter linked with the 10th lord (adviser to power)"
@rule("Rajatulyata", "raja", "simplified", src="Saravali 35")
def _(c): x = [p for p in SEVEN if c.dig(p) in ("exalted", "own", "moolatrikona_sign")]; return len(x) >= 3, x, f"{len(x)} planets in exaltation or own sign"
@rule("Rajadhiraja", "raja", "uncertain", src="Saravali 35")
def _(c): x = [p for p in SEVEN if c.dig(p) in ("exalted", "own", "moolatrikona_sign") and c.h[p] in KENDRA | KONA]; return len(x) >= 5, x, f"{len(x)} dignified planets in kendras/trines"
@rule("Amsavatara", "raja", "classical", src="Phaladeepika 6")
def _(c): return c.asc in MOVABLE and c.h["Venus"] in KENDRA and c.h["Jupiter"] in KENDRA and c.dig("Saturn") == "exalted" and c.h["Saturn"] in KENDRA, ["Venus", "Jupiter", "Saturn"], "movable lagna, Venus and Jupiter in kendras, exalted Saturn in a kendra"
@rule("Makuta", "raja", "simplified", src="Phaladeepika 6")
def _(c): n9 = c.s[c.L[9]]; return c.s["Jupiter"] == c.from_(n9, 9) and any(c.s[p] == c.from_(c.s["Jupiter"], 9) for p in c.ben) and c.h["Saturn"] == 10, ["Jupiter", "Saturn"], "Jupiter 9th from the 9th lord, a benefic 9th from Jupiter, Saturn in the 10th"
@rule("Devendra", "raja", "classical", src="Phaladeepika 6")
def _(c):
    ex = lambda a, b: SIGN_LORD[c.s[a]] == b and SIGN_LORD[c.s[b]] == a and a != b
    return c.asc in FIXED and ex(c.L[1], c.L[11]) and ex(c.L[2], c.L[10]), [c.L[1], c.L[11], c.L[2], c.L[10]], "fixed lagna; lagna and 11th lords exchange; 2nd and 10th lords exchange"
@rule("Jaya", "raja", "classical", src="Phaladeepika 6")
def _(c): return c.dig(c.L[10]) == "exalted" and c.dig(c.L[6]) == "debilitated", [c.L[10], c.L[6]], "10th lord exalted, 6th lord debilitated"
@rule("Raja Yoga Bhanga", "raja", "simplified", src="Phaladeepika 7")
def _(c):
    bad = [y for y in c.r["yogas"] if y["yoga"].startswith("Raja") and not y.get("cancelled_because") and any(c.badly(m) for m in y["members"] if m in c.P)]
    return bool(bad), sorted({m for y in bad for m in y["members"]}), "a raja yoga with a debilitated (uncancelled) or combust planet"
@rule("Srikanta", "raja", "classical", src="BPHS 36 / Phaladeepika 6")
def _(c): x = [c.L[1], "Sun", "Moon"]; return all(c.dig(p) in ("own", "exalted", "moolatrikona_sign") and c.in_kk(p) for p in x), x, "lagna lord, Sun and Moon dignified in kendras or trines"
@rule("Virinchi", "raja", "classical", src="BPHS 36")
def _(c): x = ["Jupiter", "Saturn", c.L[5]]; return all(c.dig(p) in ("own", "exalted", "moolatrikona_sign") and c.in_kk(p) for p in x), x, "Jupiter, Saturn and 5th lord dignified in kendras or trines"
@rule("Vidyut", "raja", "classical", src="Phaladeepika 6")
def _(c): l = c.L[11]; return c.dig(l) == "exalted" and c.s[l] == c.s["Venus"] and (c.s[l] - c.s[c.L[1]]) % 12 in (0, 3, 6, 9), [l, "Venus"], "11th lord exalted with Venus, in a kendra from the lagna lord"
@rule("Gandharva", "raja", "simplified", src="Phaladeepika 6")
def _(c): return c.h[c.L[10]] in (3, 7, 11) and c.s[c.L[1]] == c.s["Jupiter"] and c.strong("Sun") and c.h["Moon"] == 9, [c.L[10], c.L[1], "Jupiter", "Sun", "Moon"], "10th lord in a kama trine, lagna lord with Jupiter, strong Sun, Moon in the 9th"
@rule("Garuda", "raja", "simplified", src="Phaladeepika 6")
def _(c): return c.nav["Moon"] == EXALT["Moon"] and c.waxing and c.h["Sun"] >= 7, ["Moon"], "Moon in its exaltation navamsa, waxing, day birth"
@rule("Kulavardhana", "family", "uncertain", src="Phaladeepika 6")
def _(c): x = [p for p in SEVEN if p != "Moon" and (c.s[p] - c.s["Moon"]) % 12 == 4]; return len(x) >= 3, x, "several planets 5th from the Moon (family line grows)"
@rule("Gaja", "raja", "simplified", src="Phaladeepika 6")
def _(c): l = SIGN_LORD[c.from_(c.sign_of_house(11), 9)]; return c.h[l] == 11 and c.s["Moon"] == c.s[l] and c.sees("Jupiter", l), [l, "Moon", "Jupiter"], "lord of the 9th from the 11th sits in the 11th with the Moon, seen by Jupiter"
@rule("Sarvatobhadra", "raja", "uncertain", src="Phaladeepika 6")
def _(c): return all(any(c.h[p] == k for p in c.ben) for k in KENDRA), sorted(c.ben), "benefics in all four kendras"
@rule("Sushubha", "raja", "uncertain", src="Phaladeepika 6")
def _(c): x = [p for p in c.ben if c.h[p] in (12, 1, 2)]; return c.strong(c.L[1]) and len(x) >= 2, x, "strong lagna lord, benefics around the lagna (12, 1, 2)"
@rule("Sarada", "raja", "simplified", src="Phaladeepika 6")
def _(c): return c.h[c.L[10]] == 5 and c.h["Mercury"] in KENDRA and c.s["Sun"] == 4, [c.L[10], "Mercury", "Sun"], "10th lord in the 5th, Mercury in a kendra, Sun in Leo"
@rule("Chandika", "raja", "simplified", src="Phaladeepika 6")
def _(c): return c.asc in FIXED and c.aspects(c.L[6], c.asc) and c.s["Sun"] == c.s[c.L[1]], [c.L[6], "Sun", c.L[1]], "fixed lagna seen by the 6th lord, Sun with the lagna lord"
@rule("Hari", "raja", "classical", src="BPHS 36 (Trimurti)")
def _(c): r = c.s[c.L[2]]; x = [p for p in c.ben if (c.s[p] - r) % 12 in (1, 11, 7)]; return len({(c.s[p] - r) % 12 for p in x}) == 3, x, "benefics 2nd, 12th and 8th from the 2nd lord"
@rule("Hara", "raja", "classical", src="BPHS 36 (Trimurti)")
def _(c): r = c.s[c.L[7]]; x = [p for p in c.ben if (c.s[p] - r) % 12 in (3, 8, 7)]; return len({(c.s[p] - r) % 12 for p in x}) == 3, x, "benefics 4th, 9th and 8th from the 7th lord"
@rule("Brahma (Trimurti)", "raja", "classical", src="BPHS 36 (Trimurti)")
def _(c): r = c.s[c.L[1]]; x = [p for p in c.ben if (c.s[p] - r) % 12 in (3, 9, 10)]; return len({(c.s[p] - r) % 12 for p in x}) == 3, x, "benefics 4th, 10th and 11th from the lagna lord"
@rule("Trikalajnana", "mind", "uncertain", src="Jataka Parijata 15")
def _(c): return c.h["Jupiter"] in KENDRA and c.strong("Jupiter") and c.sees("Jupiter", "Moon") or c.s["Jupiter"] == c.s["Moon"] and c.h["Jupiter"] in KENDRA, ["Jupiter", "Moon"], "strong Jupiter in a kendra linked with the Moon (deep insight)"

# ---------------- bhava yogas of Phaladeepika 6 (one per house): good when the house lord is dignified in a good house and a benefic touches the house
BHAVA = {1: "Chamara (bhava)", 2: "Dhenu", 3: "Shaurya", 4: "Jaladhi", 5: "Chhatra (bhava)", 6: "Astra", 7: "Kama", 8: "Asura", 9: "Bhagya (bhava)", 10: "Khyati", 11: "Suparijata", 12: "Musala (bhava)"}
for _k, _n in BHAVA.items():
    def _mk(k=_k):
        def f(c):
            l = c.L[k]
            ok = (c.dig(l) in ("exalted", "own", "moolatrikona_sign") or (c.P[l]["S"] >= 1.0 and c.h[l] in KENDRA | KONA | {11})) and not c.weak(l)
            return ok and bool(c.ben_on(k)), [l] + c.ben_on(k), f"lord of house {k} ({l}) strong and well placed, a benefic on house {k}"
        return f
    rule(_n, "bhava", "simplified", sensitive=(_k == 8), src="Phaladeepika 6")(_mk())
@rule("Avayoga", "bhava", "simplified", src="Phaladeepika 6")
def _(c): l = c.L[1]; return c.h[l] in DUS and c.weak(l), [l], "lagna lord weak in a hidden house"

# ---------------- wealth
@rule("Bharati", "wealth", "uncertain", src="Phaladeepika 6")
def _(c): x = [c.L[2], c.L[5], c.L[11]]; return any(c.nav[p] == EXALT.get(p) for p in x) and any(c.s[p] == c.s[c.L[9]] for p in x if p != c.L[9]), x, "a 2nd/5th/11th lord in exaltation navamsa and joined with the 9th lord"
@rule("Shubhamala", "wealth", "classical", src="Phaladeepika 6")
def _(c): x = [p for p in c.ben if c.h[p] in (5, 6, 7)]; return len({c.h[p] for p in x}) == 3, x, "benefics in 5th, 6th and 7th"
@rule("Ashubhamala", "wealth", "classical", sensitive=True, src="Phaladeepika 6")
def _(c): x = [p for p in c.mal if c.h[p] in (6, 8, 12)]; return len({c.h[p] for p in x}) == 3, x, "malefics in 6th, 8th and 12th"
@rule("Bahudravyarjana", "wealth", "simplified", src="Jataka Parijata 10")
def _(c): return c.h[c.L[1]] == 2 and c.h[c.L[2]] == 11 and c.h[c.L[11]] == 1, [c.L[1], c.L[2], c.L[11]], "lagna lord in 2nd, 2nd lord in 11th, 11th lord in lagna"
@rule("Balya Dhana (early wealth)", "wealth", "simplified", src="Jataka Parijata 10")
def _(c): return c.h[c.L[2]] in KENDRA and c.strong(c.L[2]), [c.L[2]], "strong 2nd lord in a kendra: money early in life"
@rule("Madhya Vayasi Dhana (mid-life wealth)", "wealth", "simplified", src="Jataka Parijata 10")
def _(c): return c.h[c.L[2]] in (2, 5, 8, 11) and not c.weak(c.L[2]), [c.L[2]], "2nd lord in a panaphara house: money in middle life"
@rule("Anthya Vayasi Dhana (late wealth)", "wealth", "simplified", src="Jataka Parijata 10")
def _(c): return c.h[c.L[2]] in (3, 6, 9, 12) and not c.weak(c.L[2]), [c.L[2]], "2nd lord in an apoklima house: money later in life"
for _k, _n in ((3, "Bhratrumooladdhana (wealth via siblings)"), (4, "Matrumooladdhana (via mother)"), (9, "Pitrimooladdhana (via father)"),
               (5, "Putramooladdhana (via children)"), (6, "Satrumooladdhana (via rivals or service)"), (7, "Kalatramooladdhana (via spouse)")):
    def _mk(k=_k):
        def f(c): return c.link(c.L[2], c.L[k]) and c.link(c.L[1], c.L[2]) and not c.weak(c.L[2]), [c.L[1], c.L[2], c.L[k]], f"lagna lord, 2nd lord and house {k} lord linked"
        return f
    rule(_n, "wealth", "simplified", src="Jataka Parijata 10")(_mk())
@rule("Amaranantha Dhana", "wealth", "uncertain", src="Jataka Parijata 10")
def _(c): x = c.occ(2); return len([p for p in x if p in SEVEN]) >= 3 or (c.h["Jupiter"] == 2 and c.strong("Jupiter")), x, "2nd house heavily occupied, or strong Jupiter in the 2nd"
@rule("Ayatnadhanalabha (easy money)", "wealth", "simplified", src="Jataka Parijata 10")
def _(c): return c.h[c.L[1]] == 2 and c.h[c.L[2]] == 1, [c.L[1], c.L[2]], "lagna and 2nd lords exchange places"
@rule("Indu Lagna Dhana", "wealth", "classical", src="Phaladeepika 6 (Indu lagna)")
def _(c):
    K = {"Sun": 30, "Moon": 16, "Mars": 6, "Mercury": 8, "Jupiter": 10, "Venus": 12, "Saturn": 1}
    n = (K[SIGN_LORD[c.from_(c.asc, 9)]] + K[SIGN_LORD[c.from_(c.s["Moon"], 9)]]) % 12 or 12
    il = c.from_(c.s["Moon"], n)
    x = [p for p in c.ben if c.s[p] in (il, (il + 10) % 12)]
    return bool(x), x, f"Indu lagna in {SIGNS[il]}; benefic in it or 11th from it"
# ---------------- Moon and Sun (BPHS 37-38)
@rule("Shakata Bhanga", "chandra", "classical", src="BPHS 37")
def _(c): return (c.s["Moon"] - c.s["Jupiter"]) % 12 in (5, 7, 11) and c.h["Moon"] in KENDRA, ["Moon", "Jupiter"], "Shakata pattern cancelled: Moon in a kendra from the lagna"
@rule("Adhama (Moon in kendra from Sun)", "chandra", "classical", src="BPHS 37")
def _(c): return (c.s["Moon"] - c.s["Sun"]) % 12 in (0, 3, 6, 9), ["Moon", "Sun"], "Moon in a kendra from the Sun: modest means and skill"
@rule("Sama (Moon panaphara from Sun)", "chandra", "classical", src="BPHS 37")
def _(c): return (c.s["Moon"] - c.s["Sun"]) % 12 in (1, 4, 7, 10), ["Moon", "Sun"], "Moon in a panaphara from the Sun: middling means"
@rule("Varishtha (Moon apoklima from Sun)", "chandra", "classical", src="BPHS 37")
def _(c): return (c.s["Moon"] - c.s["Sun"]) % 12 in (2, 5, 8, 11), ["Moon", "Sun"], "Moon in an apoklima from the Sun: best of the three"
@rule("Chandra Vasumati", "chandra", "classical", src="BPHS 37")
def _(c): x = [p for p in c.ben if p != "Moon" and (c.s[p] - c.s["Moon"]) % 12 + 1 in UPA]; return len(x) >= 2, x, "benefics in upachayas from the Moon"
@rule("Chandra Amala", "chandra", "classical", src="BPHS 37")
def _(c): x = [p for p in c.ben if p != "Moon" and (c.s[p] - c.s["Moon"]) % 12 == 9]; return bool(x) and not any((c.s[p] - c.s["Moon"]) % 12 == 9 for p in c.mal), x, "only benefics in the 10th from the Moon"
@rule("Surya Adhi", "surya", "simplified", src="BPHS 38")
def _(c): x = [p for p in c.ben if (c.s[p] - c.s["Sun"]) % 12 in (5, 6, 7)]; return len(x) >= 1, x, "benefic 6th, 7th or 8th from the Sun"
@rule("Vanchana Chora Bhiti", "mind", "uncertain", True, "Jataka Parijata")
def _(c): return any(c.h[p] == 1 for p in ("Saturn", "Rahu", "Ketu", "Mars")) and c.weak("Moon") and any(c.sees(p, "Moon") for p in ("Saturn", "Mars")), ["Moon"], "malefic in lagna, weak Moon seen by malefics (fear of being cheated)"

# ---------------- property and home
@rule("Vichitra Saudha Prakara (fine house)", "property", "simplified", src="Jataka Parijata 12")
def _(c): return c.h[c.L[4]] in KENDRA and bool(c.ben_on(4)) and (c.link("Jupiter", c.L[4]) or c.sees("Jupiter", c.L[4])), [c.L[4], "Jupiter"], "4th lord in a kendra, benefic on the 4th, Jupiter linked"
@rule("Ayatna Griha Prapti (house without effort)", "property", "simplified", src="Jataka Parijata 12")
def _(c): return c.h[c.L[1]] == 1 and c.h[c.L[7]] == 1 and bool(c.ben_on(4)), [c.L[1], c.L[7]], "lagna and 7th lords in the lagna, benefic on the 4th"
@rule("Grihanasha (loss of house)", "property", "simplified", True, "Jataka Parijata 12")
def _(c): return c.h[c.L[4]] in DUS and bool(c.mal_on(4)) and not c.ben_on(4), [c.L[4]], "4th lord in a hidden house, only malefics on the 4th"
@rule("Bandhu Pujya (respected by relatives)", "family", "simplified", src="Jataka Parijata 12")
def _(c): return (c.sees("Jupiter", c.L[4]) or c.s["Jupiter"] == c.sign_of_house(4)) and c.h[c.L[4]] not in DUS, ["Jupiter", c.L[4]], "Jupiter on the 4th or its lord, 4th lord not hidden"
@rule("Bandhubhis Tyakta (left by relatives)", "family", "simplified", True, "Jataka Parijata 12")
def _(c): return c.h[c.L[4]] in DUS and c.with_any(c.L[4], c.mal) and not c.ben_on(4), [c.L[4]], "4th lord with malefics in a hidden house"
@rule("Matrika Sampatti (mother's property)", "property", "simplified", src="classical")
def _(c): return c.link(c.L[4], "Moon") and c.link(c.L[4], c.L[2]) and not c.weak(c.L[4]), [c.L[4], "Moon", c.L[2]], "4th lord linked with the Moon and the 2nd lord"
@rule("Bhoomi Nasha (loss of land)", "property", "simplified", True, "classical")
def _(c): return c.weak("Mars") and c.h[c.L[4]] in DUS, ["Mars", c.L[4]], "weak Mars and 4th lord in a hidden house"
@rule("Vahana Nasha (vehicle loss)", "property", "simplified", True, "classical")
def _(c): return c.weak("Venus") and c.h[c.L[4]] in DUS and bool(c.mal_on(4)), ["Venus", c.L[4]], "weak Venus, 4th lord hidden, malefic on 4th"

# ---------------- marriage (sensitive ones flagged)
def _sev(c): return c.L[7]
@rule("Vivaha (marriage indicated)", "info", "simplified", src="BPHS 18")
def _(c): return not c.weak(_sev(c)) and not c.weak("Venus"), [_sev(c), "Venus"], "7th lord and Venus not weak"
@rule("Sheeghra Vivaha (early marriage)", "marriage", "simplified", src="BPHS 18")
def _(c): return (c.h["Venus"] in KENDRA or c.h[_sev(c)] in KENDRA) and bool(c.ben_on(7)) and not c.mal_on(7) and not c.sees("Saturn", "Venus") and c.s["Saturn"] not in (c.s["Venus"], c.s[_sev(c)]), ["Venus", _sev(c)], "Venus or 7th lord in a kendra, benefic and no malefic on the 7th, Saturn away"
@rule("Vilambita Vivaha (late marriage)", "marriage", "simplified", src="BPHS 18")
def _(c): return c.h["Saturn"] == 7 or ((c.sees("Saturn", _sev(c)) or c.s["Saturn"] == c.s[_sev(c)]) and (c.sees("Saturn", "Venus") or c.s["Saturn"] == c.s["Venus"])), ["Saturn", _sev(c), "Venus"], "Saturn in the 7th, or on both the 7th lord and Venus"
@rule("Satkalatra (good spouse)", "marriage", "simplified", src="BPHS 18")
def _(c): return c.strong(_sev(c)) and c.h[_sev(c)] not in DUS and bool(c.ben_on(7)) and not c.weak("Venus"), [_sev(c), "Venus"], "strong 7th lord not hidden, benefic on the 7th, Venus not weak"
@rule("Kalatra Sukha / Dampatya Sukha", "marriage", "simplified", src="BPHS 18")
def _(c): return c.in_kk(_sev(c)) and not c.weak(_sev(c)) and c.strong("Venus"), [_sev(c), "Venus"], "7th lord in kendra/trine, strong Venus"
@rule("Kalatra Nasha / Vivaha Bhanga / Dampatya Viyoga (separation risk)", "marriage", "simplified", True, "BPHS 18")
def _(c): return c.h[_sev(c)] in DUS and c.with_any(_sev(c), c.mal) and (c.weak("Venus") or bool(c.mal_on(7))), [_sev(c), "Venus"], "7th lord in a hidden house with malefics, Venus weak or malefic on 7th"
@rule("Dvivivaha / Punarvivaha (second marriage)", "marriage", "simplified", True, "BPHS 18")
def _(c): dual = c.s[_sev(c)] in DUAL and c.s["Venus"] in DUAL; return dual and bool(c.mal_on(7)), [_sev(c), "Venus"], "7th lord and Venus in dual signs, malefic on the 7th"
@rule("Bahu Stree (many partners)", "marriage", "uncertain", True, "BPHS 18")
def _(c): return c.strong(_sev(c)) and c.s["Venus"] in DUAL and len(c.occ(7)) >= 2, [_sev(c), "Venus"], "strong 7th lord, Venus in a dual sign, several planets in 7th"
@rule("Jara (affairs)", "marriage", "uncertain", True, "Jataka Parijata 14")
def _(c): return c.s["Venus"] == c.s["Mars"] and (c.h["Venus"] in (7, 12) or c.sees("Saturn", "Venus")), ["Venus", "Mars"], "Venus with Mars in the 7th or 12th or seen by Saturn"
@rule("Jarajaputra", "marriage", "uncertain", True, "Jataka Parijata 14")
def _(c): return c.h["Moon"] in KENDRA and not c.sees("Jupiter", "Moon") and c.s["Sun"] == c.s["Moon"], ["Moon", "Sun"], "classical pattern on parentage; definitions vary"
@rule("Bhaga Chumbana", "marriage", "uncertain", True, "Jataka Parijata 14")
def _(c): return c.h["Venus"] == 7 and c.s["Venus"] in (c.s["Mars"], c.s["Saturn"]), ["Venus"], "Venus in the 7th with Mars or Saturn"
@rule("Bharyasaha Vyabhichara", "marriage", "uncertain", True, "Jataka Parijata 14")
def _(c): return c.s[_sev(c)] == c.s["Venus"] and c.with_any("Venus", {"Mars", "Rahu"}) and c.h["Venus"] in (7, 12), [_sev(c), "Venus"], "7th lord with Venus and Mars/Rahu in the 7th or 12th"
@rule("Kalatrashanda", "marriage", "uncertain", True, "Jataka Parijata 14")
def _(c): return c.s["Venus"] == c.s["Saturn"] and c.h["Venus"] in (6, 8, 12), ["Venus", "Saturn"], "Venus with Saturn in a hidden house"
@rule("Vikalangapatni", "marriage", "uncertain", True, "Jataka Parijata 14")
def _(c): return c.h["Venus"] in (5, 9) and any(c.sees(p, "Venus") for p in ("Mars", "Saturn", "Rahu")), ["Venus"], "Venus in a trine seen by malefics"
@rule("Putrakalatraheena", "marriage", "uncertain", True, "Jataka Parijata 14")
def _(c): return c.h[c.L[5]] in DUS and c.h[_sev(c)] in DUS and c.weak("Venus") and c.weak("Jupiter"), [c.L[5], _sev(c)], "5th and 7th lords hidden, Venus and Jupiter weak"

# ---------------- children (BPHS 19-20), curses (BPHS putra-shapa chapter)
@rule("Putra Sukha / Satputra", "children", "simplified", src="BPHS 19")
def _(c): return not c.weak(c.L[5]) and not c.weak("Jupiter") and bool(c.ben_on(5)), [c.L[5], "Jupiter"], "5th lord and Jupiter not weak, benefic on the 5th"
@rule("Bahuputra (several children)", "children", "simplified", src="BPHS 19")
def _(c): return c.strong(c.L[5]) and c.strong("Jupiter") and len(c.ben_on(5)) >= 2, [c.L[5], "Jupiter"], "strong 5th lord and Jupiter, two benefics on the 5th"
@rule("Ekaputra (one child)", "children", "uncertain", src="BPHS 19")
def _(c): return c.s[c.L[5]] in (1, 4, 7, 10) and len(c.ben_on(5)) <= 1 and not c.weak(c.L[5]), [c.L[5]], "5th lord in a fixed sign, little help on the 5th"
@rule("Dattaputra (adoption)", "children", "simplified", True, "BPHS 19")
def _(c): return c.s["Saturn"] == c.s["Mercury"] and c.h["Saturn"] == 5 or (c.h[c.L[5]] in DUS and c.with_any(c.L[5], {"Saturn", "Mercury"})), [c.L[5], "Saturn", "Mercury"], "Saturn and Mercury on the 5th or with its lord"
@rule("Anapatya / Aputra / Vamsacheda (children delayed or denied)", "children", "simplified", True, "BPHS 19")
def _(c): return c.h[c.L[5]] in DUS and c.weak("Jupiter") and bool(c.mal_on(5)) and not c.ben_on(5), [c.L[5], "Jupiter"], "5th lord hidden, Jupiter weak, only malefics on the 5th"
@rule("Kalanirdeshat Putra (time of child)", "info", "simplified", src="BPHS 19")
def _(c): return True, [c.L[5], "Jupiter"], f"child timing read in periods of the 5th lord {c.L[5]} and Jupiter"
@rule("Kalanirdeshat Putranasha", "children", "uncertain", True, "BPHS 19")
def _(c): return c.h[c.L[5]] in DUS and c.with_any(c.L[5], c.mal), [c.L[5]], "5th lord hidden with malefics (care in its periods)"
@rule("Sarpashapa", "curse", "classical", True, "BPHS putra-shapa")
def _(c): return c.h["Rahu"] == 5 and c.sees("Mars", "Rahu"), ["Rahu", "Mars"], "Rahu in the 5th seen by Mars"
@rule("Pitrishapa Sutakshaya", "curse", "classical", True, "BPHS putra-shapa")
def _(c): return c.h["Sun"] == 5 and c.dig("Sun") == "debilitated" and c.with_any("Sun", {"Saturn", "Rahu", "Mars"}), ["Sun"], "debilitated Sun in the 5th with malefics"
@rule("Matrushapa Sutakshaya", "curse", "classical", True, "BPHS putra-shapa")
def _(c): return c.h["Moon"] == 5 and c.weak("Moon") and c.with_any("Moon", c.mal), ["Moon"], "weak Moon in the 5th with malefics"
@rule("Bhratrishapa Sutakshaya", "curse", "classical", True, "BPHS putra-shapa")
def _(c): return c.h["Rahu"] == 5 and c.s["Mars"] == c.s["Rahu"] and c.h[c.L[3]] == 8, ["Mars", "Rahu", c.L[3]], "Mars and Rahu in the 5th, 3rd lord in the 8th"
@rule("Pretashapa", "curse", "classical", True, "BPHS putra-shapa")
def _(c): return c.h["Sun"] == 5 and c.s["Saturn"] == c.s["Sun"] and c.h["Moon"] == 7 and c.h["Rahu"] == 1 and c.h["Jupiter"] == 12, ["Sun", "Saturn", "Moon", "Rahu", "Jupiter"], "Sun and Saturn in 5th, Moon 7th, Rahu lagna, Jupiter 12th"

# ---------------- mother, siblings
@rule("Matru Sneha (mother's affection)", "family", "simplified", src="BPHS 12")
def _(c): return c.link(c.L[1], c.L[4]) and not c.weak("Moon") and c.h[c.L[4]] not in DUS, [c.L[1], c.L[4], "Moon"], "lagna and 4th lords linked, 4th lord not hidden, Moon not weak"
@rule("Matru Shatrutva (friction with mother)", "family", "simplified", True, "BPHS 12")
def _(c): return c.h[c.L[4]] in DUS and c.with_any(c.L[4], c.mal), [c.L[4]], "4th lord hidden with malefics"
@rule("Matrudeerghayu (mother's long life)", "longevity", "simplified", True, "BPHS 12")
def _(c): return c.strong(c.L[4]) and c.strong("Moon"), [c.L[4], "Moon"], "strong 4th lord and Moon"
@rule("Matrunasha (danger to mother)", "longevity", "simplified", True, "BPHS 12")
def _(c): return c.weak("Moon") and c.h[c.L[4]] in DUS and bool(c.mal_on(4)), ["Moon", c.L[4]], "weak Moon, 4th lord hidden, malefic on the 4th"
@rule("Bhratru Vriddhi (siblings thrive)", "family", "simplified", src="BPHS 15")
def _(c): return not c.weak(c.L[3]) and not c.weak("Mars") and bool(c.ben_on(3)), [c.L[3], "Mars"], "3rd lord and Mars not weak, benefic on the 3rd"
@rule("Sodaranasha (sibling loss)", "longevity", "simplified", True, "BPHS 15")
def _(c): return c.h[c.L[3]] in DUS and c.weak("Mars") and bool(c.mal_on(3)), [c.L[3], "Mars"], "3rd lord hidden, weak Mars, malefic on the 3rd"
@rule("Ekabhagini (one sister)", "family", "uncertain", src="BPHS 15")
def _(c): return c.s[c.L[3]] in (1, 3, 5, 9, 11) and c.s["Moon"] == c.s[c.L[3]], [c.L[3], "Moon"], "3rd lord in a female sign with the Moon"
@rule("Dwadasha / Saptasankhya Sahodara (many siblings)", "family", "uncertain", src="BPHS 15")
def _(c): return c.strong(c.L[3]) and c.strong("Mars") and c.sees("Jupiter", c.L[3]), [c.L[3], "Mars", "Jupiter"], "strong 3rd lord and Mars, Jupiter on the 3rd lord"

# ---------------- mind, speech, character
@rule("Buddhi Maturya (sharp mind)", "mind", "simplified", src="Jataka Parijata 15")
def _(c): return c.in_kk(c.L[5]) and c.with_any(c.L[5], c.ben) and not c.weak("Jupiter"), [c.L[5], "Jupiter"], "5th lord with benefics in kendra/trine, Jupiter not weak"
@rule("Teevra Buddhi (quick mind)", "mind", "simplified", src="Jataka Parijata 15")
def _(c): return c.strong(c.L[5]) and c.strong("Mercury") and c.h[c.L[5]] not in DUS, [c.L[5], "Mercury"], "strong 5th lord (not hidden) and Mercury"
@rule("Buddhi Jada / Jada (slow learning)", "mind", "simplified", True, "Jataka Parijata 15")
def _(c): return c.h[c.L[5]] in DUS and c.with_any(c.L[5], {"Saturn", "Rahu"}) and c.weak("Mercury"), [c.L[5], "Mercury"], "5th lord hidden with Saturn/Rahu, Mercury weak"
@rule("Yukti Samanvita Vagmi (skilled speaker)", "mind", "simplified", src="Jataka Parijata 15")
def _(c): return c.in_kk(c.L[2]) and (c.link(c.L[2], "Jupiter") or c.link(c.L[2], "Mercury")), [c.L[2], "Jupiter", "Mercury"], "2nd lord in kendra/trine linked with Jupiter or Mercury"
@rule("Sumukha (pleasant face and speech)", "mind", "simplified", src="Jataka Parijata 15")
def _(c): return c.h[c.L[2]] in KENDRA and bool(c.ben_on(2)), [c.L[2]], "2nd lord in a kendra, benefic on the 2nd"
@rule("Durmukha / Nishturabhashi (harsh speech)", "mind", "simplified", True, "Jataka Parijata 15")
def _(c): return bool(c.mal_on(2)) and not c.ben_on(2) and c.with_any(c.L[2], c.mal), [c.L[2]], "only malefics on the 2nd, 2nd lord with malefics"
@rule("Parihasaka (witty)", "mind", "uncertain", src="Jataka Parijata 15")
def _(c): return c.h["Mercury"] == 2 or (c.s["Mercury"] == c.s[c.L[2]] and c.s["Mercury"] in (2, 5)), ["Mercury"], "Mercury on the 2nd or with its lord in its own sign"
@rule("Asatyavadi (untruthful)", "mind", "uncertain", True, "Jataka Parijata 15")
def _(c): return c.with_any(c.L[2], {"Saturn", "Rahu"}) and c.weak("Mercury") and not c.ben_on(2), [c.L[2]], "2nd lord with Saturn/Rahu, weak Mercury, no benefic on 2nd"
@rule("Mooka (speech impairment)", "body", "uncertain", True, "Jataka Parijata 15")
def _(c): return c.h[c.L[2]] == 8 and c.s["Jupiter"] == c.s[c.L[2]], [c.L[2], "Jupiter"], "2nd lord with Jupiter in the 8th"
@rule("Vakchalana (stammer)", "body", "uncertain", True, "Jataka Parijata 15")
def _(c): return c.weak("Mercury") and c.with_any("Mercury", {"Saturn", "Rahu", "Ketu"}) and c.h["Mercury"] in (2, 6, 8, 12), ["Mercury"], "weak Mercury with a node or Saturn in 2/6/8/12"
@rule("Yuddha Praveena (good fighter)", "mind", "simplified", src="Jataka Parijata 15")
def _(c): return c.strong(c.L[3]) and c.strong("Mars") and c.h["Mars"] in KENDRA | {3, 11}, [c.L[3], "Mars"], "strong 3rd lord and Mars"
@rule("Yuddhat Purva Dridhachitta (firm before a fight)", "mind", "uncertain", src="Jataka Parijata 15")
def _(c): return c.strong("Mars") and (c.s["Mars"] - c.asc) % 12 + 1 in (1, 10), ["Mars"], "strong Mars in lagna or 10th"
@rule("Yuddhat Pashchad Druta (wavers after a fight)", "mind", "uncertain", src="Jataka Parijata 15")
def _(c): return c.weak("Mars") and c.h["Mars"] in (12, 6, 8), ["Mars"], "weak Mars in a hidden house"
@rule("Kapata (deceit)", "mind", "uncertain", True, "Jataka Parijata 15")
def _(c): return c.with_any(c.L[4], {"Saturn", "Rahu"}) and c.h[c.L[4]] in DUS and c.weak("Jupiter"), [c.L[4]], "4th lord with Saturn/Rahu in a hidden house, weak Jupiter"
@rule("Nishkapata (honest)", "mind", "simplified", src="Jataka Parijata 15")
def _(c): return c.s["Jupiter"] == c.sign_of_house(4) or c.sees("Jupiter", c.L[4]), ["Jupiter", c.L[4]], "Jupiter on the 4th or its lord"
@rule("Annadana (feeds others)", "mind", "simplified", src="Jataka Parijata 15")
def _(c): return c.with_any(c.L[2], c.ben) and c.strong("Jupiter"), [c.L[2], "Jupiter"], "2nd lord with benefics, strong Jupiter"
@rule("Bhojana Saukhya (good food)", "body", "simplified", src="Jataka Parijata 15")
def _(c): return not c.weak(c.L[2]) and bool(c.ben_on(2)), [c.L[2]], "2nd lord not weak, benefic on the 2nd"
@rule("Parannabhojana (lives on others' food)", "body", "uncertain", True, "Jataka Parijata 15")
def _(c): return c.h[c.L[2]] in DUS and c.weak(c.L[2]), [c.L[2]], "weak 2nd lord in a hidden house"
@rule("Shraddhannabhukta", "body", "uncertain", True, "Jataka Parijata 15")
def _(c): return c.h[c.L[12]] == 2 and c.with_any(c.L[12], {"Saturn", "Rahu"}), [c.L[12]], "12th lord in the 2nd with Saturn/Rahu"
@rule("Dhatrutva (generous giver)", "mind", "simplified", src="Jataka Parijata 15")
def _(c): return (c.link(c.L[9], "Jupiter") or c.link(c.L[11], "Venus")) and c.strong(c.L[9]), [c.L[9], "Jupiter"], "strong 9th lord linked with Jupiter"
@rule("Sada Sanchara (always travelling)", "mind", "simplified", src="Jataka Parijata 15")
def _(c): return c.s[c.L[1]] in MOVABLE and (c.h[c.L[1]] in (9, 12) or c.link(c.L[1], c.L[12])), [c.L[1]], "lagna lord in a movable sign, linked with the 9th/12th"
@rule("Pamara (low conduct)", "mind", "uncertain", True, "Phaladeepika 6")
def _(c): return c.dig(c.L[1]) == "debilitated" and c.h[c.L[1]] in DUS and not c.ben_on(1), [c.L[1]], "lagna lord debilitated in a hidden house"
@rule("Apakeerti (disrepute)", "mind", "simplified", True, "Phaladeepika 6")
def _(c): return c.h[c.L[10]] in DUS and bool(c.mal_on(10)) and not c.ben_on(10), [c.L[10]], "10th lord hidden, only malefics on the 10th"
@rule("Dushkriti (wrong deeds)", "mind", "uncertain", True, "Phaladeepika 6")
def _(c): return c.h[c.L[9]] in DUS and c.with_any(c.L[9], c.mal) and bool(c.mal_on(9)), [c.L[9]], "9th lord hidden with malefics"
@rule("Kuhu", "bhava", "simplified", True, "Phaladeepika 6")
def _(c): return c.h[c.L[4]] in DUS and bool(c.mal_on(4)) and c.weak(c.L[4]), [c.L[4]], "weak 4th lord hidden, malefic on the 4th"
@rule("Bandhana (confinement)", "mind", "classical", True, "Phaladeepika 6")
def _(c):
    pairs = [(2, 12), (5, 9), (4, 10), (3, 11), (6, 8), (1, 7)]
    cnt = lambda k: len([p for p in NINE if c.h[p] == k])
    hit = [f"{a}/{b}" for a, b in pairs if cnt(a) and cnt(a) == cnt(b)]
    return len(hit) >= 2, [], f"equal numbers of planets on paired sides of the lagna ({', '.join(hit)})"
@rule("Atmakaraka Bandhana", "jaimini", "uncertain", True, "Jaimini")
def _(c): from jaimini import chara_karakas; ak = chara_karakas({p: c.lon[p] for p in SEVEN})[0]["planet"]; return c.with_any(ak, {"Saturn", "Rahu"}) and c.h[ak] in DUS, [ak], "Atmakaraka with Saturn/Rahu in a hidden house"
@rule("Matibhramana (confused mind)", "mind", "simplified", True, "Jataka Parijata 15")
def _(c): return c.weak("Moon") and c.weak("Mercury") and (c.with_any("Moon", {"Rahu", "Saturn"}) or c.with_any("Mercury", {"Rahu", "Saturn"})), ["Moon", "Mercury"], "weak Moon and Mercury with Rahu or Saturn"

# ---------------- body and health (care only)
@rule("Sharira Saukhya (good health)", "body", "simplified", src="Jataka Parijata 8")
def _(c): return c.strong(c.L[1]) and c.h[c.L[1]] in KENDRA | KONA and not c.weak("Jupiter"), [c.L[1]], "strong lagna lord in kendra/trine"
@rule("Dehapushti (well-built body)", "body", "simplified", src="Jataka Parijata 8")
def _(c): return c.s[c.L[1]] in MOVABLE and c.sees("Jupiter", c.L[1]), [c.L[1], "Jupiter"], "lagna lord in a movable sign seen by Jupiter"
@rule("Dehasthaulya (heavy build)", "body", "simplified", src="Jataka Parijata 8")
def _(c): return c.s[c.L[1]] in WATERY and (c.s["Jupiter"] in WATERY or c.h["Jupiter"] == 1), [c.L[1], "Jupiter"], "lagna lord and Jupiter in watery signs"
@rule("Krishanga (thin build)", "body", "simplified", True, "Jataka Parijata 8")
def _(c): return c.s[c.L[1]] in {0, 4, 8} and c.h[c.L[1]] in DUS, [c.L[1]], "lagna lord in a fiery sign in a hidden house"
@rule("Dehakashta (bodily trouble)", "body", "simplified", True, "Jataka Parijata 8")
def _(c): return c.h[c.L[1]] in DUS and c.with_any(c.L[1], c.mal), [c.L[1]], "lagna lord with malefics in a hidden house"
@rule("Rogagrastha (prone to illness)", "body", "simplified", True, "Jataka Parijata 8")
def _(c): return c.h[c.L[1]] in DUS and c.weak(c.L[1]) and bool(c.mal_on(1)), [c.L[1]], "weak lagna lord hidden, malefic on the lagna"

# ---------------- longevity and arishta (BPHS 44-45), sensitive
@rule("Ayu (BPHS three-pair method)", "info", "classical", True, "BPHS 44")
def _(c):
    from classical import special_lagnas
    hl = int(special_lagnas(c.b)["hora_lagna"]["longitude"] // 30)
    def kind(a, b):
        t = lambda s_: 0 if s_ in MOVABLE else 1 if s_ in FIXED else 2
        x, y = t(a), t(b)
        return "long" if (x, y) in ((0, 0), (1, 2), (2, 1)) else "middle" if (x, y) in ((0, 2), (2, 0), (1, 1)) else "short"
    votes = [kind(c.asc, c.s[c.L[8]]), kind(c.s["Moon"], c.s["Saturn"]), kind(c.asc, hl)]
    best = max(set(votes), key=votes.count)
    return True, [c.L[1], c.L[8], "Moon", "Saturn"], f"three pairs say {votes}: span class {best} (Alpayu short / Madhyayu middle / Purnayu long)"
@rule("Balarishta (childhood danger)", "longevity", "classical", True, "BPHS 9")
def _(c): return c.h["Moon"] in DUS and any(c.sees(p, "Moon") or c.s[p] == c.s["Moon"] for p in ("Mars", "Saturn", "Rahu")) and not c.sees("Jupiter", "Moon"), ["Moon"], "Moon in a hidden house with or seen by malefics, no Jupiter"
@rule("Arishta Bhanga / Balarishta Bhanga", "longevity", "classical", True, "BPHS 9")
def _(c):
    bal = c.h["Moon"] in DUS and any(c.sees(p, "Moon") or c.s[p] == c.s["Moon"] for p in ("Mars", "Saturn", "Rahu")) and not c.sees("Jupiter", "Moon")
    return bal and ((c.h["Jupiter"] in KENDRA and c.strong("Jupiter")) or (c.strong(c.L[1]) and c.h[c.L[1]] in KENDRA)), ["Jupiter", c.L[1]], "Balarishta present, cancelled by a strong Jupiter or lagna lord in a kendra"
@rule("Mriti (8th-house stress)", "longevity", "uncertain", True, "Phaladeepika 6")
def _(c): return c.weak(c.L[8]) and c.h[c.L[8]] in (1, 7) and bool(c.mal_on(8)), [c.L[8]], "weak 8th lord in lagna or 7th, malefic on the 8th"

# ---------------- Jaimini
def _jai(c):
    from jaimini import jaimini
    return jaimini(c.v, c.b.utc(), "2026-01-01")
@rule("Arudha Raja", "jaimini", "simplified", src="Jaimini")
def _(c): j = _jai(c); al = SIGNS.index(j["arudha_padas"]["AL"]["sign"]); x = [p for p in c.ben if (c.s[p] - al) % 12 in (0, 3, 6, 9)]; return len(x) >= 2, x, "benefics in kendras from the arudha lagna"
@rule("Arudha-Darapada (AL and A7 friendly)", "info", "classical", src="Jaimini")
def _(c): j = _jai(c); a = SIGNS.index(j["arudha_padas"]["AL"]["sign"]); d = SIGNS.index(j["arudha_padas"]["A7"]["sign"]); return (d - a) % 12 in (0, 3, 6, 9, 4, 8), [], "A7 in a kendra or trine from AL"
@rule("Arudha Daridra", "jaimini", "simplified", True, "Jaimini")
def _(c): j = _jai(c); al = SIGNS.index(j["arudha_padas"]["AL"]["sign"]); g = len([p for p in NINE if c.s[p] == (al + 10) % 12]); l_ = len([p for p in NINE if c.s[p] == (al + 11) % 12]); return l_ > g, [], "more planets 12th from AL than 11th (spends beyond earning)"
@rule("Arudha Kemadruma", "jaimini", "simplified", src="Jaimini")
def _(c): j = _jai(c); al = SIGNS.index(j["arudha_padas"]["AL"]["sign"]); return not any(c.s[p] in ((al + 1) % 12, (al + 11) % 12) for p in SEVEN), [], "no planet 2nd or 12th from AL"
@rule("Upapada Kemadruma", "jaimini", "simplified", True, "Jaimini")
def _(c): j = _jai(c); ul = SIGNS.index(j["upapada"]["sign"]); return not any(c.s[p] in ((ul + 1) % 12, (ul + 11) % 12) for p in SEVEN), [], "no planet 2nd or 12th from the Upapada"
@rule("Karakamsha Kemadruma", "jaimini", "simplified", src="Jaimini")
def _(c): j = _jai(c); k = SIGNS.index(j["karakamsa"]) if j["karakamsa"] in SIGNS else -1; return k >= 0 and not any(c.nav[p] in ((k + 1) % 12, (k + 11) % 12) for p in SEVEN), [], "no planet 2nd or 12th from karakamsha in the navamsa"
@rule("Karakamsha Pravrajya", "jaimini", "simplified", src="Jaimini")
def _(c): j = _jai(c); k = SIGNS.index(j["karakamsa"]) if j["karakamsa"] in SIGNS else -1; return k >= 0 and sum(1 for p in SEVEN if c.nav[p] == k) >= 4, [], "four or more planets in the karakamsha"
@rule("Swamsha Raja", "jaimini", "simplified", src="Jaimini")
def _(c): j = _jai(c); k = SIGNS.index(j["karakamsa"]) if j["karakamsa"] in SIGNS else -1; x = [p for p in c.ben if c.nav[p] in (k, (k + 3) % 12, (k + 6) % 12, (k + 9) % 12)]; return len(x) >= 2, x, "benefics in kendras from the karakamsha (navamsa)"
@rule("Hora / Ghati Lagna Raja", "jaimini", "classical", src="BPHS 39")
def _(c):
    from classical import special_lagnas
    sl = special_lagnas(c.b); hl = int(sl["hora_lagna"]["longitude"] // 30); gl = int(sl["ghati_lagna"]["longitude"] // 30)
    x = [p for p in SEVEN if all(c.s[p] == t or c.aspects(p, t) for t in (c.asc, hl, gl))]
    return bool(x), x, "a planet joins or aspects lagna, hora lagna and ghati lagna together"
@rule("Bhava Lagna Raja", "jaimini", "uncertain", src="BPHS 39")
def _(c):
    from classical import special_lagnas
    bl = int(special_lagnas(c.b)["bhava_lagna"]["longitude"] // 30); x = [p for p in SEVEN if c.s[p] == bl and c.strong(p)]
    return bool(x), x, "strong planet in the bhava lagna"
@rule("Argala Raja / Shubha Argala", "jaimini", "simplified", src="Jaimini")
def _(c):
    a2 = [p for p in c.ben if c.h[p] in (2, 4, 11)]; ob = [p for p in c.mal if c.h[p] in (12, 10, 3)]
    return len(a2) >= 2 and len(ob) < len(a2), a2, "benefics give argala on the lagna (2, 4, 11) and are not blocked"


@rule("Dhana Yoga Bhanga", "wealth", "simplified", src="Phaladeepika 6")
def _(c):
    pairs = [(c.L[a], c.L[b_]) for a, b_ in ((2, 11), (1, 2), (2, 9), (2, 5), (11, 9), (11, 5)) if c.L[a] != c.L[b_] and c.link(c.L[a], c.L[b_])]
    bad = [pq for pq in pairs if c.badly(pq[0]) or c.badly(pq[1])]
    return bool(bad), sorted({m for pq in bad for m in pq}), "a wealth link (2nd/11th/5th/9th/1st lords) with a debilitated or combust planet (gives less)"
@rule("Hora Lagna Dhana", "wealth", "classical", src="BPHS 5 / Jaimini")
def _(c):
    from classical import special_lagnas
    hl = int(special_lagnas(c.b)["hora_lagna"]["longitude"] // 30); x = [p for p in c.ben if c.s[p] in (hl, (hl + 1) % 12, (hl + 10) % 12) or c.aspects(p, hl)]
    return len(x) >= 2, x, f"benefics on the hora lagna ({SIGNS[hl]}) or its 2nd/11th"
@rule("Sri Lagna Dhana", "wealth", "simplified", src="Jaimini")
def _(c):
    from points_more import special
    sl = SIGNS.index(special(c.b)["Sri Lagna"]["sign"]); x = [p for p in c.ben if c.s[p] in (sl, (sl + 1) % 12, (sl + 10) % 12)]
    return len(x) >= 2, x, f"benefic in or 2nd/11th from Sri lagna ({SIGNS[sl]})"
@rule("Raja Yoga Activation (timing)", "info", "classical", src="BPHS 34")
def _(c):
    mem = sorted({m for y in c.r["yogas"] if y["yoga"].startswith("Raja") and not y.get("cancelled_because") for m in y["members"]})
    return bool(mem), mem, f"raja yogas give results in the periods of {', '.join(mem) or 'none'}"


def run(b: BirthData, on: str = "2026-12-11") -> list[dict]:
    c = C(b, on); out = []
    for R in RULES:
        try:
            ok, mem, why = R["fn"](c)
        except Exception as e:
            ok, mem, why = False, [], f"error: {e}"
        out.append({"name": R["name"], "group": R["group"], "present": bool(ok), "members": mem, "why": why,
                    "conf": R["conf"], "sensitive": R["sensitive"], "source": R["src"]})
    return out


if __name__ == "__main__":
    rows = run(BirthData(1990, 3, 15, 10, 20, 5.5, 26.91, 75.79))  # fictional sample
    print(len(rows), "rules;", sum(r["present"] for r in rows), "present;", [r["name"] for r in rows if r["why"].startswith("error")])
