"""Turn raw answers into brand-visibility metrics.

Reads results/raw_*.jsonl, writes results/answers_clean.jsonl and results/summary.json.
"""
import glob, json, re
from collections import Counter, defaultdict
from urllib.parse import urlparse

QUESTIONS = json.load(open("questions.json", encoding="utf-8"))
TOPIC = {q: t for t, qs in QUESTIONS.items() for q in qs}
BRANDS = json.load(open("brands.json", encoding="utf-8"))
BRX = {b: re.compile(p) for b, p in BRANDS.items()}
ENGINE_NAME = {"google_ai_mode": "Google AI Mode", "gemini-4-hydrogen-medium": "Gemini 4 (no web)"}
DISCLAIMER = re.compile(r"(Odpowiedzi wygenerowane przez AI|AI responses may include mistakes|AI-generated answers may)", re.I)

# Domains that belong to a bank or financial brand (own site) — everything else is "third party".
OWN_DOMAINS = {"pkobp.pl": "PKO BP", "ipko.pl": "PKO BP", "inteligo.pl": "Inteligo", "pekao.com.pl": "Pekao",
               "santander.pl": "Erste / Santander BP", "erste.pl": "Erste / Santander BP", "erstebank.pl": "Erste / Santander BP", "santanderconsumer.pl": "Santander Consumer",
               "mbank.pl": "mBank", "ing.pl": "ING", "bankmillennium.pl": "Millennium", "aliorbank.pl": "Alior",
               "credit-agricole.pl": "Credit Agricole", "bnpparibas.pl": "BNP Paribas", "citibank.pl": "Citi Handlowy",
               "citihandlowy.pl": "Citi Handlowy", "velobank.pl": "VeloBank", "nestbank.pl": "Nest Bank", "revolut.com": "Revolut",
               "wise.com": "Wise", "unicredit.pl": "UniCredit", "xtb.com": "XTB", "pocztowy.pl": "Bank Pocztowy",
               "toyotabank.pl": "Toyota Bank", "bosbank.pl": "BOŚ", "plusbank.pl": "Plus Bank"}


def clean_google(text: str) -> tuple[str, list[str]]:
    """Keep the answer body only; return (body, citation-chip labels)."""
    m = DISCLAIMER.search(text)
    body = text[: m.start()] if m else text
    body = body.replace("[Początek wyróżnienia]", "").replace("[Koniec wyróżnienia]", "")
    lines = body.split("\n")
    keep, chips = [], []
    for i, ln in enumerate(lines):
        nxt = lines[i + 1].strip() if i + 1 < len(lines) else ""
        prev = lines[i - 1] if i else ""
        if re.fullmatch(r"\+\d+", ln.strip()):
            continue
        is_chip = (len(ln.strip()) < 45 and not ln.strip().endswith((".", ":", "?")) and "\t" not in ln
                   and (re.fullmatch(r"\+\d+", nxt) or prev.endswith(" ")))
        if is_chip and i > 0:
            chips.append(ln.strip())
            continue
        keep.append(ln)
    return "\n".join(keep).strip(), chips


def brand_order(text: str) -> list[str]:
    pos = {}
    for b, rx in BRX.items():
        m = rx.search(text)
        if m:
            pos[b] = m.start()
    return sorted(pos, key=pos.get)


def domain(u: str) -> str:
    h = urlparse(u).hostname or ""
    return re.sub(r"^www\.", "", h)


def main() -> None:
    rows = []
    for f in glob.glob("results/raw_*.jsonl"):
        if "test" in f:
            continue
        for line in open(f, encoding="utf-8"):
            if not line.strip():
                continue
            r = json.loads(line)
            if r["engine"] == "google_ai_mode":
                body, chips = clean_google(r["answer"])
            else:
                body, chips = r["answer"], []
            doms = []
            for u in r.get("sources", []):
                d = domain(u)
                if d and d not in doms and not d.endswith(("google.com", "gstatic.com", "youtube.com")):
                    doms.append(d)
            rows.append({"engine": r["engine"], "topic": TOPIC.get(r["q"], "?"), "q": r["q"], "body": body,
                         "chips": chips, "domains": doms, "brands": brand_order(body)})
    with open("results/answers_clean.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    summary = {"engines": {}, "n_questions": len({r["q"] for r in rows})}
    for eng in sorted({r["engine"] for r in rows}):
        R = [r for r in rows if r["engine"] == eng]
        n = len(R)
        mention, first, top3 = Counter(), Counter(), Counter()
        by_topic = defaultdict(Counter)
        for r in R:
            for i, b in enumerate(r["brands"]):
                mention[b] += 1
                by_topic[r["topic"]][b] += 1
                if i < 3:
                    top3[b] += 1
            if r["brands"]:
                first[r["brands"][0]] += 1
        dom = Counter(d for r in R for d in r["domains"])
        own = Counter()
        third = 0
        for d, c in dom.items():
            hit = next((b for od, b in OWN_DOMAINS.items() if d == od or d.endswith("." + od)), None)
            if hit:
                own[hit] += c
            else:
                third += c
        summary["engines"][eng] = {
            "name": ENGINE_NAME.get(eng, eng), "answers": n,
            "mention_rate": {b: round(c / n, 3) for b, c in mention.most_common()},
            "first_mention_share": {b: round(c / n, 3) for b, c in first.most_common()},
            "top3_rate": {b: round(c / n, 3) for b, c in top3.most_common()},
            "by_topic": {t: dict(c.most_common(5)) for t, c in by_topic.items()},
            "avg_brands_per_answer": round(sum(len(r["brands"]) for r in R) / n, 2),
            "top_domains": dom.most_common(15),
            "own_site_citations": dict(own.most_common()),
            "third_party_citations": third,
            "total_citations": sum(dom.values()),
        }
    json.dump(summary, open("results/summary.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for eng, s in summary["engines"].items():
        print("==", s["name"], s["answers"], "answers; avg brands", s["avg_brands_per_answer"])
        print("  mention", list(s["mention_rate"].items())[:12])
        print("  first  ", list(s["first_mention_share"].items())[:8])
        print("  domains", s["top_domains"][:12])
        print("  own", s["own_site_citations"], "third", s["third_party_citations"], "of", s["total_citations"])


if __name__ == "__main__":
    main()
