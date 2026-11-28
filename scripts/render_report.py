"""Renders research/latest.json into a readable, self-contained report/index.html."""
import json, html, os

d = json.load(open("research/latest.json"))
e = lambda s: html.escape(str(s if s is not None else ""))

def srcs(lst):
    if not lst: return ""
    return '<span class="src">' + " ".join(
        f'<a href="{e(s["url"])}" title="{e(s["title"])}">[{i+1}]</a>' for i, s in enumerate(lst)) + "</span>"

def claim(c):
    lab = {"fact": "Fact", "analysis": "Analysis", "view": "View"}[c["type"]]
    return f'<li class="{c["type"]}"><b class="tag">{lab}</b> {e(c["text"])} {srcs(c.get("sources"))}</li>'

ACT = {"consider": "Consider", "consider-gradually": "Consider — in steps", "consider-small": "Consider — small position",
       "hold-watch": "Hold / don't add", "watch": "Watch only", "none": "No trade"}
def fmtv(m):
    v = m["value"]
    if m["unit"] == "%": return f"{v:.2f}%"
    if m["unit"] == "pts": return f"{v:,.2f}"
    if m["unit"] == "USD": return f"${v:,.2f}"
    return f"Rs {v:,.2f}" if v < 1000 else f"Rs {v:,.0f}"

parts = []
parts.append(f'''<header><div class="k">Investment Studio · Daily research</div><h1>Market brief — {e(d["market_date"])}</h1>
<p class="sub">{e(d["investor_profile"])}</p></header>''')
parts.append('<section class="card"><h2>Today in four lines</h2><ul class="claims">' + "".join(claim(c) for c in d["summary"]) + "</ul></section>")
tiles = "".join(f'''<div class="tile{'' if m['verified'] else ' unv'}"><span>{e(m['label'])}</span><b>{e(fmtv(m))}</b>
<small>{(f"{m['change_pct']:+.2f}% · " if m.get('change_pct') is not None else '')}{e(m['as_of'])}{'' if m['verified'] else ' · unverified'}</small>
{f'<small>{e(m["note"])}</small>' if m.get('note') else ''}{srcs(m['sources'])}</div>''' for m in d["market"])
parts.append(f'<section class="card"><h2>Market pulse</h2><div class="tiles">{tiles}</div></section>')

def idea(i):
    meta = f'<span class="pill a-{e(i["action"])}">{e(ACT.get(i["action"], i["action"]))}</span><span class="pill">Risk: {e(i["risk"])}</span><span class="pill">Confidence: {e(i["confidence"])}</span><span class="pill">{e(i["time"])}</span>'
    px = f'<div class="px">Price at call: Rs {i["price_at_call"]:,.2f} ({e(i["price_date"])})</div>' if i.get("price_at_call") else ""
    ag = ('<h4>The case against</h4><ul class="claims">' + "".join(claim(c) for c in i["against"]) + "</ul>") if i["against"] else ""
    rule = f'<p class="rule">Rule: {e(i["rule"])}</p>' if i.get("rule") else ""
    return f'''<article class="idea"><h3>{e(i.get("ticker") + " · " if i.get("ticker") else "")}{e(i["name"])}</h3><div class="meta">{meta}</div>{px}
<h4>Why</h4><ul class="claims">{"".join(claim(c) for c in i["thesis"])}</ul>{ag}{rule}</article>'''
parts.append('<section class="card"><h2>Long-term ideas</h2>' + "".join(idea(i) for i in d["ideas"] if i["horizon"] == "long") + "</section>")
parts.append('<section class="card"><h2>Short-term</h2>' + "".join(idea(i) for i in d["ideas"] if i["horizon"] == "short") + "</section>")

a = d["allocation"]
parts.append(f'''<section class="card"><h2>Suggested split <span class="tag view">View</span></h2><p class="sub">{e(a["for"])}</p>
<div class="split">{"".join(f'<div><b>{e(s["pct"])}</b><span>{e(s["bucket"])}</span><small>{e(s["what"])}</small></div>' for s in a["split"])}</div>
<p>{e(a["why"])} {srcs(a["sources"])}</p></section>''')

rows = "".join(f'''<tr><td>{e(c["asset"])} {srcs(c["sources"])}</td><td>{e(c.get("return_text") or (str(c["return_pct"]) + "%"))}</td>
<td>{e(str(c["real_pct"]) + " pts" if c.get("real_pct") is not None else "—")}</td><td>{e(c["risk"])}</td><td>{e(c["liquidity"])}</td></tr>''' for c in d["compare"])
parts.append(f'''<section class="card"><h2>Where money works now</h2><div class="scroll"><table><thead><tr><th>Option</th><th>Return</th><th>Above inflation</th><th>Risk</th><th>Access</th></tr></thead><tbody>{rows}</tbody></table></div></section>''')

parts.append('<section class="card"><h2>Risk alerts</h2>' + "".join(f'''<div class="risk s-{e(r["severity"])}"><b>{e(r["title"])}</b> <span class="pill">{e(r["severity"])}</span>
<p>{e(r["detail"])} {srcs(r["sources"])}</p><small>Hurts: {e(", ".join(r["affects"]))}{(" · Helps: " + e(", ".join(r["positive_for"]))) if r.get("positive_for") else ""}</small></div>''' for r in d["risks"]) + "</section>")

parts.append('<section class="card"><h2>News linked to holdings</h2>' + "".join(f'''<div class="news"><small>{e(n["date"])} · {e(n["impact"])}</small><b>{e(n["title"])}</b>
<p>{e(n["reaction"])} {srcs(n["sources"])}</p><div>{"".join(f'<span class="chip">{e(t)}</span>' for t in n["tickers"] + n["sectors"])}</div></div>''' for n in d["news"]) + "</section>")

parts.append('<section class="card"><h2>Coming up</h2><ul>' + "".join(f'<li><b>{e(v["date"])}</b> — {e(v["title"])} {srcs(v["sources"])}</li>' for v in d["events"]) + "</ul></section>")
parts.append('<section class="card"><h2>Data quality notes</h2><ul>' + "".join(f"<li>{e(x)}</li>" for x in d["data_quality"]) + f'</ul><p class="sub">{e(d["disclaimer"])}</p></section>')

css = """
:root{color-scheme:dark}*{box-sizing:border-box;min-width:0}
body{margin:0;font:15px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif;color:#eef0ff;background:radial-gradient(120% 50% at 50% -5%,#6f82ff 0%,rgb(111 130 255/.25) 30%,transparent 60%) no-repeat,#23263f}
main{max-width:820px;margin:0 auto;padding:18px 14px 60px}
header{padding:10px 4px 6px}.k{color:#9da3cc;font-size:13px}h1{font-size:clamp(26px,6vw,34px);line-height:1.1;margin:4px 0}
.sub{color:#9da3cc;font-size:13.5px;margin:4px 0}
.card{background:linear-gradient(160deg,rgb(255 255 255/.07),rgb(255 255 255/.02)),#2d3050;border:1px solid rgb(255 255 255/.07);border-radius:20px;padding:16px;margin-top:14px}
h2{font-size:18px;margin:0 0 10px}h3{font-size:16px;margin:0 0 6px}h4{font-size:13px;color:#9da3cc;margin:10px 0 4px;font-weight:600}
ul.claims{list-style:none;padding:0;margin:0;display:grid;gap:6px}
.tag{font-size:11px;font-weight:700;padding:1px 7px;border-radius:99px;margin-right:4px;display:inline-block}
.fact .tag{background:rgb(91 227 138/.16);color:#7ff0a6}.analysis .tag{background:rgb(94 224 255/.16);color:#8fe9ff}.view .tag,.tag.view{background:rgb(178 140 255/.2);color:#cdb6ff}
.src a{color:#8fa0ff;font-size:12px;text-decoration:none;margin-left:2px}
.tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px}
.tile{background:rgb(255 255 255/.05);border-radius:14px;padding:10px;display:flex;flex-direction:column;gap:2px}.tile span{font-size:12px;color:#9da3cc}.tile b{font-size:17px}.tile small{font-size:11.5px;color:#9da3cc}
.tile.unv{outline:1px dashed rgb(255 207 92/.5)}
.idea{border-top:1px solid rgb(255 255 255/.08);padding:12px 0}.idea:first-of-type{border-top:0;padding-top:0}
.meta{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:4px}.pill{font-size:12px;background:rgb(255 255 255/.07);padding:2px 9px;border-radius:99px}
.a-consider,.a-consider-gradually,.a-consider-small{background:rgb(91 227 138/.18)!important;color:#8ff3b3}.a-hold-watch,.a-watch{background:rgb(255 207 92/.18)!important;color:#ffd77a}.a-none{background:rgb(255 255 255/.1)!important}
.px{font-size:13px;color:#cfd3f5}.rule{font-size:13px;color:#ffd77a;margin:8px 0 0}
.split{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:8px 0}.split div{background:rgb(255 255 255/.05);border-radius:14px;padding:10px;display:flex;flex-direction:column}.split b{font-size:20px}.split small{color:#9da3cc;font-size:12px}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:13px}th,td{text-align:left;padding:8px 6px;border-top:1px solid rgb(255 255 255/.08);vertical-align:top}th{color:#9da3cc;font-weight:600;border-top:0}
.risk{border-left:3px solid #ffcf5c;padding:4px 0 4px 10px;margin:10px 0}.risk.s-high{border-color:#ff7a8a}.risk p{margin:4px 0}.risk small{color:#9da3cc}
.news{border-top:1px solid rgb(255 255 255/.08);padding:10px 0}.news:first-of-type{border-top:0}.news small{color:#9da3cc}.news b{display:block}.news p{margin:4px 0}
.chip{display:inline-block;font-size:11.5px;background:rgb(124 140 255/.18);color:#c9d0ff;border-radius:99px;padding:1px 8px;margin:2px 4px 0 0}
@media(max-width:520px){.split{grid-template-columns:1fr}}
"""
os.makedirs("report", exist_ok=True)
open("report/index.html", "w").write(f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Market brief {e(d["market_date"])}</title><style>{css}</style></head><body><main>{"".join(parts)}</main></body></html>''')
print("ok")
