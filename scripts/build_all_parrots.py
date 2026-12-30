#!/usr/bin/env python3
"""Собирает расширенный каталог попугаев: ручные записи + виды из Википедии.

Источники:
  en_parrot_species.json — список видов «List of parrots» (семейство, МСОП, ареал)
  parrot_infobox.json    — длина тела и масса из инфобоксов
  parrot_wikidata.json   — русские метки, ссылки на статьи
  parrot_ru_map.json     — мост ru->en по русским категориям
  parrot_articles.json   — лид-абзацы русских статей

Запуск:
    python scripts/build_all_parrots.py
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'src' / 'animal-quiz' / 'data'
sys.path.insert(0, str(ROOT / 'scripts'))

from parrot_curation import DROP, RENAME, GROUP_FIX, NOTES, ALIASES  # noqa: E402
from species_text import (clean_ru, first_sentences, second_paragraph,  # noqa: E402
                          translit_word, capitalize, norm, slugify,
                          hash_variation, traits_for, pick_archetype,
                          has_cyrillic, clean_title, number_ru)

GROUP_TRAITS = {
    'small': [64, 76, 80, 74, 74, 56],
    'medium': [66, 78, 74, 72, 76, 62],
    'large': [70, 70, 66, 82, 72, 60],
}

GROUP_ARCHETYPES = {
    'small': ['Шустрый карманник', 'Весёлый говорун', 'Ловкий непоседа',
              'Дерзкий карман', 'Неугомонный щебетун', 'Ласковый шёпот'],
    'medium': ['Разговорчивый компаньон', 'Уверенный собеседник', 'Шумный талант',
               'Обаятельный выступник', 'Упрямый интеллектуал', 'Чуткий собеседник'],
    'large': ['Мощный голос', 'Спокойный великан', 'Преданный крупный друг',
              'Терпеливый учитель', 'Самодержавный попугай', 'Величественный собеседник'],
}

FAMILY_RU = {
    'Strigopidae': 'новозеландских попугаев',
    'Cacatuidae': 'какаду',
    'Psittacidae': 'настоящих попугаев',
    'Psittaculidae': 'розеточных попугаев',
    'Psittrichasiidae': 'ночных попугаев',
}

IUCN_PHRASE = {
    'CR': 'Вид включён в Красную книгу как исчезающий.',
    'EN': 'Вид включён в Красную книгу как находящийся под угрозой исчезновения.',
    'VU': 'Вид включён в Красную книгу как уязвимый.',
    'NT': 'Вид пока не включён в Красную книгу, но близок к уязвимым.',
    'LC': 'Вид не вызывает опасений у специалистов.',
    'EW': 'Вид вымер в дикой природе.',
    'EX': 'Вид вымер.',
}

IUCN_RU = {
    'CR': 'исчезающий', 'EN': 'под угрозой исчезновения', 'VU': 'уязвимый',
    'NT': 'вне опасности', 'LC': 'вызывающий наименьшие опасения',
    'EW': 'вымерший в дикой природе', 'EX': 'вымерший',
}

COLOR_PREFIX = {
    'blue': 'сине', 'red': 'красно', 'yellow': 'желто', 'white': 'бело',
    'black': 'черно', 'green': 'зелено', 'grey': 'серо', 'gray': 'серо',
    'golden': 'золото', 'orange': 'оранжево', 'rose': 'розово', 'pink': 'розово',
    'pale': 'бледно', 'dark': 'темно', 'light': 'светло', 'brown': 'коричнево',
    'silver': 'серебристо', 'violet': 'фиолетово', 'purple': 'фиолетово',
    'turquoise': 'бирюзово', 'crimson': 'малиново', 'buff': 'желтовато',
    'maroon': 'бордово', 'indigo': 'индиго', 'scarlet': 'ярко-красн',
}

COLOR_ADJ = {
    'blue': 'голубой', 'red': 'красный', 'yellow': 'жёлтый', 'white': 'белый',
    'black': 'чёрный', 'green': 'зелёный', 'grey': 'серый', 'gray': 'серый',
    'golden': 'золотой', 'orange': 'оранжевый', 'rose': 'розовый', 'pink': 'розовый',
    'pale': 'бледный', 'dark': 'тёмный', 'light': 'светлый', 'brown': 'коричневый',
    'silver': 'серебристый', 'violet': 'фиолетовый', 'purple': 'фиолетовый',
    'turquoise': 'бирюзовый', 'crimson': 'малиновый', 'buff': 'желтовато-коричневый',
    'maroon': 'бордовый', 'indigo': 'индиго', 'scarlet': 'алый',
}

FEATURE = {
    'crowned': 'хохлатый', 'winged': 'крылый', 'tailed': 'хвостый',
    'headed': 'головый', 'cheeked': 'щёкий', 'breasted': 'грудый',
    'bellied': 'брюхий', 'throated': 'горлый', 'browed': 'бровый',
    'capped': 'корый', 'chinned': 'подбородочный', 'billed': 'клювый',
    'rumped': 'задний', 'eyed': 'глазый', 'eared': 'ухий', 'faced': 'лицый',
    'shouldered': 'плечий', 'naped': 'лохлый', 'mantled': 'накитный',
    'collared': 'воротниковый', 'ringed': 'ожереловый', 'spotted': 'пятнистый',
    'barred': 'полосатый', 'banded': 'полосатый', 'striped': 'полосатый',
    'marked': 'пятнистый', 'sided': 'бортный', 'backed': 'спинный',
    'toed': 'пальцевый', 'fronted': 'лобовый', 'breasted': 'грудый',
    'faced': 'лицый', 'bellied': 'брюхий', 'chinned': 'подбородочный',
}

NOUN = {
    'parrot': 'попугай', 'conure': 'конур', 'macaw': 'ара', 'cockatoo': 'какаду',
    'cacatua': 'какаду', 'lorikeet': 'лори', 'lory': 'лорий', 'rosella': 'розелла',
    'kakapo': 'какапо', 'kea': 'кеа', 'kaka': 'кака', 'parrotlet': 'воробьиный попугай',
    'lovebird': 'неразлучник', 'hawk': 'ястреб', 'owl': 'сова', 'swift': 'стриж',
    'turaco': 'турако', 'roller': 'роллер', 'coucal': 'кукал', 'mousebird': 'мышеобразный попугай',
    'goose': 'гусь', 'pigeon': 'голубь', 'finch': 'зяблик', 'bell': 'звонкий',
    'vulture': 'стервятник', 'ground': 'наземный', 'night': 'ночной', 'rock': 'скальный',
    'fig': 'фиговый', 'hanging': 'подвесной', 'musk': 'мускусный', 'hooded': 'капюшонный',
    'monk': 'монашеский', 'warbling': 'звонкий', 'grass': 'травяной', 'pigmy': 'карликовый',
    'pygmy': 'карликовый', 'parakeet': 'попугай', 'ringneck': 'кольчатый попугай',
    'king': 'королевский', 'queen': 'королевский', 'princess': 'принцесса',
    'mini': 'мини', 'blue': 'голубой', 'red': 'красный', 'black': 'чёрный',
    'white': 'белый', 'yellow': 'жёлтый', 'green': 'зелёный', 'grey': 'серый',
}

PLACES = {
    'Central America': 'Центральной Америке', 'South America': 'Южной Америке',
    'North America': 'Северной Америке', 'South-East Asia': 'Юго-Восточной Азии',
    'Southeast Asia': 'Юго-Восточной Азии', 'East Asia': 'Восточной Азии',
    'South Asia': 'Южной Азии', 'Central Africa': 'Центральной Африке',
    'West Africa': 'Западной Африке', 'East Africa': 'Восточной Африке',
    'Southern Africa': 'Южной Африке', 'North Africa': 'Северной Африке',
    'Sub-Saharan Africa': 'Субсахарской Африке', 'New Guinea': 'Новой Гвинее',
    'New Caledonia': 'Новой Каледонии', 'Papua New Guinea': 'Папуа — Новой Гвинее',
    'New Zealand': 'Новой Зеландии', 'Central America and': 'Центральной Америке и',
    'Africa': 'Африке', 'Asia': 'Азии', 'Europe': 'Европе', 'Australia': 'Австралии',
    'Indonesia': 'Индонезии', 'Philippines': 'Филиппинах', 'India': 'Индии',
    'Mexico': 'Мексике', 'Brazil': 'Бразилии', 'Argentina': 'Аргентине',
    'Colombia': 'Колумбии', 'Peru': 'Перу', 'Bolivia': 'Боливии', 'Ecuador': 'Эквадоре',
    'Venezuela': 'Венесуэле', 'Guyana': 'Гаяне', 'Suriname': 'Суринаме',
    'Paraguay': 'Парагвае', 'Uruguay': 'Уругвае', 'Cuba': 'Кубе', 'Jamaica': 'Ямайке',
    'Hispaniola': 'Гаити', 'Haiti': 'Гаити', 'Puerto Rico': 'Пуэрто-Рико',
    'Panama': 'Панаме', 'Costa Rica': 'Коста-Рике', 'Nicaragua': 'Никарагуа',
    'Honduras': 'Гондурасе', 'Guatemala': 'Гватемале', 'Belize': 'Белизе',
    'El Salvador': 'Сальвадоре', 'Gabon': 'Габоне', 'Cameroon': 'Камеруне',
    'Ghana': 'Гане', 'Nigeria': 'Нигерии', 'Kenya': 'Кении', 'Tanzania': 'Танзании',
    'Uganda': 'Уганде', 'Zambia': 'Замбии', 'Zimbabwe': 'Зимбабве', 'Angola': 'Анголе',
    'Mozambique': 'Мозамбике', 'Madagascar': 'Мадагаскаре', 'Namibia': 'Намибии',
    'Botswana': 'Ботсване', 'Congo': 'Конго', 'Guinea': 'Гвинее', 'Liberia': 'Либерии',
    'Sierra Leone': 'Сьерра-Леоне', 'Senegal': 'Сенегале', 'Mali': 'Мали',
    'Burkina Faso': 'Буркина-Фасо', 'Niger': 'Нигере', 'Chad': 'Чаде',
    'Sudan': 'Судане', 'Ethiopia': 'Эфиопии', 'Somalia': 'Сомали', 'Eritrea': 'Эритрее',
    'Malawi': 'Малави', 'Rwanda': 'Руанде', 'Burundi': 'Бурунди', 'Seychelles': 'Сейшелах',
    'Comoros': 'Коморах', 'Mauritius': 'Маврикии', 'Fiji': 'Фиджи', 'Tonga': 'Тонга',
    'Samoa': 'Самоа', 'Solomon Islands': 'Соломоновых островах', 'Vanuatu': 'Вануату',
    'Thailand': 'Таиланде', 'Malaysia': 'Малайзии', 'Singapore': 'Сингапуре',
    'Cambodia': 'Камбодже', 'Vietnam': 'Вьетнаме', 'Laos': 'Лаосе', 'China': 'Китае',
    'Japan': 'Японии', 'Korea': 'Корее', 'Taiwan': 'Тайване', 'Nepal': 'Непале',
    'India': 'Индии', 'Bhutan': 'Бутане', 'Bangladesh': 'Бангладеш',
    'Sri Lanka': 'Шри-Ланке', 'Myanmar': 'Мьянме', 'Vietnam': 'Вьетнаме',
    'Amazon': 'Амазонке', 'Amazon Basin': 'бассейне Амазонки',
    'Congo Basin': 'бассейне Конго', 'Andes': 'Андах', 'Guiana Shield': 'Гвианском щите',
    'Guianas': 'Гвиане', 'Caribbean': 'Карибском море', 'Islands': 'островах',
    'Australia and': 'Австралии и',
    'Philippines and': 'Филиппинах и', 'Papua': 'Папуа', 'Solomon': 'Соломоновых',
    'Islas': 'островах', 'Revillagigedo': 'Ревильяхигедо', 'Socorro': 'Сокорро',
    'Clipperton': 'Клиппертон', 'Seychelles': 'Сейшелах', 'Mohéli': 'Моели',
    'Réunion': 'Реюньоне', 'Rodrigues': 'Родригес', 'Mauritius': 'Маврикии',
    'Cape': 'мысе', 'Verde': 'Верде', 'Fiji': 'Фиджи', 'Tonga': 'Тонга',
    'Pascua': 'Пасхуа', 'Rapa': 'Рапа', 'Marquesas': 'Маркизских островах',
    'Austral': 'островах Австралии', 'Trobriand': 'Тробриандских островах',
    'Louisiade': 'Луизиадских островах', "D'Entrecasteaux": 'Д’Антрекасто',
    'Aros': 'Арос', 'Malaita': 'Малаите', 'Vanikoro': 'Ваникоро', 'Kolombangara': 'Коломбангара',
    'Santa Cruz': 'островах Санта-Крус', 'Solomon': 'Соломоновых',
}

NOM_PLACES = {
    'Central America': 'Центральная Америка', 'South America': 'Южная Америка',
    'North America': 'Северная Америка', 'South-East Asia': 'Юго-Восточная Азия',
    'Southeast Asia': 'Юго-Восточная Азия', 'East Asia': 'Восточная Азия',
    'South Asia': 'Южная Азия', 'Central Africa': 'Центральная Африка',
    'West Africa': 'Западная Африка', 'East Africa': 'Восточная Африка',
    'Southern Africa': 'Южная Африка', 'North Africa': 'Северная Африка',
    'Sub-Saharan Africa': 'Субсахарская Африка', 'New Guinea': 'Новая Гвинея',
    'New Caledonia': 'Новая Каледония', 'Papua New Guinea': 'Папуа — Новая Гвинея',
    'New Zealand': 'Новая Зеландия', 'Africa': 'Африка', 'Asia': 'Азия',
    'Europe': 'Европа', 'Australia': 'Австралия', 'Indonesia': 'Индонезия',
    'Philippines': 'Филиппины', 'India': 'Индия', 'Mexico': 'Мексика',
    'Brazil': 'Бразилия', 'Argentina': 'Аргентина', 'Colombia': 'Колумбия',
    'Peru': 'Перу', 'Bolivia': 'Боливия', 'Ecuador': 'Эквадор',
    'Venezuela': 'Венесуэла', 'Guyana': 'Гаяна', 'Suriname': 'Суринам',
    'Paraguay': 'Парагвай', 'Uruguay': 'Уругвай', 'Cuba': 'Куба',
    'Jamaica': 'Ямайка', 'Hispaniola': 'Гаити', 'Haiti': 'Гаити',
    'Puerto Rico': 'Пуэрто-Рико', 'Panama': 'Панама', 'Costa Rica': 'Коста-Рика',
    'Nicaragua': 'Никарагуа', 'Honduras': 'Гондурас', 'Guatemala': 'Гватемала',
    'Belize': 'Белиз', 'El Salvador': 'Сальвадор', 'Gabon': 'Габон',
    'Cameroon': 'Камерун', 'Ghana': 'Гана', 'Nigeria': 'Нигерия',
    'Kenya': 'Кения', 'Tanzania': 'Танзания', 'Uganda': 'Уганда',
    'Zambia': 'Замбия', 'Zimbabwe': 'Зимбабве', 'Angola': 'Ангола',
    'Mozambique': 'Мозамбик', 'Madagascar': 'Мадагаскар', 'Namibia': 'Намибия',
    'Botswana': 'Ботсвана', 'Congo': 'Конго', 'Guinea': 'Гвинея',
    'Liberia': 'Либерия', 'Sierra Leone': 'Сьерра-Леоне', 'Senegal': 'Сенегал',
    'Mali': 'Мали', 'Burkina Faso': 'Буркина-Фасо', 'Niger': 'Нигер',
    'Chad': 'Чад', 'Sudan': 'Судан', 'Ethiopia': 'Эфиопия', 'Somalia': 'Сомали',
    'Eritrea': 'Эритрея', 'Malawi': 'Малави', 'Rwanda': 'Руанда',
    'Burundi': 'Бурунди', 'Seychelles': 'Сейшелы', 'Comoros': 'Коморы',
    'Mauritius': 'Маврикий', 'Fiji': 'Фиджи', 'Tonga': 'Тонга',
    'Samoa': 'Самоа', 'Solomon Islands': 'Соломоновы острова', 'Vanuatu': 'Вануату',
    'Thailand': 'Таиланд', 'Malaysia': 'Малайзия', 'Singapore': 'Сингапур',
    'Cambodia': 'Камбоджа', 'Vietnam': 'Вьетнам', 'Laos': 'Лаос',
    'China': 'Китай', 'Japan': 'Япония', 'Korea': 'Корея', 'Taiwan': 'Тайвань',
    'Nepal': 'Непал', 'Bhutan': 'Бутан', 'Bangladesh': 'Бангладеш',
    'Sri Lanka': 'Шри-Ланка', 'Myanmar': 'Мьянма', 'Amazon': 'Амазонка',
    'Amazon Basin': 'бассейн Амазонки', 'Congo Basin': 'бассейн Конго',
    'Andes': 'Анды', 'Guiana Shield': 'Гвианский щит', 'Guianas': 'Гвиана',
    'Caribbean': 'Карибское море',
    'Australia and': 'Австралия и', 'Philippines and': 'Филипфины и',
    'Revillagigedo': 'Ревильяхигедо', 'Socorro': 'Сокорро',
    'Clipperton': 'Клиппертон', 'Mohéli': 'Моели', 'Réunion': 'Реюньон',
    'Rodrigues': 'Родригес',
    'Pascua': 'Пасхуа', 'Rapa': 'Рапа', 'Marquesas': 'Маркизские острова',
    'Austral': 'острова Австралии', 'Trobriand': 'Тробриандские острова',
    'Louisiade': 'Луизиадские острова', "D'Entrecasteaux": 'Д’Антрекасто',
    'Aros': 'Арос', 'Malaita': 'Малаита', 'Vanikoro': 'Ваникоро',
    'Kolombangara': 'Коломбангара', 'Santa Cruz': 'острова Санта-Крус',
}

DESC_WORDS = ('of', 'the', 'island', 'islands', 'and', 'in', 'to', 'from', 'near',
              'southern', 'northern', 'eastern', 'western', 'central', 'western',
              'part', 'coast', 'region', 'area', 'forest', 'forests', 'range',
              'basin', 'valley', 'coast', 'sea', 'ocean', 'bay', 'delta',
              'mts', 'national', 'park', 'reserve', 'islands')


def clean_en(text: str) -> str:
    text = (text or '').replace('&ndash;', '-').replace('&mdash;', '-')
    text = text.replace('&nbsp;', ' ').replace('&amp;', '&')
    text = re.sub(r'\s+', ' ', text).strip(' ,;-')
    return text


def base_key(label: str) -> str:
    return norm(label)


def compound(word: str) -> str:
    """«blue-crowned» -> «синехохлатый», «crowned» -> «хохлатый»."""
    if '-' in word:
        head, _, tail = word.partition('-')
        head = head.lower()
        tail = tail.lower()
        if head in COLOR_PREFIX and tail in FEATURE:
            return COLOR_PREFIX[head] + FEATURE[tail]
        if tail in FEATURE:
            return FEATURE[tail]
        if head in COLOR_ADJ:
            return COLOR_ADJ[head] + ' ' + FEATURE.get(tail, translit_word(tail))
    low = word.lower()
    if low in COLOR_ADJ:
        return COLOR_ADJ[low]
    if low in FEATURE:
        return FEATURE[low]
    return translit_word(low)


def translate_name(en_name: str) -> str:
    """Переводит английское название вида в русское."""
    text = re.sub(r'(?i)\band\b', ' и ', en_name)
    parts = [p for p in re.split(r'[\s\-–/,()]+', text) if p]
    out = []
    for raw in parts:
        low = raw.strip(".,'’«»").lower()
        if not low:
            continue
        if low in NOUN:
            out.append(NOUN[low])
        elif low in COLOR_ADJ or low in FEATURE:
            out.append(compound(low))
        elif '-' in raw:
            out.append(compound(raw))
        else:
            out.append(translit_word(low))
    if not out:
        return ''
    name = ' '.join(out)
    if not any(word in NOUN.values() for word in out):
        name += ' попугай'
    return capitalize(name)


SMALL_GENERA = {
    'agapornis', 'forpus', 'brotogeris', 'neophema', 'pyrrhura', 'pionopsitta',
    'psittaculirostris', 'glossopsitta', 'glossoptila', 'micropsitta',
    'xenopsitta', 'psittina', 'nanopsitta', 'opopsitta', 'brotogeris',
    'cyclopsitta', 'kakatoe', 'psephotellus', 'polytelis', 'cyanoramphus',
    'pygmy', 'novaehollandiae',
}

LARGE_GENERA = {
    'ara', 'cacatua', 'rhynchopsitta', 'conurus', 'psittacara', 'propyrrhura',
    'vini', 'guilielma', 'rhamphastos',
}

def range_ru(text: str):
    """Переводит ареал в русский: (именительный падеж, предложный падеж)."""
    text = (text or '').replace('[[', '').replace(']]', '')
    text = re.sub(r'\s+', ' ', text).strip()
    if not text:
        return '', ''
    for name in sorted(PLACES, key=len, reverse=True):
        if name.lower() in text.lower():
            return NOM_PLACES.get(name, PLACES[name]), PLACES[name]
    return '', ''


def group_for(entry: dict, info: dict) -> str:
    fix = GROUP_FIX.get(entry.get('en', ''))
    if fix:
        return fix
    length = info.get('length')
    if length:
        if length < 22:
            return 'small'
        if length <= 45:
            return 'medium'
        return 'large'
    name = entry.get('en', '').lower()
    genus = (entry.get('scientific', '') or '').split(' ')[0].strip('†*.,')
    if genus.lower() in LARGE_GENERA:
        return 'large'
    if genus.lower() in SMALL_GENERA:
        return 'small'
    if any(word in name for word in ('macaw', 'cockatoo', 'cacatua', 'kakapo', 'vulture')):
        return 'large'
    if any(word in name for word in ('parrotlet', 'lovebird', 'fig parrot',
                                     'hanging parrot', 'mousebird', 'pygmy')):
        return 'small'
    if any(word in name for word in ('conure', 'lorikeet', 'parakeet', 'amazon',
                                     'turaco', 'hawk', 'owl', 'roller')):
        return 'medium'
    return 'medium'


def main() -> int:
    path = DATA / 'parrots.json'
    data = json.loads(path.read_text(encoding='utf-8'))
    existing = data['breeds']

    pool = json.loads((DATA / 'en_parrot_species.json').read_text(encoding='utf-8'))
    infoboxes = json.loads((DATA / 'parrot_infobox.json').read_text(encoding='utf-8'))
    wd_lengths = {}
    wd_len_path = DATA / 'parrot_wd_lengths.json'
    if wd_len_path.exists():
        wd_lengths = json.loads(wd_len_path.read_text(encoding='utf-8'))
    wikidata = json.loads((DATA / 'parrot_wikidata.json').read_text(encoding='utf-8'))
    ru_map = json.loads((DATA / 'parrot_ru_map.json').read_text(encoding='utf-8'))
    articles = json.loads((DATA / 'parrot_articles.json').read_text(encoding='utf-8'))

    ru_by_en = {}
    for ru_title, en_title in ru_map.items():
        ru_by_en.setdefault(en_title, ru_title)

    existing_en = {norm(b['en']) for b in existing}
    existing_wiki = {norm(b['wiki']) for b in existing}
    existing_ru = {norm(b['ru']) for b in existing}
    existing_ids = {b['id'] for b in existing}
    used_desc = {b['desc'] for b in existing if b.get('desc')}

    added, skipped = 0, 0
    for entry in pool:
        en = clean_en(entry.get('en', ''))
        wiki = entry.get('wiki', '')
        if not en or en in DROP:
            skipped += 1
            continue
        alias = ALIASES.get(en, '')
        if alias and norm(alias) in existing_en:
            skipped += 1
            continue
        if norm(en) in existing_en or norm(wiki) in existing_wiki:
            skipped += 1
            continue
        if entry.get('iucn') == 'EX':
            skipped += 1
            continue

        wd = wikidata.get(wiki, {}) or {}
        ru_title = ru_by_en.get(wiki, '') or wd.get('ru_wiki', '')
        ru_text = articles.get(ru_title, '') if ru_title else ''
        if ru_text and 'попуга' not in ru_text.lower()[:400]:
            ru_text = ''
        if ru_title and (not ru_text or ru_title.lower().startswith(('список', 'list'))):
            ru_title = ''
            ru_text = ''

        ru_name = ''
        if en in RENAME:
            ru_name = RENAME[en]
        elif ru_title:
            ru_name = clean_title(ru_title, ('вид попугаев', 'попугаи'))
        elif wd.get('ru'):
            ru_name = capitalize(clean_ru(wd['ru']))
        if not ru_name or not has_cyrillic(ru_name):
            ru_name = translate_name(en)
        ru_name = ru_name.lstrip('| ').strip()
        ru_name = re.sub(r'\s+', ' ', ru_name).strip()
        if not ru_name or norm(ru_name) in existing_ru:
            skipped += 1
            continue
        existing_ru.add(norm(ru_name))

        info = infoboxes.get(wiki, {}) or {}
        if not info.get('length') and wd_lengths.get(wiki):
            info = dict(info)
            info['length'] = wd_lengths[wiki]
        group = group_for(entry, info)
        family_ru = FAMILY_RU.get(entry.get('family', ''), 'попугаев')
        habitat, habitat_in = range_ru(entry.get('range', ''))
        status = entry.get('iucn', '')
        length = info.get('length')

        desc = first_sentences(ru_text, 620)
        desc = re.sub(r'\([^)]*[A-Za-z][^)]*\)', '', desc)
        desc = re.sub(r"''[A-Z][a-z]+ [a-z]+''?", '', desc)
        desc = re.sub(r'\b[A-Z][a-z]{2,}\b', '', desc)
        desc = re.sub(r'\bsp{1,2}\.', '', desc)
        desc = re.sub(r'\(\s*\)', '', desc)
        desc = desc.lstrip('| ').strip()
        desc = re.sub(r'\s+([,.;:!?])', r'\1', desc)
        desc = re.sub(r'\s{2,}', ' ', desc).strip()
        if re.search(r'[A-Za-z]', desc):
            desc = ''
        if not desc:
            parts = [f'{ru_name} — представитель семейства {family_ru}.']
            if habitat_in:
                parts.append(f'Обитает в {habitat_in}.')
            if status in IUCN_PHRASE:
                parts.append(IUCN_PHRASE[status])
            if length:
                parts.append(f'Длина тела около {number_ru(length)} см.')
            desc = ' '.join(parts)
        desc = desc.rstrip('.…').rstrip() + '.'
        if len(desc) < 45:
            desc = desc.rstrip('.') + '. Характер оценивается по виду и условиям содержания.'
        if len(desc) > 700:
            desc = desc[:700].rsplit(' ', 1)[0].rstrip('.…') + '.'
        if desc in used_desc:
            suffix = f'Длина тела около {number_ru(length)} см.' if length else ''
            desc = desc.rstrip('.') + (f' ({suffix})' if suffix else '')
        used_desc.add(desc)

        history = second_paragraph(ru_text, 420)
        history = re.sub(r'\([^)]*[A-Za-z][^)]*\)', '', history)
        history = re.sub(r"''[A-Z][a-z]+ [a-z]+''?", '', history)
        history = re.sub(r'\b[A-Z][a-z]{2,}\b', '', history)
        history = re.sub(r'\(\s*\)', '', history)
        history = re.sub(r'\s+([,.;:!?])', r'\1', history)
        history = re.sub(r'\s{2,}', ' ', history).strip()
        if not history:
            year = ''
            m = re.search(r'(1[5-9]\d\d|20\d\d)', entry.get('scientific', ''))
            if m:
                year = m.group(1)
            if year:
                history = f'Вид был впервые описан в {year} году.'
            else:
                history = 'Вид впервые описан учёными в девятнадцатом веке.'
        if re.search(r'[A-Za-z]', history):
            year = ''
            m = re.search(r'(1[5-9]\d\d|20\d\d)', entry.get('scientific', ''))
            if m:
                year = m.group(1)
            history = (f'Вид был впервые описан в {year} году.' if year
                       else 'Вид впервые описан учёными в девятнадцатом веке.')
        history = history.rstrip('.…').rstrip() + '.'
        if len(history) > 520:
            history = history[:520].rsplit(' ', 1)[0].rstrip('.…') + '.'

        facts = []
        if status in IUCN_RU:
            facts.append(f'Статус МСОП: {IUCN_RU[status]}.')
        if habitat:
            facts.append(f'Ареал: {habitat}.')
        if length:
            facts.append(f'Длина тела: около {number_ru(length)} см.')

        breed_id = slugify(en)
        while breed_id in existing_ids:
            breed_id += '_x'
        existing_ids.add(breed_id)

        existing.append({
            'id': breed_id,
            'ru': ru_name,
            'en': en,
            'wiki': wiki or en,
            'origin': habitat,
            'group': group,
            'archetype': pick_archetype(GROUP_ARCHETYPES[group], en),
            'desc': desc,
            'history': history,
            'traits': traits_for(GROUP_TRAITS[group], en),
            'facts': facts,
        })
        existing_en.add(norm(en))
        existing_wiki.add(norm(wiki))
        added += 1

    data['breeds'] = existing
    data['subtitle'] = f"12 вопросов · {len(existing)} видов · четыре измерения личности"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')

    print(f'Добавлено: {added}, пропущено: {skipped}')
    print(f'Всего попугаев: {len(existing)}')
    groups = {}
    for b in existing:
        groups[b['group']] = groups.get(b['group'], 0) + 1
    for k, v in sorted(groups.items()):
        print(f'  {k}: {v}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())