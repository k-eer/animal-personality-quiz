#!/usr/bin/env python3
"""Собирает каталог пород кроликов из Википедии, русской Википедии и Wikidata.

Источники:
  en.wikipedia.org/wiki/List_of_rabbit_breeds — таблица пород (вес, шерсть, уши, страна)
  en.wikipedia.org/wiki/Category:Rabbit_breeds — породы вне таблицы
  ru.wikipedia.org — русские названия и описания (через категории и Викисклад)
  Wikidata — русские метки, страна выведения, ссылки на статьи

Результат (src/animal-quiz/data):
  en_rabbit_breeds.json, rabbit_infobox.json, rabbit_wikidata.json,
  rabbit_ru_map.json, rabbit_articles.json, rabbit_categories.json
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'src' / 'animal-quiz' / 'data'
sys.path.insert(0, str(ROOT / 'scripts'))

from wiki_api import (api, clean, page_texts, raw_pages, wikitext,  # noqa: E402
                      category_members, wikibase_items, wikidata_entities,
                      entity_labels, table_rows, first_link, search_titles)

SKIP_TITLES = {'Rabbit', 'List of rabbit breeds', 'Domestic rabbit', 'European rabbit',
                'Oryctolagus cuniculus', 'History of the domestic rabbit',
                'Rabbit#Breeds', 'Rabbit#Breed', 'List of rabbit breeds in the United States'}

CATEGORIES = [
    'Category:Rabbit breeds',
    'Category:Extinct rabbit breeds',
]

EN_COUNTRIES = {
    'United States': 'США', 'USA': 'США', 'United Kingdom': 'Великобритания',
    'England': 'Англия', 'Scotland': 'Шотландия', 'Ireland': 'Ирландия',
    'France': 'Франция', 'Germany': 'Германия', 'Netherlands': 'Нидерланды',
    'Belgium': 'Бельгия', 'Austria': 'Австрия', 'Switzerland': 'Швейцария',
    'Italy': 'Италия', 'Spain': 'Испания', 'Portugal': 'Португалия',
    'Poland': 'Польша', 'Sweden': 'Швеция', 'Norway': 'Норвегия',
    'Denmark': 'Дания', 'Finland': 'Финляндия', 'Iceland': 'Исландия',
    'Czech Republic': 'Чехия', 'Czechia': 'Чехия', 'Slovakia': 'Словакия',
    'Slovenia': 'Словения', 'Croatia': 'Хорватия', 'Serbia': 'Сербия',
    'Bosnia': 'Босния', 'Romania': 'Румыния', 'Bulgaria': 'Болгария',
    'Greece': 'Греция', 'Russia': 'Россия', 'Soviet Union': 'Советский Союз',
    'Ukraine': 'Украина', 'Belarus': 'Белоруссия', 'Moldova': 'Молдова',
    'Lithuania': 'Литва', 'Latvia': 'Латвия', 'Estonia': 'Эстония',
    'Hungary': 'Венгрия', 'Turkey': 'Турция', 'Israel': 'Израиль',
    'Iran': 'Иран', 'Iraq': 'Ирак', 'Syria': 'Сирия', 'Egypt': 'Египет',
    'Morocco': 'Марокко', 'Algeria': 'Алжир', 'Tunisia': 'Тунис',
    'South Africa': 'Южная Африка', 'Nigeria': 'Нигерия', 'Kenya': 'Кения',
    'Ghana': 'Гана', 'Tanzania': 'Танзания', 'Ethiopia': 'Эфиопия',
    'China': 'Китай', 'Japan': 'Япония', 'Korea': 'Корея', 'Taiwan': 'Тайвань',
    'India': 'Индия', 'Pakistan': 'Пакистан', 'Bangladesh': 'Бангладеш',
    'Sri Lanka': 'Шри-Ланка', 'Nepal': 'Непал', 'Bhutan': 'Бутан',
    'Myanmar': 'Мьянма', 'Thailand': 'Таиланд', 'Vietnam': 'Вьетнам',
    'Indonesia': 'Индонезия', 'Malaysia': 'Малайзия', 'Philippines': 'Филиппины',
    'Australia': 'Австралия', 'New Zealand': 'Новая Зеландия',
    'Brazil': 'Бразилия', 'Argentina': 'Аргентина', 'Chile': 'Чили',
    'Peru': 'Перу', 'Bolivia': 'Боливия', 'Colombia': 'Колумбия',
    'Uruguay': 'Уругвай', 'Paraguay': 'Парагвай', 'Mexico': 'Мексика',
    'Cuba': 'Куба', 'Venezuela': 'Венесуэла', 'Ecuador': 'Эквадор',
    'European Union': 'Евросоюз', 'EU': 'Евросоюз', 'Great Britain': 'Великобритания',
    'Portugal and Spain': 'Испания', 'Yugoslavia': 'Югославия',
    'Czechoslovakia': 'Чехословакия', 'East Germany': 'ГДР', 'West Germany': 'ФРГ',
    'Soviet': 'Советский Союз', 'Belgium and France': 'Франция',
}


def parse_weight(cell: str):
    """Вес породы в килограммах из шаблона convert."""
    m = re.search(r'\{\{convert\|([^}]*)\}\}', cell)
    if not m:
        return None, None
    args = [a.strip() for a in m.group(1).split('|')]
    nums = []
    unit = 'kg'
    for a in args:
        low = a.lower()
        if low in ('lb', 'lbs', 'pounds'):
            unit = 'lb'
            continue
        if low in ('kg', 'kilograms', 'kilogrammes'):
            unit = 'kg'
            continue
        try:
            nums.append(float(a.replace(',', '.')))
        except ValueError:
            continue
    if not nums:
        return None, None
    if unit == 'lb':
        nums = [n * 0.45359 for n in nums]
    return round(min(nums), 2), round(max(nums), 2)


def parse_origin(cell: str):
    """Страна выведения из шаблонов flagg/flag."""
    names = []
    for m in re.finditer(r'\{\{flagg?\|([^}]*)\}\}', cell):
        args = [a.strip() for a in m.group(1).split('|')]
        for a in args[1:]:
            a = a.split('|')[0].strip()
            if a in EN_COUNTRIES:
                names.append(EN_COUNTRIES[a])
                break
    if names:
        return names[0], names
    return '', []


def normalize_label(label: str) -> str:
    label = re.sub(r'\[(?:US|UK|FR|DE|CA|AU|NL|BE|ES|IT|PL|SE|NO|DK|FI|JP|CN)\]', '', label)
    label = re.sub(r'\s*\(.*?\)\s*$', '', label)
    return re.sub(r'\s+', ' ', label).strip(' ,;')


def clean_name(cell: str) -> str:
    text = re.sub(r'(?s)<ref[^>]*?>.*?</ref>', '', cell)
    text = re.sub(r'(?s)<ref[^>]*?/>', '', text)
    text = re.sub(r'<br\s*/?>', ' ', text)
    text = re.sub(r'<small>.*?</small>', '', text, flags=re.S)
    text = re.sub(r'\{\{[^{}]*\}\}', '', text)
    text = re.sub(r'\[\[([^\]|]+)\|([^\]]+)\]\]', r'\2', text)
    text = re.sub(r'\[\[([^\]]+)\]\]', r'\1', text)
    text = text.replace('&nbsp;', ' ')
    return re.sub(r'\s+', ' ', text).strip(' ,;')


def split_sections(text: str):
    """Делит статью на разделы по заголовкам =..=."""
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


def parse_rows(text: str, extinct: bool = False):
    """Разбирает строки таблиц пород: название, вес, шерсть, уши, страна."""
    out = []
    for cells in table_rows(text):
        name_cell = cells[0]
        if 'scope="col"' in name_cell:
            continue
        low = ' '.join(cells).lower()
        if 'breed name' in low and ('origin' in low or 'size' in low):
            continue
        if 'see main entry' in low:
            continue
        label_raw = clean_name(name_cell)
        if not label_raw:
            continue
        label, wiki = first_link(name_cell)
        if wiki is None:
            wiki = label_raw
            label = label_raw
        elif not label:
            label = label_raw
        if wiki in SKIP_TITLES or wiki.startswith(('Category:', 'List of')):
            continue
        weight_cell = ''
        weight_idx = -1
        for i, cell in enumerate(cells):
            if '{{convert' in cell:
                weight_cell = cell
                weight_idx = i
                break
        origin_cell = ''
        for cell in cells[1:]:
            if '{{flagg' in cell or '{{flag|' in cell:
                origin_cell = cell
                break
        lo, hi = parse_weight(weight_cell)
        fur = clean(cells[weight_idx + 1]) if 0 <= weight_idx < len(cells) - 1 else ''
        ears = clean(cells[weight_idx + 2]) if 0 <= weight_idx < len(cells) - 2 else ''
        origin, origin_all = parse_origin(origin_cell)
        record = {
            'en': label,
            'wiki': wiki,
            'label_key': normalize_label(label),
            'weight_min': lo,
            'weight_max': hi,
            'fur': fur,
            'ears': ears,
            'origin_ru': origin,
            'origin_all': origin_all,
        }
        if extinct:
            record['extinct'] = True
        out.append(record)
    return out


def parse_table(text: str):
    """Современные породы и породы, исчезнувшие с лица земли."""
    modern, extinct = [], []
    for heading, body in split_sections(text):
        low = heading.lower()
        if 'extinct' in low:
            extinct.extend(parse_rows(body, extinct=True))
        elif 'modern' in low:
            modern.extend(parse_rows(body))
    if not modern:
        modern = parse_rows(text)
    return modern, extinct


def parse_infobox(text: str) -> dict:
    """Достаёт вес и страну из инфобокса статьи о породе."""
    out = {}
    m = re.search(r'(?is)\{\{\s*Infobox[^}]*?(?:\n\s*\}\})', text)
    block = m.group(0) if m else ''
    fields = {}
    for fm in re.finditer(r'(?im)^\s*\|\s*([a-z_ ]+)\s*=\s*([^\n|]*)', block):
        fields[fm.group(1).strip().lower()] = fm.group(2).strip()
    weight_text = fields.get('weight', '') or fields.get('male weight', '') or ''
    lo, hi = parse_weight(weight_text)
    origin = ''
    for key in ('origin', 'country', 'location', 'country of origin'):
        value = fields.get(key, '')
        if value:
            origin = clean(value)
            break
    fur = clean(fields.get('fur', '')) or clean(fields.get('coat', ''))
    ears = clean(fields.get('ears', ''))
    out['weight_min'] = lo
    out['weight_max'] = hi
    out['weight_text'] = clean(weight_text)
    out['origin_text'] = origin
    out['fur'] = fur
    out['ears'] = ears
    return out


def collect_categories() -> list:
    """Все страницы о породах из категорий (включая подкатегории по странам)."""
    titles = set()
    seen = set()

    def walk(cat, depth=0):
        if cat in seen or depth > 3:
            return
        seen.add(cat)
        for m in category_members('en', cat):
            title = m.get('title', '').strip()
            if m.get('ns') == 0:
                if title in SKIP_TITLES or title.startswith('Category:'):
                    continue
                if title.lower().startswith('list of'):
                    continue
                titles.add(title)
            elif m.get('ns') == 14:
                walk(title, depth + 1)

    for cat in CATEGORIES:
        walk(cat)
    return sorted(titles)


def ru_category_pages() -> list:
    """Русские статьи о породах: категория + её подкатегории."""
    out = []
    seen = set()

    def walk(cat):
        for m in category_members('ru', cat):
            title = m.get('title', '')
            if m.get('ns') == 0 and title not in seen:
                seen.add(title)
                out.append(title)
            elif m.get('ns') == 14 and title not in seen:
                seen.add(title)
                walk(title)

    walk('Категория:Породы кроликов')
    for cat in ('Категория:Породы кроликов по странам',):
        walk(cat)
    return out


def main() -> int:
    pool_path = DATA / 'en_rabbit_breeds.json'
    if pool_path.exists() and pool_path.stat().st_size > 100 and '--force' not in sys.argv:
        pool = json.loads(pool_path.read_text(encoding='utf-8'))
        print(f'пул из кеша: {len(pool)}', flush=True)
    else:
        text = wikitext('en', 'List of rabbit breeds')
        modern, extinct = parse_table(text)
        print(f'таблица: {len(modern)} современных, {len(extinct)} без веса', flush=True)
        cats = collect_categories()
        print(f'категории en: {len(cats)}', flush=True)
        breeds = {}
        for rec in modern + extinct:
            key = rec['label_key'].lower() or rec['wiki'].lower()
            if key in breeds:
                continue
            breeds[key] = rec
        for title in cats:
            key = normalize_label(title).lower()
            if key in breeds:
                continue
            breeds[key] = {
                'en': title, 'wiki': title, 'label_key': normalize_label(title),
                'weight_min': None, 'weight_max': None, 'fur': '', 'ears': '',
                'origin_ru': '', 'origin_all': [], 'from_category': True,
            }
        print(f'всего записей: {len(breeds)}', flush=True)
        titles = sorted({b['wiki'] for b in breeds.values()})
        pages = raw_pages('en', titles)
        infoboxes = {}
        for title, body in pages.items():
            infoboxes[title] = parse_infobox(body)
        print(f'инфобоксов: {len(infoboxes)} из {len(titles)}', flush=True)
        pool = []
        for rec in breeds.values():
            info = infoboxes.get(rec['wiki'], {})
            rec = dict(rec)
            if rec.get('weight_min') is None and info.get('weight_min'):
                rec['weight_min'] = info['weight_min']
                rec['weight_max'] = info['weight_max']
            if not rec.get('origin_ru') and info.get('origin_text'):
                rec['origin_ru'] = ''
                rec['origin_text'] = info['origin_text']
            if not rec.get('fur'):
                rec['fur'] = info.get('fur', '')
            if not rec.get('ears'):
                rec['ears'] = info.get('ears', '')
            pool.append(rec)
        pool_path.write_text(
            json.dumps(pool, ensure_ascii=False, indent=1), encoding='utf-8')
        (DATA / 'rabbit_infobox.json').write_text(
            json.dumps(infoboxes, ensure_ascii=False, indent=1), encoding='utf-8')
        (DATA / 'rabbit_categories.json').write_text(
            json.dumps(cats, ensure_ascii=False, indent=1), encoding='utf-8')

    titles = sorted({b['wiki'] for b in pool})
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
    (DATA / 'rabbit_wikidata.json').write_text(
        json.dumps(wikidata, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'wikidata: {len(wikidata)} из {len(titles)}', flush=True)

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

    (DATA / 'rabbit_ru_map.json').write_text(
        json.dumps(ru_map, ensure_ascii=False, indent=1), encoding='utf-8')

    articles = page_texts('ru', sorted(ru_titles))
    print(f'ru-текстов: {len(articles)}', flush=True)
    (DATA / 'rabbit_articles.json').write_text(
        json.dumps(articles, ensure_ascii=False, indent=1), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())