#!/usr/bin/env python3
"""Собирает инфобоксы английских статей о породах лошадей.

Нужны страна выведения, тип (верховая/тяжеловозная/пони), высота в холке и окрас —
по ним определяется группа и строится русское описание для пород без русской статьи.

Результат:
  src/animal-quiz/data/en_horse_infobox.json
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
BATCH = 40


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


def clean(text: str) -> str:
    text = re.sub(r'(?s)<ref[^>]*?/>', '', text)
    text = re.sub(r'(?s)<ref[^>]*?>.*?</ref>', '', text)
    text = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]|]+)\]\]', r'\1', text)
    text = re.sub(r'<[^>]+>', '', text)
    text = text.replace('&nbsp;', ' ').replace('&amp;', '&')
    return re.sub(r'\s+', ' ', text).strip(' ,;')


def infobox_block(text: str) -> str:
    """Возвращает текст инфобокса (первый {{Infobox horse/breed}})."""
    m = re.search(r'(?is)\{\{\s*Infobox\s+(horse|breed|equine)', text)
    if not m:
        return ''
    start = m.start()
    depth = 0
    i = start
    while i < len(text):
        if text.startswith('{{', i):
            depth += 1
            i += 2
            continue
        if text.startswith('}}', i):
            depth -= 1
            i += 2
            if depth == 0:
                return text[start:i]
            continue
        i += 1
    return text[start:start + 4000]


def parse_fields(block: str) -> dict:
    fields = {}
    for m in re.finditer(r'(?m)^\s*\|\s*([a-zA-Z0-9_ ]+)\s*=\s*(.*)$', block):
        key = m.group(1).strip().lower()
        value = clean(m.group(2))
        # значения могут содержать вложенные пары ключ=значение
        if '|' in value and '=' in value:
            head, _, tail = value.partition('|')
            if re.match(r'\s*[a-zA-Z0-9_ ]+\s*=', tail):
                value = clean(head)
        value = value.lstrip('|').strip()
        if key and value and key not in fields:
            fields[key] = value
    return fields


def plain_lead(text: str) -> str:
    body = text.split('\n==', 1)[0]
    body = infobox_block(body)
    body = re.sub(r'(?s)\{\{(?!main|short description)[^{}]*\}\}', '', body)
    body = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]|]+)\]\]', r'\1', body)
    body = re.sub(r'<[^>]+>', '', body)
    body = body.replace('&nbsp;', ' ').replace('&amp;', '&')
    body = re.sub(r'\s+', ' ', body).strip()
    return body[:600]


def fetch(titles):
    out = {}
    for i in range(0, len(titles), BATCH):
        part = titles[i:i + BATCH]
        params = urllib.parse.urlencode({
            'action': 'query', 'titles': '|'.join(part), 'prop': 'revisions',
            'rvprop': 'content', 'rvslots': 'main', 'redirects': '1',
            'format': 'json', 'formatversion': '2',
        })
        data = api(f'https://en.wikipedia.org/w/api.php?{params}')
        alias = {}
        for group in ('normalized', 'redirects'):
            for item in data.get('query', {}).get(group, []):
                alias[item.get('to', '')] = item.get('from', '')
        for page in data.get('query', {}).get('pages', []):
            title = alias.get(page.get('title', ''), page.get('title', ''))
            revs = page.get('revisions') or []
            text = ''
            if revs:
                slots = revs[0].get('slots') or {}
                text = (slots.get('main') or {}).get('content', '')
            if not text:
                continue
            block = infobox_block(text)
            fields = parse_fields(block)
            fields['lead'] = plain_lead(text)
            if fields:
                out[title] = fields
        time.sleep(PAUSE)
    return out


def main() -> int:
    pool = json.loads((DATA / 'en_horse_breeds.json').read_text(encoding='utf-8'))
    titles = sorted({b['wiki'] for b in pool})
    print(f'titles: {len(titles)}', flush=True)
    data = fetch(titles)
    print(f'infoboxes: {len(data)}', flush=True)
    (DATA / 'en_horse_infobox.json').write_text(
        json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())