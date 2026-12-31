# -*- coding: utf-8 -*-
"""Сверка профилей пород с опубликованными данными.

Источник истины — scripts/literature_refs.py: только то, что реально
прочитано в открытых статьях (Fe-BARQ Table 7; Duffy et al. 2008
Tables 3-4; Mikkola et al. 2021; Kristiansen 2011; Sackman & Houpt 2019;
Dobos et al. 2023; Grant et al. 2024; Coutant et al. 2018).

Проверяется ровно то, что следует из источника:
  * числовой источник — полный порядок пород (равные значения порядка
    не задают);
  * групповой источник — только «выше группы», внутри группы порядок
    источником не задан.

Запуск:
    python scripts/validate_against_literature.py
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from literature_refs import build_entries, resolve  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'src' / 'animal-quiz' / 'data'
SPECIES = ['cats', 'dogs', 'horses', 'rabbits', 'parrots']


def main():
    issues = []
    checked = 0
    pairs_total = 0
    report = []
    for sp in SPECIES:
        d = json.loads((DATA / (sp + '.json')).read_text(encoding='utf-8'))
        keys = d['traitKeys']
        for entry in build_entries(sp, d['breeds'], keys):
            ti = keys.index(entry['trait'])
            if entry['missing']:
                issues.append(f"{sp}/{entry['trait']}: не найдены в данных: "
                              f"{', '.join(entry['missing'])} — часть проверки пропущена")
            if len(entry['pairs']) < 1:
                continue
            checked += 1
            pairs_total += len(entry['pairs'])
            by_ru = {b['ru']: b['traits'][ti] for b in d['breeds']}
            bad = []
            for a, b2 in entry['pairs']:
                va, vb = by_ru.get(a), by_ru.get(b2)
                if va is None or vb is None:
                    continue
                if va <= vb:
                    bad.append(f'{a} ({va}) должно быть выше {b2} ({vb})')
            status = 'ok' if not bad else 'РАСХОЖДЕНИЕ'
            report.append({
                'species': sp, 'trait': entry['trait'], 'label': entry['label'],
                'mode': entry['mode'], 'pairs': len(entry['pairs']),
                'violations': len(bad),
            })
            print(f"{sp}/{entry['trait']}: {len(entry['pairs'])} пар, "
                  f"нарушений {len(bad)} — {status}")
            for b in bad:
                issues.append(f"{sp} / {entry['trait']}: {b} — по публикации должно быть иначе")

    print(f'\nПроверено шкал: {checked} | пар: {pairs_total} | всего проблем: {len(issues)}')
    for i in issues:
        print('  -', i)
    (ROOT / 'scripts' / '_literature_check.json').write_text(
        json.dumps({'rankings': report, 'issues': issues}, ensure_ascii=False, indent=1),
        encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
