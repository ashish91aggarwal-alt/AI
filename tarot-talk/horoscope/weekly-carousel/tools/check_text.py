"""Text checks for readings.json: word limits, duplicates, banned words, Roman letters in Hindi."""
import json, sys, re, itertools, difflib
d = json.load(open(sys.argv[1])); A = ['work','love','money','family','health','travel','personal']
BAN = {'en': ['danger','disaster','death','die ','curse','doom'], 'hi': ['खतरा','विनाश','मृत्यु','मौत','अनर्थ']}
LIM = {'en': (7, 9), 'hi': (8, 10)}   # headline, line
bad = []
for lang in ('en','hi'):
    lines = []
    for r in d['rashis']:
        x = r[lang]; h = len(x['headline'].split())
        if h > LIM[lang][0]: bad.append((lang, r['id'], 'headline words', h))
        for a in A:
            n = len(x[a].split()); lines.append((r['id'], a, x[a]))
            if n > LIM[lang][1]: bad.append((lang, r['id'], a, f'{n} words'))
        rw = len(x.get('remedy', '').split())
        if not x.get('remedy'): bad.append((lang, r['id'], 'missing remedy'))
        elif rw > (15 if lang == 'en' else 16) or len(x['remedy']) > (78 if lang == 'en' else 80): bad.append((lang, r['id'], 'remedy too long', rw, len(x['remedy'])))
        if len(x['headline']) > (28 if lang == 'en' else 32): bad.append((lang, r['id'], 'headline too long for one line', len(x['headline'])))
        for v in x.values():
            if any(b in v.lower() for b in BAN[lang]): bad.append((lang, r['id'], 'banned word', v))
            if lang == 'hi' and re.search('[A-Za-z]', v): bad.append((lang, r['id'], 'Roman letters', v))
    for (i1, a1, t1), (i2, a2, t2) in itertools.combinations(lines, 2):
        if i1 != i2 and difflib.SequenceMatcher(None, t1.lower(), t2.lower()).ratio() > .72: bad.append((lang, 'near-duplicate', f'{i1}.{a1}', f'{i2}.{a2}'))
for v in d['sky_lines']['hi'] + [d['week']['hi']]:
    if re.search('[A-Za-z]', v): bad.append(('hi', 'sky/week Roman letters', v))
print('PROBLEMS' if bad else 'ALL CHECKS PASS'); [print(b) for b in bad]
