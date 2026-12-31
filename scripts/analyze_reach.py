# -*- coding: utf-8 -*-
"""Точный критерий достижимости породы.

Профиль пользователя = нормированная сумма дельт выбранных вариантов.
Аффинная нормировка по достижимому диапазону шкалы:
    x_k = 100 * (s_k - lo_k) / (hi_k - lo_k),  где lo/hi — суммы
    минимумов/максимумов по вопросам.

Достижимая область P = { x(λ) } — сумма выпуклых оболочек вариантов
по вопросам (веса λ >= 0, сумма по вопросу = 1).

Ключевой факт: порода достижима тогда и только тогда, когда её вектор
лежит в P (тогда x = b даёт расстояние 0 и она строго ближе всех).
Если b вне P — ни один набор ответов её не выберет.

Проверка: LP-разрешимость системы
    Σ_j Σ_r λ_jr d_jr,k = b_k   для всех k
    Σ_r λ_jr = 1 для каждого вопроса, λ >= 0.

Запуск: python scripts/analyze_reach.py [виды...]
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


def reach(b, mats, lo, hi):
    """Достижима ли точка b: возвращает (True/False, доля невязки)."""
    dim = len(b)
    offs = []
    nv = 0
    for m in mats:
        offs.append(nv)
        nv += len(m)
    # переменные: λ (>=0) и t (максимальная нарушенная ось)
    tcol = nv
    nv += 1
    # ограничения: |x_k - b_k| <= t  ->  x_k - b_k <= t ; -(x_k - b_k) <= t
    A_ub = []
    b_ub = []
    for k in range(dim):
        row = np.zeros(nv)
        for j, m in enumerate(mats):
            for r in range(len(m)):
                row[offs[j] + r] = m[r][k]
        row[tcol] = -1.0
        A_ub.append(row.copy())
        b_ub.append(b[k])
        row2 = row.copy()
        for j, m in enumerate(mats):
            for r in range(len(m)):
                row2[offs[j] + r] = -m[r][k]
        row2[tcol] = -1.0
        A_ub.append(row2)
        b_ub.append(-b[k])
    A_eq = np.zeros((len(mats) + dim, nv))
    b_eq = np.zeros(len(mats) + dim)
    for j, m in enumerate(mats):
        A_eq[j, offs[j]:offs[j] + len(m)] = 1.0
        b_eq[j] = 1.0
    for k in range(dim):
        A_eq[len(mats) + k, offs[j] if False else 0:0] = 0.0
    # добавляем равенства по осям
    for k in range(dim):
        A_eq[len(mats) + k, :nv - 1] = 0.0
        for j, m in enumerate(mats):
            for r in range(len(m)):
                A_eq[len(mats) + k, offs[j] + r] = m[r][k]
        b_eq[len(mats) + k] = b[k]
    c_obj = np.zeros(nv)
    c_obj[tcol] = 1.0
    bounds = [(0, None)] * (nv - 1) + [(None, None)]
    res = linprog(c_obj, A_ub=np.array(A_ub), b_ub=np.array(b_ub),
                  A_eq=A_eq, b_eq=b_eq, bounds=bounds, method='highs')
    if res.status != 0:
        return None
    return float(res.x[tcol])


def main():
    want = sys.argv[1:] or SPECIES
    report = {}
    for sp in want:
        d = load(sp)
        keys = d['traitKeys']
        mats, lo, hi, dim = build(d)
        breeds = d['breeds']
        B = np.array([b['traits'] for b in breeds], dtype=float)
        n = len(breeds)
        print('== ' + sp + ': ' + str(n) + ' пород, ' + str(len(d['questions'])) + ' вопросов')
        miss = []
        for i in range(n):
            t = reach(B[i], mats, lo, hi)
            if t is None or t > 0.001:
                miss.append((i, t))
        print('   вне достижимой области: ' + str(len(miss)) +
              ' из ' + str(n) + ' (' + str(round(100.0 - 100.0 * len(miss) / n, 1)) + '% достижимы)')
        vals = sorted([t for _, t in miss if t is not None])
        if vals:
            print('   невязка: медиана ' + str(round(float(np.median(vals)), 2)) +
                  ', худшая ' + str(round(vals[-1], 2)))
        for i, t in miss[:10]:
            print('     ' + breeds[i]['ru'] + ' (невязка ' + str(round(t, 2) if t is not None else 'н/д') + ')')
        report[sp] = {
            'breeds': n,
            'outside': len(miss),
            'list': [{'ru': breeds[i]['ru'], 'gap': t} for i, t in miss],
        }
    out = ROOT / 'scripts' / '_reach_gaps.json'
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
