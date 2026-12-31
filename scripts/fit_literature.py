# -*- coding: utf-8 -*-
"""Сборка породных профилей: правки с источником + порядок из публикаций.

Правила:
  1. Правка с указанием публикации (FIXES) применяется всегда, кроме
     случаев, когда порода входит в набор, для которого публикация задаёт
     ПОРЯДОК: там порядок важнее абсолютного числа.
  2. Для таких пород значения подбираются изотонной регрессией (PAVA) с
     единичным зазором: порядок строго соблюдён, отклонения минимальны,
     диапазон 0..100 жёсткий.
  3. Породы, которых публикация не касается, не трогаются.

Запуск: python scripts/_finalize_traits.py [--apply]
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from literature_refs import build_entries  # noqa: E402
from breed_fixes import FIXES  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "src" / "animal-quiz" / "data"
APPLY = "--apply" in sys.argv
SPECIES = ["cats", "dogs", "horses", "rabbits", "parrots"]


def pava_desc(targets):
    """Строго убывающая последовательность, ближайшая к targets."""
    n = len(targets)
    if n == 0:
        return []
    u = [targets[i] + i for i in range(n)]
    vals, wts = [], []
    for x in u:
        vals.append(x)
        wts.append(1)
        while len(vals) > 1 and vals[-2] < vals[-1]:
            v2 = vals.pop()
            w1 = wts.pop()
            v1 = vals.pop()
            w2 = wts.pop()
            vals.append((v1 * w1 + v2 * w2) / (w1 + w2))
            wts.append(w1 + w2)
    out = []
    for v, w in zip(vals, wts):
        for _ in range(w):
            out.append(int(round(v)))
    for i in range(1, len(out)):
        if out[i] > out[i - 1]:
            out[i] = out[i - 1]
    res = [out[i] - i for i in range(n)]
    for i in range(1, n):
        if res[i] >= res[i - 1]:
            res[i] = res[i - 1] - 1
    return res


def shift_into_range(vals, lo=0, hi=100):
    """Сдвигает блок целиком, чтобы все значения попали в [lo, hi]."""
    if not vals:
        return vals
    if vals[0] > hi:
        d = vals[0] - hi
        return [v - d for v in vals]
    if vals[-1] < lo:
        d = lo - vals[-1]
        return [v + d for v in vals]
    return vals


def repair_groups(vals, pairs, lo=0, hi=100):
    """Минимальный сдвиг под ранговые ограничения (группы)."""
    for _ in range(500):
        moved = False
        for a, b in pairs:
            va, vb = vals.get(a), vals.get(b)
            if va is None or vb is None or va > vb:
                continue
            need = va - 1 - vb
            if lo <= vb + need <= hi:
                vals[b] = vb + need
                moved = True
                continue
            need = vb + 1 - va
            if lo <= va + need <= hi:
                vals[a] = va + need
                moved = True
        if not moved:
            break
    return vals


def main():
    total = 0
    for sp in SPECIES:
        path = DATA / (sp + ".json")
        d = json.loads(path.read_text(encoding="utf-8"))
        keys = d["traitKeys"]
        by_ru = {b["ru"]: b for b in d["breeds"]}
        by_en = {b["en"].lower(): b for b in d["breeds"]}
        fix_by_trait = {}
        for f in FIXES:
            if f[0] == sp:
                fix_by_trait.setdefault(f[2], []).append((f[1], f[3]))
        covered = set()
        for entry in build_entries(sp, d["breeds"], keys):
            trait = entry["trait"]
            ti = keys.index(trait)
            fixes = fix_by_trait.get(trait, [])
            fix_val = {}
            for en, val in fixes:
                b = by_en.get(en.lower())
                if b is not None:
                    fix_val[b["ru"]] = val
            if entry["mode"] == "numeric":
                names = [r["ru"] for r in entry["rows"]]
                names = [n for n in names if n in by_ru]
                targets = [fix_val.get(n, by_ru[n]["traits"][ti]) for n in names]
                fitted = shift_into_range(pava_desc([int(round(t)) for t in targets]))
                newvals = dict(zip(names, fitted))
                bad = [(a, b) for a, b in entry["pairs"]
                       if a in newvals and b in newvals and newvals[a] <= newvals[b]]
                if bad:
                    print("  ! %s/%s: подгонка не сошлась, пропускаю" % (sp, trait))
                    continue
                for n, f in zip(names, fitted):
                    b = by_ru[n]
                    if b["traits"][ti] != f:
                        print("   %-6s %-12s %-34s %s -> %s" % (
                            sp, trait, b["ru"], b["traits"][ti], f))
                        b["traits"][ti] = f
                        total += 1
                covered.update(names)
            else:
                names = [n for g in entry["groups"] for n in g]
                names = [n for n in names if n in by_ru]
                vals = {n: fix_val.get(n, by_ru[n]["traits"][ti]) for n in names}
                vals = repair_groups(vals, entry["pairs"])
                bad = [(a, b) for a, b in entry["pairs"]
                       if a in vals and b in vals and vals[a] <= vals[b]]
                if bad:
                    print("  ! %s/%s: ранги не сошлись, пропускаю" % (sp, trait))
                    continue
                for n, f in vals.items():
                    b = by_ru[n]
                    if b["traits"][ti] != f:
                        print("   %-6s %-12s %-34s %s -> %s" % (
                            sp, trait, b["ru"], b["traits"][ti], f))
                        b["traits"][ti] = f
                        total += 1
                covered.update(names)
        # правки по шкалам, для которых нет ранжирующего источника
        for trait, fixes in fix_by_trait.items():
            if trait not in keys:
                continue
            ti = keys.index(trait)
            for en, val in fixes:
                b = by_en.get(en.lower())
                if b is None or b["ru"] in covered:
                    continue
                if b["traits"][ti] != val:
                    print("   %-6s %-12s %-34s %s -> %s" % (
                        sp, trait, b["ru"], b["traits"][ti], val))
                    b["traits"][ti] = val
                    total += 1
        if APPLY:
            path.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n",
                            encoding="utf-8", newline="\n")
    print("изменено значений: %d" % total)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
