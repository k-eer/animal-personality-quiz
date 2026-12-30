#!/usr/bin/env python3
"""На этапе сборки подтягивает прямые ссылки на фото пород из Википедии.

Runtime-запрос к API Википедии с file:// блокируется CORS, поэтому для
стабильности сохраняем готовые URL (og:image страницы породы) в
src/animal-quiz/data/photo_urls.json. Если ссылка не получена — движок
падёт обратно к runtime-запросу.
"""
import html
import json
import pathlib
import re
import sys
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'src' / 'animal-quiz' / 'data'
OUT = DATA / 'photo_urls.json'
ORDER = ['dogs', 'horses', 'rabbits', 'parrots']
UA = 'AnimalQuizBuilder/1.0 (educational breed quiz; contact: local)'
OG_RE = re.compile(r'<meta property="og:image" content="([^"]+)"')


def fetch(url: str) -> str | None:
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'en'})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.read().decode('utf-8', 'ignore')
    except Exception as e:
        print(f'    ! {e}', file=sys.stderr)
        return None


def to_thumb(url: str, width: int = 1000) -> str:
    """upload.wikimedia.org/wikipedia/commons/f/f3/Name.jpg -> thumb/.../1000px-Name.jpg"""
    m = re.match(r'^(https://upload\.wikimedia\.org/wikipedia/commons)/(?!thumb/)([0-9a-f])/([0-9a-f]{2})/([^/]+)$', url)
    if not m:
        return url
    base, a, b, name = m.groups()
    return f'{base}/thumb/{a}/{b}/{name}/{width}px-{name}'


def resolve(wiki: str) -> str | None:
    page = None
    for attempt in range(3):
        page = fetch('https://en.wikipedia.org/wiki/' + urllib.parse.quote(wiki.replace(' ', '_')))
        if page:
            break
        time.sleep(15 * (attempt + 1))
    if not page:
        return None
    m = OG_RE.search(page)
    if not m:
        return None
    url = html.unescape(m.group(1)).split('?')[0]
    if not re.search(r'\.(jpe?g|png|webp)$', url, re.I):
        return None
    return to_thumb(url)


def main() -> int:
    existing = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
    changed = 0
    for sid in ORDER:
        data = json.loads((DATA / f'{sid}.json').read_text(encoding='utf-8'))
        bucket = existing.setdefault(sid, {})
        for b in data['breeds']:
            if bucket.get(b['id']):
                continue
            print(f'{sid}/{b["id"]} ...', flush=True)
            url = resolve(b['wiki'])
            if url:
                bucket[b['id']] = url
                changed += 1
                print(f'    OK {url[:90]}')
            time.sleep(0.7)
        OUT.write_text(json.dumps(existing, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'Готово. Новых ссылок: {changed}. Всего: {sum(len(v) for v in existing.values())}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
