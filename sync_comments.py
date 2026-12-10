#!/usr/bin/env python3
"""Komentáře z ntfy (drží je jen 12 h) → comments.json. Běží v GitHub Actions každých 15 min."""
import json, os, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); TOPIC = 'klinika-liber-088053d7e9'; P = os.path.join(HERE, 'comments.json')
key = lambda c: (c.get('s'), c.get('n', ''), c.get('d'))
cur = json.load(open(P, encoding='utf-8')) if os.path.exists(P) else []
have = {key(c) for c in cur}; new = []
raw = urllib.request.urlopen(f'https://ntfy.sh/{TOPIC}/json?poll=1&since=all', timeout=30).read().decode('utf-8', 'replace')
for line in raw.splitlines():
    try:
        m = json.loads(line)
        if m.get('event') != 'message': continue
        c = json.loads(m['message']); c.setdefault('d', m['time'] * 1000)
        c = {k: c[k] for k in ('s', 'n', 't', 'd', 'r', 'v') if k in c}
        if c.get('s') and c.get('n') and key(c) not in have: have.add(key(c)); new.append(c)
    except Exception: pass
if new:
    cur = sorted(cur + new, key=lambda c: c.get('d', 0))
    with open(P, 'w', encoding='utf-8') as f: json.dump(cur, f, ensure_ascii=False, indent=1); f.write('\n')
print(f'new: {len(new)}, total {len(cur)}')
