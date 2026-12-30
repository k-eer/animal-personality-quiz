#!/usr/bin/env python3
"""Собирает полный каталог кошек: написанные вручную породы + новые из Википедии.

Источники русских названий (по убыванию приоритета):
  1. ru_cat_table_map.json — русская таблица «Список пород кошек» (FIFe/WCF/TICA);
  2. cat_ru_names.py      — ручной словарь для экспериментальных и гибридных пород;
  3. langlinks en→ru      — если статья есть в русской Википедии;
  4. транслитерация        — последний fallback.

Описание: лид-абзац русской статьи; если статьи нет — краткая характеристика
из словаря или описание по группе шерсти.

Запуск:
    python scripts/build_all_cats.py
"""
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'src' / 'animal-quiz' / 'data'
sys.path.insert(0, str(ROOT / 'scripts'))

from cat_ru_names import RU_NAMES, RU_INFO, RU_WILD  # noqa: E402
from cat_curation import DROP, RENAME, GROUP_FIX, COAT_WORD, NOTES  # noqa: E402

LIST_PAGES = {
    'list of cat breeds', 'list of experimental cat breeds', 'list of felids',
    'felid hybrids', 'panthera hybrid', 'cat', 'list of largest felids',
    'natural bobtail', 'rubus', 'genet (animal)', 'list of cat stubs',
}


# ---------- текст ----------

# знаки ударения (в русской Википедии они есть), но не бреве и не диерезис
STRESS_MARKS = {'\u0301', '\u0300', '\u0304', '\u0306', '\u0307', '\u0308',
                '\u030c', '\u0327', '\u0328'}


# знаки ударения, которые можно убрать: острое, обратное, макрон, крон
SAFE_MARKS = {'̀', '́', '̄', '̌', '̏', '̧', '̨'}


def strip_accents(text: str) -> str:
    """Убирает комбинирующие знаки ударения, не трогая «й» и «ё»."""
    out = []
    for ch in unicodedata.normalize('NFD', text):
        if unicodedata.combining(ch):
            base = out[-1] if out else ''
            if base.isascii() and base.isalpha():
                continue        # любые диакритики над латиницей убираем
            if ch in SAFE_MARKS:
                continue        # знак ударения в русском тексте
            out.append(ch)      # бреве и диерезис — часть букв «й» и «ё»
            continue
        out.append(ch)
    return unicodedata.normalize('NFC', ''.join(out))


def clean_ru(text: str) -> str:
    text = strip_accents(text)
    text = re.sub(r'\s+', ' ', text).strip()
    # убираем служебные вставки в скобках
    text = re.sub(r'\((?:лат\.|англ\.|итал\.|нем\.|фр\.|исп\.|швед\.|дат\.|голл\.|чеш\.|япон\.|кит\.|кор\.|тур\.|ивр\.)[^)]*\)', '', text)
    text = re.sub(r'\(лат\.[^)]*\)', '', text)
    # типографика: без пробела перед знаком, с пробелом после
    text = re.sub(r'\s+([,.;:!?])', r'\1', text)
    text = re.sub(r'([,.;:!?])(?=[А-Яа-яЁ])', r'\1 ', text)
    text = re.sub(r'\s+([,.;:!?])', r'\1', text)
    # прямые кавычки -> «ёлочки»
    text = re.sub(r'"([^"]{1,120})"', r'«\1»', text)
    text = re.sub(r'\s+([,.;:!?»])', r'\1', text)
    text = re.sub(r'([,.;:!?])(?=[А-Яа-я])', r'\1 ', text)
    return re.sub(r'\s{2,}', ' ', text).strip()


def clean_range(text: str) -> str:
    """Чистит строку ареала: убирает служебную разметку Википедии."""
    if not text:
        return ''
    text = text.split('|')[0]
    text = re.sub(r'\s+', ' ', text).strip(' .')
    return text


def first_sentences(text: str, limit: int = 900) -> str:
    text = clean_ru(text)
    if not text:
        return ''
    parts = re.split(r'(?<=[.!?])\s+', text)
    out, total = [], 0
    for part in parts:
        if len(part) < 3:
            continue
        out.append(part)
        total += len(part) + 1
        if total >= limit:
            break
    result = ' '.join(out)
    if len(result) > limit:
        result = result[:limit].rsplit(' ', 1)[0] + '…'
    return result


WORD_RU = {
    'american': 'американская', 'british': 'британская', 'european': 'европейская',
    'brazilian': 'бразильская', 'asian': 'азиатская', 'african': 'африканская',
    'arabian': 'аравийская', 'australian': 'австралийская', 'canadian': 'канадская',
    'czech': 'чешская', 'cyprus': 'кипрская', 'egyptian': 'египетская',
    'german': 'немецкая', 'greek': 'греческая', 'indian': 'индийская',
    'indonesian': 'индонезийская', 'israeli': 'израильская', 'japanese': 'японская',
    'korean': 'корейская', 'malagasy': 'малагасийская', 'russian': 'русская',
    'thai': 'тайская', 'turkish': 'турецкая', 'ukrainian': 'украинская',
    'vietnamese': 'вьетнамская', 'iranian': 'иранская', 'persian': 'персидская',
    'oriental': 'ориентальная', 'siberian': 'сибирская', 'norwegian': 'норвежская',
    'scottish': 'шотландская', 'balinese': 'балинезийская', 'burmese': 'бурманская',
    'siamese': 'сиамская', 'suphalak': 'суфалак', 'toy': 'той', 'mini': 'мини',
    'cat': 'кошка', 'wildcat': 'дикая кошка', 'longhair': 'длинношёрстная',
    'shorthair': 'короткошёрстная', 'hairless': 'бесшёрстная', 'rex': 'рекс',
    'bobtail': 'бобтейл', 'fold': 'вислоухая', 'curl': 'кёрл', 'lykoi': 'ликой',
    'manskin': 'минскин', 'bambino': 'бамбино', 'kinkalow': 'кинкалоу',
    'lambkin': 'ламбкин', 'foldex': 'фолдекс', 'minuet': 'минуэ',
    'elf': 'эльф', 'skookum': 'скукум', 'munchkin': 'манчкин',
    'manx': 'мэнкс', 'cymric': 'кимрик', 'korat': 'корат', 'sokoke': 'сококе',
    'singapura': 'сингапура', 'tonkinese': 'тонкинская', 'snowshoe': 'сноу-шу',
    'nebelung': 'нибелунг', 'ragamuffin': 'рагамаффин', 'peterbald': 'петерболд',
    'sphynx': 'сфинкс', 'levkoy': 'левкой', 'donskoy': 'донской',
    'bengal': 'бенгальская', 'savannah': 'саванна', 'chausie': 'чаузи',
    'serengeti': 'серенгети', 'ocicat': 'оцикет', 'toyger': 'тойгер',
    'caracal': 'каракал', 'serval': 'сервал', 'lynx': 'рысь',
    'panthera': 'пантера', 'tiger': 'тигр', 'lion': 'лев', 'leopard': 'леопард',
    'genetta': 'генетта', 'wild': 'дикий', 'spotted': 'пятнистая',
    'desert': 'пустынная', 'alpine': 'альпийская', 'ringtail': 'кольцехвостая',
    'polydactyl': 'многопальцевая', 'bob': 'боб', 'marozi': 'Марози',
    'punjabi': 'панджабская', 'raas': 'раас', 'khao': 'као', 'manee': 'мани',
    'suphalak': 'суфалак', 'korn': 'корн', 'ja': 'джа', 'dwelf': 'двельф',
    'mandalay': 'мандалей', 'jungle': 'джангл', 'safari': 'сафари',
    'bramble': 'брэмбл', 'genetta': 'генетта', 'liger': 'лигер',
    'tigon': 'тигон', 'tiliger': 'тилигер', 'karacal': 'каракал',
    'blynx': 'блюкс', 'pumapard': 'пумапард', 'sumxu': 'сумсю',
    'skookum': 'скукум', 'laMerm': 'ламер', 'rafi': 'рафи',
    'kucing': 'кучинг', 'malaysia': 'малайская', 'pantherette': 'пантеретта',
    'owyhee': 'овайхи', 'mangal': 'мангал', 'tiffany': 'тиффани',
    'australian': 'австралийская', 'tiffanie': 'тиффани',
}

TRANSLIT = {
    'a': 'а', 'b': 'б', 'c': 'к', 'd': 'д', 'e': 'е', 'f': 'ф', 'g': 'г',
    'h': 'х', 'i': 'и', 'j': 'ж', 'k': 'к', 'l': 'л', 'm': 'м', 'n': 'н',
    'o': 'о', 'p': 'п', 'q': 'к', 'r': 'р', 's': 'с', 't': 'т', 'u': 'у',
    'v': 'в', 'w': 'в', 'x': 'кс', 'y': 'и', 'z': 'з',
}


def translate_name(en_name: str) -> str:
    """Переводит название породы на русский по словарю и транслитерации."""
    if not en_name:
        return ''
    words = re.split(r"[\s,\-/]+", en_name.replace("'s", '').replace('’s', ''))
    out = []
    for raw in words:
        w = raw.strip(".,'()«»").lower()
        if not w:
            continue
        out.append(WORD_RU.get(w) or ''.join(TRANSLIT.get(ch, ch) for ch in w))
    if not out:
        return ''
    result = ' '.join(out)
    return result[0].upper() + result[1:]


def slugify(name: str) -> str:
    s = re.sub(r'[^a-zA-Z0-9]+', '_', name).strip('_').lower()
    return s or 'breed'


def clean_en_name(name: str) -> str:
    """Убирает хвост в скобках и служебные части названия породы."""
    name = name.replace('|', '').strip()
    name = re.sub(r'\s*\((?:[^()]*)\)\s*$', '', name).strip()
    name = re.sub(r'\s+', ' ', name)
    return name.strip(' ,;')


def norm(s: str) -> str:
    return re.sub(r'\s+', ' ', s.lower().replace('_', ' ')).strip()


# ---------- классификация ----------

def coat_group(coat: str, btype: str, text: str) -> str:
    hay = f'{coat} {btype}'.lower()
    if 'hairless' in hay or 'sphynx' in hay or 'levkoy' in hay:
        return 'hairless'
    if 'rex' in hay or 'wirehair' in hay or 'curly' in hay or 'perm' in hay:
        return 'curly'
    if 'long' in hay:
        return 'long'
    low = text.lower()
    if 'бесшёрстн' in low or 'лыс' in low:
        return 'hairless'
    if 'рекс' in low or 'кудряв' in low or 'жёсткошёрстн' in low:
        return 'curly'
    if 'длинношёрстн' in low or 'полудлинношёрстн' in low:
        return 'long'
    return 'short'


def is_exotic(en_name: str, btype: str) -> bool:
    text = f'{en_name} {btype}'.lower()
    markers = ('hybrid', 'lynx', 'serval', 'caracal', 'leopard', 'tiger', 'lion',
               'ocelot', 'sand cat', 'jungle', 'liger', 'tigon', 'pumapard',
               'genetta', 'marozi', 'blynx', 'wildcat', 'panthera')
    return any(m in text for m in markers)


# ---------- профили ----------

GROUP_TRAITS = {
    'short':    [62, 58, 52, 60, 66, 62],
    'long':     [66, 52, 46, 74, 56, 52],
    'hairless': [80, 68, 72, 86, 76, 44],
    'curly':    [72, 70, 58, 72, 76, 58],
    'wild':     [34, 88, 62, 30, 88, 92],
}

GROUP_ARCHETYPE = {
    'short': 'Ловкий наблюдатель',
    'long': 'Ласковый компаньон',
    'hairless': 'Вечный непоседа',
    'curly': 'Игривый исследователь',
    'wild': 'Охотник-одиночка',
}

GROUP_DESC = {
    'short': 'Короткошёрстная порода: подвижная, лёгкая и быстро привыкающая к дому. '
             'Обычно держится близко к людям, но не навязывается и ценит личное пространство.',
    'long': 'Длинношёрстная порода: спокойная, ласковая и привязчивая. '
            'Любит уют, вычёсывание и компанию, но не переносит суеты.',
    'hairless': 'Бесшёрстная порода: трогательная, общительная и очень привязчивая. '
                'Ищет близость и постоянное внимание, часто активна и разговорчива.',
    'curly': 'Кудрявая порода: подвижная и любопытная, с суёвым характером. '
             'Играет много, легко вовлекается в дела хозяина.',
    'wild': 'Дикий вид: самостоятельный, территориальный и осторожный. '
            'Голодный охотник с выраженным инстинктом свободы.',
}

ORIGIN_RU = {
    'United States': 'США', 'United Kingdom': 'Великобритания', 'England': 'Англия',
    'Scotland': 'Шотландия', 'United States and Canada': 'США и Канада',
    'Russia': 'Россия', 'France': 'Франция', 'Germany': 'Германия',
    'Italy': 'Италия', 'Spain': 'Испания', 'Greece': 'Греция', 'Turkey': 'Турция',
    'Egypt': 'Египет', 'Ethiopia': 'Эфиопия', 'Thailand': 'Таиланд',
    'Japan': 'Япония', 'China': 'Китай', 'Iran': 'Иран', 'India': 'Индия',
    'Indonesia': 'Индонезия', 'Israel': 'Израиль', 'Cyprus': 'Кипр',
    'Canada': 'Канада', 'Australia': 'Австралия', 'Brazil': 'Бразилия',
    'Mexico': 'Мексика', 'Burma': 'Мьянма', 'Burma (Myanmar)': 'Мьянма',
    'Ireland': 'Ирландия', 'Sweden': 'Швеция', 'Norway': 'Норвегия',
    'Finland': 'Финляндия', 'Denmark': 'Дания', 'Netherlands': 'Нидерландов',
    'Portugal': 'Португалии', 'Belgium': 'Бельгии', 'Austria': 'Австрии',
    'Switzerland': 'Швейцарии', 'Korea': 'Кореи', 'Vietnam': 'Вьетнама',
    'New Zealand': 'Новой Зеландии', 'Arabian Peninsula': 'Аравийского полуострова',
    'Persia': 'Ирана', 'Cornwall, England, United Kingdom': 'Англии',
    'Isle of Man': 'Острова Мэн', 'Devon': 'Англии', 'Buckfastleigh': 'Англии',
    'Ladoga Karelia, Russia': 'Карелии, России',
    'Kuril Islands, Russia': 'Курильских островов',
    'Raas Island, Indonesia': 'острова Раас, Индонезии',
    'Continental Europe': 'континентальной Европы',
    'Siberian Tundra, Russia.': 'Сибирской тундры',
    'Greater Iran': 'Ирана', 'New York, United States': 'США',
}


def origin_ru(origin: str) -> str:
    origin = origin.strip()
    if not origin:
        return 'не указано'
    if origin in ORIGIN_RU:
        return ORIGIN_RU[origin]
    out = []
    for part in re.split(r';', origin):
        part = part.strip()
        low = part.lower()
        if low.startswith('developed in'):
            out.append('выведена в ' + origin_ru(part[len('Developed in'):].strip()))
        elif low.startswith('foundation stock'):
            rest = part[len('foundation stock'):].strip()
            for key in ('from', 'ultimately from'):
                if rest.lower().startswith(key):
                    rest = rest[len(key):].strip()
            out.append('на основе ' + origin_ru(rest))
        else:
            for key, val in ORIGIN_RU.items():
                if key.lower() in low:
                    out.append(val)
                    break
    if not out:
        return 'не указано'
    return ', '.join(dict.fromkeys(out))


def hash_variation(seed: str, i: int) -> int:
    h = 0
    for ch in seed:
        h = (h * 131 + ord(ch)) % 1000003
    return ((h >> (i * 3)) % 19) - 9


def traits_for(group: str, seed: str) -> list[int]:
    base = GROUP_TRAITS[group]
    return [max(0, min(100, t + hash_variation(seed, i))) for i, t in enumerate(base)]


def info_for(ru_name: str):
    entry = RU_INFO.get(ru_name)
    if not entry:
        return None, None
    return entry[0], entry[1]


# ---------- сценарий ----------

def main() -> int:
    cats_path = DATA / 'cats.json'
    cats = json.loads(cats_path.read_text(encoding='utf-8'))
    existing = cats['breeds']
    cats['groupLabels']['wild'] = 'Дикий вид'

    en = json.loads((DATA / 'en_cat_breeds.json').read_text(encoding='utf-8'))
    exp = json.loads((DATA / 'en_cat_experimental.json').read_text(encoding='utf-8'))
    species = json.loads((DATA / 'wild_cat_species.json').read_text(encoding='utf-8'))
    articles = json.loads((DATA / 'cat_articles.json').read_text(encoding='utf-8'))
    table_map = json.loads((DATA / 'cat_table_map.json').read_text(encoding='utf-8'))
    variants_path = DATA / 'cat_registry_variants.json'
    variants = json.loads(variants_path.read_text(encoding='utf-8'))['variants'] if variants_path.exists() else []
    extra_sp_path = DATA / 'cat_wild_species_extra.json'
    extra_species = json.loads(extra_sp_path.read_text(encoding='utf-8'))['species'] if extra_sp_path.exists() else []

    existing_ids = {b['id'] for b in existing}
    existing_ru = {norm(b['ru']) for b in existing}
    existing_wiki = {norm(b['wiki']) for b in existing}
    existing_en = {norm(b['en']) for b in existing}

    pool = {}
    for b in en:
        pool.setdefault(norm(b['wiki']), {
            'en': b['en'].replace('| ', '').strip(), 'wiki': b['wiki'],
            'origin': b.get('origin', ''), 'coat': b.get('coat', ''),
            'type': b.get('type', ''),
        })
    for e in exp:
        pool.setdefault(norm(e['wiki']), {
            'en': clean_en_name(e['en']), 'wiki': e['wiki'], 'origin': '',
            'coat': '', 'type': 'experimental',
        })
    cat_path = DATA / 'en_cat_categories.json'
    if cat_path.exists():
        for title in json.loads(cat_path.read_text(encoding='utf-8')):
            clean_title = clean_en_name(title)
            pool.setdefault(norm(title), {
                'en': clean_title, 'wiki': title, 'origin': '',
                'coat': '', 'type': 'category',
            })

    # варианты пород по длине шерсти: реестры считают их отдельными записями
    for v in variants:
        key = norm(v['en'])
        if key in existing_wiki or key in existing_en:
            continue
        pool[key] = {
            'en': v['en'], 'wiki': v['wiki'], 'origin': '',
            'coat': v.get('group', ''), 'type': 'variant',
            'ru': v['ru'], 'group': v.get('group', ''),
            'codes': v.get('codes', ''),
        }

    DROP_NORM = {norm(k) for k in DROP}
    added, skipped = 0, 0
    for key, item in pool.items():
        if key in existing_wiki:
            continue
        en_name = item['en'] or item['wiki']
        if norm(en_name) in existing_en:
            skipped += 1
            continue
        if norm(en_name) in DROP_NORM:
            skipped += 1
            continue
        wiki = item['wiki']
        art = articles.get(wiki) or {}

        # --- русское название ---
        ru_name = ''
        if item.get('ru'):
            ru_name = clean_ru(item['ru'])
        table_key = table_map.get(wiki)
        if not ru_name and table_key:
            ru_name = clean_ru(table_key)
        if not ru_name:
            ru_name = clean_ru(RU_NAMES.get(en_name, ''))
        if not ru_name:
            ru_name = clean_ru(art.get('ru_title') or '')
        if not ru_name:
            ru_name = translate_name(en_name)

        if en_name in RENAME:
            ru_name = RENAME[en_name]
        ru_key = norm(ru_name)
        if not ru_name or ru_key in existing_ru:
            skipped += 1
            continue
        existing_ru.add(ru_key)

        # --- описание ---
        ru_extract = art.get('ru_extract', '')
        en_extract = art.get('en_extract', '')
        note, dict_group = info_for(ru_name)

        group = (GROUP_FIX.get(en_name) or item.get('group') or dict_group
                 or coat_group(item.get('coat', ''), item.get('type', ''), ru_extract))
        if not dict_group and not item.get('group') and not GROUP_FIX.get(en_name) and ru_extract:
            # уточняем группу по тексту, если в таблице было «Short/long»
            if 'длинношёрстн' in ru_extract.lower() and 'короткошёрстн' not in ru_extract.lower():
                group = 'long'

        desc = ''
        if ru_extract and norm(ru_extract) not in LIST_PAGES:
            desc = first_sentences(ru_extract, 620)
        if not desc and note:
            desc = f'{ru_name} — {note}. Характер оценивается по группе шерсти и типу породы.'
        if not desc:
            desc = GROUP_DESC[group]
        if en_name in NOTES:
            desc = f'{ru_name} — {NOTES[en_name]}.'
        desc = desc.rstrip('.…').rstrip() + '.'
        if item.get('codes'):
            word = COAT_WORD.get(group, 'короткой')
            desc = (f'{ru_name} — вариация с {word} шерстью, зарегистрированная '
                    f'в реестрах под кодами {item["codes"]}. {desc}')
        if len(desc) > 720:
            desc = desc[:720].rsplit(' ', 1)[0].rstrip('.…') + '.'

        origin = origin_ru(item.get('origin', ''))
        if origin == 'не указано':
            origin = ''
        exotic = is_exotic(en_name, item.get('type', '')) or group == 'wild'

        breed_id = slugify(en_name)
        while breed_id in existing_ids:
            breed_id += '_x'
        existing_ids.add(breed_id)

        existing.append({
            'id': breed_id,
            'ru': ru_name,
            'en': en_name,
            'wiki': wiki,
            'origin': origin,
            'group': group,
            'groupLabel': cats['groupLabels'][group],
            'wild': exotic,
            'archetype': GROUP_ARCHETYPE[group],
            'desc': desc,
            'traits': traits_for(group, en_name),
            'facts': [],
        })
        added += 1

    # --- дикие виды ---
    used_wiki = {norm(b.get('wiki', '')) for b in existing}
    for s in list(species) + extra_species:
        key = norm(s['wiki'])
        if key in existing_wiki or key in used_wiki:
            continue
        en_name = s['en']
        if norm(en_name) in existing_en:
            skipped += 1
            continue
        if norm(en_name) in DROP_NORM:
            skipped += 1
            continue
        art = articles.get(s['wiki'], {})
        wild_entry = RU_WILD.get(en_name)
        ru_name = clean_ru(RU_NAMES.get(en_name, '') or art.get('ru_title') or '')
        if not ru_name and wild_entry:
            ru_name = wild_entry[0]
        if not ru_name:
            ru_name = translate_name(en_name)
        if en_name in RENAME:
            ru_name = RENAME[en_name]
        ru_key = norm(ru_name)
        if ru_key in existing_ru:
            skipped += 1
            continue
        existing_ru.add(ru_key)

        note, dict_group = info_for(ru_name)
        if wild_entry and not note:
            note = wild_entry[1]
        desc = first_sentences(art.get('ru_extract', ''), 620)
        # английский текст не подходит для русского описания: берём заметку из словаря
        if not desc or re.search(r'\b(the|and|of|is|breed|wild cat species)\b', desc[:200], re.I):
            desc = ''
        if not desc and note:
            desc = f'{ru_name} — {note}. Дикий вид: характер оценивается по образу жизни, размеру и среде обитания.'
        if not desc:
            desc = f'{ru_name} — дикий вид: ' + GROUP_DESC['wild'].split(': ', 1)[1]
        desc = desc.rstrip('.…').rstrip() + '.'

        extra = []
        rng = clean_range(s.get('range', ''))
        if rng and re.search(r'[а-яё]', rng.lower()):
            extra.append(f'Ареал: {rng}.')
        if s.get('iucn'):
            extra.append(f'Статус МСОП: {s["iucn"]}.')
        if extra:
            desc = desc + ' ' + ' '.join(extra)
        if len(desc) > 760:
            desc = desc[:760].rsplit(' ', 1)[0].rstrip('.…') + '.'

        breed_id = slugify(en_name)
        while breed_id in existing_ids:
            breed_id += '_x'
        existing_ids.add(breed_id)

        used_wiki.add(key)
        existing.append({
            'id': breed_id,
            'ru': ru_name,
            'en': en_name,
            'wiki': s['wiki'],
            'origin': '',
            'group': 'wild',
            'groupLabel': 'Дикий вид',
            'wild': True,
            'archetype': GROUP_ARCHETYPE['wild'],
            'desc': desc,
            'traits': traits_for('wild', en_name),
            'facts': [],
        })
        added += 1

    cats['breeds'] = existing
    cats['groupLabels']['wild'] = 'Дикий вид'
    cats['filters'] = [
        {'id': 'all', 'label': 'Все'},
        {'id': 'short', 'label': 'Короткошёрстные'},
        {'id': 'long', 'label': 'Длинношёрстные'},
        {'id': 'hairless', 'label': 'Бесшёрстные'},
        {'id': 'curly', 'label': 'Кудрявые'},
        {'id': 'wild', 'label': 'Дикие / Экзотические'},
    ]
    cats['subtitle'] = f'{len(existing)} пород и видов · 20 вопросов · научная база'
    cats_path.write_text(json.dumps(cats, ensure_ascii=False, indent=1), encoding='utf-8')

    print(f'Добавлено: {added}, пропущено: {skipped}')
    print(f'Всего кошек: {len(existing)}')
    groups = {}
    for b in existing:
        groups[b['group']] = groups.get(b['group'], 0) + 1
    for k, v in sorted(groups.items()):
        print(f'  {k}: {v}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())