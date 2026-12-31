# -*- coding: utf-8 -*-
"""Покрытие комбинаций шкал и дубликаты профилей.

Профиль — точка в 6-мерном кубе шкал. Достижимые профили образуют
многогранник (нормированная сумма по вопросам). Чтобы порода могла
стать результатом, её ячейка Вороного должна пересекаться с этим
многогранником.

Проверяем:
1) для каждой пары шкал — достижим ли их совместный максимум и минимум;
2) есть ли породы с полностью совпадающими векторами (они недостижимы
   всегда: одна из пары перебьёт другую).
"""
import json
import pathlib
from itertools import combinations

import numpy as np
from scipy.optimize import linprog

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'src' / 'animal-quiz' / 'data'
SPECIES = ['cats', 'dogs', 'horses', 'rabbits', 'parrots']


def load(sp):
    return json.loads((DATA / f'{sp}.json').read_text(encoding='utf-8'))


def build(d):
    keys = d['traitKeys']
    dim = len(keys)
    mats = []
    for q in d['questions']:
        mats.append(np.array([[o['d'].get(k, 0) for k in keys] for o in q['options']], dtype=float))
    lo = np.zeros(dim)
    hi = np.zeros(dim)
    for j in range(len(d['questions'])):
        for kk in range(dim):
            vals = mats[j][:, kk]
            lo[kk] += vals.min()
            hi[kk] += vals.max()
    return mats, lo, hi, dim


def joint_extreme(mats, dim, i, j, want_max):
    """Максимум (или минимум) суммы по двум осям при нормировке в 0..100."""
    n = len(mats)
    offs = []
    nv = 0
    for m in mats:
        offs.append(nv)
        nv += len(m)
    # переменные: веса вариантов (n) + целевая величина t (1)
    c = np.zeros(nv + 1)
    for jj, m in enumerate(mats):
        for r in range(len(m)):
            c[offs[jj] + r] = m[r][i] + m[r][j]
    c[nv] = -1.0 if want_max else 1.0
    A_eq = np.zeros((n, nv + 1))
    for jj, m in enumerate(mats):
        A_eq[jj, offs[jj]:offs[jj] + len(m)] = 1.0
    b_eq = np.ones(n)
    # нормировка: каждая ось = 100*(s - lo)/(hi - lo); для совместного экстремума
    # считаем s_i/s_j через линейные ограничения на нормированные значения
    lo = np.zeros(dim)
    hi = np.zeros(dim)
    for jj, m in enumerate(mats):
        for kk in range(dim):
            vals = m[:, kk]
            lo[kk] += vals.min()
            hi[kk] += vals.max()
    A_ub = []
    b_ub = []
    for kk in range(dim):
        if hi[kk] == lo[kk]:
            continue
        row = np.zeros(nv + 1)
        for jj, m in enumerate(mats):
            for r in range(len(m)):
                row[offs[jj] + r] = m[r][kk] / (hi[kk] - lo[kk])
        A_ub.append(row)
        b_ub.append(100.0 * (-lo[kk]) / (hi[kk] - lo[kk]))
    bounds = [(0, None)] * nv + [(None, None)]
    res = linprog(c, A_ub=np.array(A_ub) if A_ub else None,
                  b_ub=np.array(b_ub) if b_ub else None,
                  A_eq=A_eq, b_eq=b_eq, bounds=bounds, method='highs')
    if res.status != 0:
        return None
    return res.x[nv]


def main():
    for sp in SPECIES:
        d = load(sp)
        keys = d['traitKeys']
        mats, lo, hi, dim = build(d)
        # дубликаты векторов
        seen = {}
        dups = []
        for b in d['breeds']:
            t = tuple(b['traits'])
            if t in seen:
                dups.append((seen[t], b['ru']))
            else:
                seen[t] = b['ru']
        # покрытие пар
        bad = []
        for i, j in combinations(range(dim), 2):
            mx = joint_extreme(mats, dim, i, j, True)
            mn = joint_extreme(mats, dim, i, j, False)
            if mx is None or mn is None:
                bad.append(f'{keys[i]}+{keys[j]}: недостижимо')
                continue
            if mx < 99.0:
                bad.append(f'{keys[i]}+{keys[j]}: совместный максимум только {mx:.0f} из 100')
            if mn > 1.0:
                bad.append(f'{keys[i]}+{keys[j]}: совместный минимум только {mn:.0f} из 0')
        print(f'== {sp}: {len(d["questions"])} вопросов, {len(d["breeds"])} пород')
        print(f'   дубликатов профилей: {len(dups)}')
        for a, b in dups[:6]:
            print(f'     «{a}» и «{b}» — одинаковый профиль')
        print(f'   непокрытых пар шкал: {len(bad)}')
        for x in bad:
            print('     ', x)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
