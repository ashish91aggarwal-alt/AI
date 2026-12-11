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

# ======================================================================================
# FIXES after the outside attack of 2026-12-11 (ChatGPT strict audit + BPHS 36 text, enjoylearningsanskrit.com chapter 36).
# A later rule with the same name replaces the earlier one. conf "bphs" = checked against the BPHS 36 text;
# "bvr" = per B.V. Raman's 300 Combinations as relayed by the outside audit (verify against the book).
DEEP = {"Sun": 10, "Moon": 33, "Mars": 298, "Mercury": 165, "Jupiter": 95, "Venus": 357, "Saturn": 200}


def _navdisp(c, p): return SIGN_LORD[c.nav[p]]
def _deep_ex(c, p): return p in DEEP and abs((c.lon[p] - DEEP[p] + 180) % 360 - 180) <= 5
def _dig_good(c, p): return c.dig(p) in ("exalted", "own", "moolatrikona_sign")
def _friendly(c, p): return c.dig(p) in ("exalted", "own", "moolatrikona_sign", "friend", "great_friend")
def _vaiseshika(c, p):
    """count of the ten vargas (dasavarga) where p is in own or exaltation sign: 2 Parijata, 3 Uttama, 4 Gopura, 5 Simhasana ..."""
    from vargas import VARGA_FN
    own = {"Sun": {4}, "Moon": {3}, "Mars": {0, 7}, "Mercury": {2, 5}, "Jupiter": {8, 11}, "Venus": {1, 6}, "Saturn": {9, 10}}
    n = 0
    for v in ("D1", "D2", "D3", "D7", "D9", "D10", "D12", "D16", "D30", "D60"):
        sg = VARGA_FN[v](c.lon[p])
        n += sg in own.get(p, set()) or sg == EXALT.get(p)
    return n
AMSA = {2: "Parijatamsa", 3: "Uttamamsa", 4: "Gopuramsa", 5: "Simhasanamsa", 6: "Paravatamsa", 7: "Devalokamsa", 8: "Brahmalokamsa", 9: "Airavatamsa", 10: "Sridhamamsa"}

# ---- BPHS 36, checked against the text
@rule("Shubha", "raja", "bphs", src="BPHS 36.1")
def _(c): x = [p for p in c.ben if c.h[p] in (1, 2, 12)]; return bool(x) and not any(c.h[p] in (1, 2, 12) for p in c.mal if p in SEVEN), x, "benefics in lagna, 2nd or 12th, no malefic there"
@rule("Ashubha", "raja", "bphs", True, "BPHS 36.1")
def _(c): x = [p for p in c.mal if p in SEVEN and c.h[p] in (1, 2, 12)]; return bool(x) and not any(c.h[p] in (1, 2, 12) for p in c.ben), x, "malefics in lagna, 2nd or 12th, no benefic there"
@rule("Gajakesari (BPHS full form)", "chandra", "bphs", src="BPHS 36.3-4")
def _(c):
    k = c.h["Jupiter"] in KENDRA or (c.s["Jupiter"] - c.s["Moon"]) % 12 in (0, 3, 6, 9)
    helped = any(c.s[p] == c.s["Jupiter"] or c.sees(p, "Jupiter") for p in c.ben if p != "Jupiter")
    ok = k and helped and not c.badly("Jupiter") and c.dig("Jupiter") not in ("enemy", "great_enemy")
    return ok, ["Jupiter", "Moon"], "Jupiter in a kendra from lagna or Moon, joined or seen by a benefic, not debilitated, combust or in an enemy sign"
@rule("Kahala", "raja", "bphs", src="BPHS 36.9-10")
def _(c):
    a = (c.s["Jupiter"] - c.s[c.L[4]]) % 12 in (0, 3, 6, 9) and c.L[4] != "Jupiter" and c.strong(c.L[1])
    b = _dig_good(c, c.L[4]) and c.s[c.L[4]] == c.s[c.L[10]] and c.L[4] != c.L[10]
    return a or b, [c.L[4], "Jupiter", c.L[1], c.L[10]], "4th lord and Jupiter in mutual kendras with a strong lagna lord, or dignified 4th lord with the 10th lord"
@rule("Kahala (Jataka Parijata variant)", "raja", "classical", src="Jataka Parijata 7.130")
def _(c): return c.L[4] != c.L[9] and (c.s[c.L[9]] - c.s[c.L[4]]) % 12 in (0, 3, 6, 9) and c.strong(c.L[1]), [c.L[4], c.L[9], c.L[1]], "4th and 9th lords in mutual kendras, lagna lord strong"
@rule("Chamara", "raja", "bphs", src="BPHS 36.11-12")
def _(c):
    a = c.dig(c.L[1]) == "exalted" and c.h[c.L[1]] in KENDRA and c.sees("Jupiter", c.L[1])
    b = any(len([p for p in c.ben if c.h[p] == k]) >= 2 for k in (1, 7, 9, 10))
    return a or b, [c.L[1], "Jupiter"], "exalted lagna lord in a kendra seen by Jupiter, or two benefics together in 1, 7, 9 or 10"
@rule("Shankha", "raja", "bphs", src="BPHS 36.13-14")
def _(c):
    a = c.strong(c.L[1]) and (c.s[c.L[6]] - c.s[c.L[5]]) % 12 in (0, 3, 6, 9) and c.L[5] != c.L[6]
    b = c.s[c.L[1]] in MOVABLE and c.s[c.L[10]] in MOVABLE and c.strong(c.L[9])
    return a or b, [c.L[1], c.L[5], c.L[6], c.L[10], c.L[9]], "strong lagna lord with 5th and 6th lords in mutual kendras, or lagna and 10th lords in movable signs with a strong 9th lord"
@rule("Bheri", "raja", "bphs", src="BPHS 36.15-16")
def _(c):
    a = c.strong(c.L[9]) and all(c.occ(k) for k in (1, 2, 7, 12))
    b = c.strong(c.L[9]) and all(c.h[p] in KENDRA for p in ("Venus", "Jupiter", c.L[1]))
    return a or b, [c.L[9], "Venus", "Jupiter", c.L[1]], "strong 9th lord and houses 1, 2, 7, 12 occupied; or Venus, Jupiter, lagna lord in kendras with a strong 9th lord"
@rule("Mridanga", "raja", "bphs", src="BPHS 36.17")
def _(c): x = [p for p in SEVEN if _dig_good(c, p) and c.in_kk(p)]; return c.strong(c.L[1]) and len(x) >= 2, x, "strong lagna lord, planets in own/exalted signs in kendras or trines"
@rule("Shrinatha", "raja", "bphs", src="BPHS 36.18")
def _(c): l7 = c.L[7]; return c.h[l7] == 10 and c.dig(l7) == "exalted" and c.s[c.L[10]] == c.s[c.L[9]] and c.L[10] != c.L[9], [l7, c.L[10], c.L[9]], "7th lord exalted in the 10th, 10th lord with the 9th lord (reading of the verse differs: some make the 10th lord exalted)"
@rule("Sarada", "raja", "bphs", src="BPHS 36.19-20")
def _(c):
    base = c.h[c.L[10]] == 5 and c.h["Mercury"] in KENDRA and c.s["Sun"] == 4 and c.strong("Sun")
    extra = any((c.s[p] - c.s["Moon"]) % 12 in (4, 8) for p in ("Jupiter", "Mercury")) or c.h["Mars"] == 11
    return base and extra, [c.L[10], "Mercury", "Sun"], "10th lord in 5th, Mercury in kendra, strong Sun in Leo, and Jupiter/Mercury trine from Moon or Mars in 11th"
@rule("Matsya", "raja", "bphs", src="BPHS 36.21-22")
def _(c):
    b19 = all(any(c.h[p] == k for p in c.ben) for k in (1, 9))
    mixed5 = any(c.h[p] == 5 for p in c.ben) and any(c.h[p] == 5 for p in c.mal)
    m48 = all(any(c.h[p] == k for p in c.mal if p in SEVEN) for k in (4, 8))
    return b19 and mixed5 and m48, [], "benefics in 1 and 9, mixed planets in 5, malefics in 4 and 8 (BVR variant differs on 1/9)"
@rule("Kurma", "raja", "bphs", src="BPHS 36.23-24")
def _(c):
    b = [p for p in c.ben if c.h[p] in (5, 6, 7) and _friendly(c, p)]; m = [p for p in c.mal if p in SEVEN and c.h[p] in (1, 3, 11) and _dig_good(c, p)]
    return len({c.h[p] for p in b}) >= 2 and len(m) >= 1, b + m, "dignified benefics in 5-7 and dignified malefics in 1, 3, 11"
@rule("Lakshmi (BPHS)", "wealth", "bphs", src="BPHS 36.27-28")
def _(c): return c.in_kk(c.L[9]) and _dig_good(c, c.L[9]) and c.strong(c.L[1]), [c.L[9], c.L[1]], "9th lord dignified in a kendra or trine, strong lagna lord"
@rule("Kusuma", "raja", "bphs", src="BPHS 36.29-30")
def _(c): return c.asc in FIXED and c.h["Venus"] in KENDRA and c.h["Moon"] in KONA and c.with_any("Moon", c.ben) and c.h["Saturn"] == 10, ["Venus", "Moon", "Saturn"], "fixed lagna, Venus in kendra, Moon in a trine with a benefic, Saturn in 10th"
@rule("Kalanidhi", "wealth", "bphs", src="BPHS 36.31-32")
def _(c):
    a = c.h["Jupiter"] in (2, 5) and all(c.s[p] == c.s["Jupiter"] or c.sees(p, "Jupiter") for p in ("Mercury", "Venus"))
    b = c.h["Jupiter"] in (2, 5) and SIGN_LORD[c.s["Jupiter"]] in ("Mercury", "Venus")
    return a or b, ["Jupiter", "Mercury", "Venus"], "Jupiter in 2nd/5th joined or seen by both Mercury and Venus, or there in a sign of Mercury/Venus"
@rule("Kalpadruma (Parijata)", "raja", "bphs", src="BPHS 36.33")
def _(c):
    l1 = c.L[1]; d1 = SIGN_LORD[c.s[l1]]; d2 = SIGN_LORD[c.s[d1]]; d3 = _navdisp(c, d2)
    ch = [l1, d1, d2, d3]
    return all(c.in_kk(x) or c.dig(x) == "exalted" for x in ch), sorted(set(ch)), "lagna lord and its chain of sign and navamsa lords all in kendras, trines or exaltation"
@rule("Lagnadhi", "raja", "bphs", src="BPHS 36.37")
def _(c): x = [p for p in c.ben if c.h[p] in (7, 8)]; return bool(x) and not any(c.h[p] in (7, 8) or c.aspects(p, c.sign_of_house(7)) or c.aspects(p, c.sign_of_house(8)) for p in c.mal if p in SEVEN), x, "benefics in 7th and 8th from lagna, no malefic there or aspecting"
@rule("Lagna lord amsa (Vaiseshikamsa)", "info", "bphs", src="BPHS 36.38-39")
def _(c): n = _vaiseshika(c, c.L[1]); return n >= 2, [c.L[1]], f"lagna lord in own/exaltation sign in {n} of 10 vargas: {AMSA.get(min(n, 10), 'none')}"

# ---- outside-audit corrections (BVR / PD 6), verify against the book
@rule("Rajatulyata", "raja", "bvr", src="BVR 245")
def _(c): x = [p for p in SEVEN if _dig_good(c, p) and c.h[p] in KENDRA]; return len(x) >= 3, x, "three or more planets in own/exaltation signs in kendras"
@rule("Jaya", "raja", "bvr", src="BVR 58")
def _(c): return _deep_ex(c, c.L[10]) and c.dig(c.L[6]) == "debilitated", [c.L[10], c.L[6]], "10th lord in deep exaltation, 6th lord debilitated"
@rule("Srikanta", "raja", "classical", src="Phaladeepika 6.25")
def _(c): x = [c.L[1], "Sun", "Moon"]; return all(_friendly(c, p) and c.in_kk(p) for p in x), x, "lagna lord, Sun and Moon in own, exalted or friendly signs in kendras/trines"
@rule("Vidyut", "raja", "bvr", src="BVR 59")
def _(c): l = c.L[11]; return _deep_ex(c, l) and c.s[l] == c.s["Venus"] and (c.s[l] - c.s[c.L[1]]) % 12 in (0, 3, 6, 9), [l, "Venus"], "11th lord in deep exaltation with Venus, in a kendra from the lagna lord"
@rule("Gandharva", "raja", "bvr", src="BVR 60")
def _(c): return c.h[c.L[10]] in (3, 7, 11) and c.s[c.L[1]] == c.s["Jupiter"] and c.dig("Sun") == "exalted" and c.h["Moon"] == 9, [c.L[10], c.L[1], "Jupiter", "Sun", "Moon"], "10th lord in 3/7/11, lagna lord with Jupiter, exalted Sun, Moon in 9th"
@rule("Garuda", "raja", "bvr", src="BVR 66")
def _(c): return c.dig("Moon") == "exalted" and c.waxing and c.h["Sun"] >= 7, ["Moon"], "exalted waxing Moon, day birth"
@rule("Kulavardhana", "family", "bvr", src="BVR 70")
def _(c): return all(c.h[p] == 5 for p in SEVEN), SEVEN, "all seven planets in the 5th"
@rule("Gaja", "raja", "bvr", src="BVR 48")
def _(c): l7 = c.L[7]; return c.h[l7] == 11 and c.s["Moon"] == c.s[l7] and c.sees(c.L[11], l7), [l7, "Moon", c.L[11]], "7th lord in the 11th with the Moon, seen by the 11th lord"
@rule("Sushubha", "raja", "classical", src="Phaladeepika 6.8")
def _(c): x = [p for p in c.ben if c.h[p] == 2]; return bool(x) and not any(c.aspects(p, c.sign_of_house(2)) or c.h[p] == 2 for p in c.mal if p in SEVEN), x, "benefics in 2nd free of malefic aspect"
@rule("Chandika", "raja", "bvr", src="BVR 57")
def _(c): return c.asc in FIXED and c.aspects(c.L[6], c.asc) and c.s[c.L[6]] == c.s["Sun"] and c.s[_navdisp(c, c.L[9])] == c.s["Sun"], [c.L[6], "Sun"], "fixed lagna seen by 6th lord; 6th lord and the navamsa lord of the 9th lord with the Sun"
@rule("Trikalajnana", "mind", "bvr", src="BVR 234")
def _(c): return c.nav["Jupiter"] in (8, 11) and _vaiseshika(c, "Jupiter") >= 4 and bool([p for p in c.ben if c.sees(p, "Jupiter")]), ["Jupiter"], "Jupiter in own navamsa and Gopuramsa (4+ dignified vargas) with benefic aspect"
@rule("Avayoga", "bhava", "classical", True, "Phaladeepika 6.57")
def _(c): return c.h[c.L[1]] in DUS or bool([p for p in c.mal if p in SEVEN and (c.h[p] == 1 or c.aspects(p, c.asc))]) and not c.ben_on(1), [c.L[1]], "lagna lord in 6/8/12, or lagna afflicted by malefics without benefic help"
for _k, _n in BHAVA.items():
    def _mk2(k=_k):
        def f(c):
            l = c.L[k]
            return bool(c.ben_on(k)) and _dig_good(c, l) and not c.badly(l) and c.h[l] not in DUS, [l] + c.ben_on(k), f"benefic on house {k}; its lord own/exalted, not combust, not hidden"
        return f
    rule(_n, "bhava", "classical", sensitive=(_k == 8), src="Phaladeepika 6.44")(_mk2())
BAD_BHAVA = {1: "Avayoga", 2: "Nisswa", 3: "Mriti", 4: "Kuhu", 5: "Pamara", 6: "Harsha (bhava)", 7: "Dushkriti", 8: "Sarala (bhava)", 9: "Nirbhagya", 10: "Duryoga", 11: "Daridra (bhava)", 12: "Vimala (bhava)"}
for _k, _n in BAD_BHAVA.items():
    if _k in (6, 8, 12): continue                 # for dusthanas the classics read their lord's affliction as good (Viparita family), handled elsewhere
    def _mk3(k=_k):
        def f(c):
            l = c.L[k]
            return c.h[l] in DUS or (bool(c.mal_on(k)) and not c.ben_on(k)), [l], f"lord of house {k} in 6/8/12, or house {k} afflicted by malefics without benefic help"
        return f
    rule(_n, "bhava", "classical", sensitive=_k in (3, 5, 7), src="Phaladeepika 6.57")(_mk3())
@rule("Bharati", "wealth", "bvr", src="BVR 29")
def _(c): x = [l for l in (c.L[2], c.L[5], c.L[11]) if c.dig(_navdisp(c, l)) == "exalted" and c.s[_navdisp(c, l)] == c.s[c.L[9]]]; return bool(x), x + [c.L[9]], "navamsa lord of the 2nd/5th/11th lord exalted and with the 9th lord"
@rule("Shubhamala", "wealth", "classical", src="Phaladeepika 6.21")
def _(c): return all(any(c.h[p] == k for p in c.ben) for k in (5, 6, 7)), [p for p in c.ben if c.h[p] in (5, 6, 7)], "benefics occupy the 5th, 6th and 7th"
@rule("Ashubhamala", "wealth", "classical", True, "Phaladeepika 6.20")
def _(c): return all(any(c.h[p] == k for p in c.mal if p in SEVEN) for k in (6, 8, 12)), [], "malefics occupy the 6th, 8th and 12th (adverse Mala)"
@rule("Bahudravyarjana", "wealth", "bvr", src="BVR 129")
def _(c): return c.h[c.L[1]] == 2 and c.h[c.L[2]] == 11 and c.h[c.L[11]] == 1, [c.L[1], c.L[2], c.L[11]], "lagna lord in 2nd, 2nd lord in 11th, 11th lord in lagna"
@rule("Balya Dhana (early wealth)", "wealth", "bvr", src="BVR 135")
def _(c): return c.s[c.L[2]] == c.s[c.L[10]] and c.h[c.L[2]] in KENDRA and c.L[2] != c.L[10] and (c.sees(_navdisp(c, c.L[1]), c.L[2]) or c.s[_navdisp(c, c.L[1])] == c.s[c.L[2]]), [c.L[2], c.L[10]], "2nd and 10th lords together in a kendra, seen by the navamsa lord of the lagna lord"
@rule("Madhya Vayasi Dhana (mid-life wealth)", "wealth", "bvr", src="BVR 133")
def _(c): x = [c.L[1], c.L[2], c.L[11]]; return len({c.s[p] for p in x}) == 1 and c.in_kk(c.L[1]) and any(c.sees(p, c.L[1]) for p in c.ben), x, "lagna, 2nd and 11th lords together in a kendra or trine with benefic aspect"
@rule("Anthya Vayasi Dhana (late wealth)", "wealth", "bvr", src="BVR 134")
def _(c): return c.s[c.L[1]] == c.s[c.L[2]] and any(c.s[p] == c.s[c.L[1]] for p in c.ben if p not in (c.L[1], c.L[2])), [c.L[1], c.L[2]], "lagna and 2nd lords together with a benefic"
@rule("Bhratrumooladdhana (wealth via siblings)", "wealth", "bvr", src="BVR 136-137")
def _(c): return (c.h[c.L[1]] == 3 and c.h[c.L[2]] == 3 and any(c.sees(p, c.L[1]) for p in c.ben)) or (c.s[c.L[3]] == c.s["Jupiter"] and c.h["Jupiter"] == 2 and _vaiseshika(c, c.L[1]) >= 2), [c.L[1], c.L[2], c.L[3]], "lagna and 2nd lords in the 3rd with benefic aspect, or 3rd lord with Jupiter in the 2nd and lagna lord in Vaiseshikamsa"
@rule("Matrumooladdhana (via mother)", "wealth", "bvr", src="BVR 138")
def _(c): return c.L[2] != c.L[4] and (c.s[c.L[2]] == c.s[c.L[4]] or c.sees(c.L[4], c.L[2])), [c.L[2], c.L[4]], "2nd lord joined or seen by the 4th lord"
@rule("Putramooladdhana (via children)", "wealth", "bvr", src="BVR 139")
def _(c): return c.strong(c.L[2]) and (c.s[c.L[2]] in (c.s[c.L[5]], c.s["Jupiter"])) and _vaiseshika(c, c.L[1]) >= 2, [c.L[2], c.L[5], "Jupiter"], "strong 2nd lord with the 5th lord or Jupiter, lagna lord in Vaiseshikamsa"
@rule("Satrumooladdhana (via rivals or service)", "wealth", "bvr", src="BVR 140")
def _(c): return c.strong(c.L[2]) and c.s[c.L[2]] in (c.s[c.L[6]], c.s["Mars"]) and _vaiseshika(c, c.L[1]) >= 2, [c.L[2], c.L[6], "Mars"], "strong 2nd lord with the 6th lord or Mars, lagna lord in Vaiseshikamsa"
@rule("Kalatramooladdhana (via spouse)", "wealth", "bvr", src="BVR 141")
def _(c): return c.strong(c.L[2]) and (c.s[c.L[7]] == c.s[c.L[2]] or c.sees(c.L[7], c.L[2])) and (c.s["Venus"] == c.s[c.L[2]] or c.sees("Venus", c.L[2])) and c.strong(c.L[1]), [c.L[2], c.L[7], "Venus"], "strong 2nd lord joined/seen by the 7th lord and Venus, strong lagna lord"
@rule("Amaranantha Dhana", "wealth", "bvr", src="BVR 142")
def _(c): return len([p for p in SEVEN if c.h[p] == 2]) >= 2 and c.strong(c.L[2]) and c.strong("Jupiter"), [c.L[2], "Jupiter"], "several planets in the 2nd, with a strong 2nd lord and Jupiter"
@rule("Indu Lagna Dhana", "wealth", "classical", src="Uttara Kalamrita 4")
def _(c):
    K = {"Sun": 30, "Moon": 16, "Mars": 6, "Mercury": 8, "Jupiter": 10, "Venus": 12, "Saturn": 1}
    n = (K[SIGN_LORD[c.from_(c.asc, 9)]] + K[SIGN_LORD[c.from_(c.s["Moon"], 9)]]) % 12 or 12
    il = c.from_(c.s["Moon"], n)
    x = [p for p in SEVEN if c.s[p] == il and (p in c.ben or c.dig(p) == "exalted")]
    return bool(x), x, f"Indu lagna in {SIGNS[il]} holds a benefic or an exalted malefic"
@rule("Shakata Bhanga", "chandra", "classical", src="Phaladeepika 6.14")
def _(c): return (c.s["Moon"] - c.s["Jupiter"]) % 12 in (5, 7, 11) and c.h["Moon"] in KENDRA, ["Moon", "Jupiter"], "Shakata pattern cancelled by the Moon in a kendra from lagna"
@rule("Chandra Amala", "chandra", "classical", src="BPHS 36.5-6")
def _(c): x = [p for p in c.ben if p != "Moon" and (c.s[p] - c.s["Moon"]) % 12 == 9]; return bool(x) and not any((c.s[p] - c.s["Moon"]) % 12 == 9 for p in c.mal if p != "Moon"), x, "only benefics in the 10th from the Moon"
@rule("Vanchana Chora Bhiti", "mind", "bvr", True, "BVR 11")
def _(c):
    from classical import upagrahas
    try: g = SIGNS.index(upagrahas(c.b, c.v)["Gulika"]["sign"])
    except Exception: g = -1
    return g >= 0 and any(c.h[p] == 1 for p in c.mal if p in SEVEN) and (g - c.asc) % 12 in (4, 8), [], "malefic in lagna with Gulika in a trine"
@rule("Vichitra Saudha Prakara (fine house)", "property", "bvr", src="BVR 188")
def _(c): return c.s[c.L[4]] == c.s[c.L[10]] and c.s["Saturn"] == c.s[c.L[4]] and c.s["Mars"] == c.s[c.L[4]], [c.L[4], c.L[10], "Saturn", "Mars"], "4th and 10th lords together with Saturn and Mars"
@rule("Ayatna Griha Prapti (house without effort)", "property", "bvr", src="BVR 189-190")
def _(c): return c.s[c.L[1]] == c.s[c.L[7]] and c.h[c.L[1]] in (1, 4), [c.L[1], c.L[7]], "lagna and 7th lords together in lagna or 4th"
@rule("Grihanasha (loss of house)", "property", "bvr", True, "BVR 191-192")
def _(c): return c.h[c.L[4]] == 3 and any(c.sees(p, c.L[4]) for p in c.mal if p in SEVEN), [c.L[4]], "4th lord in the 3rd seen by a malefic"
@rule("Bandhu Pujya (respected by relatives)", "family", "bvr", src="BVR 193-194")
def _(c): return c.s["Jupiter"] == c.sign_of_house(4) or c.sees("Jupiter", c.L[4]) or c.s["Jupiter"] == c.s[c.L[4]] or (c.h["Mercury"] == 1 and c.L[4] in c.ben and bool(c.ben_on(4))), ["Jupiter", c.L[4]], "Jupiter joins or aspects the 4th or its lord; or Mercury in lagna with a benefic 4th lord helped"
@rule("Bandhubhis Tyakta (left by relatives)", "family", "bvr", True, "BVR 195")
def _(c): return c.dig(c.L[4]) in ("debilitated", "enemy", "great_enemy") or any(c.s[p] == c.s[c.L[4]] or c.sees(p, c.L[4]) for p in c.mal if p in SEVEN and p != c.L[4]), [c.L[4]], "4th lord debilitated, in an enemy sign, or afflicted by malefics"
@rule("Satkalatra (good spouse)", "marriage", "bvr", src="BVR 239")
def _(c): return any(c.s[x] == c.s[j] or c.sees(j, x) for x in (c.L[7], "Venus") for j in ("Jupiter", "Mercury") if x != j), [c.L[7], "Venus"], "7th lord or Venus joined or seen by Jupiter or Mercury"
@rule("Dvivivaha / Punarvivaha (second marriage)", "marriage", "classical", True, "BPHS 18 / Phaladeepika 10")
def _(c): return (c.s[c.L[7]] in DUAL and c.s["Venus"] in DUAL) or (c.nav[c.L[7]] in DUAL and c.nav["Venus"] in DUAL) or (c.dig(c.L[7]) == "debilitated" and bool([p for p in c.mal if c.h[p] == 7])), [c.L[7], "Venus"], "7th lord and Venus in dual signs or dual navamsas, or debilitated 7th lord with a malefic in the 7th"
@rule("Bahu Stree (many partners)", "marriage", "bvr", True, "BVR 238")
def _(c): return c.L[1] != c.L[7] and (c.s[c.L[1]] == c.s[c.L[7]] or (c.sees(c.L[1], c.L[7]) and c.sees(c.L[7], c.L[1]))), [c.L[1], c.L[7]], "lagna and 7th lords together or in mutual aspect"
@rule("Jara (affairs)", "marriage", "bvr", True, "BVR 236")
def _(c): return c.h[c.L[10]] == 10 and c.h[c.L[2]] == 10 and c.h[c.L[7]] == 10, [c.L[10], c.L[2], c.L[7]], "10th, 2nd and 7th lords together in the 10th"
@rule("Jarajaputra", "marriage", "bvr", True, "BVR 237")
def _(c): return c.s[c.L[5]] == c.s[c.L[7]] == c.s[c.L[6]] and any(c.sees(p, c.L[5]) for p in c.ben), [c.L[5], c.L[7], c.L[6]], "5th and 7th lords with the 6th lord, benefic aspect"
@rule("Bhaga Chumbana", "marriage", "bvr", True, "BVR 240")
def _(c): return c.s[c.L[7]] == c.s["Venus"] and c.h["Venus"] == 4, [c.L[7], "Venus"], "7th lord with Venus in the 4th"
@rule("Bharyasaha Vyabhichara", "marriage", "bvr", True, "BVR 282")
def _(c): return all(c.h[p] == 7 for p in ("Venus", "Saturn", "Mars")), ["Venus", "Saturn", "Mars"], "Venus, Saturn and Mars together in the 7th"
@rule("Kalatrashanda", "marriage", "bvr", True, "BVR 267")
def _(c): return c.s[c.L[7]] == c.s["Venus"] and c.h["Venus"] == 6, [c.L[7], "Venus"], "7th lord with Venus in the 6th"
@rule("Vikalangapatni", "marriage", "bvr", True, "BVR 280")
def _(c): return c.s["Sun"] == c.s["Venus"] and c.h["Venus"] in (5, 7, 9), ["Sun", "Venus"], "Sun and Venus together in 5, 7 or 9"
@rule("Putrakalatraheena", "marriage", "bvr", True, "BVR 281")
def _(c): return c.h["Moon"] == 5 and not c.waxing and any(c.h[p] == 12 for p in c.mal if p in SEVEN) and any(c.h[p] in (7, 1) for p in c.mal if p in SEVEN), ["Moon"], "waning Moon in the 5th, malefics in 12th and 7th/1st"
@rule("Putra Sukha / Satputra", "children", "bvr", src="BVR 235 / 226")
def _(c): return any(c.h[p] == 5 for p in c.ben) or (c.L[5] == "Jupiter" and not c.weak("Sun") and c.in_kk("Sun")), [c.L[5], "Jupiter"], "benefic in the 5th; or Jupiter rules the 5th with a well placed Sun"
@rule("Bahuputra (several children)", "children", "bvr", src="BVR 220-221")
def _(c): return (c.h["Rahu"] == 5 or c.s["Rahu"] == c.s[c.L[5]]) and c.nav["Rahu"] not in (9, 10), ["Rahu", c.L[5]], "Rahu in the 5th or with the 5th lord, not in a Saturn navamsa"
@rule("Ekaputra (one child)", "children", "classical", src="BPHS 19")
def _(c): return c.dig(c.L[5]) == "debilitated" and not c.aspects(c.L[5], c.sign_of_house(5)) and c.h["Saturn"] == 5 and c.h["Mercury"] == 5, [c.L[5], "Saturn", "Mercury"], "debilitated 5th lord not seeing the 5th, Saturn and Mercury in the 5th"
@rule("Dattaputra (adoption)", "children", "classical", True, "BPHS 19")
def _(c):
    from classical import upagrahas
    try: g = SIGNS.index(upagrahas(c.b, c.v)["Mandi"]["sign"]) if "Mandi" in upagrahas(c.b, c.v) else -1
    except Exception: g = -1
    a = SIGN_LORD[c.sign_of_house(5)] in ("Mercury", "Saturn") and (c.h["Saturn"] == 5 or c.sees("Saturn", c.L[5])) and g >= 0 and (g == c.s["Saturn"] or g in aspects_of("Saturn", c.s["Saturn"]))
    b = len(c.occ(5)) >= 6 and c.h[c.L[5]] == 12 and c.strong(c.L[1]) and c.strong("Moon")
    return a or b, [c.L[5], "Saturn"], "5th in a Mercury/Saturn sign with Saturn linked to Mandi; or six planets in the 5th, its lord in the 12th"
@rule("Anapatya (no children shown)", "children", "bvr", True, "BVR 211")
def _(c): return all(c.weak(p) for p in (c.L[1], c.L[5], c.L[7], "Jupiter")), [c.L[1], c.L[5], c.L[7], "Jupiter"], "lagna, 5th and 7th lords and Jupiter all weak"
@rule("Vamsacheda", "children", "bvr", True, "BVR 283")
def _(c): return c.h["Moon"] == 10 and c.h["Venus"] == 7 and any(c.h[p] == 4 for p in c.mal if p in SEVEN), ["Moon", "Venus"], "Moon in 10th, Venus in 7th, malefics in 4th"
@rule("Kalanirdeshat Putranasha", "children", "bvr", True, "BVR 229-230")
def _(c): return any(c.h[p] == 5 for p in c.mal if p in SEVEN) and any((c.s[p] - c.s["Jupiter"]) % 12 == 4 for p in c.mal if p in SEVEN), [], "malefics in the 5th from both lagna and Jupiter"
@rule("Pitrishapa Sutakshaya", "curse", "classical", True, "BPHS 83.20")
def _(c):
    s5 = c.sign_of_house(5)
    hem = any(c.s[p] == (s5 + 1) % 12 for p in c.mal if p in SEVEN) and any(c.s[p] == (s5 - 1) % 12 for p in c.mal if p in SEVEN)
    return c.h["Sun"] == 5 and c.dig("Sun") == "debilitated" and hem, ["Sun"], "debilitated Sun in the 5th hemmed by malefics"
@rule("Matrushapa Sutakshaya", "curse", "classical", True, "BPHS 83.34-46")
def _(c): return c.L[5] == "Moon" and c.dig("Moon") == "debilitated" and any(c.h[p] in (4, 5) for p in c.mal if p in SEVEN), ["Moon"], "debilitated Moon as 5th lord, malefics in the 4th/5th (one branch of many)"
@rule("Bhratrishapa Sutakshaya", "curse", "classical", True, "BPHS 83.51-64")
def _(c): return c.h[c.L[3]] == 5 and c.h["Mars"] == 5 and c.h["Rahu"] == 5 and c.h[c.L[1]] == 8 and c.h[c.L[5]] == 8, [c.L[3], "Mars", "Rahu"], "3rd lord with Mars and Rahu in the 5th, lagna and 5th lords in the 8th"
@rule("Pretashapa", "curse", "classical", True, "BPHS 83.96-108")
def _(c): return c.h["Sun"] == 5 and c.s["Saturn"] == c.s["Sun"] and c.h["Moon"] == 7 and c.weak("Moon") and c.h["Rahu"] == 1 and c.h["Jupiter"] == 12, ["Sun", "Saturn", "Moon", "Rahu", "Jupiter"], "Sun and Saturn in 5th, weak Moon in 7th, Rahu in lagna, Jupiter in 12th"
@rule("Matru Sneha (mother's affection)", "family", "bvr", src="BVR 208")
def _(c): return c.L[1] == c.L[4] or (c.link(c.L[1], c.L[4]) and any(c.sees(p, c.L[4]) for p in c.ben)), [c.L[1], c.L[4]], "lagna and 4th lord the same planet, or linked with benefic aspect on the 4th lord"
@rule("Matru Shatrutva (friction with mother)", "family", "bvr", True, "BVR 207")
def _(c): return c.L[1] == c.L[4] == "Mercury" and any(c.s[p] == c.s["Mercury"] or c.sees(p, "Mercury") for p in c.mal if p in SEVEN), ["Mercury"], "Mercury rules both lagna and 4th and is afflicted"
@rule("Matrudeerghayu (mother's long life)", "longevity", "bvr", True, "BVR 196-197")
def _(c): return any(c.h[p] == 4 for p in c.ben) and c.dig(c.L[4]) == "exalted" and c.strong("Moon"), [c.L[4], "Moon"], "benefic in the 4th, exalted 4th lord, strong Moon"
@rule("Matrunasha (danger to mother)", "longevity", "bvr", True, "BVR 198-199")
def _(c):
    hem = any(c.s[p] == (c.s["Moon"] + 1) % 12 for p in c.mal if p in SEVEN and p != "Moon") and any(c.s[p] == (c.s["Moon"] - 1) % 12 for p in c.mal if p in SEVEN and p != "Moon")
    return hem or c.h[_navdisp(c, c.L[4])] in DUS and c.weak(c.L[4]), ["Moon", c.L[4]], "Moon hemmed by malefics, or the 4th lord's navamsa lord hidden with a weak 4th lord"
@rule("Ekabhagini (one sister)", "family", "bvr", src="BVR 179")
def _(c): return c.h["Mercury"] == 3 or c.s[c.L[3]] == c.s["Moon"] or (c.weak("Mars") and c.s["Mars"] == c.s["Saturn"]), [c.L[3]], "Mercury in 3rd, or 3rd lord with Moon, or weak Mars with Saturn"
@rule("Dwadasha / Saptasankhya Sahodara (many siblings)", "family", "bvr", src="BVR 180-181")
def _(c):
    a = c.h[c.L[3]] in KENDRA and c.dig("Mars") == "exalted" and (c.s["Jupiter"] - c.s[c.L[3]]) % 12 in (4, 8)
    b = c.s[c.L[12]] == c.s["Mars"] and c.h["Moon"] == 3 and c.h["Jupiter"] == 3 and not (c.h["Venus"] == 3 or c.aspects("Venus", c.sign_of_house(3)))
    return a or b, [c.L[3], "Mars", "Jupiter"], "angular 3rd lord, exalted Mars, Jupiter trine from it; or 12th lord with Mars, Moon and Jupiter in 3rd, no Venus"
@rule("Buddhi Maturya (sharp mind)", "mind", "bvr", src="BVR 231")
def _(c): return any(c.h[p] == 5 for p in c.ben) or any(c.s[p] == c.s[c.L[5]] or c.sees(p, c.L[5]) for p in ("Jupiter", "Mercury", "Venus") if p != c.L[5]), [c.L[5]], "benefic in the 5th, or Jupiter/Mercury/Venus joined or aspecting the 5th lord"
@rule("Teevra Buddhi (quick mind)", "mind", "bvr", src="BVR 232")
def _(c): d = _navdisp(c, c.L[5]); return any(c.s[p] == c.s[d] or c.sees(p, d) for p in c.ben if p != d), [d], "navamsa lord of the 5th lord joined or seen by a benefic"
@rule("Buddhi Jada / Jada (slow learning)", "mind", "bvr", True, "BVR 233")
def _(c): return any(c.s[p] == c.s[c.L[1]] for p in c.mal if p in SEVEN and p != c.L[1]) and c.h["Saturn"] == 5 and c.sees("Saturn", c.L[1]), [c.L[1], "Saturn"], "afflicted lagna lord, Saturn in the 5th aspecting it"
@rule("Yukti Samanvita Vagmi (skilled speaker)", "mind", "bvr", src="BVR 154-155")
def _(c): return c.in_kk(c.L[2]) and c.with_any(c.L[2], c.ben), [c.L[2]], "2nd lord with a benefic in a kendra or trine"
@rule("Sumukha (pleasant face and speech)", "mind", "bvr", src="BVR 166-167")
def _(c): return (c.h[c.L[2]] in KENDRA and any(c.sees(p, c.L[2]) for p in c.ben)) or any(c.h[p] == 2 for p in c.ben) or (c.dig(c.L[2]) == "exalted" and c.with_any(c.L[2], c.ben)), [c.L[2]], "angular 2nd lord seen by a benefic, benefic in 2nd, or exalted 2nd lord with a benefic"
@rule("Durmukha / Nishturabhashi (harsh speech)", "mind", "bvr", True, "BVR 168-169")
def _(c): return c.dig(c.L[2]) in ("debilitated", "enemy", "great_enemy") and any(c.s[p] == c.s[c.L[2]] for p in c.mal if p in SEVEN and p != c.L[2]), [c.L[2]], "2nd lord weak in dignity and joined by a malefic"
@rule("Parihasaka (witty)", "mind", "bvr", src="BVR 156")
def _(c): d = _navdisp(c, "Sun"); return c.h[d] == 2 and _vaiseshika(c, d) >= 2, [d], "navamsa lord of the Sun in the 2nd and in Vaiseshikamsa"
@rule("Asatyavadi (untruthful)", "mind", "bvr", True, "BVR 157")
def _(c): return SIGN_LORD[c.s[c.L[2]]] in ("Mars", "Saturn") and len([p for p in c.mal if p in SEVEN and c.in_kk(p)]) >= 2, [c.L[2]], "2nd lord in a sign of Mars or Saturn, malefics in kendras/trines"
@rule("Mooka (speech impairment)", "body", "bvr", True, "BVR 163")
def _(c): return c.h[c.L[2]] == 8 and c.s["Jupiter"] == c.s[c.L[2]], [c.L[2], "Jupiter"], "2nd lord with Jupiter in the 8th"
@rule("Yuddha Praveena (good fighter)", "mind", "bvr", src="BVR 183")
def _(c): return _vaiseshika(c, _navdisp(c, c.L[3])) >= 2, [c.L[3]], "navamsa lord of the 3rd lord in its own vargas"
@rule("Yuddhat Purva Dridhachitta (firm before a fight)", "mind", "bvr", src="BVR 184")
def _(c): return c.dig(c.L[3]) == "exalted" and c.with_any(c.L[3], c.mal) and (c.s[c.L[3]] in MOVABLE or c.nav[c.L[3]] in MOVABLE), [c.L[3]], "exalted 3rd lord with a malefic in a movable sign or navamsa"
@rule("Yuddhat Pashchad Dridhachitta (firm after a fight)", "mind", "bvr", src="BVR 185")
def _(c): return c.s[c.L[3]] in FIXED and c.nav[c.L[3]] in FIXED and c.dig(SIGN_LORD[c.s[c.L[3]]]) == "debilitated", [c.L[3]], "3rd lord in fixed sign and navamsa, its sign lord debilitated"
@rule("Kapata (deceit)", "mind", "bvr", True, "BVR 202-204")
def _(c): return any(c.h[p] == 4 for p in ("Saturn", "Mars", "Rahu")) and (c.weak(c.L[4]) or bool(c.mal_on(4))), [c.L[4]], "Saturn, Mars or Rahu in the 4th with an afflicted 4th"
@rule("Nishkapata (honest)", "mind", "bvr", src="BVR 205-206")
def _(c): return any(c.h[p] == 4 and _friendly(c, p) for p in c.ben) or (c.h[c.L[1]] == 4 and c.h[c.L[4]] == 4 and any(c.sees(p, c.L[4]) for p in c.ben)), [c.L[4]], "dignified benefic in the 4th, or lagna and 4th lords in the 4th with benefic aspect"
@rule("Annadana (feeds others)", "mind", "bvr", src="BVR 171")
def _(c): return _vaiseshika(c, c.L[2]) >= 2 and any(c.s[p] == c.s[c.L[2]] or c.sees(p, c.L[2]) for p in ("Jupiter", "Mercury") if p != c.L[2]), [c.L[2]], "2nd lord in Vaiseshikamsa linked with Jupiter or Mercury"
@rule("Bhojana Saukhya (good food)", "body", "bvr", src="BVR 170")
def _(c): return c.strong(c.L[2]) and _vaiseshika(c, c.L[2]) >= 2 and any(c.s[p] == c.s[c.L[2]] or c.sees(p, c.L[2]) for p in ("Jupiter", "Venus") if p != c.L[2]), [c.L[2]], "strong 2nd lord in Vaiseshikamsa with Jupiter/Venus influence"
@rule("Parannabhojana (lives on others' food)", "body", "bvr", True, "BVR 172")
def _(c): return c.dig(c.L[2]) not in ("exalted", "own") and any(c.sees(p, c.L[2]) for p in SEVEN if c.dig(p) == "debilitated" and p != c.L[2]) and c.nav[c.L[2]] == DEBIL.get(c.L[2], -1), [c.L[2]], "2nd lord in debilitated navamsa seen by a debilitated planet"
@rule("Shraddhannabhukta", "body", "bvr", True, "BVR 173")
def _(c): return c.L[2] == "Saturn" or c.s["Saturn"] == c.s[c.L[2]] or (c.dig("Saturn") == "debilitated" and c.aspects("Saturn", c.sign_of_house(2))), ["Saturn", c.L[2]], "Saturn owns or joins the 2nd lord, or debilitated Saturn sees the 2nd"
@rule("Dhatrutva (generous giver)", "mind", "bvr", src="BVR 243")
def _(c): return c.dig(c.L[9]) == "exalted" and any(c.sees(p, c.L[9]) for p in c.ben) and any(c.h[p] == 9 for p in c.ben), [c.L[9]], "exalted 9th lord with benefic aspect and a benefic in the 9th"
@rule("Sada Sanchara (always travelling)", "mind", "bvr", src="BVR 117")
def _(c): return c.s[c.L[1]] in MOVABLE or c.s[SIGN_LORD[c.s[c.L[1]]]] in MOVABLE, [c.L[1]], "lagna lord or its sign lord in a movable sign"
@rule("Apakeerti (disrepute)", "mind", "bvr", True, "BVR 244")
def _(c): return c.h["Sun"] == 10 and c.h["Saturn"] == 10 and (any(c.sees(p, "Sun") for p in ("Mars", "Rahu")) or c.nav["Sun"] == DEBIL["Sun"]), ["Sun", "Saturn"], "Sun and Saturn in the 10th with malefic aspect or weak navamsa"
@rule("Bandhana (confinement)", "mind", "classical", True, "Jaimini Sutras 1.3.42")
def _(c):
    from jaimini import jaimini
    al = SIGNS.index(jaimini(c.v, c.b.utc(), "2026-01-01")["arudha_padas"]["AL"]["sign"])
    def hit(ref):
        cnt = lambda k: len([p for p in NINE if (c.s[p] - ref) % 12 + 1 == k])
        return [f"{a}/{b}" for a, b in ((2, 12), (3, 11), (4, 10), (5, 9), (6, 8)) if cnt(a) and cnt(a) == cnt(b)]
    x = hit(c.asc) + [f"AL {y}" for y in hit(al)]
    return bool(x), [], "equal (non-zero) planets in paired houses: " + ", ".join(x)
@rule("Sharira Saukhya (good health)", "body", "bvr", src="BVR 108")
def _(c): return any(c.h[p] in KENDRA for p in (c.L[1], "Jupiter", "Venus")), [c.L[1], "Jupiter", "Venus"], "lagna lord, Jupiter or Venus in a kendra"
@rule("Dehapushti (well-built body)", "body", "bvr", src="BVR 109")
def _(c): return c.s[c.L[1]] in MOVABLE and any(c.sees(p, c.L[1]) for p in c.ben), [c.L[1]], "lagna lord in a movable sign with benefic aspect"
@rule("Dehasthaulya (heavy build)", "body", "bvr", src="BVR 114-116")
def _(c): return (c.s[c.L[1]] in WATERY and c.nav[c.L[1]] in WATERY) or (c.s["Jupiter"] in WATERY and (c.h["Jupiter"] == 1 or c.aspects("Jupiter", c.asc))) or (c.asc in WATERY and bool(c.ben_on(1))), [c.L[1], "Jupiter"], "lagna lord in watery sign and navamsa, or watery Jupiter on the lagna, or watery lagna with benefics"
@rule("Krishanga (thin build)", "body", "bvr", True, "BVR 112-113")
def _(c): return c.s[c.L[1]] in {0, 4, 8, 2, 5, 10} and any(c.h[p] == 1 for p in c.mal if p in SEVEN), [c.L[1]], "lagna lord in a dry sign with malefics in the lagna"
@rule("Dehakashta (bodily trouble)", "body", "bvr", True, "BVR 110")
def _(c): return c.with_any(c.L[1], {p for p in c.mal if p in SEVEN}) or c.h[c.L[1]] == 8, [c.L[1]], "lagna lord with malefics, or in the 8th"
@rule("Rogagrastha (prone to illness)", "body", "bvr", True, "BVR 111")
def _(c): return any(c.L[1] != c.L[k] and c.link(c.L[1], c.L[k]) for k in (6, 8, 12)), [c.L[1]], "lagna lord linked with the 6th, 8th or 12th lord"
@rule("Balarishta (childhood danger)", "longevity", "classical", True, "BPHS 9")
def _(c): return c.h["Moon"] in DUS and any(c.sees(p, "Moon") for p in ("Mars", "Saturn", "Rahu")) and not any(c.sees(p, "Moon") or c.s[p] == c.s["Moon"] for p in ("Jupiter", "Venus", "Mercury")), ["Moon"], "Moon in 6/8/12 seen by malefics, no benefic help (one branch of many)"
@rule("Arishta Bhanga / Balarishta Bhanga", "longevity", "classical", True, "BPHS 10")
def _(c): return (c.h["Jupiter"] == 1 and c.strong("Jupiter")) or (c.strong(c.L[1]) and c.h[c.L[1]] in KENDRA), ["Jupiter", c.L[1]], "strong Jupiter in lagna or strong lagna lord in a kendra"
@rule("Arudha Daridra", "jaimini", "classical", True, "BPHS 29")
def _(c):
    from jaimini import jaimini
    j = jaimini(c.v, c.b.utc(), "2026-01-01"); al = SIGNS.index(j["arudha_padas"]["AL"]["sign"]); a7 = SIGNS.index(j["arudha_padas"]["A7"]["sign"])
    return (a7 - al) % 12 + 1 in (6, 8, 12), [], "Darapada (A7) in the 6th, 8th or 12th from AL"
@rule("Arudha Kemadruma", "jaimini", "classical", src="Jaimini Sutras 1.2")
def _(c):
    from jaimini import jaimini
    al = SIGNS.index(jaimini(c.v, c.b.utc(), "2026-01-01")["arudha_padas"]["AL"]["sign"])
    m2 = [p for p in c.mal if c.s[p] == (al + 1) % 12]; m8 = [p for p in c.mal if c.s[p] == (al + 7) % 12]
    return bool(m2) and len(m2) == len(m8), m2 + m8, "equal numbers of malefics in the 2nd and 8th from AL"
@rule("Karakamsha Kemadruma", "jaimini", "classical", src="BPHS Karakamsha")
def _(c):
    from jaimini import jaimini
    j = jaimini(c.v, c.b.utc(), "2026-01-01"); k = SIGNS.index(j["karakamsa"]) if j["karakamsa"] in SIGNS else -1
    m2 = [p for p in c.mal if c.nav.get(p, -9) == (k + 1) % 12]; m8 = [p for p in c.mal if c.nav.get(p, -9) == (k + 7) % 12]
    return k >= 0 and bool(m2) and bool(m8), m2 + m8, "malefics in the 2nd and 8th from karakamsha"
@rule("Pravrajya (four strong planets together)", "jaimini", "classical", src="Brihat Jataka 15")
def _(c):
    for sg in set(c.s.values()):
        x = [p for p in SEVEN if c.s[p] == sg]
        if len(x) >= 4 and sum(c.P[p]["S"] >= 1.0 for p in x) >= 4: return True, x, "four or more strong planets in one sign"
    return False, [], "four or more strong planets in one sign"
@rule("Rajamantri", "raja", "unverified", src="(no verified source)")
def _(c): return c.strong("Mercury") and c.strong("Jupiter") and (c.link("Mercury", c.L[10]) or c.link("Jupiter", c.L[10])), ["Mercury", "Jupiter", c.L[10]], "UNVERIFIED rule: strong Mercury and Jupiter linked with the 10th lord"
@rule("Bhagya (BVR)", "wealth", "bvr", src="BVR 241")
def _(c): return any(c.h[p] in (1, 3, 5) and c.strong(p) and c.sees(p, c.L[9]) for p in c.ben), [c.L[9]], "strong benefic in 1, 3 or 5 aspecting the 9th lord"
@rule("Go", "wealth", "bvr", src="BVR 67")
def _(c): return c.dig("Jupiter") == "moolatrikona_sign" and c.strong("Jupiter") and c.s["Jupiter"] == c.s[c.L[2]] and c.dig(c.L[1]) == "exalted", ["Jupiter", c.L[2], c.L[1]], "strong Jupiter in moolatrikona with the 2nd lord, exalted lagna lord"
@rule("Uttama Griha", "property", "bvr", src="BVR 187")
def _(c): return c.in_kk(c.L[4]) and c.strong(c.L[4]) and any(c.s[p] == c.s[c.L[4]] or c.sees(p, c.L[4]) for p in c.ben), [c.L[4]], "strong 4th lord in kendra/trine with benefic conjunction or aspect"
@rule("Gauri", "raja", "classical", src="Phaladeepika 6.21")
def _(c): return _dig_good(c, "Moon") and c.in_kk("Moon") and c.sees("Jupiter", "Moon"), ["Moon", "Jupiter"], "Moon in own/exalted sign in a kendra or trine, aspected by Jupiter"
@rule("Bhaskara", "raja", "classical", src="Jataka Parijata 7 / BVR 159")
def _(c): return (c.s["Mercury"] - c.s["Sun"]) % 12 == 1 and (c.s["Moon"] - c.s["Mercury"]) % 12 == 10 and (c.s["Jupiter"] - c.s["Moon"]) % 12 in (4, 8), ["Sun", "Mercury", "Moon", "Jupiter"], "Mercury 2nd from Sun, Moon 11th from Mercury, Jupiter trine from Moon"
@rule("Marud", "raja", "classical", src="Jataka Parijata 7 / BVR 160")
def _(c): return (c.s["Jupiter"] - c.s["Venus"]) % 12 in (4, 8) and (c.s["Moon"] - c.s["Jupiter"]) % 12 == 4 and (c.s["Sun"] - c.s["Moon"]) % 12 in (0, 3, 6, 9), ["Venus", "Jupiter", "Moon", "Sun"], "Jupiter trine from Venus, Moon 5th from Jupiter, Sun in a kendra from the Moon"
@rule("Budha", "raja", "bvr", src="BVR 162")
def _(c): return c.h["Jupiter"] == 1 and (c.s["Moon"] - c.s["Jupiter"]) % 12 in (3, 6, 9) and (c.s["Rahu"] - c.s["Moon"]) % 12 == 1 and all((c.s[p] - c.s["Rahu"]) % 12 == 2 for p in ("Sun", "Mars")), ["Jupiter", "Moon", "Rahu", "Sun", "Mars"], "Jupiter in lagna, Moon in kendra from it, Rahu 2nd from Moon, Sun and Mars 3rd from Rahu"
@rule("Pushkala", "wealth", "classical", src="Phaladeepika 6.16")
def _(c): d = SIGN_LORD[c.s["Moon"]]; return d != c.L[1] and c.s[d] == c.s[c.L[1]] and (c.h[d] in KENDRA or _friendly(c, d)) and any(c.aspects(p, c.asc) and c.strong(p) for p in c.ben), [d, c.L[1]], "Moon's sign lord with the lagna lord in a kendra or friendly sign, a strong benefic aspecting the lagna"
@rule("Akhanda Samrajya", "raja", "bvr", src="BVR 262")
def _(c): return any(c.L[k] == "Jupiter" for k in (2, 5, 11)) and any((c.s[c.L[k]] - c.s["Moon"]) % 12 in (0, 3, 6, 9) for k in (2, 9, 11)), ["Jupiter"], "Jupiter rules 2/5/11 and a lord of 2/9/11 is in a kendra from the Moon"
@rule("Saraswati", "mind", "classical", src="Phaladeepika 6.26")
def _(c): return all(c.h[p] in KENDRA | KONA | {2} for p in ("Jupiter", "Venus", "Mercury")) and c.strong("Jupiter"), ["Jupiter", "Venus", "Mercury"], "Jupiter, Venus, Mercury in kendras, trines or 2nd, Jupiter strong"
@rule("Brahma (Phaladeepika)", "raja", "bvr", src="BVR 63")
def _(c): return (c.s["Jupiter"] - c.s[c.L[9]]) % 12 in (0, 3, 6, 9) and (c.s["Venus"] - c.s[c.L[11]]) % 12 in (0, 3, 6, 9) and ((c.s["Mercury"] - c.s[c.L[1]]) % 12 in (0, 3, 6, 9) or (c.s["Mercury"] - c.s[c.L[10]]) % 12 in (0, 3, 6, 9)), ["Jupiter", "Venus", "Mercury"], "Jupiter kendra from 9th lord, Venus kendra from 11th lord, Mercury kendra from lagna or 10th lord"
@rule("Mriti", "bhava", "classical", True, "Phaladeepika 6.57")
def _(c): return c.h[c.L[3]] in DUS or (bool(c.mal_on(3)) and not c.ben_on(3)), [c.L[3]], "3rd lord in 6/8/12, or 3rd house afflicted"
@rule("Vivaha (marriage indicated)", "info", "unverified", src="(general reading, not a named classical yoga)")
def _(c): return not c.weak(c.L[7]) and not c.weak("Venus"), [c.L[7], "Venus"], "general reading only: 7th lord and Venus not weak"


@rule("Kaal Amrita (popular)", "popular", "popular", True, "modern")
def _(c):
    r_, k_ = c.lon["Rahu"], c.lon["Ketu"]
    inside = all(((c.lon[p] - k_) % 360) < ((r_ - k_) % 360) for p in SEVEN)
    return inside, [], "all planets between Ketu and Rahu (mirror of Kaal Sarp)"
@rule("Shani-Ketu (popular)", "popular", "popular", src="modern")
def _(c): return c.s["Saturn"] == c.s["Ketu"], ["Saturn", "Ketu"], "Saturn with Ketu"
@rule("Shani-Mangal (popular)", "popular", "popular", src="modern")
def _(c): return c.s["Saturn"] == c.s["Mars"] or (c.sees("Saturn", "Mars") and c.sees("Mars", "Saturn")), ["Saturn", "Mars"], "Saturn and Mars together or in mutual aspect"
@rule("Mangal Dosha Bhanga (popular)", "popular", "popular", src="modern (common cancellations)")
def _(c):
    md = c.h["Mars"] in (1, 2, 4, 7, 8, 12)
    canc = _dig_good(c, "Mars") or c.sees("Jupiter", "Mars") or c.s["Jupiter"] == c.s["Mars"] or (c.h["Mars"] == 1 and c.s["Mars"] in (0, 4, 10))
    return md and canc, ["Mars"], "Mars in a dosha house but in own/exalted sign, or with/seen by Jupiter, or in lagna in Aries/Leo/Aquarius"
@rule("Vaiseshikamsa planets (Shadvarga / amsa raja)", "info", "classical", src="BPHS 7 / 36.38-39")
def _(c):
    x = {p: _vaiseshika(c, p) for p in SEVEN}; good = [p for p, n in x.items() if n >= 4]
    return bool(good), good, "planets in own/exaltation sign in 4+ of 10 vargas (Gopuramsa or higher): " + ", ".join(f"{p} {AMSA.get(min(n,10))}" for p, n in x.items() if n >= 2)
SUPERSEDED = {"Pamara (low conduct)", "Dushkriti (wrong deeds)", "Mriti (8th-house stress)", "Anapatya / Aputra / Vamsacheda (children delayed or denied)",
              "Yuddhat Pashchad Druta (wavers after a fight)", "Raja Yoga Bhanga"}   # replaced by corrected rules of another name (or judged not a real yoga)
CONFLICTS = [("Sheeghra Vivaha (early marriage)", "Vilambita Vivaha (late marriage)"), ("Satkalatra (good spouse)", "Kalatra Nasha / Vivaha Bhanga / Dampatya Viyoga (separation risk)"),
             ("Bahuputra (several children)", "Anapatya (no children shown)"), ("Matru Sneha (mother's affection)", "Matru Shatrutva (friction with mother)"),
             ("Sumukha (pleasant face and speech)", "Durmukha / Nishturabhashi (harsh speech)"), ("Teevra Buddhi (quick mind)", "Buddhi Jada / Jada (slow learning)"),
             ("Sharira Saukhya (good health)", "Rogagrastha (prone to illness)"), ("Nishkapata (honest)", "Kapata (deceit)"),
             ("Bandhu Pujya (respected by relatives)", "Bandhubhis Tyakta (left by relatives)"), ("Bhratru Vriddhi (siblings thrive)", "Sodaranasha (sibling loss)"),
             ("Shubha", "Ashubha"), ("Shubhamala", "Ashubhamala"), ("Dehasthaulya (heavy build)", "Krishanga (thin build)")]


VERIFIED = {'Jaya': 'BVR 58 (checked)', 'Vidyut': 'BVR 59 (checked)', 'Bharati': 'BVR 29 (checked)', 'Bahudravyarjana': 'BVR 129 / Wikipedia Dhana yoga (checked)', 'Duryoga': 'BVR 103 (checked)', 'Sharira Saukhya (good health)': 'BVR 108 (checked)', 'Dehapushti (well-built body)': 'BVR 109 (checked)', 'Dehakashta (bodily trouble)': 'BVR 110 (checked)', 'Krishanga (thin build)': 'BVR 112-113 (checked)'}



# ---- BPHS 83 curse branches checked against the verse page (enjoylearningsanskrit, ch. 83). Sensitive: childlessness readings, astrologer view only.
def _withmal(c, p): return any(q != p and c.s[q] == c.s[p] for q in c.mal)
def _afflicted(c, k): return bool(c.mal_on(k))
def _branches(c, items):
    hit = [v for v, ok in items if ok]
    return bool(hit), hit
@rule("Brahmana Shapa", "curse", "bphs", True, "BPHS 83.72-78")
def _(c):
    L = c.L; h = c.h
    ok, hit = _branches(c, [
        ("83.72", c.s["Rahu"] in (8, 11) and all(h[p] == 5 for p in ("Jupiter", "Mars", "Saturn")) and h[L[9]] in DUS),
        ("83.73", h[L[9]] == 5 and h[L[5]] == 12 and all(c.s[p] == c.s[L[5]] for p in ("Jupiter", "Mars", "Rahu") if p != L[5])),
        ("83.74", c.dig(L[9]) == "debilitated" and h[L[12]] == 5 and (c.s["Rahu"] == c.s[L[12]] or c.sees("Rahu", L[12]))),
        ("83.75", c.dig("Jupiter") == "debilitated" and h["Rahu"] in (1, 5) and h[L[5]] in DUS),
        ("83.76", (L[5] == "Jupiter" and h["Jupiter"] == 8 and _withmal(c, "Jupiter")) or (c.s[L[5]] == c.s["Sun"] == c.s["Moon"] and L[5] not in ("Sun", "Moon"))),
        ("83.77", c.nav["Jupiter"] in (9, 10) and c.s["Jupiter"] == c.s["Saturn"] == c.s["Mars"] and h[L[5]] == 12),
        ("83.78", (h["Saturn"] == h["Jupiter"] == 1) or (h["Saturn"] == h["Rahu"] == 9) or (h["Saturn"] == h["Jupiter"] == 12))])
    return ok, ["Jupiter", L[5], L[9]], "BPHS " + ", ".join(hit) if hit else "no branch"
@rule("Matula Shapa", "curse", "bphs", True, "BPHS 83.65-66")
def _(c):
    h, L = c.h, c.L
    ok, hit = _branches(c, [
        ("83.65", all(h[p] == 5 for p in ("Mercury", "Jupiter", "Mars", "Rahu")) and h["Saturn"] == 1),
        ("83.66", h[L[1]] == 5 and h[L[5]] == 5 and all(h[p] == 5 for p in ("Mercury", "Mars", "Saturn")))])
    return ok, ["Mercury", L[5]], "BPHS " + ", ".join(hit) if hit else "no branch"
@rule("Patni Shapa", "curse", "bphs", True, "BPHS 83.82-92")
def _(c):
    h, L = c.h, c.L
    ok, hit = _branches(c, [
        ("83.82", h[L[7]] == 5 and SIGN_LORD[c.nav["Saturn"]] == L[7] and h[L[5]] == 12),
        ("83.83", h[L[7]] == 12 and h[L[5]] == 12 and _withmal(c, "Jupiter")),
        ("83.84", h["Venus"] == 5 and h[L[7]] == 8 and _withmal(c, "Jupiter")),
        ("83.85", any(h[p] == 2 for p in c.mal) and h[L[7]] == 12 and any(h[p] == 5 for p in c.mal)),
        ("83.86", h["Venus"] == 9 and h[L[7]] == 12 and _afflicted(c, 1) and _afflicted(c, 5)),
        ("83.88", c.sign_of_house(5) in (1, 6) and h["Rahu"] == 5 and h["Moon"] == 5 and all(any(h[p] == k for p in c.mal) for k in (12, 1, 2))),
        ("83.89", h["Saturn"] == h["Venus"] == 7 and h[L[8]] == 5 and h["Sun"] == 5 and h["Rahu"] == 1),
        ("83.90", h["Mars"] == 2 and h["Jupiter"] == 12 and h["Venus"] == 5 and ((h["Saturn"] == h["Rahu"] == 5) or any(c.sees(p, "Venus") for p in c.mal))),
        ("83.91", h[L[2]] == 12 and h[L[7]] == 12 and h["Mars"] == 5 and h["Saturn"] == 1 and _withmal(c, "Jupiter")),
        ("83.92", h["Rahu"] == 1 and h["Saturn"] == 5 and h["Mars"] == 9 and h[L[5]] == 8 and h[L[7]] == 8)])
    return ok, ["Venus", L[7], L[5]], "BPHS " + ", ".join(hit) if hit else "no branch"


def run(b: BirthData, on: str = "2026-12-11") -> list[dict]:
    c = C(b, on); out = []
    last = {}
    for R in RULES: last[R["name"]] = R                       # a later definition of the same name wins
    for old in SUPERSEDED: last.pop(old, None)
    for R in last.values():
        try:
            ok, mem, why = R["fn"](c)
        except Exception as e:
            ok, mem, why = False, [], f"error: {e}"
        conf, src = (("verified", VERIFIED[R["name"]]) if R["name"] in VERIFIED else (R["conf"], R["src"]))
        out.append({"name": R["name"], "group": R["group"], "present": bool(ok), "members": mem, "why": why,
                    "conf": conf, "sensitive": R["sensitive"], "source": src})
    by = {r["name"]: r for r in out}
    for a, b_ in CONFLICTS:                                     # textbook yogas can contradict: never show one side alone as fact
        if by.get(a, {}).get("present") and by.get(b_, {}).get("present"):
            by[a]["conflict"] = b_; by[b_]["conflict"] = a
    from yoga_baserate import rate
    for r in out: r["base_rate"] = rate(r["name"])
    return out


if __name__ == "__main__":
    rows = run(BirthData(1990, 3, 15, 10, 20, 5.5, 26.91, 75.79))  # fictional sample
    print(len(rows), "rules;", sum(r["present"] for r in rows), "present;", [r["name"] for r in rows if r["why"].startswith("error")])
