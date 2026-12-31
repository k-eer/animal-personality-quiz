# -*- coding: utf-8 -*-
"""Диагностика геометрии профилей: почему породы недостижимы.

Классификация:
  dup      — профиль дословно совпадает с профилем другой породы;
  interior — порода не вершина выпуклой оболочки остальных (внутренние
             точки никогда не бывают ближайшими);
  outside  — вершина оболочки, но достижимая область ответов не
             пересекает её ячейку Вороного.
"""
import json
import pathlib
import sys

import numpy as np
from scipy.optimize import linprog

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'src' / 'animal-quiz' / 'data'
SPECIES = ['cats', 'dogs', 'horses', 'rabbits', 'parrots']
NEIGH = 40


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
    dim = len(b)
    A = np.array([b - c for c in others], dtype=float)
    res = linprog(np.zeros(dim), A_ub=-A, b_ub=-np.ones(len(A)),
                  bounds=[(None, None)] * dim, method='highs')
    return res.status == 0


def margin_lp(b, B, mats, scale, off_lo):
    n = len(B)
    offs = []
    nv = 0
    for m in mats:
        offs.append(nv)
        nv += len(m)
    mcol = nv
    nv += 1
    A_eq = np.zeros((len(mats), nv))
    for j, m in enumerate(mats):
        A_eq[j, offs[j]:offs[j] + len(m)] = 1.0
    b_eq = np.ones(len(mats))
    coef = 100.0 / scale
    const_x = 100.0 * (-off_lo / scale)
    dist = np.linalg.norm(B - b, axis=1)
    order = np.argsort(dist)
    comp = B[order[1:NEIGH + 1]]
    A_ub = []
    b_ub = []
    for c in comp:
        row = np.zeros(nv)
        for j, m in enumerate(mats):
            for r in range(len(m)):
                row[offs[j] + r] = float((coef * m[r]) @ (c - b))
        row[mcol] = 1.0
        A_ub.append(row)
        b_ub.append(float(c @ c - b @ b) - 2.0 * float(const_x @ (c - b)))
    c_obj = np.zeros(nv)
    c_obj[mcol] = -1.0
    res = linprog(c_obj, A_ub=np.array(A_ub), b_ub=np.array(b_ub),
                  A_eq=A_eq, b_eq=b_eq, bounds=[(0, None)] * (nv - 1) + [(None, None)],
                  method='highs')
    if res.status != 0:
        return None
    return float(res.x[mcol])


def main():
    want = sys.argv[1:] or SPECIES
    for sp in want:
        d = load(sp)
        keys = d['traitKeys']
        mats, lo, hi, dim = build(d)
        breeds = d['breeds']
        B = np.array([b['traits'] for b in breeds], dtype=float)
        n = len(breeds)
        scale = np.maximum(np.abs(hi), np.abs(lo))
        scale[scale == 0] = 1.0
        print('== ' + sp + ': ' + str(n) + ' пород, ' + str(len(d['questions'])) + ' вопросов')
        for k in range(dim):
            print('   ' + keys[k].ljust(12) + ' сумма дельт [' + str(int(lo[k])) + '; ' +
                  str(int(hi[k])) + ']  шкала достигает [' +
                  str(round(50 + 50 * lo[k] / scale[k])) + '; ' +
                  str(round(50 + 50 * hi[k] / scale[k])) + ']')
        seen = {}
        dups = []
        for b in breeds:
            t = tuple(b['traits'])
            if t in seen:
                dups.append((seen[t], b['ru']))
            else:
                seen[t] = b['ru']
        print('   дубликатов профилей: ' + str(len(dups)))
        for a, bb in dups:
            print('     "' + a + '" == "' + bb + '"')
        classes = {'dup': [], 'interior': [], 'outside': []}
        for i in range(n):
            others = np.delete(B, i, axis=0)
            if not is_vertex(B[i], others):
                classes['interior'].append(i)
                continue
            mg = margin_lp(B[i], B, mats, scale, lo)
            if mg is None or mg <= 0:
                classes['outside'].append(i)
        print('   внутренних: ' + str(len(classes['interior'])) +
              '; недостижимых из вершин: ' + str(len(classes['outside'])))
        for i in classes['outside'][:12]:
            mg = margin_lp(B[i], B, mats, scale, lo)
            print('     недостижима: ' + breeds[i]['ru'] + ' (m=' + str(round(mg, 1)) + ')')
        for i in classes['interior'][:6]:
            print('     внутренняя: ' + breeds[i]['ru'])


if __name__ == '__main__':
    raise SystemExit(main())
