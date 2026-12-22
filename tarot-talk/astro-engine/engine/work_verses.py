"""Conditional classical verses about work characteristics: parse their conditions, test them on a chart (audit part 5).

A verse such as Saravali "Mars and Mercury together in the 9th: chief of men, skilled in scriptures" is a DIRECT
classical rule with a condition. It says something only about charts that meet the condition; on other charts it is
silent (never a 'no'). rules/work_evidence.json lists every such verse found for a characteristic, with its condition
parsed into atoms by `parse` below. A verse whose condition we cannot parse exactly is listed with `atoms: null` and is
never applied (we do not guess the rest of a condition).

Atoms (all must hold):
  ["house", P, n, ref]       P in the n-th house from ref ("lagna" or "Moon"), whole-sign
  ["sign", P, [signs]]       P in one of these signs (index 0 = Aries)
  ["navamsa", P, [signs]]    P's navamsa sign is one of these
  ["navamsa_lord", P, Q]     P in a navamsa owned by Q
  ["aspected_by", P, Q]      Q casts a full graha drishti on P's sign (BPHS 26; Mars 4/8, Jupiter 5/9, Saturn 3/10)
  ["together", [P, Q, ...]]  all in one sign
  ["dignity", P, d]          d in exalted, debilitated, own

`fires(c, atoms)` evaluates on an evidence.ChartFacts. Nothing here weighs a verse: the texts give no weights.
"""
from __future__ import annotations

import re

PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu")
SIGNS = ("Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces")
_P = r"(Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn|Rahu|Ketu)"
_S = r"(Aries|Taurus|Gemini|Cancer|Leo|Virgo|Libra|Scorpio|Sagittarius|Capricorn|Aquarius|Pisces)"
_N = r"(\d{1,2})(?:st|nd|rd|th)"
_PL = r"((?:Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn|Rahu|Ketu)(?:(?:, | and |, and )(?:Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn|Rahu|Ketu))+)"
OWN = {"Sun": [4], "Moon": [3], "Mars": [0, 7], "Mercury": [2, 5], "Jupiter": [8, 11], "Venus": [1, 6], "Saturn": [9, 10]}


def _plist(s):
    return re.findall(_P, s)


def _h(n):
    n = int(n)
    if not 1 <= n <= 12:
        raise ValueError
    return n


def parse(text: str):
    """Condition text -> list of atoms, or None when the text is not one of the exact shapes we read."""
    t = text.strip().rstrip(".")
    t = re.sub(r":\s*general$", "", t)
    t = re.sub(r"\bthe (lagna|ascendant)\b", "lagna", t, flags=re.I)
    t = re.sub(r"\bascendant\b", "lagna", t, flags=re.I)
    try:
        m = re.fullmatch(_P + r" in (?:the )?" + _N + r"(?: house)?(?: from (?:the )?(Moon|lagna))?", t)
        if m:
            return [["house", m[1], _h(m[2]), "Moon" if m[3] == "Moon" else "lagna"]]
        m = re.fullmatch(_P + r" in house (\d{1,2})", t)
        if m:
            return [["house", m[1], _h(m[2]), "lagna"]]
        m = re.fullmatch(_P + r" in lagna", t, flags=re.I)
        if m:
            return [["house", m[1], 1, "lagna"]]
        m = re.fullmatch(_P + r" in " + _S + r"(?:/" + _S + r")?(?: aspected by " + _P + r")?", t)
        if m:
            a = [["sign", m[1], sorted({SIGNS.index(x) for x in (m[2], m[3]) if x})]]
            if m[4]:
                if m[4] == m[1]:
                    return None
                a.append(["aspected_by", m[1], m[4]])
            return a
        m = re.fullmatch(_P + r" in " + _S + r"(?:/" + _S + r")? navam?sh?a(?: aspected by " + _P + r")?", t)
        if m:
            a = [["navamsa", m[1], sorted({SIGNS.index(x) for x in (m[2], m[3]) if x})]]
            if m[4]:
                a.append(["aspected_by", m[1], m[4]])
            return a
        m = re.fullmatch(_P + r" in " + _P + r"(?:'s)? navam?sh?a(?: aspected by " + _P + r")?", t)
        if m:
            a = [["navamsa_lord", m[1], m[2]]]
            if m[3]:
                a.append(["aspected_by", m[1], m[3]])
            return a
        m = re.fullmatch(_P + r" (exalted|debilitated|in own sign|in its own sign)", t)
        if m:
            return [["dignity", m[1], {"exalted": "exalted", "debilitated": "debilitated"}.get(m[2], "own")]]
        m = re.fullmatch(_PL + r" together(?: in (?:the )?" + _N + r"(?: house)?(?: from (?:the )?(Moon|lagna))?)?", t)
        if m:
            ps = _plist(m[1])
            if len(set(ps)) != len(ps):
                return None
            a = [["together", ps]]
            if m[2]:
                a.append(["house", ps[0], _h(m[2]), "Moon" if m[3] == "Moon" else "lagna"])
            return a
        m = re.fullmatch(r"((?:Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn)(?:-(?:Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn))+)(?: in house (\d{1,2}))?", t)
        if m:
            ps = m[1].split("-")
            if len(set(ps)) != len(ps):
                return None
            a = [["together", ps]]
            if m[2]:
                a.append(["house", ps[0], _h(m[2]), "lagna"])
            return a
    except ValueError:
        return None
    return None


def _nav_sign(c, p):
    n = c.P[p].get("navamsa")
    if n is None:
        return None
    return SIGNS.index(n) if isinstance(n, str) else int(n)


def holds(c, a) -> bool:
    k = a[0]
    if k == "house":
        _, p, n, ref = a
        base = c.asc if ref == "lagna" else c.sign["Moon"]
        return (c.sign[p] - base) % 12 + 1 == n
    if k == "sign":
        return c.sign[a[1]] in a[2]
    if k == "navamsa":
        s = _nav_sign(c, a[1])
        return s is not None and s in a[2]
    if k == "navamsa_lord":
        s = _nav_sign(c, a[1])
        return s is not None and s in OWN.get(a[2], [])
    if k == "aspected_by":
        return c.aspects_sign(a[2], c.sign[a[1]])
    if k == "together":
        return len({c.sign[p] for p in a[1]}) == 1
    if k == "dignity":
        d = c.dignity(a[1])
        if a[2] == "own":
            # part 6 agreement check: "own sign" is the sign (Mercury in Virgo is in its own sign though also exalted),
            # as the coded conditions read it
            return d in ("own", "moolatrikona_sign", "moolatrikona") or c.sign[a[1]] in OWN.get(a[1], [])
        return d == a[2]
    raise ValueError(f"unknown atom {a}")


def fires(c, atoms) -> bool | None:
    """True / False on this chart; None when the verse's condition was not parsed (never applied)."""
    if atoms is None:
        return None
    return all(holds(c, a) for a in atoms)


def describe(atoms) -> str:
    if atoms is None:
        return "condition not coded"
    out = []
    for a in atoms:
        k = a[0]
        if k == "house":
            out.append(f"{a[1]} in house {a[2]} from {'the Moon' if a[3] == 'Moon' else 'the lagna'}")
        elif k == "sign":
            out.append(f"{a[1]} in {'/'.join(SIGNS[s] for s in a[2])}")
        elif k == "navamsa":
            out.append(f"{a[1]} in {'/'.join(SIGNS[s] for s in a[2])} navamsa")
        elif k == "navamsa_lord":
            out.append(f"{a[1]} in a navamsa of {a[2]}")
        elif k == "aspected_by":
            out.append(f"{a[1]} aspected by {a[2]}")
        elif k == "together":
            out.append(" + ".join(a[1]) + " in one sign")
        elif k == "dignity":
            out.append(f"{a[1]} {a[2]}")
    return "; ".join(out)
