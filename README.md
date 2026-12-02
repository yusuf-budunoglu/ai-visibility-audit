# AI visibility audit: Polish retail banking

Which banks do AI assistants recommend when people in Poland ask everyday banking questions, and which sites are those answers built on?

I asked 30 real customer questions to two engines on 2 Dec 2026:

- **Google AI Mode**, which searches the web and cites sources
- **Gemini 4** with no web access, which answers from model memory

25 questions are in Polish and cover accounts, loans and cards, mortgages, savings, and apps and FX. 5 are expat questions in English. For every answer I recorded which banks are named, which one is named first, and which sites are cited.

**One-page report:** [`report/index.html`](report/index.html)

## Findings

| | |
|---|---|
| 73% of Google AI Mode citations go to third-party sites | 181 of 247 links point to comparison sites, media, blogs, Facebook or Reddit, not to banks |
| The Erste rebrand is invisible to model memory | 0 of 30 memory answers say "Erste" and 23 still say "Santander". Santander Bank Polska became Erste Bank Polska on 24 Apr 2026 |
| Search is only halfway there | 9 of 30 Google AI Mode answers still use the old Santander name |
| Stale products are still recommended | 8 of 30 memory answers recommend Citi Handlowy retail loans or cards. That business moved to VeloBank on 12 Jun 2026 |
| Expats get Bank Millennium | It is named first in expat answers by both engines (memory 4/5, search 2/5), and both say it is because of its English app and support |

**What a bank could do about it**

1. Win the comparison layer. Keep offer data on ranking sites current and track your share of citations.
2. Run entity hygiene after a rebrand: Organization `alternateName` and `sameAs`, Wikidata, and renamed listings on comparison sites. Measure the "old name share" every month.
3. Publish English product pages and passport onboarding FAQs to compete for the expat segment.

## How it works

```mermaid
flowchart LR
  Q[questions.json<br/>30 questions, 6 topics] --> G[Google AI Mode<br/>browser capture<br/>capture/google_ai_mode.js]
  Q --> M[Gemini 4, no web<br/>run_model.py via Antigravity CLI]
  G --> C[collector.py<br/>local JSONL sink]
  C --> R[results/raw_*.jsonl]
  M --> R
  R --> A[analyze.py<br/>strip citation chips and source cards,<br/>regex brand matching, domain stats]
  A --> S[results/summary.json]
  S --> P[make_report.py<br/>report/index.html]
```

```bash
python run_model.py --model gemini-4-hydrogen-medium   # needs the Antigravity CLI
python collector.py                                    # then run capture/google_ai_mode.js per question in a browser
python analyze.py
python make_report.py
```

The code uses the Python standard library only. Brand patterns are in `brands.json`, and you can swap `questions.json` to audit any other category.

## Limits

- Each question was asked once per engine, so treat the results as directional, not a market share.
- Google AI Mode ran in a logged-in session with Polish locale, so some personalisation is possible.
- Brand matching uses regular expressions. "Erste / Santander BP" is counted as one brand, and Santander Consumer Bank is counted separately.
- Citations are the external links on the answer page.
- ChatGPT, Perplexity and Copilot need an account and were left out of this run.
- Rebrand and sale dates come from the banks' own announcements: [erste.pl](https://www.erste.pl), [Citi press release](https://www.citigroup.com/global/news/press-release/2026/citi-handlowy-completes-sale-consumer-banking-business-poland-velobank-sa).

This is an independent study, not affiliated with any bank. Raw answers are stored in `results/` for transparency.

**How I used AI:** developed with AI coding agents (Claude Code) under my review. Every number in the report is computed by `analyze.py` from the raw answers.

MIT License, Yusuf Budunoglu.
