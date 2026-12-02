// Paste into the DevTools console (or run through browser automation) on a Google AI Mode page:
//   https://www.google.com/search?udm=50&hl=pl&gl=pl&q=<question>
// Waits until the answer stops growing, then stores {q, answer, sources} in localStorage.geo.
// After the last question: window.name = JSON lines of localStorage.geo, then open http://127.0.0.1:8765/
// (collector.py) in the same tab; the collector page posts window.name to results/raw_google_ai_mode.jsonl.
(async () => {
  const q = new URLSearchParams(location.search).get('q');
  let prev = -1, same = 0;
  for (let i = 0; i < 16; i++) {                     // max ~32 s
    await new Promise(r => setTimeout(r, 2000));
    const L = document.body.innerText.length;
    if (L === prev) { if (++same >= 3) break; } else { same = 0; prev = L; }
  }
  const t = document.body.innerText;
  const i = t.lastIndexOf(q);
  const answer = t.slice(i + q.length, i + q.length + 9000);   // cleaned later in analyze.py
  const sources = [...new Set([...document.querySelectorAll('a[href^="http"]')]
    .map(a => a.href).filter(h => !/^https?:\/\/([a-z]+\.)*(google|gstatic)\./.test(h)))].slice(0, 40);
  const arr = JSON.parse(localStorage.geo || '[]');
  arr.push({ engine: 'google_ai_mode', q, answer, sources, ts: new Date().toISOString() });
  localStorage.geo = JSON.stringify(arr);
  return `${arr.length} answers stored`;
})();
