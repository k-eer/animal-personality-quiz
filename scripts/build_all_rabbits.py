#!/usr/bin/env python3
"""Собирает расширенный каталог кроликов: ручные записи + породы из Википедии.

Источники:
  en_rabbit_breeds.json — таблица «List of rabbit breeds» + категории Википедии
  rabbit_wikidata.json  — русские метки, страна выведения, ссылки на статьи
  rabbit_ru_map.json    — мост ru->en по русским категориям
  rabbit_articles.json  — лид-абзацы русских статей

Запуск:
    python scripts/build_all_rabbits.py
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'src' / 'animal-quiz' / 'data'
sys.path.insert(0, str(ROOT / 'scripts'))

from rabbit_curation import DROP, RENAME, GROUP_FIX, NOTES  # noqa: E402
from species_text import (clean_ru, first_sentences, second_paragraph,  # noqa: E402
                          translit_word, capitalize, norm, slugify,
                          hash_variation, traits_for, pick_archetype,
                          has_cyrillic, clean_title, number_ru)

GROUP_RU = {'dwarf': 'карликовая', 'medium': 'средняя', 'large': 'крупная'}

LIST_TITLES = {'Породы кроликов', 'Список пород кроликов', 'Порода кроликов'}

EXTINCT_NOTE = {'Beaver', 'Swan', 'Rouennais', 'Tax-Xiber', 'Patagonian', 'Sitka'}

GROUP_TRAITS = {
    'dwarf': [56, 68, 72, 58, 58, 50],
    'medium': [60, 60, 62, 62, 62, 54],
    'large': [62, 48, 50, 56, 58, 60],
}

GROUP_ARCHETYPES = {
    'dwarf': ['Карманный огонёк', 'Милаха-микро', 'Дерзкий малыш',
              'Пушистый карман', 'Шустрый непоседа', 'Тихий карманник',
              'Аккуратный зайчонок'],
    'medium': ['Дружелюбный сосед', 'Спокойный компаньон', 'Любопытный умница',
               'Уютный домовод', 'Весёлый приятель', 'Крепкий середняк',
               'Ласковый выходец'],
    'large': ['Мягкий великан', 'Спокойная сила', 'Обстоятельный хозяин',
              'Уравновешенный тяжеловес', 'Ласковый исполин', 'Добрый тяжеловес',
              'Невозмутимый гигант'],
}

FUR_RU = {
    'Short': 'короткая шерсть',
    'Long': 'длинная шерсть',
    'Medium': 'средняя по длине шерсть',
    'Curly': 'кудрявая шерсть',
    'Rex Curly Short': 'рексовая короткая шерсть',
    'Rex Straight Short': 'рексовая прямая короткая шерсть',
    'Rex Curly Medium': 'рексовая кудрявая шерсть',
    'Rex Curly Long': 'рексовая кудрявая длинная шерсть',
}

EARS_RU = {
    'Erect': 'прямые уши',
    'Lop': 'висячие уши',
    'Medium': 'уши средней длины',
    'Semi-lop': 'полувисячие уши',
    'Carried': 'прижатые уши',
    'Fox': 'лисиные уши',
}

RU_COUNTRIES = [
    'Великобритания', 'Нидерланды', 'Германия', 'Франция', 'Бельгия', 'Испания',
    'Италия', 'Австрия', 'Швейцария', 'Польша', 'Чехия', 'Словакия', 'Венгрия',
    'Россия', 'Дания', 'Швеция', 'Норвегия', 'Финляндия', 'Турция', 'Египет',
    'Алжир', 'Марокко', 'США', 'Канада', 'Мексика', 'Бразилия', 'Аргентина',
    'Чили', 'Перу', 'Австралия', 'Новая Зеландия', 'Япония', 'Китай', 'Индия',
    'Индонезия', 'Филиппины', 'Южная Африка', 'Мьянма', 'Непал', 'Иран',
    'Ирак', 'Сирия', 'Израиль', 'Грузия', 'Армения', 'Узбекистан', 'Казахстан',
]

RU_WORD = {
    'rabbit': 'кролик', 'dwarf': 'карликовый', 'giant': 'великан', 'lop': 'баран',
    'rex': 'рекс', 'angora': 'ангора', 'holland': 'голландский', 'flemish': 'фландрский',
    'english': 'английский', 'french': 'французский', 'german': 'немецкий',
    'austrian': 'австрийский', 'belgian': 'бельгийский', 'czech': 'чешский',
    'polish': 'польский', 'russian': 'российский', 'soviet': 'советский',
    'swedish': 'шведский', 'norwegian': 'норвежский', 'danish': 'датский',
    'finnish': 'финский', 'spanish': 'испанский', 'italian': 'итальянский',
    'turkish': 'турецкий', 'japanese': 'японский', 'chinese': 'китайский',
    'indian': 'индийский', 'australian': 'австралийский', 'egyptian': 'египетский',
    'algerian': 'алжирский', 'thuringian': 'тюрингенский', 'turingen': 'тюрингенский',
    'saxon': 'саксонский', 'hessian': 'гессенский', 'bavarian': 'баварский',
    'mecklenburg': 'мекленбургский', 'rhön': 'рёнский', 'rhon': 'рёнский',
    'göttingen': 'гёттингенский', 'gottingen': 'гёттингенский', 'gotland': 'готландский',
    'california': 'калифорнийский', 'californian': 'калифорнийский',
    'florida': 'флоридский', 'texas': 'техасский', 'mexican': 'мексиканский',
    'canadian': 'канадский', 'brazilian': 'бразильский', 'argentine': 'аргентинский',
    'peruvian': 'перуанский', 'chilean': 'чилийский', 'hungarian': 'венгерский',
    'nitra': 'нитры', 'new': 'новый', 'zealand': 'зеландский', 'north': 'северный',
    'south': 'южный', 'eastern': 'восточный', 'western': 'западный',
    'american': 'американский', 'argenté': 'серебристый', 'argente': 'серебристый',
    'silver': 'серебристый', 'white': 'белый', 'black': 'чёрный', 'blue': 'голубой',
    'red': 'красный', 'cream': 'кремовый', 'crème': 'кремовый',
    'chocolate': 'шоколадный', 'hazel': 'ореховый', 'fawn': 'палевый',
    'lilac': 'сиреневый', 'cinnamon': 'коричный', 'grey': 'серый', 'gray': 'серый',
    'champagne': 'шампанский', 'sable': 'саблевой', 'golden': 'золотой',
    'gold': 'золотой', 'imperial': 'имперский', 'harlequin': 'арлекин',
    'tri-coloured': 'трёхцветный', 'spot': 'пятнистый', 'spotted': 'пятнистый',
    'checkered': 'пятнистый', 'checker': 'пятнистый', 'standard': 'стандартный',
    'mini': 'мини', 'miniature': 'миниатюрный', 'pygmy': 'пигмей',
    'satin': 'сатиновый', 'cashmere': 'кашемировый', 'plush': 'плюшевый',
    'hare': 'заяц', 'marten': 'мартен', 'fox': 'лис', 'chinchilla': 'шиншилла',
    'wooly': 'вулли', 'woolly': 'вулли', 'lion': 'львиный', 'lionhead': 'львиноголовый',
    'head': 'голова', 'pinto': 'пинто', 'pearl': 'жемчужина', 'smoke': 'дымчатый',
    'de': 'де', 'of': 'из', 'and': 'и', 'du': 'дю', 'from': 'из', 'line': 'линия',
    'belted': 'поясной', 'small': 'малый', 'larger': 'крупный',
    'blanc': 'белый', 'bleu': 'голубой', 'brun': 'бурый', 'clair': 'светлый',
    'noir': 'чёрный', 'st': 'святого', 'hubert': 'Губера', 'gris': 'серый',
    'bouscat': 'боска', 'popielno': 'попельно', 'termonde': 'термонде',
    'argent': 'серебристый', 'ham': 'Гамма', 'sint': 'Синт', 'niklaas': 'Никлас',
    'bourbonnais': 'бурбонне', 'carmagnola': 'карманьола', 'caldes': 'кальдес',
    'giza': 'гиза', 'kabyle': 'кабильский', 'lynx': 'рысь', 'isabella': 'изабелла',
    'halle': 'Галле', 'lux': 'люкс', 'gouwenaar': 'гуовенаар', 'big': 'большой',
    'dutch': 'голландский', 'vienna': 'венский', 'wheaten': 'пшеничный',
    'blue-eyed': 'с голубыми глазами', 'lincoln': 'линкольн', 'harris': 'харрис',
    'havana': 'гавана', 'm': 'м', 'v': 'в', 'white': 'белый',
}

NOUNS = ('кролик', 'великан', 'баран', 'заяц', 'рекс', 'мартен', 'лис',
         'шиншилла', 'карлик', 'вулли', 'ангора')


def clean_en(text: str) -> str:
    text = (text or '').replace('&ndash;', '-').replace('&mdash;', '-')
    text = text.replace('&nbsp;', ' ').replace('&amp;', '&')
    text = re.sub(r'\[[A-Z]{2,3}(?:/[A-Z]{2,3})?\]', '', text)
    text = re.sub(r'\s*\((?:rabbit|кролик)\)\s*\Z', '', text, flags=re.I)
    text = re.sub(r'\s+', ' ', text).strip(' ,;-')
    return text


def clean_wiki(text: str) -> str:
    text = (text or '').strip()
    if text.startswith(':'):
        text = text[1:]
    if ':' in text:
        head, tail = text.split(':', 1)
        if len(head) <= 4 and re.match(r'^[a-z]{2,3}\Z', head):
            text = tail
    text = re.sub(r'\[[A-Z]{2,3}(?:/[A-Z]{2,3})?\]', '', text).strip()
    return text


def base_key(label: str) -> str:
    text = re.sub(r'\s+rabbit\Z', '', clean_en(label), flags=re.I)
    text = re.sub(r'^the\s+', '', text, flags=re.I)
    return norm(text)


def translate_name(en_name: str) -> str:
    """Переводит английское название породы в русское (словарь + транслитерация)."""
    text = re.sub(r'(?i)tri[- ]?colou?red?', 'триколорный', en_name)
    text = re.sub(r'(?i)blue[- ]eyed', 'с голубыми глазами', text)
    parts = re.split(r'[\s\-–/,()]+', text)
    out = []
    for raw in parts:
        word = raw.strip(".,'’«»").lower()
        if not word:
            continue
        if word in RU_WORD:
            piece = RU_WORD[word]
        elif has_cyrillic(word):
            piece = word
        else:
            piece = translit_word(word)
        if piece.strip():
            out.append(piece.strip())
    if not out:
        return ''
    name = ' '.join(out)
    if not out[-1].endswith(NOUNS):
        name += ' кролик'
    return capitalize(name)


def group_for(rec: dict, en_label: str) -> str:
    fix = GROUP_FIX.get(en_label)
    if fix:
        return fix
    weight = rec.get('weight_min')
    if weight is None:
        weight = rec.get('weight_max')
    if weight is not None:
        if weight < 2.0:
            return 'dwarf'
        if weight <= 4.0:
            return 'medium'
        return 'large'
    low = en_label.lower()
    if any(word in low for word in ('dwarf', 'mini', 'pygmy', 'lionhead', 'miniature')):
        return 'dwarf'
    if any(word in low for word in ('giant', 'continental', 'belgian hare')):
        return 'large'
    return 'medium'


def origin_for(rec: dict, wd: dict, ru_text: str) -> str:
    head = ru_text[:400]
    for name in RU_COUNTRIES:
        if re.search(r'(?<![А-Яа-яЁ])' + re.escape(name) + r'(?![А-Яа-яЁ])', head):
            return name
    country = wd.get('country', '').strip()
    if country:
        return country
    all_origins = [o for o in (rec.get('origin_all') or []) if o and o != 'Евросоюз']
    if all_origins:
        return all_origins[0]
    one = (rec.get('origin_ru') or '').strip()
    if one and one != 'Евросоюз':
        return one
    return ''


def appearance(rec: dict) -> str:
    parts = []
    fur = FUR_RU.get((rec.get('fur') or '').strip())
    ears = EARS_RU.get((rec.get('ears') or '').strip())
    if fur:
        parts.append(fur)
    if ears:
        parts.append(ears)
    if not parts:
        return ''
    return ', '.join(parts).capitalize() + '.'


def weight_text(rec: dict) -> str:
    lo = rec.get('weight_min')
    hi = rec.get('weight_max')
    if lo is None and hi is None:
        return ''
    if lo is None:
        lo = hi
    if hi is None:
        hi = lo
    if abs(hi - lo) < 0.05:
        return f'весом около {number_ru(lo)} кг'
    return f'весом около {number_ru(lo)}-{number_ru(hi)} кг'


def main() -> int:
    path = DATA / 'rabbits.json'
    data = json.loads(path.read_text(encoding='utf-8'))
    existing = data['breeds']

    pool = json.loads((DATA / 'en_rabbit_breeds.json').read_text(encoding='utf-8'))
    wikidata = json.loads((DATA / 'rabbit_wikidata.json').read_text(encoding='utf-8'))
    ru_map = json.loads((DATA / 'rabbit_ru_map.json').read_text(encoding='utf-8'))
    articles = json.loads((DATA / 'rabbit_articles.json').read_text(encoding='utf-8'))

    ru_by_en = {}
    for ru_title, en_title in ru_map.items():
        ru_by_en.setdefault(en_title, ru_title)

    # Слияние дублей: одна и та же порода встречается и в таблице, и в категории.
    merged = {}
    order = []
    for rec in pool:
        label = clean_en(rec.get('en', ''))
        key = base_key(label)
        if not key:
            continue
        if key not in merged:
            merged[key] = dict(rec)
            merged[key]['labels'] = [label]
            order.append(key)
            continue
        cur = merged[key]
        cur['labels'].append(label)
        if cur.get('weight_min') is None and rec.get('weight_min') is not None:
            cur['weight_min'] = rec['weight_min']
            cur['weight_max'] = rec['weight_max']
        if not cur.get('origin_all') and rec.get('origin_all'):
            cur['origin_all'] = rec['origin_all']
        if not cur.get('fur') and rec.get('fur'):
            cur['fur'] = rec['fur']
        if not cur.get('ears') and rec.get('ears'):
            cur['ears'] = rec['ears']
        cur_wiki = clean_wiki(cur.get('wiki', ''))
        new_wiki = clean_wiki(rec.get('wiki', ''))
        if cur_wiki not in wikidata and new_wiki in wikidata:
            cur['wiki'] = rec['wiki']
    print(f'после слияния: {len(merged)}')

    existing_en = {norm(b['en']) for b in existing}
    existing_wiki = {norm(b['wiki']) for b in existing}
    existing_ru = {norm(b['ru']) for b in existing}
    existing_ids = {b['id'] for b in existing}
    used_desc = {b['desc'] for b in existing if b.get('desc')}

    added, skipped = 0, 0
    for key in order:
        rec = merged[key]
        label = clean_en(rec.get('en', ''))
        wiki = clean_wiki(rec.get('wiki', ''))
        if not label or label in DROP:
            skipped += 1
            continue
        short = re.sub(r'\s+rabbit\Z', '', label, flags=re.I).strip()
        if not re.search(r'[A-Za-z]', short):
            skipped += 1
            continue
        if norm(short) in existing_en or norm(wiki) in existing_wiki:
            skipped += 1
            continue
        label = short

        wd = wikidata.get(wiki, {}) or wikidata.get(rec.get('wiki', ''), {})
        ru_title = ru_by_en.get(wiki, '') or wd.get('ru_wiki', '')
        ru_text = articles.get(ru_title, '') if ru_title else ''
        # Русская статья подходит только если она действительно о кроликах:
        # иначе под тем же названием прячется город, река или другое животное.
        if ru_text and 'кролик' not in ru_text.lower()[:400]:
            ru_text = ''
        if ru_title and (not ru_text or ru_title in LIST_TITLES):
            ru_title = ''
            ru_text = ''

        ru_name = ''
        if label in RENAME:
            ru_name = RENAME[label]
        elif ru_title:
            ru_name = clean_title(ru_title, ('порода кроликов', 'порода'))
        elif wd.get('ru'):
            ru_name = capitalize(clean_ru(wd['ru']))
        if not ru_name or not has_cyrillic(ru_name):
            ru_name = translate_name(label)
        ru_name = re.sub(r'\s+', ' ', ru_name).strip()
        if not ru_name or norm(ru_name) in existing_ru:
            skipped += 1
            continue
        existing_ru.add(norm(ru_name))

        group = group_for(rec, label)
        origin = origin_for(rec, wd, ru_text)

        desc = first_sentences(ru_text, 620)
        desc = re.sub(r'\([^)]*[A-Za-z][^)]*\)', '', desc)
        desc = re.sub(r'\s{2,}', ' ', desc).strip()
        if not desc and label in NOTES:
            desc = NOTES[label]
        if not desc:
            parts = [f'{ru_name} — {GROUP_RU[group]} порода кроликов']
            wtxt = weight_text(rec)
            if wtxt:
                parts[0] += ' ' + wtxt
            if origin:
                parts[0] += f', выведенная в {origin}'
            parts[0] += '.'
            extra = appearance(rec)
            if extra:
                parts.append(extra)
            desc = ' '.join(parts)
        desc = desc.rstrip('.…').rstrip() + '.'
        if len(desc) < 45:
            desc = desc.rstrip('.') + '. Характер оценивается по породным стандартам.'
        if label in EXTINCT_NOTE:
            desc = desc.rstrip('.') + '. Порода считается утраченной.'
        if len(desc) > 700:
            desc = desc[:700].rsplit(' ', 1)[0].rstrip('.…') + '.'
        if desc in used_desc:
            suffix = weight_text(rec) or (f'выведена в {origin}' if origin else '')
            desc = desc.rstrip('.') + (f' ({suffix}).' if suffix else '')
        used_desc.add(desc)

        history = second_paragraph(ru_text, 420)
        history = re.sub(r'\([^)]*[A-Za-z][^)]*\)', '', history).strip()
        if not history:
            if origin:
                history = f'Порода выведена в {origin} и распространилась по миру.'
            else:
                history = 'Сведения о происхождении породы в русских источниках не описаны.'
        history = history.rstrip('.…').rstrip() + '.'
        if label in EXTINCT_NOTE:
            history = 'Порода была распространена в прошлом, но сейчас считается утраченной.'
        if len(history) > 520:
            history = history[:520].rsplit(' ', 1)[0].rstrip('.…') + '.'

        breed_id = slugify(label)
        while breed_id in existing_ids:
            breed_id += '_x'
        existing_ids.add(breed_id)

        existing.append({
            'id': breed_id,
            'ru': ru_name,
            'en': label,
            'wiki': wiki or label,
            'origin': origin,
            'group': group,
            'archetype': pick_archetype(GROUP_ARCHETYPES[group], label),
            'desc': desc,
            'history': history,
            'traits': traits_for(GROUP_TRAITS[group], label),
            'facts': [],
        })
        existing_en.add(norm(label))
        existing_wiki.add(norm(wiki))
        added += 1

    data['breeds'] = existing
    data['subtitle'] = (f"12 вопросов · {len(existing)} пород · "
                        "смелость, активность, исследовательское поведение")
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')

    print(f'Добавлено: {added}, пропущено: {skipped}')
    print(f'Всего кроликов: {len(existing)}')
    groups = {}
    for b in existing:
        groups[b['group']] = groups.get(b['group'], 0) + 1
    for k, v in sorted(groups.items()):
        print(f'  {k}: {v}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())