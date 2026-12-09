#!/usr/bin/env python3
"""Usage: python3 make_report.py lots.json out.html
lots.json: {"date": "DD.MM.YYYY", "30": [lots...], "31": [lots...]}  (30 = Samarqand shahri, 31 = Samarqand tumani)
"""
import json, sys, re, html
from datetime import datetime

AREAS = {"30": ("Самарқанд ш.", "city"), "31": ("Самарқанд т.", "dist")}

def parse_date(s):
    for f in ("%d.%m.%Y %H:%M", "%Y-%m-%d %H:%M:%S"):
        try: return datetime.strptime(s, f)
        except Exception: pass
    return datetime.max

def money(v):
    return f"{round(v or 0):,}".replace(",", " ")

def lot_url(x):
    if x.get("shop"): return f"https://e-auksionshop.uz/lot-view/{x['id']}"
    st = x.get("status")
    if st in (2, 3, 10): return f"https://e-auksion.uz/lot-view?lot_id={x['id']}"
    if st == 11: return f"https://e-auksion.uz/lot-game-view?lot_id={x['id']}"
    return f"https://e-auksion.uz/auction-result?lots_id={x['id']}"

def short_addr(a):
    a = re.sub(r"^\s*Samarqand viloyati,\s*", "", a or "")
    a = re.sub(r"^\s*Samarqand (shahri|tumani),\s*", "", a)
    return re.sub(r"\s+", " ", a).strip()

e = html.escape
import os
LOCAL = len(sys.argv) > 3 and sys.argv[3] == "--local-img"
def img_src(x):
    if LOCAL:
        return f"img/{x['id']}.jpg" if os.path.exists(f"thumbs/{x['id']}.jpg") else None
    return x.get("img")
data = json.load(open(sys.argv[1], encoding="utf-8"))
rows, shop, seen = [], [], set()
for key, (label, cls) in AREAS.items():
    for x in data.get(key, []):
        if x.get("shop"):
            if x["id"] not in seen: seen.add(x["id"]); shop.append(x)
            continue
        rows.append((parse_date(x["date"]), label, cls, x))
rows.sort(key=lambda r: (r[0], r[3]["id"]))
n_city = sum(1 for r in rows if r[2] == "city"); n_dist = len(rows) - n_city
nearest = rows[0][0].strftime("%d.%m.%Y") if rows else "—"

trs = []
for i, (dt, label, cls, x) in enumerate(rows, 1):
    url = lot_url(x)
    img = (f'<a href="{e(url)}" target="_blank" rel="noopener"><img src="{e(img_src(x))}" alt="" loading="lazy"></a>'
           if img_src(x) else '<span class="noimg">расм йўқ</span>')
    term = f'ҳа ({x.get("term_month") or ""} ой)' if x.get("term") == 1 else "йўқ"
    trs.append(f"""<tr>
<td class="n">{i}</td><td class="ph">{img}</td>
<td><span class="tag {cls}">{label}</span></td>
<td><a href="{e(url)}" target="_blank" rel="noopener">{x['id']}</a></td>
<td class="nm">{e(x['name'].strip())}<div class="ad">{e(short_addr(x['addr']))}</div></td>
<td class="num">{money(x['price'])}</td><td class="num">{money(x.get('zaklad'))}</td>
<td class="dt">{dt.strftime('%d.%m.%Y')}<div class="ad">ариза {e(x['end'][-5:])} гача</div></td>
<td>{term}</td></tr>""")

shop_html = ""
if shop:
    items = "".join(f'<li><a href="{e(lot_url(x))}" target="_blank" rel="noopener">{x["id"]}</a> — {e(x["name"])}, {e(short_addr(x["addr"]))}, {money(x["price"])} сўм</li>' for x in shop)
    shop_html = f'<section class="band"><h2>e-auksionshop лотлари (ҳудуди текширилмаган)</h2><p class="muted">Бу лотлар ҳудуд фильтридан қатъи назар рўйхатда чиқади, манзилида туман ёки шаҳар кўрсатилмаган.</p><ul>{items}</ul></section>'

page = f"""<!DOCTYPE html><html lang="uz"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Нотурар жой лотлари — Самарқанд, {e(data['date'])}</title>
<meta name="robots" content="noindex,nofollow">
<meta name="claude:search" content="Daily report of non-residential real estate lots on auction at e-auksion.uz for Samarkand city and Samarkand district, Uzbekistan. A table with a photo, area, lot number linked to the auction site, name and address, starting price, deposit, auction date and installment terms for each lot. Header shows totals and the nearest auction date.">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#fff,#111416);--ink:light-dark(#14212b,#e8edf0);--mut:light-dark(#5b6b77,#9aa8b2);--line:light-dark(#e3e8ec,#2a3237);--top:#0f4c5c;--acc:#e36414;--city:light-dark(#dcecf4,#173847);--dist:light-dark(#e6f2dc,#24391b)}}
*{{box-sizing:border-box;min-width:0}}body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 "Segoe UI",Roboto,Arial,sans-serif}}
header{{background:var(--top);color:#fff;padding:28px max(4vw,16px)}}h1{{margin:0 0 6px;font-size:clamp(22px,3.4vw,32px);line-height:1.15}}
.sum{{display:flex;flex-wrap:wrap;gap:10px 28px;margin-top:14px}}.sum b{{display:block;font-size:26px}}.sum span{{opacity:.85;font-size:13px}}
.band{{padding:20px max(4vw,16px)}}.muted,.ad{{color:var(--mut);font-size:13px}}a{{color:var(--acc)}}
table{{border-collapse:collapse;width:100%}}th,td{{padding:10px 8px;border-bottom:1px solid var(--line);vertical-align:top;text-align:left}}
th{{font-size:13px;color:var(--mut);font-weight:600}}.num{{text-align:right;white-space:nowrap}}.dt{{white-space:nowrap}}.n{{color:var(--mut)}}
.ph img{{width:120px;height:90px;object-fit:cover;border-radius:6px;display:block;background:var(--line)}}.noimg{{display:inline-block;width:120px;height:90px;line-height:90px;text-align:center;border-radius:6px;background:var(--line);color:var(--mut);font-size:12px}}
.tag{{display:inline-block;padding:2px 8px;border-radius:12px;font-size:12px;white-space:nowrap}}.city{{background:var(--city)}}.dist{{background:var(--dist)}}.nm{{max-width:360px}}
@media(max-width:700px){{thead{{display:none}}tr{{display:grid;grid-template-columns:120px 1fr;gap:4px 12px;padding:12px 0;border-bottom:1px solid var(--line)}}td{{border:0;padding:0}}td.n{{display:none}}td.ph{{grid-row:span 8}}td:not(.ph){{grid-column:2}}.num,.dt{{text-align:left}}
td[data-l]::before{{content:attr(data-l) ": ";color:var(--mut);font-size:12px}}}}
</style></head><body>
<header><h1>Нотурар жой объектлари: Самарқанд шаҳри ва тумани</h1>
<div>e-auksion.uz, савдодаги лотлар · {e(data['date'])} ҳолатига</div>
<div class="sum"><div><b>{len(rows)}</b><span>жами лот</span></div><div><b>{n_city}</b><span>Самарқанд шаҳри</span></div><div><b>{n_dist}</b><span>Самарқанд тумани</span></div><div><b>{nearest}</b><span>энг яқин аукцион</span></div></div></header>
<section class="band"><p class="muted">Аукционлар соат 10:00 да бошланади, ариза бир соат олдин ёпилади. Расм ёки лот рақамини босиб, сайтдаги лот саҳифасини очинг.</p>
<table><thead><tr><th>№</th><th>Расм</th><th>Ҳудуд</th><th>Лот</th><th>Номи ва манзили</th><th class="num">Бошланғич нарх, сўм</th><th class="num">Закалат, сўм</th><th>Аукцион</th><th>Бўлиб тўлаш</th></tr></thead>
<tbody>{''.join(trs) or '<tr><td colspan="9">Бугун савдода нотурар жой объекти йўқ.</td></tr>'}</tbody></table></section>
{shop_html}
<script>{{const h=[...document.querySelectorAll('thead th')].map(t=>t.textContent);document.querySelectorAll('tbody tr').forEach(r=>[...r.children].forEach((c,i)=>{{if(i>2&&i!=4)c.dataset.l=h[i]}}))}}</script>
</body></html>"""
open(sys.argv[2], "w", encoding="utf-8").write(page)
print(f"ok: {len(rows)} lots ({n_city} city, {n_dist} district), {len(shop)} shop")
