# Controllo delle date: per ogni cartello scarica la pagina Wikipedia della fonte e verifica che l'anno (o la parola chiave) ci sia.
import json, re, time, requests, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_story as M
def fetch(titles):   # wikitext a blocchi di 20 (una richiesta per blocco: niente limite di frequenza)
    out = {}
    for i in range(0, len(titles), 20):
        for t in range(6):
            r = requests.get('https://en.wikipedia.org/w/api.php', params={'action': 'query', 'prop': 'revisions', 'rvprop': 'content', 'rvslots': 'main', 'redirects': 1, 'titles': '|'.join(titles[i:i + 20]), 'format': 'json', 'formatversion': 2}, headers={'User-Agent': 'city-timelapse-factcheck/1.0'}, timeout=90)
            if r.status_code == 200 and r.text.startswith('{'): break
            print('attesa', r.status_code); time.sleep(20 * (t + 1))
        q = r.json()['query']; txt = {p_['title']: (p_.get('revisions') or [{'slots': {'main': {'content': ''}}}])[0]['slots']['main']['content'] for p_ in q['pages']}
        alias = {n['from']: n['to'] for n in q.get('normalized', []) + q.get('redirects', [])}
        for n in titles[i:i + 20]:
            k = n
            while k in alias: k = alias.pop(k) if False else alias[k]
            out[n] = txt.get(k, '')
        time.sleep(3)
    return out
cache = fetch(sorted({M.PAGES[c[4]] for c in M.CARDS} | {M.PAGES[l['src'][0]] for l in M.LANDMARKS}))
def text(title): return cache[title]
for y, t, l1, l2, src, *_ in M.CARDS:
    x = text(M.PAGES[src]); yr = str(int(y))
    nums = re.findall(r'\b\d[\d,]*\b', f'{l1} {l2}')
    miss = [n for n in [yr] + nums if n not in x]
    if not x or miss:
        hit = [s.strip() for s in re.split(r'(?<=\.)\s+', x) if re.search(r'\b1[6-9]\d\d\b|\b20\d\d\b', s)][:3]
        print(f'CHECK {y} {t} | {M.PAGES[src]} | {"PAGINA VUOTA" if not x else "manca " + ",".join(miss)} | ' + ' / '.join(h[:140] for h in hit))
for l in M.LANDMARKS:
    y = str(l['phases'][0]['y1']); n = M.PAGES[l['src'][0]]
    if y not in text(n): print('CHECK monumento', l['name'], y, n)
print('pagine', len(cache), 'vuote', [k for k, v in cache.items() if len(v) < 500])
