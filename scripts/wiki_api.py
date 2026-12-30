#!/usr/bin/env python3
"""Общие помощники для скриптов, тянущих данные из Википедии и Wikidata.

Заточено под батчи с паузами, чтобы не ловить rate limit.
"""
import json
import re
import time
import urllib.parse
import urllib.request

UA = 'k-eer-quiz-builder/1.0 (https://github.com/k-eer/animal-personality-quiz)'
PAUSE = 1.1
BATCH = 20


def api(url: str) -> dict:
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                return json.loads(resp.read().decode('utf-8'))
        except Exception as exc:  # noqa: BLE001
            if attempt == 3:
                print(f'  ! {exc}')
                return {}
            time.sleep(4 * (attempt + 1))
    return {}


def chunk(items, size=BATCH):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def alias_map(data: dict) -> dict:
    """Возвращает соответствие «итоговый заголовок -> исходный»."""
    alias = {}
    for group in ('normalized', 'redirects'):
        for item in data.get('query', {}).get(group, []):
            alias[item.get('to', '')] = item.get('from', '')
    return alias


def wikitext(lang: str, title: str) -> str:
    params = urllib.parse.urlencode({
        'action': 'parse', 'page': title, 'prop': 'wikitext',
        'format': 'json', 'formatversion': '2',
    })
    payload = api(f'https://{lang}.wikipedia.org/w/api.php?{params}')
    time.sleep(PAUSE)
    if 'error' in payload:
        return ''
    return payload.get('parse', {}).get('wikitext', '') or ''


def page_texts(lang: str, titles, lang_link: str = None) -> dict:
    """Отдаёт текст (или langlinks) страниц пачками, ключ — исходный заголовок."""
    out = {}
    for part in chunk(titles):
        params = {
            'action': 'query', 'titles': '|'.join(part), 'redirects': '1',
            'format': 'json', 'formatversion': '2',
        }
        if lang_link:
            params.update({'prop': 'langlinks', 'lllang': lang_link, 'lllimit': 'max'})
        else:
            params.update({'prop': 'extracts', 'exintro': '1', 'explaintext': '1',
                           'exlimit': 'max'})
        data = api(f'https://{lang}.wikipedia.org/w/api.php?{urllib.parse.urlencode(params)}')
        alias = alias_map(data)
        for page in data.get('query', {}).get('pages', []):
            title = alias.get(page.get('title', ''), page.get('title', ''))
            if lang_link:
                for link in page.get('langlinks', []):
                    if link.get('lang') == lang_link:
                        out[title] = link.get('title', '')
                        break
            else:
                ext = (page.get('extract') or '').strip()
                if title and ext:
                    out[title] = ext
        time.sleep(PAUSE)
    return out


def raw_pages(lang: str, titles, size: int = 40) -> dict:
    """Отдаёт сырой wikitext страниц пачками (для инфобоксов)."""
    out = {}
    for part in chunk(titles, size):
        params = {
            'action': 'query', 'titles': '|'.join(part), 'prop': 'revisions',
            'rvprop': 'content', 'rvslots': 'main', 'redirects': '1',
            'format': 'json', 'formatversion': '2',
        }
        data = api(f'https://{lang}.wikipedia.org/w/api.php?{urllib.parse.urlencode(params)}')
        alias = alias_map(data)
        for page in data.get('query', {}).get('pages', []):
            title = alias.get(page.get('title', ''), page.get('title', ''))
            revs = page.get('revisions') or []
            if not revs:
                continue
            slots = revs[0].get('slots') or {}
            text = (slots.get('main') or {}).get('content', '')
            if text:
                out[title] = text
        time.sleep(PAUSE)
    return out


def category_members(lang: str, category: str) -> list:
    params = urllib.parse.urlencode({
        'action': 'query', 'list': 'categorymembers', 'cmtitle': category,
        'cmlimit': '500', 'format': 'json', 'formatversion': '2',
    })
    data = api(f'https://{lang}.wikipedia.org/w/api.php?{params}')
    time.sleep(PAUSE)
    return data.get('query', {}).get('categorymembers', [])


def search_titles(lang: str, term: str, limit: int = 5) -> list:
    """Поиск статей по названию — запасной путь к русскому названию."""
    params = urllib.parse.urlencode({
        'action': 'query', 'list': 'search', 'srsearch': term,
        'srlimit': str(limit), 'format': 'json', 'formatversion': '2',
    })
    data = api(f'https://{lang}.wikipedia.org/w/api.php?{params}')
    time.sleep(PAUSE)
    return [x.get('title', '') for x in data.get('query', {}).get('search', [])]


def wikibase_items(titles) -> dict:
    """Заголовок -> QID предмета Викисклада."""
    out = {}
    for part in chunk(titles, 40):
        params = {
            'action': 'query', 'titles': '|'.join(part), 'prop': 'pageprops',
            'redirects': '1', 'format': 'json', 'formatversion': '2',
        }
        data = api(f'https://en.wikipedia.org/w/api.php?{urllib.parse.urlencode(params)}')
        alias = alias_map(data)
        for page in data.get('query', {}).get('pages', []):
            title = alias.get(page.get('title', ''), page.get('title', ''))
            item = (page.get('pageprops') or {}).get('wikibase_item', '')
            if title and item:
                out[title] = item
        time.sleep(PAUSE)
    return out


def wikidata_entities(qids, claims=('P495', 'P31', 'P183', 'P225', 'P2043')) -> dict:
    """Метки, ссылки на сайты и нужные утверждения по QID."""
    out = {}
    for part in chunk(sorted({q for q in qids if q}), 50):
        params = urllib.parse.urlencode({
            'action': 'wbgetentities', 'ids': '|'.join(part),
            'props': 'labels|claims|sitelinks', 'languages': 'ru|en',
            'sitefilter': 'ruwiki|enwiki', 'format': 'json',
        })
        data = api(f'https://www.wikidata.org/w/api.php?{params}')
        for qid, ent in (data.get('entities') or {}).items():
            labels = ent.get('labels', {})
            ru = (labels.get('ru') or {}).get('value', '')
            en = (labels.get('en') or {}).get('value', '')
            links = {}
            for site, site_data in (ent.get('sitelinks') or {}).items():
                title = site_data.get('title', '')
                if title:
                    links[site] = title
            got = {}
            for prop in claims:
                values = []
                for claim in ent.get('claims', {}).get(prop, []):
                    try:
                        values.append(claim['mainsnak']['datavalue']['value'])
                    except Exception:  # noqa: BLE001
                        continue
                got[prop] = values
            out[qid] = {'ru': ru, 'en': en, 'sitelinks': links, 'claims': got}
        time.sleep(PAUSE)
    return out


def entity_labels(qids) -> dict:
    out = {}
    for part in chunk(sorted({q for q in qids if q}), 50):
        params = urllib.parse.urlencode({
            'action': 'wbgetentities', 'ids': '|'.join(part),
            'props': 'labels', 'languages': 'ru|en', 'format': 'json',
        })
        data = api(f'https://www.wikidata.org/w/api.php?{params}')
        for qid, ent in (data.get('entities') or {}).items():
            labels = ent.get('labels', {})
            ru = (labels.get('ru') or {}).get('value', '')
            en = (labels.get('en') or {}).get('value', '')
            out[qid] = ru or en
        time.sleep(PAUSE)
    return out


CELL_SPLIT = re.compile(r'(?m)(?:\|\||^[|!])')


def table_rows(text: str) -> list:
    """Список строк таблиц: каждая строка — список ячеек (строковый вид).

    Умеет и разделитель `||` в одной строке, и отдельные строки `|ячейка`,
    и заголовочные ячейки `!ячейка` (как в «List of parrots»).
    """
    rows = []
    for chunk in re.split(r'(?m)^\|-.*$', text):
        lines = []
        for line in chunk.split('\n'):
            s = line.strip()
            if not s or s.startswith('|+') or s in ('|}', '|'):
                continue
            if s.startswith('|') or s.startswith('!'):
                lines.append(s)
            elif lines:
                lines[-1] += ' ' + s
        if not lines:
            continue
        cells = [c.strip() for c in CELL_SPLIT.split('\n'.join(lines))]
        cells = [c for c in cells if c]
        if len(cells) >= 2:
            rows.append(cells)
    return rows


def first_link(cell: str):
    m = re.search(r'\[\[([^\]|]+)(?:\|([^\]]+))?\]\]', cell)
    if not m:
        return None, None
    target = m.group(1).strip()
    label = (m.group(2) or target).strip()
    if target.startswith(('File:', 'Файл:', 'Image:')):
        return None, None
    return label, target.split('#')[0].strip()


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