#!/usr/bin/env python3
"""Собирает список видов попугаев из Википедии, русской Википедии и Wikidata.

Источники:
  en.wikipedia.org/wiki/List_of_parrots — виды (семейство, статус МСОП, ареал)
  en.wikipedia.org/wiki/<вид>            — длина тела и масса (инфобокс)
  ru.wikipedia.org — русские названия и описания
  Wikidata — русские метки и ссылки на статьи

Результат (src/animal-quiz/data):
  en_parrot_species.json, parrot_infobox.json, parrot_wikidata.json,
  parrot_ru_map.json, parrot_articles.json

Запуск:
    python scripts/fetch_parrot_species.py [--force-species] [--force-data]
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'src' / 'animal-quiz' / 'data'
sys.path.insert(0, str(ROOT / 'scripts'))

from wiki_api import (clean, page_texts, raw_pages, wikitext,  # noqa: E402
                      category_members, wikibase_items, wikidata_entities,
                      entity_labels, table_rows, first_link)

SKIP_TITLES = {'List of parrots', 'Parrot', 'Psittaciformes', 'Parrots'}


def split_sections(text: str):
    """Делит текст на разделы по заголовкам =..=."""
    out = []
    current = ''
    buffer = []
    for line in text.split('\n'):
        m = re.match(r'^(={2,4})\s*(.+?)\s*\1\s*$', line)
        if m:
            out.append((current, '\n'.join(buffer)))
            current = m.group(2).strip()
            buffer = []
            continue
        buffer.append(line)
    out.append((current, '\n'.join(buffer)))
    return out


def strip_scope(cell: str) -> str:
    cell = re.sub(r'scope="(?:row|col)"', '', cell)
    cell = re.sub(r'style="[^"]*"', '', cell)
    cell = re.sub(r'class="[^"]*"', '', cell)
    cell = cell.strip()
    # в заголовочной ячейке после атрибутов стоит «|» — разделитель сортировки
    while cell.startswith('|'):
        cell = cell[1:].strip()
    return cell


def clean_range(cell: str) -> str:
    """Убирает картинки-карты и wikilinks, оставляя текст ареала."""
    cell = re.sub(r'\[\[(?:File|Image|Файл)[^\]]*\]\]', '', cell, flags=re.I)
    cell = re.sub(r'\[\[([^\]|]+)\|([^\]]+)\]\]', r'\2', cell)
    cell = re.sub(r'\[\[([^\]]+)\]\]', r'\1', cell)
    cell = re.sub(r'<[^>]+>', '', cell)
    cell = cell.replace('&nbsp;', ' ').replace('&ndash;', '-').replace('&mdash;', '-')
    cell = re.sub(r'\s+', ' ', cell).strip(' ,;-')
    return cell


def parse_species(text: str):
    """Разбирает «List of parrots»: вид, научное имя, статус МСОП, ареал, семейство."""
    out = []
    family = ''
    subfamily = ''
    for heading, body in split_sections(text):
        low = heading.lower()
        m = re.match(r'(?i)^family\s+(.+)$', heading)
        if m:
            family = m.group(1).strip()
            subfamily = ''
        m = re.match(r'(?i)^subfamily\s+(.+)$', heading)
        if m:
            subfamily = m.group(1).strip()
        for cells in table_rows(body):
            raw_name = cells[0]
            if 'scope="row"' not in raw_name:
                continue
            cells = [strip_scope(c) for c in cells]
            name_cell = cells[0]
            if not name_cell:
                continue
            label_raw = clean(name_cell)
            if not label_raw:
                continue
            m = re.search(r'\[\[([^\]|]+)(?:\|([^\]]+))?\]\]', name_cell)
            if not m:
                continue
            wiki = m.group(1).strip()
            if wiki in SKIP_TITLES or wiki.startswith(('File:', 'Category:')):
                continue
            if len(cells) < 4:
                continue
            sci = clean(cells[1].split('<br')[0])
            sci = re.sub(r'^\[\[([^\]|]+)\|([^\]]+)\]\]$', r'\2', sci)
            status = ''
            ms = re.search(r'\{\{IUCN status\|([A-Z]+)', cells[2])
            if ms:
                status = ms.group(1)
            rng = clean_range(cells[3].split('<br')[0])
            out.append({
                'en': label_raw,
                'wiki': wiki,
                'scientific': sci,
                'iucn': status,
                'range': rng,
                'family': family,
                'subfamily': subfamily,
            })
    return out



def expand_convert(text: str) -> str:
    """Разворачивает шаблоны convert в обычный вид «90 cm»."""
    def repl(m):
        args = [a.strip() for a in m.group(1).split('|')]
        nums = []
        unit = ''
        for a in args:
            if re.fullmatch(r'[\d.]+', a):
                nums.append(a)
            elif a in ('cm', 'mm', 'm', 'in', 'ft') and not unit:
                unit = a
        if not nums:
            return m.group(0)
        return '-'.join(nums) + (' ' + unit if unit else '')
    return re.sub(r'\{\{convert\|([^}]*)\}\}', repl, text)

def parse_size(text: str) -> dict:
    """Длина тела и масса: из инфобокса, а если там нет — из лид-текста."""
    out = {'length': None, 'mass': None, 'length_text': '', 'mass_text': ''}
    m = re.search(r'(?is)\{\{\s*(?:Speciesbox|Infobox bird|Infobox)(.*?)\n\}\}', text)
    block = m.group(1) if m else ''
    fields = {}
    for fm in re.finditer(r'(?im)^\s*\|\s*([a-z_ ]+)\s*=\s*([^\n|]*)', block):
        fields[fm.group(1).strip().lower()] = fm.group(2).strip()
    length_text = fields.get('length', '') or fields.get('length_cm', '')
    mass_text = fields.get('mass', '') or fields.get('mass_g', '')

    nums = re.findall(r'([\d.]+)\s*cm', length_text)
    if nums:
        out['length'] = max(float(n) for n in nums)
    elif re.fullmatch(r'[\d.]+', length_text.strip()):
        out['length'] = float(length_text.strip())

    grams = re.findall(r'([\d.]+)\s*g\b', mass_text)
    if grams:
        out['mass'] = max(float(n) for n in grams)
    elif re.fullmatch(r'[\d.]+', mass_text.strip()):
        out['mass'] = float(mass_text.strip())
    kg = re.findall(r'([\d.]+)\s*kg', mass_text)
    if kg and not out['mass']:
        out['mass'] = max(float(n) for n in kg) * 1000

    body_text = expand_convert(text)
    if out['length'] is None:
        for mm in re.finditer(r'(?i)length[^.\d]{0,40}(\d+(?:[.,]\d+)?)'
                             r'(?:\s*[-–]\s*(\d+(?:[.,]\d+)?))?\s*cm', body_text):
            start = max(0, mm.start() - 120)
            context = body_text[start:mm.end() + 40]
            if 'wingspan' in context.lower():
                continue
            out['length'] = float((mm.group(2) or mm.group(1)).replace(',', '.'))
            break
    if out['length'] is None:
        for mm in re.finditer(r'(?i)(?:long|tall|reach(?:es|ing)?)\s+(?:up to\s+)?'
                             r'(\d+(?:[.,]\d+)?)\s*cm', body_text):
            out['length'] = float(mm.group(1).replace(',', '.'))
            break
    if out['length'] is None:
        for mm in re.finditer(r'(\d+(?:[.,]\d+)?)(?:\s*[-–]\s*(\d+(?:[.,]\d+)?))?\s*cm'
                             r'\s+(?:long|tall|in length)', body_text):
            out['length'] = float((mm.group(2) or mm.group(1)).replace(',', '.'))
            break
    if out['length'] is None:
        for mm in re.finditer(r'(\d{1,3}(?:[.,]\d)?)\s*cm\b', body_text):
            value = float(mm.group(1).replace(',', '.'))
            if 8 <= value <= 120:
                out['length'] = value
                break
    if out['mass'] is None:
        for mm in re.finditer(r'(?i)(?:weighs?|weight)[^.\d]{0,25}(\d+(?:[.,]\d+)?)\s*g\b',
                             body_text):
            out['mass'] = float(mm.group(1).replace(',', '.'))
            break
    out['length_text'] = clean(length_text)
    out['mass_text'] = clean(mass_text)
    return out


def ru_category_pages() -> list:
    """Русские статьи о попугаях: категории «Попугаи» и подкатегории."""
    out = []
    seen = set()

    def walk(cat, depth=0):
        if depth > 2:
            return
        for m in category_members('ru', cat):
            title = m.get('title', '')
            if m.get('ns') == 0 and title not in seen:
                seen.add(title)
                out.append(title)
            elif m.get('ns') == 14 and title not in seen:
                seen.add(title)
                walk(title, depth + 1)

    for cat in ('Категория:Попугаи', 'Категория:Виды попугаев',
                'Категория:Настоящие попугаи', 'Категория:Какаду'):
        walk(cat)
    return out


LENGTH_UNITS = {'Q11573': 100.0, 'Q174219': 1.0, 'Q102821': 100000.0,
                'Q3710': 30.48, 'Q174218': 2.54, 'Q7727': 100.0}


def write_wd_lengths(ents: dict, items: dict) -> None:
    """Длина тела (в см) из утверждения P2043 «длина»."""
    out = {}
    for title, qid in items.items():
        ent = ents.get(qid, {})
        for claim in ent.get('claims', {}).get('P2043', []):
            try:
                dv = claim['mainsnak']['datavalue']['value']
                amount = float(dv['amount'])
                unit = str(dv.get('unit', '')).rsplit('/', 1)[-1]
            except Exception:  # noqa: BLE001
                continue
            cm = amount * LENGTH_UNITS.get(unit, 0)
            if 5 <= cm <= 250:
                out[title] = round(cm, 1)
                break
    (DATA / 'parrot_wd_lengths.json').write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'длин из викисклада: {len(out)}', flush=True)


def main() -> int:
    force_species = '--force-species' in sys.argv
    force_data = '--force-data' in sys.argv

    pool_path = DATA / 'en_parrot_species.json'
    info_path = DATA / 'parrot_infobox.json'
    if pool_path.exists() and not force_species:
        species = json.loads(pool_path.read_text(encoding='utf-8'))
        print(f'список из кеша: {len(species)}', flush=True)
    else:
        text = wikitext('en', 'List of parrots')
        species = parse_species(text)
        seen = set()
        unique = []
        for sp in species:
            if sp['wiki'] in seen:
                continue
            seen.add(sp['wiki'])
            unique.append(sp)
        species = unique
        print(f'уникальных видов: {len(species)}', flush=True)
        pool_path.write_text(
            json.dumps(species, ensure_ascii=False, indent=1), encoding='utf-8')

    titles = sorted({s['wiki'] for s in species})
    if info_path.exists() and not force_species:
        infoboxes = json.loads(info_path.read_text(encoding='utf-8'))
        print(f'размеры из кеша: {len(infoboxes)}', flush=True)
    else:
        pages = raw_pages('en', titles)
        infoboxes = {}
        for title, body in pages.items():
            infoboxes[title] = parse_size(body)
        print(f'размеров: {len(infoboxes)} из {len(titles)}', flush=True)
        info_path.write_text(
            json.dumps(infoboxes, ensure_ascii=False, indent=1), encoding='utf-8')

    wd_path = DATA / 'parrot_wikidata.json'
    if wd_path.exists() and not force_data:
        wikidata = json.loads(wd_path.read_text(encoding='utf-8'))
        print(f'wikidata из кеша: {len(wikidata)}', flush=True)
    else:
        items = wikibase_items(titles)
        ents = wikidata_entities(items.values())
        country_ids = [v.get('id') for v in ents.values()
                       for v in v['claims'].get('P495', []) if isinstance(v, dict)]
        countries = entity_labels(country_ids)
        wikidata = {}
        for title, qid in items.items():
            ent = ents.get(qid, {})
            country = ''
            for value in ent.get('claims', {}).get('P495', []):
                if isinstance(value, dict) and value.get('id'):
                    country = countries.get(value['id'], '')
                    break
            links = ent.get('sitelinks', {})
            wikidata[title] = {
                'ru': ent.get('ru', ''),
                'en': ent.get('en', ''),
                'country': country,
                'ru_wiki': links.get('ruwiki', ''),
                'qid': qid,
            }
        wd_path.write_text(
            json.dumps(wikidata, ensure_ascii=False, indent=1), encoding='utf-8')
        print(f'wikidata: {len(wikidata)} из {len(titles)}', flush=True)
        write_wd_lengths(ents, items)

    map_path = DATA / 'parrot_ru_map.json'
    art_path = DATA / 'parrot_articles.json'
    if map_path.exists() and art_path.exists() and not force_data:
        ru_map = json.loads(map_path.read_text(encoding='utf-8'))
        articles = json.loads(art_path.read_text(encoding='utf-8'))
        print(f'ru-тексты из кеша: {len(articles)}', flush=True)
        return 0

    ru_map = {}
    ru_titles = set()
    for title, wd in wikidata.items():
        if wd.get('ru_wiki'):
            ru_map[wd['ru_wiki']] = title
            ru_titles.add(wd['ru_wiki'])

    ru_cats = ru_category_pages()
    print(f'ru-категории: {len(ru_cats)} страниц', flush=True)
    if ru_cats:
        links = page_texts('ru', ru_cats, lang_link='en')
        for ru_title, en_title in links.items():
            if ru_title not in ru_map:
                ru_map[ru_title] = en_title
                ru_titles.add(ru_title)
    print(f'ru-статей с переводом: {len(ru_map)}', flush=True)
    map_path.write_text(
        json.dumps(ru_map, ensure_ascii=False, indent=1), encoding='utf-8')

    articles = page_texts('ru', sorted(ru_titles))
    print(f'ru-текстов: {len(articles)}', flush=True)
    art_path.write_text(
        json.dumps(articles, ensure_ascii=False, indent=1), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())