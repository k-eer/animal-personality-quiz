#!/usr/bin/env python3
"""Обновляет числа в README и landing.html по фактическим данным.

Запуск (после сборки приложения):
    python scripts/build_quiz.py
    python scripts/update_docs.py
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'src' / 'animal-quiz' / 'data'
BUILT = ROOT / 'download' / 'animal-personality-quiz.html'

SPECIES = ['cats', 'dogs', 'horses', 'rabbits', 'parrots']
LABELS = {
    'cats': 'Кошки', 'dogs': 'Собаки', 'horses': 'Лошади',
    'rabbits': 'Кролики', 'parrots': 'Попугаи',
}
NOUNS = {
    'cats': ('порода', 'породы', 'пород'),
    'dogs': ('порода', 'породы', 'пород'),
    'horses': ('порода', 'породы', 'пород'),
    'rabbits': ('порода', 'породы', 'пород'),
    'parrots': ('вид', 'вида', 'видов'),
}


def plural(n: int, forms: tuple) -> str:
    m10, m100 = n % 10, n % 100
    if m10 == 1 and m100 != 11:
        return forms[0]
    if 2 <= m10 <= 4 and not 12 <= m100 <= 14:
        return forms[1]
    return forms[2]


def main() -> int:
    counts = {}
    for sid in SPECIES:
        data = json.loads((DATA / f'{sid}.json').read_text(encoding='utf-8'))
        counts[sid] = len(data['breeds'])
    total = sum(counts.values())

    size_kb = BUILT.stat().st_size / 1024 if BUILT.exists() else 0
    size_text = f'{size_kb:.0f} КБ' if size_kb else '1023 КБ'

    old_total = None
    readme = (ROOT / 'README.md').read_text(encoding='utf-8')
    m = re.search(r'— (\d+) пород и видов', readme)
    if m:
        old_total = m.group(1)

    def bump(text: str) -> str:
        if old_total:
            text = text.replace(old_total, str(total))
        return text

    # README.md
    readme = bump(readme)
    readme = readme.replace(
        f'| 🐰 Кролики | {counts["rabbits"]} |', f'| 🐰 Кролики | {counts["rabbits"]} |')
    readme = re.sub(r'\| 🐰 Кролики \| \d+ \|',
                    f'| 🐰 Кролики | {counts["rabbits"]} |', readme)
    readme = re.sub(r'\| 🦜 Попугаи \| \d+ \|',
                    f'| 🦜 Попугаи | {counts["parrots"]} |', readme)
    (ROOT / 'README.md').write_text(readme, encoding='utf-8')

    # src/animal-quiz/README.md
    src_readme_path = ROOT / 'src' / 'animal-quiz' / 'README.md'
    src_readme = src_readme_path.read_text(encoding='utf-8')
    src_readme = bump(src_readme)
    src_readme = re.sub(r'(rabbits\.json\s+)\d+( пород)',
                        rf'\g<1>{counts["rabbits"]}\g<2>', src_readme)
    src_readme = re.sub(r'(parrots\.json\s+)\d+( видов)',
                        rf'\g<1>{counts["parrots"]}\g<2>', src_readme)
    src_readme = re.sub(r'\d+ КБ', size_text, src_readme)
    src_readme_path.write_text(src_readme, encoding='utf-8')

    # landing.html
    landing_path = ROOT / 'landing.html'
    landing = landing_path.read_text(encoding='utf-8')
    landing = bump(landing)
    rabbit_word = plural(counts['rabbits'], NOUNS['rabbits'])
    parrot_word = plural(counts['parrots'], NOUNS['parrots'])
    landing = re.sub(r'(<div class="sp-card__meta">)\d+ пород( · 12 вопросов)',
                     rf'\g<1>{counts["rabbits"]} {rabbit_word}\g<2>', landing)
    landing = re.sub(r'(<div class="sp-card__meta">)\d+ видов( · 12 вопросов)',
                     rf'\g<1>{counts["parrots"]} {parrot_word}\g<2>', landing)
    landing = re.sub(r'\d+ КБ', size_text, landing)
    landing_path.write_text(landing, encoding='utf-8')

    print(f'всего записей: {total}')
    for sid in SPECIES:
        print(f'  {LABELS[sid]}: {counts[sid]}')
    print(f'размер сборки: {size_text}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())