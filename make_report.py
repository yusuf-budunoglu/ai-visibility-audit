"""Build the one-page report (report/index.html) from results/summary.json."""
import html, json, os
E = html.escape
S = json.load(open("results/summary.json", encoding="utf-8"))["engines"]
G, M = S["google_ai_mode"], S["gemini-4-hydrogen-medium"]
brands = [b for b in G["mention_rate"] if G["mention_rate"][b] >= 0.1 or M["mention_rate"].get(b, 0) >= 0.1][:14]
third = G["third_party_citations"]; total = G["total_citations"]

bars = "".join(
    f"<div class=row><span class=lab>{E(b)}</span><div class=pair>"
    f"<div class='bar g' style='width:{G['mention_rate'].get(b,0)*100:.0f}%'><i>{G['mention_rate'].get(b,0)*100:.0f}%</i></div>"
    f"<div class='bar m' style='width:{M['mention_rate'].get(b,0)*100:.0f}%'><i>{M['mention_rate'].get(b,0)*100:.0f}%</i></div></div></div>"
    for b in brands)
doms = "".join(f"<li><span>{E(d)}</span><b>{c}</b></li>" for d, c in G["top_domains"][:12])

page = f"""<!DOCTYPE html><html lang=en><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>AI visibility audit: Polish retail banking</title>
<style>
:root{{--ink:#0f1c2e;--mute:#56657a;--line:#dde3ea;--g:#1a73e8;--m:#9a5cf4;--acc:#86bc25}}
*{{box-sizing:border-box;min-width:0}}body{{margin:0;font:16px/1.55 system-ui,-apple-system,Segoe UI,sans-serif;color:var(--ink);background:#fff}}
main{{max-width:1080px;margin:0 auto;padding:36px 22px 60px}}
.k{{color:var(--mute);font-size:14px}}h1{{font-size:clamp(28px,4vw,40px);line-height:1.1;margin:6px 0 14px;text-wrap:balance}}
h2{{font-size:20px;margin:34px 0 10px}}
.figs{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:22px 0}}
.fig{{border-top:3px solid var(--acc);padding:10px 2px}}.fig b{{display:block;font-size:30px;line-height:1.1}}.fig span{{font-size:14px;color:var(--mute)}}
ol li{{margin-bottom:10px}}
.legend{{display:flex;gap:18px;font-size:14px;color:var(--mute);margin-bottom:8px}}.legend i{{display:inline-block;width:12px;height:12px;border-radius:2px;margin-right:6px;vertical-align:-1px}}
.row{{display:grid;grid-template-columns:150px minmax(0,1fr);gap:10px;align-items:center;margin:5px 0}}.lab{{font-size:14px;text-align:right}}
.pair{{display:grid;gap:2px}}.bar{{height:14px;border-radius:2px;position:relative;min-width:2px}}.bar.g{{background:var(--g)}}.bar.m{{background:var(--m)}}
.bar i{{position:absolute;left:calc(100% + 6px);top:-2px;font-style:normal;font-size:12px;color:var(--mute);white-space:nowrap}}
.two{{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);gap:34px}}
ul.d{{list-style:none;padding:0;margin:0}}ul.d li{{display:flex;justify-content:space-between;border-bottom:1px solid var(--line);padding:5px 0;font-size:15px}}
.note{{font-size:14px;color:var(--mute)}}
@media(max-width:760px){{.figs{{grid-template-columns:repeat(2,minmax(0,1fr))}}.two{{grid-template-columns:minmax(0,1fr)}}.row{{grid-template-columns:110px minmax(0,1fr)}}}}
</style></head><body><main>
<div class=k>AI search visibility audit · Polish retail banking · 30 real customer questions · run on 2 Dec 2026 · independent study, not affiliated with any bank</div>
<h1>In AI search, Polish banks are described mostly by comparison sites, and a six-month-old rebrand is still half invisible</h1>
<p>I asked 30 everyday banking questions (25 in Polish, 5 from expats in English) to Google AI Mode, which searches the web, and to Gemini 4 without web access, which answers from model memory. Then I counted which banks each answer names, which bank it names first and which sites it cites.</p>
<div class=figs>
<div class=fig><b>{third/total*100:.0f}%</b><span>of Google AI Mode citations go to third-party sites, not to banks ({third} of {total})</span></div>
<div class=fig><b>0 / 30</b><span>memory answers say "Erste"; 23 still say "Santander" (rebranded 24 Apr 2026)</span></div>
<div class=fig><b>9 / 30</b><span>Google AI Mode answers still use the old Santander name</span></div>
<div class=fig><b>8 / 30</b><span>memory answers recommend Citi Handlowy retail products, sold to VeloBank on 12 Jun 2026</span></div>
</div>
<h2>What a bank should do about it</h2>
<ol>
<li><b>Win the comparison layer, not only your own pages.</b> Ranking and comparison sites (moneteo, bankier, rankomat, kontomaniak, totalmoney) and finance creators are what Google AI Mode reads first. Keep offer data on those sites current every month and track your share of citations, not just your rank.</li>
<li><b>Run entity hygiene after every rebrand or acquisition.</b> State the change plainly on your own site and in structured data (Organization alternateName, sameAs), update Wikipedia and Wikidata, and ask comparison sites to rename listings. Measure the "old name share" in AI answers monthly until it reaches zero.</li>
<li><b>Treat English pages as an AI-visibility asset.</b> Bank Millennium is named first in expat answers by both engines (4 of 5 memory answers, 2 of 5 search answers), and its English-language offer is the reason both give. Competitors without English product pages and passport-onboarding FAQs are missing from this segment.</li>
</ol>
<h2>Who gets mentioned</h2>
<div class=legend><span><i style="background:var(--g)"></i>Google AI Mode (web)</span><span><i style="background:var(--m)"></i>Gemini 4 (memory, no web)</span></div>
<div class=two><div>{bars}<p class=note>Share of the 30 answers that name the bank at least once.</p></div>
<div><h3 style="margin:0 0 8px;font-size:16px">Most cited sites in Google AI Mode</h3><ul class=d>{doms}</ul></div></div>
<h2>Method and limits</h2>
<p class=note>Each question was asked once per engine on 2 Dec 2026. Google AI Mode ran in a logged-in browser session with Polish locale, so some personalisation is possible. Gemini 4 Hydrogen was called through the Antigravity CLI with tools disabled. Brands are matched with regular expressions (brands.json). Citation chips and source cards are stripped before counting. Citations are links on the answer page. Thirty questions with one run each is a directional sample, not a market measurement. Next steps: weekly reruns, ChatGPT and Perplexity with accounts, sentiment per mention. Rebrand and sale dates come from the banks' own announcements (erste.pl, citigroup.com). Code and raw answers: see the repository README. Built by Yusuf Budunoglu with Claude Code.</p>
</main></body></html>"""
os.makedirs("report", exist_ok=True)
open("report/index.html", "w", encoding="utf-8").write(page)
print(len(page))
