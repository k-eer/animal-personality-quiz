# -*- coding: utf-8 -*-
"""Честная проверка достижимости породы (все конкуренты).

Условие «порода b — результат»: существует достижимый профиль x,
для которого ||x-b|| < ||x-c|| для ВСЕХ остальных пород c.

    ||x-b||^2 < ||x-c||^2  <=>  2 x.(c-b) < |c|^2 - |b|^2

Профиль достижим, если x = const + sum_j sum_r lam_jr * coef * m_jr,
где lam_jr >= 0 и sum_r lam_jr = 1 по каждому вопросу. Задача линейная:
максимизируем запас m.

    2 x.(c-b) + m <= |c|^2 - |b|^2   для всех c != b

Две причины недостижимости:
  1) порода НЕ вершина выпуклой оболочки остальных (внутренняя точка
     никогда не бывает ближайшей);
  2) порода — вершина, но её ячейка Вороного не пересекает достижимую
     область (мало вопросов или плохо распределены дельты).

Запуск: python scripts/check_reach.py [виды...]
"""
import json
import pathlib
import sys

import numpy as np
from scipy.optimize import linprog

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'src' / 'animal-quiz' / 'data'
SPECIES = ['cats', 'dogs', 'horses', 'rabbits', 'parrots']


def load(sp):
    return json.loads((DATA / (sp + '.json')).read_text(encoding='utf-8'))


def build(d):
    keys = d['traitKeys']
    dim = len(keys)
    mats = []
    for q in d['questions']:
        mats.append(np.array([[o['d'].get(k, 0) for k in keys] for o in q['options']], dtype=float))
    lo = np.zeros(dim)
    hi = np.zeros(dim)
    for m in mats:
        lo += m.min(axis=0)
        hi += m.max(axis=0)
    return mats, lo, hi, dim


def is_vertex(b, others):
    A = np.array([b - c for c in others], dtype=float)
    res = linprog(np.zeros(len(b)), A_ub=-A, b_ub=-np.ones(len(A)),
                  bounds=[(None, None)] * len(b), method='highs')
    return res.status == 0


def margin(b, B, mats, lo, hi):
    """Максимальный запас b над всеми конкурентами (m > 0 -> достижима)."""
    offs = []
    nv = 0
    for m in mats:
        offs.append(nv)
        nv += len(m)
    mcol = nv
    nv += 1
    coef = 100.0 / (hi - lo)
    const_x = -100.0 * lo / (hi - lo)
    A_eq = np.zeros((len(mats), nv))
    b_eq = np.ones(len(mats))
    for j, m in enumerate(mats):
        A_eq[j, offs[j]:offs[j] + len(m)] = 1.0
    A_ub = []
    b_ub = []
    for c in B:
        if np.array_equal(c, b):
            continue
        row = np.zeros(nv)
        for j, m in enumerate(mats):
            for r in range(len(m)):
                row[offs[j] + r] = 2.0 * float((coef * m[r]) @ (c - b))
        row[mcol] = 1.0
        A_ub.append(row)
        b_ub.append(float(c @ c - b @ b) - 2.0 * float(const_x @ (c - b)))
    c_obj = np.zeros(nv)
    c_obj[mcol] = -1.0
    res = linprog(c_obj, A_ub=np.array(A_ub), b_ub=np.array(b_ub), A_eq=A_eq, b_eq=b_eq,
                  bounds=[(0, None)] * (nv - 1) + [(None, None)], method='highs')
    if res.status != 0:
        return None
    return float(res.x[mcol])


def main():
    want = sys.argv[1:] or SPECIES
    report = {}
    for sp in want:
        d = load(sp)
        mats, lo, hi, dim = build(d)
        breeds = d['breeds']
        B = np.array([b['traits'] for b in breeds], dtype=float)
        n = len(breeds)
        interior = 0
        unreachable = []
        for i in range(n):
            others = np.delete(B, i, axis=0)
            if not is_vertex(B[i], others):
                interior += 1
                continue
            mg = margin(B[i], B, mats, lo, hi)
            if mg is None or mg <= 0:
                unreachable.append((breeds[i]['ru'], mg))
        reach = n - interior - len(unreachable)
        print('== ' + sp + ': ' + str(n) + ' пород, ' + str(len(mats)) + ' вопросов')
        print('   достижимо: ' + str(reach) + ' (' + str(round(100.0 * reach / n, 1)) + ' %)')
        print('   внутренних (не могут быть ближайшими): ' + str(interior) +
              '; вершин вне достижимой области: ' + str(len(unreachable)))
        for ru, mg in unreachable[:6]:
            print('     ' + ru + ' (m=' + (str(round(mg, 1)) if mg is not None else 'н/д') + ')')
        report[sp] = {'breeds': n, 'reachable': reach,
                      'interior': interior, 'outside': len(unreachable)}
    (ROOT / 'scripts' / '_reach_report.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
