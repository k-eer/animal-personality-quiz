# -*- coding: utf-8 -*-
"""Анализ покрытия: какие породы вообще может выдать тест.

Считает по каждому виду:
  * насыщение шкал — доля ответов, где профиль обрезан в 0 или 100;
  * достижимый диапазон по каждой шкале;
  * покрытие — сколько пород может оказаться первой (top-1) и в тройке;
  * сколько вопросов реально работают по каждой шкале.

Запуск:
    python3 scripts/analyze_coverage.py            # все виды
    python3 scripts/analyze_coverage.py cats dogs  # выборочно
"""
import json
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'src' / 'animal-quiz' / 'data'
SPECIES = ['cats', 'dogs', 'horses', 'rabbits', 'parrots']
SAMPLES = 6000


def load(sp):
    return json.loads((DATA / f'{sp}.json').read_text(encoding='utf-8'))


def trait_stats(sp, d):
    """По каждой шкале: диапазон дельт и число вопросов, которые её двигают."""
    keys = d['traitKeys']
    stats = {}
    for i, k in enumerate(keys):
        lo = hi = 0.0
        active = 0
        for q in d['questions']:
            vals = [o['d'].get(k, 0) for o in q['options']]
            mn, mx = min(vals), max(vals)
            if mn != mx:
                active += 1
            lo += mn
            hi += mx
        stats[k] = {'lo': lo, 'hi': hi, 'active': active}
    return stats


def trait_ranges(d):
    """Достижимый диапазон каждой шкалы: сумма минимумов и максимумов по вопросам."""
    ranges = {}
    for k in d['traitKeys']:
        lo = hi = 0
        for q in d['questions']:
            vals = [o['d'].get(k, 0) for o in q['options']]
            lo += min(vals)
            hi += max(vals)
        ranges[k] = (lo, hi)
    return ranges


def sample_profiles(d, n, rng):
    """Профили по правилам движка: сумма дельт -> нормировка по достижимому диапазону."""
    keys = d['traitKeys']
    ranges = trait_ranges(d)
    opts = [[o['d'] for o in q['options']] for q in d['questions']]
    nq = len(opts)
    out = []
    for _ in range(n):
        sums = {k: 0 for k in keys}
        for q in range(nq):
            o = opts[q][rng.randrange(len(opts[q]))]
            for k in keys:
                sums[k] += o.get(k, 0)
        vec = {}
        for k in keys:
            lo, hi = ranges[k]
            s = sums[k]
            if s >= 0:
                v = 50 + 50 * s / hi if hi > 0 else 50
            else:
                v = 50 + 50 * s / (-lo) if lo < 0 else 50
            vec[k] = max(0, min(100, round(v)))
        out.append(vec)
    return out


def clamp(vec, keys):
    return {k: max(0, min(100, round(vec[k]))) for k in keys}


def analyse(sp, d, rng, samples=SAMPLES):
    keys = d['traitKeys']
    breeds = d['breeds']
    n_breeds = len(breeds)
    bvecs = [(b['traits'], b['ru'], b['id']) for b in breeds]

    stats = trait_stats(sp, d)
    raw = sample_profiles(d, samples, rng)

    # насыщение: сколько шкал обрезано
    sat_total = 0
    sat_by_trait = {k: 0 for k in keys}
    clamped = []
    for vec in raw:
        cv = clamp(vec, keys)
        n_sat = 0
        for k in keys:
            if cv[k] != round(vec[k]):
                n_sat += 1
                sat_by_trait[k] += 1
        sat_total += n_sat
        clamped.append(cv)

    # покрытие top-1 / top-3
    top1 = set()
    top3 = set()
    for cv in clamped:
        ds = []
        for i, (tr, ru, bid) in enumerate(bvecs):
            s = 0
            for j, k in enumerate(keys):
                diff = cv[k] - tr[j]
                s += diff * diff
            ds.append((s, i))
        ds.sort()
        top1.add(ds[0][1])
        for _, i in ds[:3]:
            top3.add(i)

    # покрытие по подмножествам вопросов (сколько вопросов нужно)
    coverage_by_n = {}
    for nq in sorted({4, 8, 12, 16, 20, 24, 30, 40, 60}):
        if nq > len(d['questions']):
            continue
        cov = set()
        sub = {'traitKeys': keys, 'questions': d['questions'][:nq]}
        rng2 = random.Random(777 + nq)
        for cv in sample_profiles(sub, 1500, rng2):
            best = None
            for i, (tr, ru, bid) in enumerate(bvecs):
                s = 0
                for j, k in enumerate(keys):
                    diff = cv[k] - tr[j]
                    s += diff * diff
                if best is None or s < best[0]:
                    best = (s, i)
            cov.add(best[1])
        coverage_by_n[nq] = (len(cov), len(cov) / n_breeds)

    return {
        'species': sp,
        'questions': len(d['questions']),
        'breeds': n_breeds,
        'saturation_per_answer': round(sat_total / samples, 2),
        'saturation_by_trait': {k: round(v / samples, 2) for k, v in sat_by_trait.items()},
        'trait_ranges': {k: {'lo': stats[k]['lo'], 'hi': stats[k]['hi'],
                             'active_questions': stats[k]['active']} for k in keys},
        'top1_covered': len(top1),
        'top1_ratio': round(len(top1) / n_breeds, 3),
        'top3_covered': len(top3),
        'top3_ratio': round(len(top3) / n_breeds, 3),
        'coverage_by_questions': {str(k): v for k, v in coverage_by_n.items()},
    }


def main():
    want = sys.argv[1:] or SPECIES
    out = []
    for sp in want:
        d = load(sp)
        rng = random.Random(20261231)
        res = analyse(sp, d, rng)
        out.append(res)
        print(f"== {sp}: {res['questions']} вопросов, {res['breeds']} пород")
        print(f"   насыщение шкал: {res['saturation_per_answer']} из 6 на ответ")
        print(f"   top-1 покрытие: {res['top1_covered']} ({res['top1_ratio']:.1%})"
              f" | top-3: {res['top3_covered']} ({res['top3_ratio']:.1%})")
        print('   диапазоны шкал:')
        for k, v in res['trait_ranges'].items():
            print(f"     {k:<14} [{v['lo']:>5.0f}..{v['hi']:>5.0f}]  вопросов: {v['active_questions']}")
        print('   покрытие по числу вопросов (top-1):')
        for nq, (c, r) in res['coverage_by_questions'].items():
            print(f"     {nq:>3} вопросов -> {c:>4} пород ({r:.1%})")
    (ROOT / 'scripts' / '_coverage_report.json').write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
