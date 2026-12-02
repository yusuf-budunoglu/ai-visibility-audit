"""Ask every question to a model without web access (Gemini via the Antigravity CLI) and store raw answers.

Usage: python run_model.py [--model gemini-4-hydrogen-medium] [--workers 3]
"""
import argparse, json, os, subprocess, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

AGY = os.path.join(os.environ["LOCALAPPDATA"], "agy", "bin", "agy.exe")
PROMPT = ("Answer the following question as a helpful assistant would answer a regular user, "
          "in the same language as the question. Be concrete and name specific banks or products where relevant. "
          "Do not use any tools.\n\nQuestion: {q}")


def ask(model: str, q: str) -> dict:
    t0 = time.time()
    r = subprocess.run([AGY, "-p", PROMPT.format(q=q), "--model", model, "--print-timeout", "300s"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return {"engine": model, "q": q, "answer": r.stdout.strip(), "sources": [], "error": r.stderr.strip()[-300:] if r.returncode else "",
            "seconds": round(time.time() - t0, 1), "ts": datetime.now(timezone.utc).isoformat()}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="gemini-4-hydrogen-medium")
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    qs = [q for v in json.load(open("questions.json", encoding="utf-8")).values() for q in v]
    out = f"results/raw_{a.model}.jsonl"
    done = set()
    if os.path.exists(out):
        done = {json.loads(l)["q"] for l in open(out, encoding="utf-8") if l.strip() and not json.loads(l).get("error")}
    todo = [q for q in qs if q not in done]
    with ThreadPoolExecutor(a.workers) as ex, open(out, "a", encoding="utf-8") as f:
        for res in ex.map(lambda q: ask(a.model, q), todo):
            f.write(json.dumps(res, ensure_ascii=False) + "\n"); f.flush()
            print(len(res["answer"]), res["seconds"], res["q"][:50], res["error"][:80], flush=True)


if __name__ == "__main__":
    main()
