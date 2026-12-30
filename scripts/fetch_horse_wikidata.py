#!/usr/bin/env python3
"""Достаёт русские названия и страну выведения пород из Wikidata.

Источник: en.wikipedia -> wikibase_item -> русская метка + страна (P495).

Результат:
  src/animal-quiz/data/horse_wikidata.json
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
BATCH = 50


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


def fetch_items(titles):
    out = {}
    for part in chunk(titles, BATCH):
        params = urllib.parse.urlencode({
            'action': 'query', 'titles': '|'.join(part), 'prop': 'pageprops',
            'redirects': '1', 'format': 'json', 'formatversion': '2',
        })
        data = api(f'https://en.wikipedia.org/w/api.php?{params}')
        alias = {}
        for group in ('normalized', 'redirects'):
            for item in data.get('query', {}).get(group, []):
                alias[item.get('to', '')] = item.get('from', '')
        for page in data.get('query', {}).get('pages', []):
            title = alias.get(page.get('title', ''), page.get('title', ''))
            item = (page.get('pageprops') or {}).get('wikibase_item', '')
            if title and item:
                out[title] = item
        time.sleep(PAUSE)
    return out


def fetch_labels(items):
    out = {}
    ids = sorted(set(items.values()))
    for part in chunk(ids, BATCH):
        params = urllib.parse.urlencode({
            'action': 'wbgetentities', 'ids': '|'.join(part),
            'props': 'labels|claims', 'languages': 'ru|en', 'format': 'json',
        })
        data = api(f'https://www.wikidata.org/w/api.php?{params}')
        for qid, ent in (data.get('entities') or {}).items():
            labels = ent.get('labels', {})
            ru = (labels.get('ru') or {}).get('value', '')
            en = (labels.get('en') or {}).get('value', '')
            claims = ent.get('claims', {})
            country = ''
            for claim in claims.get('P495', []):
                try:
                    country = claim['mainsnak']['datavalue']['value']['id']
                    break
                except Exception:  # noqa: BLE001
                    continue
            kinds = []
            for claim in claims.get('P31', []):
                try:
                    kinds.append(claim['mainsnak']['datavalue']['value']['id'])
                except Exception:  # noqa: BLE001
                    continue
            out[qid] = {'ru': ru, 'en': en, 'country_qid': country, 'kinds': kinds}
        time.sleep(PAUSE)
    return out


def fetch_kind_labels(qids):
    out = {}
    ids = sorted({q for q in qids if q})
    for part in chunk(ids, BATCH):
        params = urllib.parse.urlencode({
            'action': 'wbgetentities', 'ids': '|'.join(part),
            'props': 'labels', 'languages': 'ru|en', 'format': 'json',
        })
        data = api(f'https://www.wikidata.org/w/api.php?{params}')
        for qid, ent in (data.get('entities') or {}).items():
            labels = ent.get('labels', {})
            ru = (labels.get('ru') or {}).get('value', '')
            en = (labels.get('en') or {}).get('value', '')
            if ru:
                out[qid] = ru
            elif en:
                out[qid] = en
        time.sleep(PAUSE)
    return out


def fetch_country_labels(qids):
    out = {}
    ids = sorted({q for q in qids if q})
    for part in chunk(ids, BATCH):
        params = urllib.parse.urlencode({
            'action': 'wbgetentities', 'ids': '|'.join(part),
            'props': 'labels', 'languages': 'ru|en', 'format': 'json',
        })
        data = api(f'https://www.wikidata.org/w/api.php?{params}')
        for qid, ent in (data.get('entities') or {}).items():
            labels = ent.get('labels', {})
            ru = (labels.get('ru') or {}).get('value', '')
            en = (labels.get('en') or {}).get('value', '')
            if ru:
                out[qid] = ru
            elif en:
                out[qid] = en
        time.sleep(PAUSE)
    return out


def main() -> int:
    pool = json.loads((DATA / 'en_horse_breeds.json').read_text(encoding='utf-8'))
    titles = sorted({b['wiki'] for b in pool})
    items = fetch_items(titles)
    print(f'wikibase items: {len(items)}', flush=True)
    labels = fetch_labels(items)
    print(f'entities: {len(labels)}', flush=True)
    countries = fetch_country_labels([v['country_qid'] for v in labels.values()])
    print(f'countries: {len(countries)}', flush=True)
    kinds = fetch_kind_labels([q for v in labels.values() for q in v.get('kinds', [])])
    print(f'kinds: {len(kinds)}', flush=True)

    out = {}
    for title, qid in items.items():
        ent = labels.get(qid, {})
        ru = ent.get('ru', '')
        country = countries.get(ent.get('country_qid', ''), '')
        kind_labels = [kinds.get(q, '') for q in ent.get('kinds', [])]
        out[title] = {'ru': ru, 'en': ent.get('en', ''), 'country': country,
                      'kinds': [k for k in kind_labels if k]}
    (DATA / 'horse_wikidata.json').write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'written: {len(out)}', flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())