#!/usr/bin/env python3
"""Собирает полный список пород и видов кошек из Википедии.

Источники:
  en.wikipedia.org/wiki/List_of_cat_breeds             — таблица пород (страна, тип, шерсть)
  en.wikipedia.org/wiki/List_of_experimental_cat_breeds — экспериментальные породы
  ru.wikipedia.org/wiki/Список_пород_кошек              — русские названия и коды FIFe/WCF/TICA
  en.wikipedia.org/wiki/List_of_felids                  — виды семейства кошачьих (8 линий)
  en.wikipedia.org/wiki/Category:*                     — страницы пород, не попавшие в таблицы

Результат:
  src/animal-quiz/data/en_cat_breeds.json
  src/animal-quiz/data/en_cat_experimental.json
  src/animal-quiz/data/ru_cat_breeds.json
  src/animal-quiz/data/wild_cat_species.json
  src/animal-quiz/data/en_cat_categories.json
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

CATEGORIES = [
    'Category:Cat breeds',
    'Category:Experimental cat breeds',
    'Category:Extinct cat breeds',
    'Category:Natural cat breeds',
    'Category:Rare cat breeds',
    'Category:Domestic–wild hybrid cats',
    'Category:Panthera hybrids',
    'Category:Felid hybrids',
]

# служебные страницы: не породы
SKIP_TITLES = {
    'List of cat breeds', 'List of experimental cat breeds', 'Felid hybrids',
    'Panthera hybrid', 'List of felids', 'Cat', 'Cat behaviour',
    'Prionailurus bengalensis × Felis catus',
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


def strip_refs(text: str) -> str:
    text = re.sub(r'<ref[^>]*?/>', '', text)
    text = re.sub(r'(?s)<ref[^>]*?>.*?</ref>', '', text)
    text = re.sub(r'(?s)\{\{Efn\|.*?\}\}', '', text)
    text = re.sub(r'\{\{efn\|.*?\}\}', '', text)
    return text


def clean(text: str) -> str:
    text = strip_refs(text)
    text = re.sub(r'\{\{cite[^}]*\}\}', '', text, flags=re.I)
    text = re.sub(r'\{\{[^{}]*\}\}', '', text)
    text = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]|]+)\]\]', r'\1', text)
    text = re.sub(r"'''?", '', text)
    text = re.sub(r'<[^>]+>', '', text)
    text = (text.replace('&nbsp;', ' ').replace('&amp;', '&')
                .replace('&ndash;', '-').replace('&mdash;', '-').replace('&quot;', '"'))
    return re.sub(r'\s+', ' ', text).strip(' ,;')


def split_cells(chunk: str):
    """Делит кусок wikitable на ячейки.

    Правила MediaWiki:
      * строка с '|' — новая ячейка данных; '||' — несколько ячеек подряд;
      * строка с '!' — новая ячейка заголовка; '!!' — несколько подряд;
      * одиночный '|' внутри строки разделяет атрибуты и содержимое ячейки,
        поэтому ячейки делим только по '||' и '!!';
      * строка без маркера — продолжение предыдущей ячейки.
    """
    cells = []
    for raw in chunk.split('\n'):
        line = raw.rstrip()
        if not line:
            continue
        if line.startswith('||'):
            cells.extend(line[2:].split('||'))
        elif line.startswith('|'):
            cells.extend(line[1:].split('||'))
        elif line.startswith('!!'):
            cells.extend(line[2:].split('!!'))
        elif line.startswith('!'):
            cells.extend(line[1:].split('!!'))
        elif cells:
            cells[-1] = cells[-1] + ' ' + line
        else:
            cells.append(line)
    return cells


def link_target(cell: str):
    m = re.search(r'\[\[([^\]|]+)(?:\|([^\]]+))?\]\]', cell)
    if not m:
        return None, None
    target = m.group(1).strip()
    label = (m.group(2) or target).strip()
    if target.startswith((':en:', ':ru:')):
        target = target.split(':', 2)[2]
    return label, target.split('#')[0].strip()


def parse_en_table(text: str):
    breeds = []
    for chunk in re.split(r'(?m)^\|-.*$', text):
        if 'scope="row"' not in chunk:
            continue
        cells = split_cells(chunk)
        if not cells:
            continue
        head = re.sub(r'^\s*scope="row"\s*', '', cells[0])
        head = re.sub(r'^\s*class="[^"]*"\s*', '', head)
        label, wiki = link_target(head)
        if not wiki:
            continue
        name = re.sub(r'\s*\(.*?\)\s*$', '', clean(head)).strip()
        fields = [clean(c) for c in cells[1:]]
        breeds.append({
            'en': name, 'wiki': wiki,
            'origin': fields[1] if len(fields) > 1 else '',
            'type': fields[2] if len(fields) > 2 else '',
            'body': fields[3] if len(fields) > 3 else '',
            'coat': fields[4] if len(fields) > 4 else '',
            'pattern': fields[5] if len(fields) > 5 else '',
        })
    return breeds


def parse_experimental(text: str):
    out = []
    sections = re.split(r'(?m)^==[ \t]*(.+?)[ \t]*==[ \t]*$', text)
    for i in range(1, len(sections) - 1, 2):
        heading = sections[i].strip()
        body = sections[i + 1]
        if heading.startswith(('See also', 'References', 'External links')):
            continue
        m = re.search(r'\{\{Main\|([^\]|]+)', body)
        out.append({
            'en': heading,
            'wiki': m.group(1).strip() if m else heading,
            'text': clean(body)[:700],
        })
    return out


def parse_ru_table(text: str):
    out = []
    for chunk in re.split(r'(?m)^\|-.*$', text):
        if '[[Файл:' not in chunk:
            continue
        cells = split_cells(chunk)
        if len(cells) < 2:
            continue
        label, wiki = link_target(cells[1])
        if not label:
            continue
        out.append({'ru': clean(cells[1]), 'wiki': wiki, 'codes': [clean(c) for c in cells[2:]]})
    return out


def parse_felids(text: str):
    """Виды из List of felids: шаблоны {{Species table/row|name=…|binomial=…}}."""
    species = []
    lineage_marks = [(m.start(), m.group(1).strip())
                     for m in re.finditer(r'(?m)^====[ \t]*(.+?)[ \t]*====[ \t]*$', text)]
    for row in re.finditer(r'(?s)\{\{Species table/row\n(.*?)\n\}\}', text):
        raw = row.group(1)
        name_m = re.search(r'\|name=\[\[([^\]|]+)(?:\|([^\]]+))?\]\]', raw)
        if not name_m:
            continue
        lineage = ''
        for pos, label in lineage_marks:
            if pos < row.start():
                lineage = label
            else:
                break
        genus = ''
        before = text[max(0, row.start() - 400):row.start()]
        g = re.search(r'\{\{Species table \|genus=\[\[([^\]]+)\]', before)
        if g:
            genus = g.group(1).strip()
        binom = re.search(r'\|binomial=([^\|\n]+)', raw)
        range_m = re.search(r'\|range=(.*)', raw)
        habitat_m = re.search(r'\|habitat=(.*)', raw)
        size_m = re.search(r'\|size=(.*)', raw)
        status_m = re.search(r'\|iucn-status=([^\|\n]+)', raw)
        species.append({
            'en': (name_m.group(2) or name_m.group(1)).strip(),
            'wiki': name_m.group(1).split('#')[0].strip(),
            'genus': genus,
            'lineage': lineage,
            'binomial': binom.group(1).strip() if binom else '',
            'range': clean(range_m.group(1)) if range_m else '',
            'habitat': clean(habitat_m.group(1)) if habitat_m else '',
            'size': clean(size_m.group(1)) if size_m else '',
            'iucn': status_m.group(1).strip() if status_m else '',
        })
    return species


def fetch_categories() -> list:
    """Страницы пород из категорий Википедии."""
    titles = set()
    for cat in CATEGORIES:
        params = urllib.parse.urlencode({
            'action': 'query', 'list': 'categorymembers', 'cmtitle': cat,
            'cmlimit': '500', 'format': 'json', 'formatversion': '2',
        })
        data = api(f'https://en.wikipedia.org/w/api.php?{params}')
        for m in data.get('query', {}).get('categorymembers', []):
            if m.get('ns') != 0:
                continue
            title = m['title'].lstrip('\ufeff').strip()
            if title in SKIP_TITLES or title.startswith('Category:'):
                continue
            titles.add(title)
        time.sleep(PAUSE)
    return sorted(titles)


def main() -> int:
    breeds = parse_en_table(wikitext('en', 'List of cat breeds'))
    print(f'EN breeds: {len(breeds)}')
    experimental = parse_experimental(wikitext('en', 'List of experimental cat breeds'))
    print(f'Experimental: {len(experimental)}')
    ru_rows = parse_ru_table(wikitext('ru', 'Список пород кошек'))
    print(f'RU rows: {len(ru_rows)}')
    species = parse_felids(wikitext('en', 'List of felids'))
    print(f'Wild species: {len(species)}')
    categories = fetch_categories()
    print(f'Category pages: {len(categories)}')

    (DATA / 'en_cat_breeds.json').write_text(
        json.dumps(breeds, ensure_ascii=False, indent=1), encoding='utf-8')
    (DATA / 'en_cat_experimental.json').write_text(
        json.dumps(experimental, ensure_ascii=False, indent=1), encoding='utf-8')
    (DATA / 'ru_cat_breeds.json').write_text(
        json.dumps(ru_rows, ensure_ascii=False, indent=1), encoding='utf-8')
    (DATA / 'wild_cat_species.json').write_text(
        json.dumps(species, ensure_ascii=False, indent=1), encoding='utf-8')
    (DATA / 'en_cat_categories.json').write_text(
        json.dumps(categories, ensure_ascii=False, indent=1), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())