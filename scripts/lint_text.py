# -*- coding: utf-8 -*-
"""Линтер текста проекта: типографика, русские согласования, целостность данных.

Запуск:
    python3 scripts/lint_text.py            # список замечаний
    python3 scripts/lint_text.py --json     # машинный формат
"""
import json
import pathlib
import re
import sys
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'src/animal-quiz/data'
SPECIES_FILES = ['cats.json', 'dogs.json', 'horses.json', 'rabbits.json', 'parrots.json']

issues = []


def add(where, kind, message, snippet=''):
    issues.append({'where': where, 'kind': kind, 'message': message, 'snippet': snippet[:160]})


def pick_form(one, few, many, n):
    m10, m100 = n % 10, n % 100
    if m10 == 1 and m100 != 11:
        return one
    if 2 <= m10 <= 4 and not (12 <= m100 <= 14):
        return few
    return many


NOUNS = {
    'порода': ('порода', 'породы', 'пород'),
    'вид': ('вид', 'вида', 'видов'),
    'вопрос': ('вопрос', 'вопроса', 'вопросов'),
    'тест': ('тест', 'теста', 'тестов'),
    'лошадь': ('лошадь', 'лошади', 'лошадей'),
    'кролик': ('кролик', 'кролика', 'кроликов'),
    'попугай': ('попугай', 'попугая', 'попугаев'),
    'кошка': ('кошка', 'кошки', 'кошек'),
    'собака': ('собака', 'собаки', 'собак'),
    'шкала': ('шкала', 'шкалы', 'школ'),
    'портрет': ('портрет', 'портрета', 'портретов'),
    'вариант': ('вариант', 'варианта', 'вариантов'),
    'запись': ('запись', 'записи', 'записей'),
}
NOUN_FORMS = {}
for base, forms in NOUNS.items():
    NOUN_FORMS[base] = forms

# родительный падеж стран: после "из" требуется именно он
GENITIVE = {
    'Австралия': 'Австралии', 'Австрия': 'Австрии', 'Азия': 'Азии', 'Англия': 'Англии',
    'Аравийский полуостров': 'Аравийского полуострова', 'Аргентина': 'Аргентины',
    'Афганистан': 'Афганистана', 'Африка': 'Африки', 'Бельгия': 'Бельгии',
    'Ближний Восток': 'Ближнего Востока', 'Бразилия': 'Бразилии',
    'Великобритания': 'Великобритании', 'Венгрия': 'Венгрии', 'Германия': 'Германии',
    'Дания': 'Дании', 'Европа': 'Европы', 'Египет': 'Египта', 'Израиль': 'Израиля',
    'Индия': 'Индии', 'Индонезия': 'Индонезии', 'Иран': 'Ирана', 'Ирландия': 'Ирландии',
    'Исландия': 'Исландии', 'Испания': 'Испании', 'Италия': 'Италии', 'Канада': 'Канады',
    'Кения': 'Кении', 'Кипр': 'Кипра', 'Китай': 'Китая', 'Куба': 'Кубы',
    'Кыргызстан': 'Кыргызстана', 'Литва': 'Литвы', 'Мадагаскар': 'Мадагаскара',
    'Мали': 'Мали', 'Мальта': 'Мальты', 'Марокко': 'Марокко', 'Мексика': 'Мексики',
    'Мьянма': 'Мьянмы', 'Нидерланды': 'Нидерландов', 'Новая Зеландия': 'Новой Зеландии',
    'Норвегия': 'Норвегии', 'Остров Мэн': 'Острова Мэн', 'Перу': 'Перу', 'Польша': 'Польши',
    'Португалия': 'Португалии', 'Пуэрто-Рико': 'Пуэрто-Рико', 'Россия': 'России',
    'Румыния': 'Румынии', 'Сербия': 'Сербии', 'Сингапур': 'Сингапура',
    'Словакия': 'Словакии', 'Словения': 'Словении',
    'Соединённые Штаты Америки': 'Соединённых Штатов Америки',
    'Средиземноморье': 'Средиземноморья', 'США': 'США', 'Таиланд': 'Таиланда',
    'Тибет': 'Тибета', 'Туркменистан': 'Туркменистана', 'Турция': 'Турции',
    'Украина': 'Украины', 'Уэльс': 'Уэльса', 'Финляндия': 'Финляндии',
    'Франция': 'Франции', 'Хорватия': 'Хорватии', 'Центральная Америка': 'Центральной Америки',
    'Черногория': 'Черногории', 'Чехия': 'Чехии', 'Швейцария': 'Швейцарии',
    'Швеция': 'Швеции', 'Шетландские острова': 'Шетландских островов',
    'Шотландия': 'Шотландии', 'Эстония': 'Эстонии', 'Эфиопия': 'Эфиопии',
    'Южная Америка': 'Южной Америки', 'Южная Африка': 'Южной Африки',
    'Южно-Африканская Республика': 'Южно-Африканской Республики', 'Япония': 'Японии',
    'Китайская Республика (Тайвань)': 'Китайской Республики (Тайвань)',
    'Западная и Центральная Африка': 'Западной и Центральной Африки',
    'Колумбия': 'Колумбии', 'Сибирь': 'Сибири', 'Болгария': 'Болгарии',
    'Алжир': 'Алжира', 'Танзания': 'Танзании', 'Чили': 'Чили', 'Греция': 'Греции',
    'Непал': 'Непала', 'Боливия': 'Боливии', 'Перу': 'Перу', 'Индонезия': 'Индонезии',
}

ALLOWED_LATIN = {
    'portrait', 'wikipedia', 'barq', 'feline', 'five', 'fci', 'hpq', 'morp', 'carn',
    'kennel', 'akc', 'ruff', 'whippet', 'greyhound', 'terrier', 'spaniel', 'hound',
    'schnauzer', 'pinscher', 'setter', 'retriever', 'pointer', 'shepherd', 'collie',
    'mastiff', 'bulldog', 'poodle', 'dachshund', 'dalmatian', 'husky', 'malamute',
    'chihuahua', 'pomeranian', 'pug', 'boxer', 'beagle', 'basset', 'weimaraner',
    'rottweiler', 'doberman', 'akita', 'shiba', 'samoyed', 'corgi', 'poodle',
}


def check_text(where, text, kinds=None):
    if not isinstance(text, str) or not text.strip():
        return
    kinds = kinds or {'space', 'dash', 'quotes', 'mixed', 'dup', 'typo', 'placeholder', 'punct'}

    if 'space' in kinds:
        if '  ' in text:
            add(where, 'space', 'двойной пробел', text)
        if re.search(r'[ \t]+$', text):
            add(where, 'space', 'пробелы в конце строки', text)
        if re.search(r'\s+[,.;:!?]', text):
            add(where, 'space', 'пробел перед знаком препинания', text)
        if re.search(r'[,.;:!?][А-Яа-яёЁ]', text):
            add(where, 'space', 'нет пробела после знака препинания', text)

    if 'dash' in kinds and re.search(r'\b\d{2,}\s?--\s?', text):
        add(where, 'dash', 'двойное тире вместо em-dash', text)

    if 'quotes' in kinds and re.search(r'"[^"]{1,80}"', text):
        add(where, 'quotes', 'прямые кавычки вместо «ёлочек»', text)

    if 'mixed' in kinds and re.search(r'[а-яёА-ЯЁ][a-zA-Z]|[a-zA-Z][а-яёА-ЯЁ]', text):
        add(where, 'mixed', 'смешение кириллицы и латиницы в слове', text)

    if 'dup' in kinds:
        for m in re.finditer(r'\b(\w+)\s+\1\b', text, re.IGNORECASE):
            # латинские биномиалы (Lynx lynx, Felis catus) — не опечатка
            if not re.search(r'[\u0400-\u04ff]', m.group(0)):
                continue
            add(where, 'dup', 'повтор слова: ' + m.group(0), text)
        for m in re.finditer(r'([а-яё])', text, re.IGNORECASE):
            if m.group(1) not in 'аеиоуыэюя':
                add(where, 'dup', 'тройная буква: ' + m.group(0), text)

    if 'typo' in kinds and re.search(r'зоопарковск|расчитыва|предстовля|коом|\bи т\.д\.', text):
        add(where, 'typo', 'подозрительное слово', text)

    if 'placeholder' in kinds and re.search(r'\b(TODO|TBD|FIXME|lorem|ipsum|xxx)\b', text, re.I):
        add(where, 'placeholder', 'заглушка/недописанный текст', text)

    if 'punct' in kinds:
        if re.search(r'(?<!\.)\.\.(?!\.)', text):
            add(where, 'punct', 'две точки подряд', text)
        if re.search(r'[,;:]\s*[,;:]', text):
            add(where, 'punct', 'двойной знак препинания', text)


def check_numbers(where, text):
    for m in re.finditer(r'(\d+)\s+([а-яё]{3,})', text):
        num, word = int(m.group(1)), m.group(2).lower()
        for base, forms in NOUN_FORMS.items():
            if word in forms:
                want = pick_form(*forms, num)
                if word != want:
                    add(where, 'agree', f'число {num}: "{word}" -> "{want}"', text)
                break


def check_fragment(where, text):
    check_text(where, text)
    check_numbers(where, text)


def check_genitive(where, text):
    """После "из" страна должна стоять в родительном падеже."""
    for name, gen in GENITIVE.items():
        if gen == name:
            continue
        for m in re.finditer(' из ' + re.escape(name) + '(?![а-яё])', text):
            add(where, 'case', f'после «из» нужен родительный падеж: «{gen}» (сейчас «{name}»)', text)
        # составные «X / Y»
        for m in re.finditer(' из ' + re.escape(name) + ' / ', text):
            add(where, 'case', f'составное происхождение: «{gen} / …»', text)


def lint_species(fname):
    path = DATA / fname
    data = json.loads(path.read_text(encoding='utf-8'))
    seen_desc = {}

    for i, q in enumerate(data.get('questions', [])):
        w = f'{fname}: вопрос {i + 1}'
        check_fragment(w, q.get('text', ''))
        opts = q.get('options', [])
        if not (3 <= len(opts) <= 5):
            add(w, 'structure', f'необычное число вариантов: {len(opts)}', str(opts)[:120])
        for j, o in enumerate(opts):
            ow = f'{fname}: вопрос {i + 1}, вариант {j + 1}'
            check_fragment(ow, o.get('text', ''))
            if not o.get('d'):
                add(ow, 'structure', 'нет дельт', str(o)[:120])

    for b in data.get('breeds', []):
        w = f'{fname}: {b.get("ru", b.get("id"))}'
        for field in ('ru', 'en', 'origin', 'archetype', 'desc', 'history'):
            val = b.get(field)
            if not val:
                continue
            if field == 'en':
                # английское название: проверяем только пробелы, повтор слова там норма
                check_text(w, val, kinds={'space'})
            else:
                check_fragment(w, val)
                if field in ('desc', 'history'):
                    check_genitive(w, val)
        desc = (b.get('desc') or '').strip()
        if desc:
            if not desc.endswith(('.', '!', '»', ')')):
                add(w, 'punct', 'описание не заканчивается точкой', desc)
            if desc[0].islower():
                add(w, 'case', 'описание начинается со строчной буквы', desc)
            if len(desc) < 40:
                add(w, 'length', 'описание слишком короткое', desc)
        # У собак описания шаблонные (генерируются по FCI-группам), поэтому
        # повторы там — норма. У остальных видов описание индивидуально,
        # и одинаковый текст у двух пород — ошибка.
        key = desc.lower()
        if key and fname != 'dogs.json':
            if key in seen_desc:
                add(w, 'dup', f'тот же текст у другой породы: {seen_desc[key]}', desc)
            seen_desc[key] = b.get('ru', b.get('id'))
        arch = (b.get('archetype') or '').strip()
        if arch and len(arch.split()) > 6:
            add(w, 'length', 'архетип слишком длинный', arch)


def lint_markdown(path):
    text = path.read_text(encoding='utf-8')
    in_code = False
    prev_cols = 0
    for i, line in enumerate(text.split(chr(10)), 1):
        w = f'{path.name}:{i}'
        if line.strip().startswith('```'):
            in_code = not in_code
            continue
        if in_code:
            continue
        if '](' not in line and not line.strip().startswith(('<', '!', '|', '-', '*', '#')):
            check_text(w, line)
        if line.strip().startswith('|') and line.count('|') > 2:
            cols = line.count('|') - 1
            if prev_cols and cols != prev_cols:
                add(w, 'table', f'колонок: {cols}, в шапке {prev_cols}', line)
            prev_cols = cols
        elif not line.strip().startswith('|'):
            prev_cols = 0
    for i, line in enumerate(text.split(chr(10)), 1):
        if line.strip().startswith('```'):
            continue
        if line.count('`') % 2 == 1:
            add(f'{path.name}:{i}', 'md', 'нечётное число backtick', line)
    for m in re.finditer(r'!\[([^\]]*)\]\(([^)]+)\)', text):
        if m.group(2).startswith('http'):
            continue
        if not (ROOT / m.group(2)).exists():
            add(path.name, 'link', 'битая картинка: ' + m.group(2), m.group(0))
    for m in re.finditer(r'(?<!!)\[([^\]]+)\]\(([^)]+)\)', text):
        url = m.group(2)
        if url.startswith('http'):
            continue
        if not (ROOT / url.split('#')[0]).exists():
            add(path.name, 'link', 'битая ссылка: ' + url, m.group(0))
    # якоря оглавления
    headings = {}
    for line in text.split(chr(10)):
        m = re.match(r'#{1,6}\s+(.*)', line)
        if m:
            slug = re.sub(r'[^\w\s-]', '', m.group(1).strip().lower()).replace(' ', '-')
            headings[slug] = m.group(1)
    for m in re.finditer(r'\]\(#([^)]+)\)', text):
        if m.group(1) not in headings:
            add(path.name, 'toc', 'якорь без заголовка: #' + m.group(1), m.group(0))


def lint_html(path):
    text = path.read_text(encoding='utf-8')
    stripped = re.sub(r'<script.*?</script>', '<script></script>', text, flags=re.S)
    stripped = re.sub(r'<style.*?</style>', '<style></style>', stripped, flags=re.S)
    for m in re.finditer(r'>([^<>{}]{2,140})<', stripped):
        s = m.group(1).strip()
        if s:
            check_fragment(f'{path.name}: текст', s)


def lint_js(path):
    text = path.read_text(encoding='utf-8')
    for i, line in enumerate(text.split(chr(10)), 1):
        s = line.strip()
        if s.startswith('//'):
            check_text(f'{path.name}:{i}', s[2:].strip(), kinds={'space', 'dup', 'typo'})


for f in SPECIES_FILES:
    lint_species(f)
lint_markdown(ROOT / 'README.md')
lint_markdown(ROOT / 'src/animal-quiz/README.md')
lint_html(ROOT / 'src/animal-quiz/template.html')
lint_js(ROOT / 'src/animal-quiz/engine.js')

if '--json' in sys.argv:
    print(json.dumps(issues, ensure_ascii=False, indent=1))
else:
    c = Counter(i['kind'] for i in issues)
    print('Замечаний:', len(issues))
    for k, v in c.most_common():
        print(f'  {k}: {v}')
    print()
    for i in issues:
        print(f"[{i['kind']}] {i['where']}: {i['message']}")
        if i['snippet']:
            print('     ', i['snippet'])
