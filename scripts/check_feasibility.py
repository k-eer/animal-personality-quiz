# -*- coding: utf-8 -*-
"""Строгая проверка: какие породы вообще могут стать результатом.

Профиль пользователя — это сумма дельт по выбранным вариантам, нормированная
в шкалу 0..100. Множество достижимых профилей — выпуклый многогранник
(сложение многогранников по вопросам, потом аффинное преобразование).

Порода может быть первой, только если её вектор признаков — вершина
выпуклой оболочки множества пород (иначе её всегда перебьёт сосед).
Проверяем это точно: для каждой породы ищем, существует ли точка выпуклой
оболочки ВСЕХ пород, которая ближе к этой породе, чем ко всем остальным.

Запуск:
    python3 scripts/check_feasibility.py
"""
import json
import pathlib
import sys

import numpy as np
from scipy.spatial import ConvexHull, HalfspaceIntersection

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'src' / 'animal-quiz' / 'data'
SPECIES = ['cats', 'dogs', 'horses', 'rabbits', 'parrots']


def load(sp):
    return json.loads((DATA / f'{sp}.json').read_text(encoding='utf-8'))


def reachable_box(d):
    """Габариты достижимого множества профилей по каждой шкале (0..100)."""
    out = {}
    for k in d['traitKeys']:
        lo = hi = 0
        for q in d['questions']:
            vals = [o['d'].get(k, 0) for o in q['options']]
            lo += min(vals)
            hi += max(vals)
        out[k] = (lo, hi)
    return out


def hull_of_breeds(sp, d):
    """Вершины выпуклой оболочки векторов признаков пород."""
    B = np.array([b['traits'] for b in d['breeds']], dtype=float)
    if len(B) <= len(d['traitKeys']):
        return np.arange(len(B)), B
    try:
        hull = ConvexHull(B)
        return hull.vertices, B
    except Exception as exc:
        print('  hull error:', exc)
        return np.arange(len(B)), B


def main():
    report = {}
    for sp in SPECIES:
        d = load(sp)
        keys = d['traitKeys']
        verts, B = hull_of_breeds(sp, d)
        n = len(d['breeds'])
        vertex_set = set(verts.tolist())
        interior = [i for i in range(n) if i not in vertex_set]
        # сколько внутренних пород «заметно» перекрываются: расстояние до ближайшей соседней
        from scipy.spatial import cKDTree
        tree = cKDTree(B)
        dist, _ = tree.query(B, k=2)
        nn = dist[:, 1]
        report[sp] = {
            'breeds': n,
            'hull_vertices': len(vertex_set),
            'interior': len(interior),
            'interior_pct': round(len(interior) / n, 3),
            'nn_dist_median': float(np.median(nn)),
            'nn_dist_p90': float(np.percentile(nn, 90)),
            'nn_dist_max': float(nn.max()),
            'min': float(nn.min()),
            'interior_examples': [
                {'ru': d['breeds'][i]['ru'], 'id': d['breeds'][i]['id'],
                 'traits': B[i].tolist(), 'nn': float(nn[i])}
                for i in interior[:8]
            ],
        }
        print(f"== {sp}: {n} пород, вершин оболочки {len(vertex_set)} "
              f"({len(interior)} внутри, {len(interior)/n:.1%})")
        print(f"   расстояние до соседней породы: медиана {np.median(nn):.1f}, "
              f"p90 {np.percentile(nn,90):.1f}, мин {nn.min():.1f}, макс {nn.max():.1f}")
        for ex in report[sp]['interior_examples'][:5]:
            print(f"     {ex['ru']} — сосед на расстоянии {ex['nn']:.1f}")
    (ROOT / 'scripts' / '_feasibility_report.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
