#!/usr/bin/env python3
"""Собирает полный список пород лошадей и пони из Википедии.

Источники:
  en.wikipedia.org/wiki/List_of_horse_breeds   — список (верховые, тяжеловозные, пони, исчезнувшие, типы)
  ru.wikipedia.org/wiki/Список_пород_лошадей  — русские названия
  en.wikipedia.org/wiki/Category:*            — породы, не попавшие в список

Результат:
  src/animal-quiz/data/en_horse_breeds.json
  src/animal-quiz/data/ru_horse_breeds.json
  src/animal-quiz/data/en_horse_categories.json
  src/animal-quiz/data/horse_category_map.json
  src/animal-quiz/data/horse_langlinks.json
  src/animal-quiz/data/horse_articles.json
"""
import json
import pathlib
import re
import sys
import time
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'src' / 'animal-quiz' / 'data'
UA = 'k-eer-quiz-builder/1.0 (https://github.com/k-eer/animal-personality-quiz)'
PAUSE = 1.1
BATCH = 20

CATEGORIES = [
    'Category:Horse breeds',
    'Category:Pony breeds',
    'Category:Draft horse breeds',
    'Category:Extinct horse breeds',
    'Category:Horse types',
    'Category:Horse breeds by country',
]

SKIP_TITLES = {
    'List of horse breeds', 'List of horse types', 'Horse breed', 'Horse',
    'Pony', 'Equus ferus caballus', 'Equus caballus', 'Horse types',
    'Draft horse', 'Pony (horse)', 'List of equine species', 'Horse coat',
}

KIND_BY_HEADING = {
    'horse breeds': 'riding',
    'pony breeds': 'pony',
    'extinct breeds': 'extinct',
    'modern types': 'type',
    'archaic types': 'type',
}

EXCLUDE_HEADINGS = {
    'color "breeds"', 'crossbred registration', 'see also', 'references',
    'types of horse', 'notes', 'references and sources', 'further reading',
}


def api(url: str) -> dict:
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read().decode('utf-8'))
        except Exception as exc:  # noqa: BLE001
            if attempt == 3:
                print(f'  ! {exc}', file=sys.stderr)
                return {}
            time.sleep(4 * (attempt + 1))
    return {}


def wikitext(lang: str, title: str) -> str:
    params = urllib.parse.urlencode({
        'action': 'parse', 'page': title, 'prop': 'wikitext',
        'format': 'json', 'formatversion': '2',
    })
    payload = api(f'https://{lang}.wikipedia.org/w/api.php?{params}')
    time.sleep(PAUSE)
    return payload.get('parse', {}).get('wikitext', '') or ''


def clean(text: str) -> str:
    text = re.sub(r'(?s)<ref[^>]*?/>', '', text)
    text = re.sub(r'(?s)<ref[^>]*?>.*?</ref>', '', text)
    text = re.sub(r'\{\{[^{}]*\}\}', '', text)
    text = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]|]+)\]\]', r'\1', text)
    text = re.sub(r"'''?", '', text)
    text = re.sub(r'<[^>]+>', '', text)
    text = (text.replace('&nbsp;', ' ').replace('&amp;', '&')
                .replace('&ndash;', '-').replace('&mdash;', '-').replace('&quot;', '"'))
    return re.sub(r'\s+', ' ', text).strip(' ,;')


def parse_en_list(text: str):
    """Разбирает список пород: секции задают тип (верховая/пони/исчезнувшая/тип)."""
    marks = [(m.start(), m.group(2).strip(), len(m.group(1)))
              for m in re.finditer(r'(?m)^(={2,4})[ \t]*(.+?)[ \t]*\1[ \t]*$', text)]
    out = []
    seen = set()
    kind = None
    for i, (pos, heading, level) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else len(text)
        key = heading.lower()
        if key in KIND_BY_HEADING:
            kind = KIND_BY_HEADING[key]
        elif key in EXCLUDE_HEADINGS:
            kind = None
        body = text[pos:end]
        if not kind:
            continue
        for raw in re.findall(r'(?m)^\*+[ \t]*(.+)$', body):
            line = raw.strip()
            if not line or line.startswith('<!--'):
                continue
            m = re.match(r'\[\[([^\]|]+)(?:\|([^\]]+))?\]\]', line)
            if not m:
                continue
            target = m.group(1).strip()
            label = (m.group(2) or target).strip()
            if target.startswith((':en:', ':ru:')):
                target = target.split(':', 2)[2]
            if '#' in target:
                target = target.split('#')[0].strip()
            if not target or target in SKIP_TITLES:
                continue
            name = re.sub(r'\s*\(.*?\)\s*$', '', clean(label)).strip()
            if not name:
                continue
            if name.lower() in seen:
                continue
            seen.add(name.lower())
            out.append({'en': name, 'wiki': target, 'kind': kind})
    return out


def parse_ru_list(text: str):
    out = []
    for raw in re.findall(r'(?m)^\*+[ \t]*(.+)$', text):
        line = raw.strip()
        m = re.match(r'\[\[([^\]|]+)(?:\|([^\]]+))?\]\]', line)
        if not m:
            continue
        target = m.group(1).strip()
        label = (m.group(2) or target).strip()
        ru = clean(label)
        if not ru:
            continue
        out.append({'ru': ru, 'wiki': target})
    return out


def fetch_categories():
    titles = {}
    for cat in CATEGORIES:
        params = urllib.parse.urlencode({
            'action': 'query', 'list': 'categorymembers', 'cmtitle': cat,
            'cmlimit': '500', 'format': 'json', 'formatversion': '2',
        })
        data = api(f'https://en.wikipedia.org/w/api.php?{params}')
        for m in data.get('query', {}).get('categorymembers', []):
            if m.get('ns') != 0:
                continue
            title = m['title'].strip()
            if title in SKIP_TITLES or title.startswith('Category:'):
                continue
            titles.setdefault(title, []).append(cat.split(':', 1)[1])
        time.sleep(PAUSE)
    return titles


def chunk(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def fetch_langlinks(titles, lang='ru'):
    out = {}
    for part in chunk(titles, BATCH):
        params = urllib.parse.urlencode({
            'action': 'query', 'titles': '|'.join(part), 'prop': 'langlinks',
            f'lllang': lang, 'lllimit': 'max', 'redirects': '1',
            'format': 'json', 'formatversion': '2',
        })
        data = api(f'https://en.wikipedia.org/w/api.php?{params}')
        alias = {}
        for group in ('normalized', 'redirects'):
            for item in data.get('query', {}).get(group, []):
                alias[item.get('to', '')] = item.get('from', '')
        for page in data.get('query', {}).get('pages', []):
            title = alias.get(page.get('title', ''), page.get('title', ''))
            for link in page.get('langlinks', []):
                if link.get('lang') == lang:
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
    en_text = wikitext('en', 'List of horse breeds')
    breeds = parse_en_list(en_text)
    print(f'en list: {len(breeds)}', flush=True)

    ru_text = wikitext('ru', 'Список пород лошадей')
    ru_breeds = parse_ru_list(ru_text)
    print(f'ru list: {len(ru_breeds)}', flush=True)

    cats = fetch_categories()
    print(f'categories: {len(cats)}', flush=True)

    known = {b['wiki'] for b in breeds}
    for title, kind_list in cats.items():
        if title in known:
            continue
        breeds.append({'en': title, 'wiki': title, 'kind': 'category',
                       'categories': kind_list})
        known.add(title)
    print(f'total pool: {len(breeds)}', flush=True)

    (DATA / 'en_horse_breeds.json').write_text(
        json.dumps(breeds, ensure_ascii=False, indent=1), encoding='utf-8')
    (DATA / 'ru_horse_breeds.json').write_text(
        json.dumps(ru_breeds, ensure_ascii=False, indent=1), encoding='utf-8')
    (DATA / 'en_horse_categories.json').write_text(
        json.dumps(sorted(cats), ensure_ascii=False, indent=1), encoding='utf-8')
    (DATA / 'horse_category_map.json').write_text(
        json.dumps(cats, ensure_ascii=False, indent=1), encoding='utf-8')

    langlinks = fetch_langlinks(sorted(known))
    print(f'langlinks en->ru: {len(langlinks)}', flush=True)

    # обратная связь: русские статьи -> английские (для пород с другим названием)
    ru_titles = sorted({r['wiki'] for r in ru_breeds})
    back = fetch_langlinks(ru_titles, lang='en')
    print(f'langlinks ru->en: {len(back)}', flush=True)
    for ru_title, en_title in back.items():
        if en_title in known and ru_title not in langlinks.values():
            langlinks.setdefault(en_title, ru_title)

    (DATA / 'horse_langlinks.json').write_text(
        json.dumps(langlinks, ensure_ascii=False, indent=1), encoding='utf-8')

    all_ru = sorted(set(langlinks.values()) | set(back.keys()) | {r['wiki'] for r in ru_breeds})
    articles = fetch_extracts(all_ru)
    print(f'ru articles: {len(articles)}', flush=True)
    (DATA / 'horse_articles.json').write_text(
        json.dumps(articles, ensure_ascii=False, indent=1), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())