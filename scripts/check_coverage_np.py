# -*- coding: utf-8 -*-
"""Покрытие пород в зависимости от числа вопросов (векторная выборка).

Для каждого вида и каждого числа вопросов берём N случайных профилей
(по тем же правилам, что и движок) и считаем, сколько пород может
хотя бы раз оказаться первой, в тройке и в пятёрке.

Запуск:
    python3 scripts/check_coverage_np.py [виды...]
"""
import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'src' / 'animal-quiz' / 'data'
SPECIES = ['cats', 'dogs', 'horses', 'rabbits', 'parrots']
N = 400000
COUNTS = [12, 16, 20, 24, 28, 32, 40]


def load(sp):
    return json.loads((DATA / f'{sp}.json').read_text(encoding='utf-8'))


def norm_params(d, nq):
    """(lo, hi) достижимого диапазона по каждой шкале для первых nq вопросов."""
    keys = d['traitKeys']
    out = []
    for k in keys:
        lo = hi = 0
        for q in d['questions'][:nq]:
            vals = [o['d'].get(k, 0) for o in q['options']]
            lo += min(vals)
            hi += max(vals)
        out.append((lo, hi))
    return out


def sample(d, nq, n, rng):
    keys = d['traitKeys']
    qs = d['questions'][:nq]
    mats = []
    sizes = []
    for q in qs:
        mats.append(np.array([[o['d'].get(k, 0) for k in keys] for o in q['options']], dtype=float))
        sizes.append(len(q['options']))
    idx = np.column_stack([rng.integers(0, s, size=n) for s in sizes])
    sums = np.zeros((n, len(keys)))
    for qi in range(nq):
        sums += mats[qi][idx[:, qi]]
    params = norm_params(d, nq)
    for j, (lo, hi) in enumerate(params):
        s = sums[:, j]
        pos = s >= 0
        v = np.full(n, 50.0)
        if hi > 0:
            v[pos] = 50 + 50 * s[pos] / hi
        if lo < 0:
            v[~pos] = 50 + 50 * s[~pos] / (-lo)
        sums[:, j] = np.clip(v, 0, 100)
    return sums


def winners(profiles, B, k):
    """Индексы пород в top-k для каждого профиля."""
    out = [[] for _ in range(k)]
    b2 = (B * B).sum(axis=1)
    chunk = 20000
    for i in range(0, len(profiles), chunk):
        p = profiles[i:i + chunk]
        d2 = (p * p).sum(axis=1)[:, None] - 2 * p @ B.T + b2[None, :]
        idx = np.argpartition(d2, kth=k, axis=1)[:, :k]
        for c in range(p.shape[0]):
            row = idx[c]
            order = row[np.argsort(d2[c, row])]
            for j in range(k):
                out[j].add = None
                out[j].append(int(order[j]))
    return out


def main():
    want = sys.argv[1:] or SPECIES
    report = {}
    for sp in want:
        d = load(sp)
        keys = d['traitKeys']
        B = np.array([b['traits'] for b in d['breeds']], dtype=float)
        b2 = (B * B).sum(axis=1)
        n = len(d['breeds'])
        print(f'== {sp}: {n} пород, {len(d["questions"])} вопросов сейчас')
        rows = {}
        for nq in COUNTS:
            if nq > len(d['questions']):
                continue
            rng = np.random.default_rng(4242 + nq)
            P = sample(d, nq, N, rng)
            top1 = set()
            top3 = set()
            top5 = set()
            chunk = 20000
            for i in range(0, N, chunk):
                p = P[i:i + chunk]
                d2 = (p * p).sum(axis=1)[:, None] - 2 * p @ B.T + b2[None, :]
                k = min(5, n)
                idx = np.argpartition(d2, kth=k - 1, axis=1)[:, :k]
                for c in range(p.shape[0]):
                    order = idx[c][np.argsort(d2[c, idx[c]])]
                    top1.add(int(order[0]))
                    for j in range(1, min(3, k)):
                        top3.add(int(order[j]))
                    for j in range(min(5, k)):
                        top5.add(int(order[j]))
            rows[nq] = (len(top1), len(top3), len(top5))
            print(f'   {nq:>3} вопросов -> top-1 {len(top1):>4} ({len(top1)/n:5.1%})'
                  f' | top-3 {len(top3):>4} ({len(top3)/n:5.1%})'
                  f' | top-5 {len(top5):>4} ({len(top5)/n:5.1%})')
        report[sp] = {'breeds': n, 'rows': {str(k): v for k, v in rows.items()}}
    (ROOT / 'scripts' / '_coverage_np.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
