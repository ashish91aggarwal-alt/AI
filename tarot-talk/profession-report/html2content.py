"""Turn a hand-built report HTML (one <div class="page"> per page) into content.json shape so checks.py can gate it.
    python3 html2content.py report.html /tmp/work/report.content.json
"""
import re, html, json, sys
s = open(sys.argv[1], encoding="utf-8").read()
s = re.sub(r"(?s)<style.*?</style>|<script.*?</script>", "", s)
body = s[s.find("<body"):]
starts = [m.start() for m in re.finditer(r'<div class="page', body)] + [len(body)]
clean = lambda h: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()
pages = []
for a, b in zip(starts, starts[1:]):
    ch = body[a:b]
    kick = clean((re.search(r'<div class="kick">(.*?)</div>', ch, re.S) or [None, ""])[1]) if re.search(r'class="kick"', ch) else ""
    title = clean((re.search(r"<h[12][^>]*>(.*?)</h[12]>", ch, re.S) or [None, ""])[1]) if re.search(r"<h[12]", ch) else ""
    lead = clean((re.search(r'<p class="lead">(.*?)</p>', ch, re.S) or [None, ""])[1]) if 'class="lead"' in ch else ""
    blocks = []
    for t in re.findall(r"(?s)<table.*?</table>", ch):
        rows = [[clean(c) for c in re.findall(r"(?s)<t[hd][^>]*>(.*?)</t[hd]>", r)] for r in re.findall(r"(?s)<tr.*?</tr>", t)]
        blocks.append({"type": "table", "rows": rows})
    rest = re.sub(r"(?s)<table.*?</table>", "", ch)
    for el in re.findall(r"(?s)<(?:p|li|h3|div class=\"card[^\"]*\"[^>]*)>(.*?)</(?:p|li|h3|div)>", rest):
        t = clean(el)
        if t: blocks.append({"type": "note", "text": t})
    pages.append({"kick": kick, "title": title, "lead": lead, "blocks": blocks})
json.dump({"pages": pages}, open(sys.argv[2], "w"), ensure_ascii=False, indent=0)
print(len(pages), "pages", [p["kick"] for p in pages])
