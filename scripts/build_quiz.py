#!/usr/bin/env python3
"""Собирает один самодостаточный HTML из модульных исходников.

Исходники:
  src/animal-quiz/template.html  — разметка и стили
  src/animal-quiz/engine.js      — универсальный движок теста
  src/animal-quiz/data/*.json    — данные по видам (вопросы, породы, источники)

Результат:
  download/animal-personality-quiz.html — один файл, открывается с диска и с любого хостинга.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'src' / 'animal-quiz'
OUT = ROOT / 'download' / 'animal-personality-quiz.html'

ORDER = ['cats', 'dogs', 'horses', 'rabbits', 'parrots']


def plural(n: int, one: str, few: str, many: str) -> str:
    m10, m100 = n % 10, n % 100
    if m10 == 1 and m100 != 11:
        return one
    if 2 <= m10 <= 4 and not 12 <= m100 <= 14:
        return few
    return many


def total_label(total: int) -> str:
    if total >= 100:
        return f'{total} пород и видов'
    return (f'{total} {plural(total, "порода", "породы", "пород")} и '
            f'{plural(total, "вид", "вида", "видов")}')


def main() -> int:
    data = {}
    for sid in ORDER:
        path = SRC / 'data' / f'{sid}.json'
        data[sid] = json.loads(path.read_text(encoding='utf-8'))

    # Статические ссылки на фото, собранные заранее (см. resolve_photos.py /
    # fetch_photos_search.py). Для кошек они уже лежат в данных.
    photo_path = SRC / 'data' / 'photo_urls.json'
    if photo_path.exists():
        photos = json.loads(photo_path.read_text(encoding='utf-8'))
        for sid in ORDER:
            if sid != 'cats' and photos.get(sid):
                data[sid]['photoUrls'] = photos[sid]

    species_js = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    engine_js = (SRC / 'engine.js').read_text(encoding='utf-8')
    template = (SRC / 'template.html').read_text(encoding='utf-8')

    if '__SPECIES_DATA__' not in template or '__ENGINE__' not in template:
        print('В шаблоне нет placeholders', file=sys.stderr)
        return 1

    total = sum(len(d['breeds']) for d in data.values())
    html = (template.replace('__SPECIES_DATA__', species_js)
                    .replace('__ENGINE__', engine_js)
                    .replace('__TOTAL_BREEDS__', total_label(total)))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding='utf-8')

    print(f'Собрано: {OUT} ({OUT.stat().st_size / 1024:.0f} КБ)')
    print(f'Видов: {len(data)}, пород: {total}')
    for sid in ORDER:
        d = data[sid]
        print(f"  {d['nav']:<10} {len(d['breeds']):>3} записей · {len(d['questions'])} вопросов")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
