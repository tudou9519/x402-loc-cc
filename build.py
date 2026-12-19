#!/usr/bin/env python3
"""Static site generator: issues/*.json + site.json -> index/archive/issue pages/feed."""
import html, json, pathlib, re

ROOT = pathlib.Path(__file__).parent
site = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
issues = []
for p in sorted((ROOT / "issues").glob("*.json"), reverse=True):
    issues.append(json.loads(p.read_text(encoding="utf-8")))

def esc(s): return html.escape(str(s), quote=True)

CSS = """
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font-family:-apple-system,'PingFang SC','Microsoft YaHei',sans-serif;background:var(--bg);color:var(--ink);line-height:1.75}
a{color:inherit;text-decoration:none}
.wrap{max-width:1080px;margin:0 auto;padding:0 20px}
header{position:sticky;top:0;z-index:9;backdrop-filter:blur(14px);background:var(--head);border-bottom:1px solid var(--line)}
.nav{display:flex;align-items:center;gap:18px;padding:14px 0}
.logo{display:flex;align-items:center;gap:12px;font-weight:800;font-size:20px;letter-spacing:1px}
.mark{width:40px;height:40px;border-radius:12px;display:grid;place-items:center;background:var(--grad);color:#fff;font-size:20px;font-weight:900;box-shadow:0 8px 24px var(--glow)}
.nav nav{margin-left:auto;display:flex;gap:20px;font-size:15px;color:var(--mut)}
.nav nav a:hover{color:var(--acc)}
.hero{padding:64px 0 34px;position:relative;overflow:hidden}
.hero::before{content:'';position:absolute;inset:-40% -10% auto;height:520px;background:radial-gradient(closest-side,var(--glow),transparent);opacity:.55;pointer-events:none}
.kicker{display:inline-block;padding:4px 14px;border:1px solid var(--acc);color:var(--acc);border-radius:999px;font-size:13px;letter-spacing:3px}
h1{font-size:clamp(34px,6vw,58px);line-height:1.2;margin:20px 0 14px}
h1 .hl{background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}
.lead{font-size:18px;color:var(--mut);max-width:760px;margin:0}
.stats{display:flex;gap:14px;flex-wrap:wrap;margin:30px 0 6px}
.stat{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px 22px;min-width:140px}
.stat b{display:block;font-size:26px;color:var(--acc)}
.stat span{font-size:13px;color:var(--mut)}
.issue-head{margin:44px 0 8px;display:flex;align-items:baseline;gap:16px;flex-wrap:wrap}
.issue-head h2{font-size:28px;margin:0}
.date{color:var(--mut);font-size:15px}
.intro{color:var(--mut);max-width:860px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:18px;margin:26px 0 10px}
.card{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:22px;display:flex;flex-direction:column;gap:10px;transition:transform .18s,border-color .18s}
.card:hover{transform:translateY(-4px);border-color:var(--acc)}
.card .top{display:flex;align-items:center;gap:10px}
.tag{font-size:12px;padding:3px 11px;border-radius:999px;background:var(--tagbg);color:var(--acc);font-weight:700;letter-spacing:1px}
.hot{margin-left:auto;font-size:13px;color:var(--hot);font-weight:800}
.card h3{margin:0;font-size:19px;line-height:1.45}
.card p{margin:0;color:var(--mut);font-size:15px;flex:1}
.meta{font-size:14px;background:var(--tagbg);border-radius:12px;padding:10px 14px}
.meta b{color:var(--acc)}
.foot{display:flex;align-items:center;gap:10px;font-size:13px;color:var(--mut);border-top:1px dashed var(--line);padding-top:12px}
.go{margin-left:auto;background:var(--grad);color:#fff;padding:7px 16px;border-radius:999px;font-weight:700;font-size:14px;white-space:nowrap}
.go:hover{opacity:.88}
.archive{margin:30px 0 60px;display:grid;gap:12px}
.arc{display:flex;gap:16px;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px 22px}
.arc:hover{border-color:var(--acc)}
.arc .d{color:var(--acc);font-weight:800;white-space:nowrap}
.arc .t{font-weight:700}
.arc .n{margin-left:auto;color:var(--mut);font-size:14px;white-space:nowrap}
footer{border-top:1px solid var(--line);padding:34px 0 46px;color:var(--mut);font-size:14px;margin-top:56px}
.note{background:var(--tagbg);border:1px solid var(--line);border-radius:16px;padding:16px 20px;color:var(--mut);font-size:14px;margin:26px 0}
@media(max-width:640px){.nav nav{gap:12px;font-size:14px}.hero{padding:42px 0 22px}}
/* --- 2026-12-19 纯 CSS 高级感升级（借 React Bits/Aceternity 视觉思路，无 JS） --- */
body{background-image:radial-gradient(900px 480px at 85% -5%,var(--glow),transparent 60%),radial-gradient(700px 420px at -10% 30%,rgba(245,158,11,.14),transparent 60%)}
.hero::after{content:'';position:absolute;inset:0;background-image:linear-gradient(var(--line) 1px,transparent 1px),linear-gradient(90deg,var(--line) 1px,transparent 1px);background-size:44px 44px;opacity:.35;-webkit-mask-image:radial-gradient(ellipse 80% 90% at 50% 0%,#000 30%,transparent 75%);mask-image:radial-gradient(ellipse 80% 90% at 50% 0%,#000 30%,transparent 75%);pointer-events:none}
.hero .wrap{position:relative;z-index:1}
@keyframes rise{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:none}}
.hero .kicker,.hero h1,.hero .lead,.hero .stats{animation:rise .7s cubic-bezier(.2,.7,.2,1) both}
.hero h1{animation-delay:.08s}.hero .lead{animation-delay:.16s}.hero .stats{animation-delay:.24s}
h1 .hl{background-size:200% 100%;animation:shine 5s linear infinite}
@keyframes shine{to{background-position:200% 0}}
.kicker{background:var(--card);box-shadow:0 4px 18px var(--glow)}
.stat{background:linear-gradient(160deg,var(--card),var(--tagbg));box-shadow:0 10px 30px rgba(35,21,10,.06);transition:transform .2s,box-shadow .2s}
.stat:hover{transform:translateY(-3px);box-shadow:0 16px 36px var(--glow)}
.card{position:relative;overflow:hidden;box-shadow:0 6px 24px rgba(35,21,10,.05);transition:transform .22s,border-color .22s,box-shadow .22s}
.card::before{content:'';position:absolute;inset:0 0 auto;height:3px;background:var(--grad);opacity:0;transition:opacity .22s}
.card::after{content:'';position:absolute;inset:0;background:radial-gradient(420px circle at 50% -10%,var(--glow),transparent 65%);opacity:0;transition:opacity .25s;pointer-events:none}
.card:hover{transform:translateY(-6px);box-shadow:0 20px 44px rgba(35,21,10,.12)}
.card:hover::before,.card:hover::after{opacity:1}
.card>*{position:relative;z-index:1}
.go{box-shadow:0 6px 18px var(--glow);transition:transform .18s,opacity .18s}
.go:hover{transform:translateY(-1px)}
.arc{transition:transform .2s,border-color .2s,box-shadow .2s}
.arc:hover{transform:translateX(4px);box-shadow:0 12px 30px rgba(35,21,10,.08)}
.issue-head h2{letter-spacing:.5px}
::selection{background:var(--acc);color:#fff}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
"""

def page(title, desc, body, prefix=""):
    vars_css = "".join(f"--{k}:{v};" for k, v in site["theme"].items())
    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<style>:root{{{vars_css}}}{CSS}</style></head><body>
<header><div class="wrap nav">
<a class="logo" href="{prefix}index.html"><span class="mark">{esc(site['mark'])}</span>{esc(site['name'])}</a>
<nav><a href="{prefix}index.html">今日一期</a><a href="{prefix}archive.html">往期归档</a><a href="{prefix}feed.xml">RSS</a></nav>
</div></header>
{body}
<footer><div class="wrap">{esc(site['footer'])}<br>内容由 AI 每日全网检索整理，每条标注来源与直达链接；免费额度与活动规则以官方页面为准，领取前请核对。<br>联系方式 / Contact：X <a href="https://x.com/tudou9519" target="_blank" rel="noopener" style="color:var(--acc);font-weight:700">@tudou9519</a></div></footer>
<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "73fcdcfc4a4d45fbaef6b3dfc47bc0c4"}}'></script></body></html>"""

def card(it, i):
    return f"""<article class="card">
<div class="top"><span class="tag">{esc(it['tag'])}</span><span class="hot">热度 {esc(it.get('score',''))}</span></div>
<h3>{i}. {esc(it['name'])}</h3><p>{esc(it['detail'])}</p>
<div class="meta"><b>{esc(site['meta_label'])}</b> {esc(it['meta'])}</div>
<div class="foot"><span>来源：{esc(it['source'])}</span><a class="go" href="{esc(it['url'])}" target="_blank" rel="noopener">{esc(site['go_label'])} →</a></div>
</article>"""

def issue_block(iss, prefix=""):
    cards = "\n".join(card(it, i + 1) for i, it in enumerate(iss["items"]))
    return f"""<section class="wrap">
<div class="issue-head"><h2>{esc(iss['title'])}</h2><span class="date">{esc(iss['date'])} · 第 {esc(iss.get('no',''))} 期 · {len(iss['items'])} 条</span></div>
<p class="intro">{esc(iss['intro'])}</p>
<div class="grid">{cards}</div>
<div class="note">{esc(iss.get('note',''))}</div>
</section>"""

latest = issues[0]
total_items = sum(len(i["items"]) for i in issues)
hero = f"""<section class="hero"><div class="wrap">
<span class="kicker">{esc(site['kicker'])}</span>
<h1>{site['hero_html']}</h1><p class="lead">{esc(site['lead'])}</p>
<div class="stats">
<div class="stat"><b>{len(issues)}</b><span>已发布期数</span></div>
<div class="stat"><b>{total_items}</b><span>累计收录条目</span></div>
<div class="stat"><b>{esc(latest['date'])}</b><span>最新一期</span></div>
<div class="stat"><b>{esc(site['stat4'])}</b><span>{esc(site['stat4_label'])}</span></div>
</div></div></section>"""

(ROOT / "index.html").write_text(
    page(f"{site['name']} · {latest['title']}", site["lead"], hero + issue_block(latest)), encoding="utf-8")

arc = "\n".join(
    f'<a class="arc" href="issues/{i["date"]}.html"><span class="d">{esc(i["date"])}</span>'
    f'<span class="t">{esc(i["title"])}</span><span class="n">{len(i["items"])} 条 →</span></a>'
    for i in issues)
(ROOT / "archive.html").write_text(page(
    f"往期归档 · {site['name']}", site["lead"],
    f'<section class="wrap"><div class="issue-head"><h2>往期归档</h2></div><div class="archive">{arc}</div></section>'),
    encoding="utf-8")

for iss in issues:
    (ROOT / "issues" / f"{iss['date']}.html").write_text(page(
        f"{iss['title']} · {site['name']}", iss["intro"], issue_block(iss, "../"), "../"), encoding="utf-8")

items_xml = "\n".join(
    f"<item><title>{esc(i['title'])}</title><link>https://{site['domain']}/issues/{i['date']}.html</link>"
    f"<guid>https://{site['domain']}/issues/{i['date']}.html</guid><pubDate>{i['date']}T01:00:00+08:00</pubDate>"
    f"<description>{esc(i['intro'])}</description></item>" for i in issues)
(ROOT / "feed.xml").write_text(
    f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
    f"<title>{esc(site['name'])}</title><link>https://{site['domain']}/</link>"
    f"<description>{esc(site['lead'])}</description>{items_xml}</channel></rss>", encoding="utf-8")

urls = [f"https://{site['domain']}/", f"https://{site['domain']}/archive.html"] + \
    [f"https://{site['domain']}/issues/{i['date']}.html" for i in issues]
sm = "\n".join(f"<url><loc>{u}</loc></url>" for u in urls)
(ROOT / "sitemap.xml").write_text(
    f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>',
    encoding="utf-8")
(ROOT / "robots.txt").write_text(
    f"User-agent: *\nAllow: /\nSitemap: https://{site['domain']}/sitemap.xml\n", encoding="utf-8")
print(f"built {site['domain']}: {len(issues)} issues, {total_items} items")
