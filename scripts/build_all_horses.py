#!/usr/bin/env python3
"""Собирает расширенный каталог лошадей: написанные вручную породы + породы из Википедии.

Источники:
  en_horse_breeds.json    — список пород (тип: верховая/пони/исчезнувшая)
  ru_horse_breeds.json    — русские названия из «Список пород лошадей»
  horse_langlinks.json    — мост en->ru (название статьи)
  horse_articles.json     — лид-абзацы русских статей
  horse_category_map.json — категории Википедии (пони/тяжеловозные/исчезнувшие)
  en_horse_infobox.json   — страна выведения и тип из инфобоксов

Запуск:
    python scripts/build_all_horses.py
"""
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'src' / 'animal-quiz' / 'data'
sys.path.insert(0, str(ROOT / 'scripts'))

from horse_curation import DROP, RENAME, GROUP_FIX, NOTES  # noqa: E402

SAFE_MARKS = {'\u0300', '\u0301', '\u0304', '\u030c', '\u030f', '\u0327', '\u0328'}


def strip_accents(text: str) -> str:
    """Убирает комбинирующие знаки ударения, не трогая «й» и «ё»."""
    out = []
    for ch in unicodedata.normalize('NFD', text):
        if unicodedata.combining(ch):
            base = out[-1] if out else ''
            if base.isascii() and base.isalpha():
                continue
            if ch in SAFE_MARKS:
                continue
            out.append(ch)
            continue
        out.append(ch)
    return unicodedata.normalize('NFC', ''.join(out))


def clean_ru(text: str) -> str:
    text = strip_accents(text)
    text = re.sub(r'\s+', ' ', text).strip()
    text = re.sub(r'\((?:лат\.|англ\.|нем\.|фр\.|исп\.|итал\.|швед\.|дат\.|голл\.|чеш\.|япон\.|кит\.|кор\.|тур\.|ивр\.|венг\.|поль\.)[^)]*\)', '', text)
    text = re.sub(r'\(лат\.[^)]*\)', '', text)
    text = re.sub(r'\s+([,.;:!?])', r'\1', text)
    text = re.sub(r'([,.;:!?])(?=[А-Яа-яЁ])', r'\1 ', text)
    text = re.sub(r'\s+([,.;:!?])', r'\1', text)
    text = re.sub(r'"([^"]{1,120})"', r'«\1»', text)
    text = re.sub(r'\s+([,.;:!?»])', r'\1', text)
    text = re.sub(r'([,.;:!?])(?=[А-Яа-я])', r'\1 ', text)
    return re.sub(r'\s{2,}', ' ', text).strip()


def first_sentences(text: str, limit: int = 620) -> str:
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
        result = result[:limit].rsplit(' ', 1)[0].rstrip('.…') + '.'
    return result


def norm(s: str) -> str:
    return re.sub(r'\s+', ' ', s.lower().replace('_', ' ')).strip()


def slugify(name: str) -> str:
    s = re.sub(r'[^a-zA-Z0-9]+', '_', name).strip('_').lower()
    return s or 'breed'


def to_cyrillic(text: str) -> str:
    """Заменяет оставшуюся латиницу (é, í, ū и т. п.) на кириллицу."""
    out = []
    for ch in text:
        if 'a' <= ch <= 'z' or 'A' <= ch <= 'Z':
            out.append(TRANSLIT.get(ch.lower(), ch.lower()))
        else:
            out.append(LATIN_EXTRA.get(ch, ch))
    return ''.join(out)


def capitalize(text: str) -> str:
    text = (text or '').strip()
    if not text:
        return ''
    return text[0].upper() + text[1:]


def clean_ru_title(title: str) -> str:
    title = re.sub(r'\s*\((?:порода лошадей|лошадь|порода|порода пони|пони)\)\s*$', '', title, flags=re.I)
    return clean_ru(title).strip()


TRANSLIT = {
    'a': 'а', 'b': 'б', 'c': 'к', 'd': 'д', 'e': 'е', 'f': 'ф', 'g': 'г',
    'h': 'х', 'i': 'и', 'j': 'ж', 'k': 'к', 'l': 'л', 'm': 'м', 'n': 'н',
    'o': 'о', 'p': 'п', 'q': 'к', 'r': 'р', 's': 'с', 't': 'т', 'u': 'у',
    'v': 'в', 'w': 'в', 'x': 'кс', 'y': 'и', 'z': 'з',
}

LATIN_EXTRA = {
    'ü': 'у', 'ö': 'о', 'ä': 'а', 'é': 'е', 'è': 'е', 'á': 'а', 'ó': 'о',
    'ú': 'у', 'ñ': 'н', 'ç': 'с', 'ß': 'с', 'ø': 'о', 'å': 'а', 'ë': 'е',
    'ï': 'и', 'î': 'и', 'ê': 'е', 'ô': 'о', 'û': 'у', 'æ': 'э', 'œ': 'э',
    'í': 'и', 'ì': 'и', 'ù': 'у', 'â': 'а', 'ã': 'а', 'õ': 'о', 'ÿ': 'й',
    'š': 'ш', 'ž': 'ж', 'č': 'ч', 'ř': 'р', 'ł': 'л', 'ę': 'э', 'ą': 'а',
}

EN_WORD = {
    'horse': 'лошадь', 'pony': 'пони', 'horses': 'лошади', 'ponies': 'пони',
    'breed': '', 'the': '', 'and': '', 'type': '', 'land': '',
    'warmblood': 'теплокровная', 'coldblood': 'холоднокровная',
    'draught': 'тяжеловозная', 'draft': 'тяжеловозная', 'heavy': 'тяжёлая',
    'light': 'верховая', 'cob': 'коб', 'stock': 'пастушья', 'sport': 'спортивная',
    'mountain': 'горная', 'native': 'аборигенная', 'wild': 'дикая',
    'harness': 'упряжная', 'work': 'рабочая', 'island': 'островная',
    'paint': 'пейнтхорс', 'saddle': 'седдлбред', 'quarter': 'квартерхорс',
    'walker': 'уокер', 'friesian': 'фризская', 'shire': 'шайр',
    'percheron': 'першерон', 'suffolk': 'саффолк', 'hackney': 'хакнэ',
    'clydesdale': 'клайдесдаль', 'morgan': 'морган', 'appaloosa': 'аппалуза',
    'bell': 'белл', 'highlander': 'хайлендер', 'mustang': 'мустанг',
    'lipizzan': 'липиццианская', 'akhal': 'ахалтекинская', 'teke': 'теке',
    'american': 'американская', 'british': 'британская', 'belgian': 'бельгийская',
    'dutch': 'нидерландская', 'french': 'французская', 'german': 'немецкая',
    'spanish': 'испанская', 'italian': 'итальянская', 'portuguese': 'португальская',
    'australian': 'австралийская', 'canadian': 'канадская', 'russian': 'российская',
    'soviet': 'советская', 'polish': 'польская', 'swedish': 'шведская',
    'norwegian': 'норвежская', 'danish': 'датская', 'finnish': 'финляндская',
    'icelandic': 'исландская', 'austrian': 'австрийская', 'swiss': 'швейцарская',
    'irish': 'ирландская', 'scottish': 'шотландская', 'english': 'английская',
    'arabian': 'арабская', 'japanese': 'японская', 'chinese': 'китайская',
    'indian': 'индийская', 'turkish': 'турецкая', 'egyptian': 'египетская',
    'mexican': 'мексиканская', 'brazilian': 'бразильская', 'argentine': 'аргентинская',
    'argentinian': 'аргентинская', 'chilean': 'чилийская', 'peruvian': 'перуанская',
    'colombian': 'колумбийская', 'venezuelan': 'венесуэльская', 'cuban': 'кубинская',
    'zealand': 'новозеландская', 'african': 'африканская', 'tibetan': 'тибетская',
    'mongolian': 'монгольская', 'yakut': 'якутская', 'kazakh': 'казахская',
    'azerbaijani': 'азербайджанская', 'ukrainian': 'украинская', 'czech': 'чешская',
    'hungarian': 'венгерская', 'greek': 'греческая', 'serbian': 'сербская',
    'croatian': 'хорватская', 'romanian': 'румынская', 'bulgarian': 'болгарская',
    'estonian': 'эстонская', 'latvian': 'латвийская', 'lithuanian': 'литовская',
    'slovak': 'словацкая', 'bosnian': 'боснийская', 'filipino': 'филиппинская',
    'indonesian': 'индонезийская', 'thai': 'тайская', 'vietnamese': 'вьетнамская',
    'burmese': 'бирманская', 'nigerian': 'нигерийская', 'ethiopian': 'эфиопская',
    'moroccan': 'марокканская', 'algerian': 'алжирская', 'saudi': 'саудовская',
    'iranian': 'иранская', 'iraqi': 'иракская', 'syrian': 'сирийская',
    'israeli': 'израильская', 'belarusian': 'белорусская', 'asian': 'азиатская',
    'european': 'европейская', 'northern': 'северная', 'southern': 'южная',
    'northern': 'северная', 'western': 'западная', 'eastern': 'восточная',
    'new': '', 'zealand': 'новозеландская', 'grey': 'серая', 'black': 'чёрная',
    'white': 'белая', 'red': 'красная', 'brown': 'бурая', 'buckskin': ' Buckskin',
}

# мужской/неутный род для пони, кобы и жеребца
MASCULINE = ('коб', 'жеребец', 'мерин', 'троттер', 'пони-верх', 'барак')
NEUTER = ('пони',)


def agree(words: list) -> list:
    """Согласует прилагательное с существительным по роду."""
    if len(words) < 2:
        return words
    noun = words[-1]
    adj = words[-2]
    if not noun or not adj:
        return words
    for ending, repl in (('ая', 'ое'), ('ий', 'ое'), ('яя', 'ое'),
                          ('ская', 'ское'), ('ная', 'ное')):
        if not adj.endswith(ending):
            continue
        stem = adj[:-len(ending)]
        if noun in NEUTER:
            words[-2] = stem + repl
        elif noun in MASCULINE:
            if ending == 'ая':
                soft = stem.endswith(('к', 'г', 'х', 'ж', 'ч', 'ш', 'щ'))
                words[-2] = stem + ('ий' if soft else 'ый')
            else:
                words[-2] = stem + 'ий'
        break
    return words


def translate_name(en_name: str) -> str:
    if not en_name:
        return ''
    words = re.split(r"[\s,\-/()]+", en_name)
    out = []
    for raw in words:
        w = raw.strip(".,'\u2019«»").lower()
        if not w:
            continue
        if w in EN_WORD:
            piece = EN_WORD[w]
        else:
            piece = ''.join(TRANSLIT.get(ch, LATIN_EXTRA.get(ch, ch)) for ch in w)
        if piece and piece.strip():
            out.append(piece.strip())
    if not out:
        return ''
    out = agree(out)
    result = ' '.join(out)
    return result[0].upper() + result[1:]


EN_COUNTRY = {
    'United States': 'США', 'USA': 'США', 'United Kingdom': 'Великобритания',
    'England': 'Англия', 'Scotland': 'Шотландия', 'Ireland': 'Ирландия',
    'France': 'Франция', 'Germany': 'Германия', 'Netherlands': 'Нидерланды',
    'Belgium': 'Бельгия', 'Austria': 'Австрия', 'Switzerland': 'Швейцария',
    'Italy': 'Италия', 'Spain': 'Испания', 'Portugal': 'Португалия',
    'Poland': 'Польша', 'Sweden': 'Швеция', 'Norway': 'Норвегия',
    'Denmark': 'Дания', 'Finland': 'Финляндия', 'Iceland': 'Исландия',
    'Czech Republic': 'Чехия', 'Hungary': 'Венгрия', 'Romania': 'Румыния',
    'Bulgaria': 'Болгария', 'Greece': 'Греция', 'Serbia': 'Сербия',
    'Croatia': 'Хорватия', 'Slovakia': 'Словакия', 'Estonia': 'Эстония',
    'Latvia': 'Латвия', 'Lithuania': 'Литва', 'Belarus': 'Беларусь',
    'Ukraine': 'Украина', 'Russia': 'Россия', 'Kazakhstan': 'Казахстан',
    'Mongolia': 'Монголия', 'Turkey': 'Турция', 'Iran': 'Иран',
    'Iraq': 'Ирак', 'Syria': 'Сирия', 'Saudi Arabia': 'Саудовская Аравия',
    'United Arab Emirates': 'ОАЭ', 'Israel': 'Израиль', 'Egypt': 'Египет',
    'Morocco': 'Марокко', 'Algeria': 'Алжир', 'Tunisia': 'Тунис',
    'Ethiopia': 'Эфиопия', 'South Africa': 'Южная Африка', 'Nigeria': 'Нигерия',
    'Brazil': 'Бразилия', 'Argentina': 'Аргентина', 'Chile': 'Чили',
    'Peru': 'Перу', 'Colombia': 'Колумбия', 'Venezuela': 'Венесуэла',
    'Uruguay': 'Уругвай', 'Mexico': 'Мексика', 'Cuba': 'Куба',
    'United States of America': 'США',
    'Canada': 'Канада', 'Australia': 'Австралия', 'New Zealand': 'Новая Зеландия',
    'Japan': 'Япония', 'China': 'Китай', 'Mongolian': 'Монголия',
    'India': 'Индия', 'Nepal': 'Непал', 'Pakistan': 'Пакистан',
    'Indonesia': 'Индонезия', 'Thailand': 'Таиланд', 'Vietnam': 'Вьетнам',
    'Myanmar': 'Мьянма', 'South Korea': 'Южная Корея', 'Korea': 'Корея',
    'Philippines': 'Филиппины',
}

RU_COUNTRIES = sorted(set(EN_COUNTRY.values()), key=len, reverse=True)


def country_from_info(info: dict) -> str:
    raw = (info.get('country') or '').strip()
    if not raw:
        return ''
    if raw in EN_COUNTRY:
        return EN_COUNTRY[raw]
    low = raw.lower()
    for key in sorted(EN_COUNTRY, key=len, reverse=True):
        if key.lower() in low:
            return EN_COUNTRY[key]
    return ''


def origin_from_text(text: str) -> str:
    head = text[:320]
    for name in RU_COUNTRIES:
        if re.search(r'(?<![А-Яа-яЁ])' + re.escape(name) + r'(?![А-Яа-яЁ])', head):
            return name
    return ''


GROUP_TRAITS = {
    'riding': [58, 52, 68, 45, 66, 70],
    'draft': [45, 40, 38, 62, 58, 42],
    'pony': [52, 56, 58, 60, 74, 70],
}

GROUP_ARCHETYPES = {
    'riding': ['Огненный аристократ', 'Спринтер-чемпион', 'Рабочая лошадка',
               'Уверенный партнёр', 'Сценический артист', 'Золотой статный',
               'Гордый артист', 'Немецкий спортсмен', 'Шёлковый шаг',
               'Охотничий друг', 'Выносливый ездок'],
    'draft': ['Добрый великан', 'Спокойная сила', 'Мощный тихоня',
              'Гигант-добряк', 'Красный работяга', 'Высокий шаг',
              'Тяжёлый трудовик'],
    'pony': ['Компактный упрямец', 'Солнечный работяга', 'Уверенный шагист',
             'Ловкий непоседа', 'Викинг-работяга', 'Горный спутник'],
}

GROUP_DESC = {
    'riding': 'Верховая порода: подвижная, выносливая и ориентированная на всадника. '
               'Обычно энергична, охотно идёт в работу и требует регулярной тренировки.',
    'draft': 'Тяжеловозная порода: массивная, спокойная и выносливая. '
              'Работает на нём тяжело и медленно, зато уверенно и без лишнего нервов.',
    'pony': 'Порода пони: небольшая, крепкая и выносливая. '
            'Любит человека, легко переносит переезды и отлично работает в компании.',
}


def hash_variation(seed: str, i: int) -> int:
    h = 0
    for ch in seed:
        h = (h * 131 + ord(ch)) % 1000003
    return ((h >> (i * 3)) % 19) - 9


def traits_for(group: str, seed: str) -> list:
    base = GROUP_TRAITS[group]
    return [max(0, min(100, t + hash_variation(seed, i))) for i, t in enumerate(base)]


def archetype_for(group: str, seed: str) -> str:
    pool = GROUP_ARCHETYPES[group]
    h = 0
    for ch in seed:
        h = (h * 131 + ord(ch)) % 1000003
    return pool[h % len(pool)]


PONY_WORDS = ['pony', 'shetland', 'welsh', 'fell pony', 'dales', 'exmoor',
              'dartmoor', 'haflinger', 'fjord', 'iceland', 'connemara',
              'sansaw', 'yakut', 'tibetan', 'mongolian', 'pindos', 'gagauz']
DRAFT_WORDS = ['draft', 'draught', 'clydesdale', 'shire', 'belgian', 'percheron',
               'suffolk', 'hackney', 'boleske', 'breton', 'ardennais', 'comtois',
               'noriker', 'murden', 'soviet heavy', 'rhenish', 'freiberg',
               'gulf coast', 'marshrans', 'palfinger', 'belgian blue']


def type_from_text(text: str) -> str:
    low = (text or '').lower()
    if 'pony' in low:
        return 'pony'
    if 'draft horse' in low or 'heavy horse' in low:
        return 'draft'
    if 'light horse' in low or 'warmblood' in low or 'sport horse' in low:
        return 'riding'
    return ''


def height_ru(info: dict) -> str:
    raw = (info.get('height') or '').strip()
    if not raw:
        raw = (info.get('male_height') or '').strip()
    if not raw:
        raw = (info.get('female_height') or '').strip()
    if not raw:
        return ''
    m = re.search(r'\{\{hands\|([\d.]+)(?:\|to\|([\d.]+))?\}\}', raw)
    if m:
        lo = float(m.group(1)) * 0.1016
        hi = float(m.group(2)) * 0.1016 if m.group(2) else lo
        if abs(lo - hi) < 0.01:
            return f'{lo:.2f}'.replace('.', ',') + ' м'
        return f'{lo:.2f}'.replace('.', ',') + '-' + f'{hi:.2f}'.replace('.', ',') + ' м'
    m = re.search(r'([\d.]+)\s*[-\u2013\u2014]\s*([\d.]+)\s*m', raw)
    if m:
        return m.group(1) + '-' + m.group(2) + ' м'
    m = re.search(r'([\d.]+)\s*m', raw)
    if m:
        return m.group(1).replace('.', ',') + ' м'
    return ''


def group_for(entry, ru_text: str, cats: list, info: dict, wd: dict) -> str:
    kinds = ' '.join(wd.get('kinds', [])).lower()
    if 'pony' in kinds:
        return 'pony'
    if 'draft' in kinds or 'heavy' in kinds:
        return 'draft'
    lower_cats = [c.lower() for c in cats]
    if 'pony breeds' in lower_cats:
        return 'pony'
    if 'draft horse breeds' in lower_cats:
        return 'draft'
    lead_type = type_from_text(info.get('lead', ''))
    if lead_type:
        return lead_type
    feat_type = type_from_text(info.get('features', ''))
    if feat_type:
        return feat_type
    if entry.get('kind') == 'pony':
        return 'pony'
    hay = f"{entry.get('en', '')} {info.get('breed', '')}".lower()
    for word in PONY_WORDS:
        if word in hay:
            return 'pony'
    for word in DRAFT_WORDS:
        if word in hay:
            return 'draft'
    low = ru_text.lower()
    if 'пони' in low[:400]:
        return 'pony'
    if 'тяжеловоз' in low[:400]:
        return 'draft'
    return 'riding'


TYPE_RU = [
    ('pony', 'пони'),
    ('draft', 'тяжеловозная'),
    ('heavy', 'тяжеловозная'),
    ('cob', 'верховая'),
    ('light', 'верховая'),
    ('sport', 'спортивная'),
    ('saddle', 'верховая'),
    ('warmblood', 'теплокровная'),
    ('mountain', 'горная'),
    ('stock', 'аборигенная'),
]


def type_ru(info: dict) -> str:
    lead = info.get('lead', '')
    hay = f"{lead} {info.get('breed', '')} {info.get('features', '')} {info.get('use', '')}".lower()
    for word, ru in TYPE_RU:
        if word in hay:
            return ru
    return 'верховая'


def main() -> int:
    path = DATA / 'horses.json'
    data = json.loads(path.read_text(encoding='utf-8'))
    existing = data['breeds']

    pool = json.loads((DATA / 'en_horse_breeds.json').read_text(encoding='utf-8'))
    ru_list = json.loads((DATA / 'ru_horse_breeds.json').read_text(encoding='utf-8'))
    langlinks = json.loads((DATA / 'horse_langlinks.json').read_text(encoding='utf-8'))
    articles = json.loads((DATA / 'horse_articles.json').read_text(encoding='utf-8'))
    cat_map = json.loads((DATA / 'horse_category_map.json').read_text(encoding='utf-8'))
    infoboxes = json.loads((DATA / 'en_horse_infobox.json').read_text(encoding='utf-8'))
    ru_map_path = DATA / 'horse_ru_map.json'
    if ru_map_path.exists():
        ru_map = json.loads(ru_map_path.read_text(encoding='utf-8'))
        for ru_title, en_title in ru_map.items():
            langlinks.setdefault(en_title, ru_title)
    wikidata = {}
    wd_path = DATA / 'horse_wikidata.json'
    if wd_path.exists():
        wikidata = json.loads(wd_path.read_text(encoding='utf-8'))
    ru_articles_path = DATA / 'horse_ru_articles.json'
    if ru_articles_path.exists():
        articles.update(json.loads(ru_articles_path.read_text(encoding='utf-8')))

    ru_names = {}
    for item in ru_list:
        name = clean_ru_title(item['wiki'])
        if name:
            ru_names.setdefault(item['wiki'], name)

    existing_ids = {b['id'] for b in existing}
    existing_ru = {norm(b['ru']) for b in existing}
    existing_wiki = {norm(b['wiki']) for b in existing}
    existing_en = {norm(b['en']) for b in existing}
    drop_norm = {norm(k) for k in DROP}

    added, skipped = 0, 0
    seen_wiki = set(existing_wiki)
    for entry in pool:
        if entry.get('kind') == 'type':
            continue
        en_name = entry['en']
        wiki = entry['wiki']
        key = norm(wiki)
        if key in seen_wiki or norm(en_name) in existing_en or norm(en_name) in drop_norm:
            skipped += 1
            continue
        seen_wiki.add(key)

        wd = wikidata.get(wiki, {})
        ru_title = langlinks.get(wiki, '')
        ru_name = capitalize(clean_ru_title(wd.get('ru', '')))
        if not ru_name:
            ru_name = ru_names.get(ru_title, '')
        if not ru_name and ru_title:
            ru_name = capitalize(clean_ru_title(ru_title))
        if not ru_name:
            ru_name = translate_name(en_name)
        if en_name in RENAME:
            ru_name = RENAME[en_name]
        if not re.search(r'[\u0430-\u044f\u0451]', ru_name.lower()):
            ru_name = translate_name(en_name)
        ru_name = to_cyrillic(ru_name)
        ru_name = ru_name.replace(' тяжёлая тяжеловозная', ' тяжеловозная')
        ru_name = re.sub(r'\s+', ' ', ru_name).strip()
        ru_key = norm(ru_name)
        if not ru_name or ru_key in existing_ru:
            skipped += 1
            continue
        existing_ru.add(ru_key)

        ru_text = articles.get(ru_title, '')
        info = infoboxes.get(wiki, {})
        cats = cat_map.get(wiki, [])
        group = GROUP_FIX.get(en_name) or group_for(entry, ru_text, cats, info, wd)

        desc = first_sentences(ru_text, 620)
        if not desc and en_name in NOTES:
            desc = f'{ru_name} — {NOTES[en_name]}.'
        if not desc:
            country = wd.get('country', '') or country_from_info(info)
            kind = type_ru(info)
            height = height_ru(info)
            parts = [f'{ru_name} — {kind} порода лошадей.']
            if country:
                parts.append(f'Страна выведения: {country}.')
            if height:
                parts.append(f'Высота в холке — около {height}.')
            parts.append('Характер оценивается по типу использования и породным стандартам.')
            desc = ' '.join(parts)
        if not desc:
            desc = GROUP_DESC[group]
        desc = desc.rstrip('.…').rstrip() + '.'
        if len(desc) > 700:
            desc = desc[:700].rsplit(' ', 1)[0].rstrip('.…') + '.'

        origin = (wd.get('country', '') or country_from_info(info)
                  or origin_from_text(ru_text))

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
            'archetype': archetype_for(group, en_name),
            'desc': desc,
            'traits': traits_for(group, en_name),
            'facts': [],
        })
        added += 1

    data['breeds'] = existing
    data['subtitle'] = f"12 вопросов · {len(existing)} пород · шкалы Horse Personality Questionnaire"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')

    print(f'Добавлено: {added}, пропущено: {skipped}')
    print(f'Всего лошадей: {len(existing)}')
    groups = {}
    for b in existing:
        groups[b['group']] = groups.get(b['group'], 0) + 1
    for k, v in sorted(groups.items()):
        print(f'  {k}: {v}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())