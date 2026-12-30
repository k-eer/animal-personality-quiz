#!/usr/bin/env python3
"""Обход русских категорий Википедии: породы лошадей -> русские статьи и их тексты.

Даёт русские названия и описания для пород, у которых английское название
не совпадает с русским (мост строится через langlinks ru->en).

Результат:
  src/animal-quiz/data/horse_ru_map.json      — английский заголовок -> русский
  src/animal-quiz/data/horse_ru_articles.json — русский заголовок -> лид-абзац
"""
import json
import pathlib
import sys
import time
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'src' / 'animal-quiz' / 'data'
UA = 'k-eer-quiz-builder/1.0 (https://github.com/k-eer/animal-personality-quiz)'
PAUSE = 1.1
BATCH = 20

ROOTS = [
    'Категория:Породы лошадей по алфавиту',
    'Категория:Породы лошадей по странам',
    'Категория:Группы пород лошадей',
    'Категория:Породы пони',
]

SKIP = {'Список пород лошадей', 'Породы лошадей', 'Лошадь', 'Порода лошадей',
        'Конный спорт', 'Коневодство', 'Конный спорт в России'}


def api(url: str) -> dict:
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                return json.loads(resp.read().decode('utf-8'))
        except Exception as exc:  # noqa: BLE001
            if attempt == 3:
                print(f'  ! {exc}', file=sys.stderr)
                return {}
            time.sleep(4 * (attempt + 1))
    return {}


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def cat_members(name):
    params = urllib.parse.urlencode({
        'action': 'query', 'list': 'categorymembers', 'cmtitle': name,
        'cmlimit': '500', 'format': 'json', 'formatversion': '2',
    })
    data = api(f'https://ru.wikipedia.org/w/api.php?{params}')
    time.sleep(PAUSE)
    return data.get('query', {}).get('categorymembers', [])


def collect():
    pages = set()
    cats = set(ROOTS)
    queue = list(ROOTS)
    depth = 0
    while queue and depth < 3:
        nxt = []
        for name in queue:
            for m in cat_members(name):
                title = m['title'].strip()
                if m.get('ns') == 0:
                    if title not in SKIP:
                        pages.add(title)
                elif m.get('ns') == 14:
                    if title not in cats:
                        cats.add(title)
                        nxt.append(title)
        queue = nxt
        depth += 1
    return sorted(pages), sorted(cats)


def fetch_langlinks(titles):
    out = {}
    for part in chunk(titles, BATCH):
        params = urllib.parse.urlencode({
            'action': 'query', 'titles': '|'.join(part), 'prop': 'langlinks',
            'lllang': 'en', 'lllimit': 'max', 'redirects': '1',
            'format': 'json', 'formatversion': '2',
        })
        data = api(f'https://ru.wikipedia.org/w/api.php?{params}')
        alias = {}
        for group in ('normalized', 'redirects'):
            for item in data.get('query', {}).get(group, []):
                alias[item.get('to', '')] = item.get('from', '')
        for page in data.get('query', {}).get('pages', []):
            title = alias.get(page.get('title', ''), page.get('title', ''))
            for link in page.get('langlinks', []):
                if link.get('lang') == 'en':
                    out[title] = link.get('title', '')
                    break
        time.sleep(PAUSE)
    return out


def fetch_extracts(titles):
    out = {}
    for part in chunk(titles, BATCH):
        params = urllib.parse.urlencode({
            'action': 'query', 'titles': '|'.join(part), 'prop': 'extracts',
            'exintro': '1', 'explaintext': '1', 'exlimit': 'max',
            'redirects': '1', 'format': 'json', 'formatversion': '2',
        })
        data = api(f'https://ru.wikipedia.org/w/api.php?{params}')
        alias = {}
        for group in ('normalized', 'redirects'):
            for item in data.get('query', {}).get(group, []):
                alias[item.get('to', '')] = item.get('from', '')
        for page in data.get('query', {}).get('pages', []):
            title = alias.get(page.get('title', ''), page.get('title', ''))
            ext = (page.get('extract') or '').strip()
            if title and ext:
                out[title] = ext
        time.sleep(PAUSE)
    return out


def main() -> int:
    pages, cats = collect()
    print(f'ru pages: {len(pages)}, categories: {len(cats)}', flush=True)
    links = fetch_langlinks(pages)
    print(f'ru->en links: {len(links)}', flush=True)
    articles = fetch_extracts(pages)
    print(f'ru extracts: {len(articles)}', flush=True)
    (DATA / 'horse_ru_map.json').write_text(
        json.dumps(links, ensure_ascii=False, indent=1), encoding='utf-8')
    (DATA / 'horse_ru_articles.json').write_text(
        json.dumps(articles, ensure_ascii=False, indent=1), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())