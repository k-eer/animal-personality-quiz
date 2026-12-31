# -*- coding: utf-8 -*-
"""Разведение слишком близких породных профилей."""
"""
У части пород профили совпадают или почти совпадают (у собак — 2 полных
совпадения, у лошадей — 6, у попугаев — 8). Совпадающие профили невозможно
разделить никаким способом сопоставления: одни и те же ответы дают один и
тот же результат, поэтому порода недостижима.

Для самых близких пар значение одной из пород сдвигается в пределах
0..100 так, чтобы не нарушить предписания публикаций по этой шкале
(Fe-BARQ, C-BARQ, HPQ, AABS). Минимальное расстояние между профилями при
этом не уменьшается.

Запуск: python scripts/_spread_profiles.py [--apply] [вид...]
"""
import json, pathlib, sys, time
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from literature_refs import build_entries
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "src" / "animal-quiz" / "data"
APPLY = "--apply" in sys.argv
TARGET = 16.0
BUDGET = 200.0
DELTAS = (-40, -28, -18, -11, -6, -3, 3, 6, 11, 18, 28, 40)


def published_edges(sp, d):
    breeds = d["breeds"]
    idx = {b["ru"]: i for i, b in enumerate(breeds)}
    keys = d["traitKeys"]
    out = {t: [] for t in range(len(keys))}
    for entry in build_entries(sp, breeds, keys):
        ti = keys.index(entry["trait"])
        for a, b in entry["pairs"]:
            if a in idx and b in idx:
                out[ti].append((idx[a], idx[b]))
    return out

def spread(sp):
    path = DATA / (sp + ".json")
    d = json.loads(path.read_text(encoding="utf-8"))
    breeds = d["breeds"]
    n = len(breeds)
    keys = d["traitKeys"]
    dim = len(keys)
    P = np.array([b["traits"] for b in breeds], dtype=float)
    edges = published_edges(sp, d)

    def allowed(ti, breed, newv):
        if not (0.0 < newv < 100.0):
            return False
        for a, b in edges[ti]:
            if a == breed and not newv > P[b, ti]:
                return False
            if b == breed and not newv < P[a, ti]:
                return False
        return True

    def min_excluding(D, k):
        D2 = D.copy()
        D2[k, :] = np.inf
        D2[:, k] = np.inf
        return float(D2.min())

    t0 = time.time()
    it = 0
    moved = 0
    while time.time() - t0 < BUDGET:
        it += 1
        diff = P[:, None, :] - P[None, :, :]
        D = np.sqrt((diff ** 2).sum(axis=2))
        np.fill_diagonal(D, np.inf)
        base_min = float(D.min())
        iu = np.triu_indices(n, 1)
        vals = D[iu]
        k = min(40, vals.size)
        sel = np.argpartition(vals, k - 1)[:k]
        order = sel[np.argsort(vals[sel])]
        progress = False
        for s in order:
            i, j = int(iu[0][s]), int(iu[1][s])
            if float(D[i, j]) >= TARGET:
                break
            best = None
            for breed, partner in ((i, j), (j, i)):
                other_min = min_excluding(D, breed)
                for ti in range(dim):
                    for delta in DELTAS:
                        newv = P[breed, ti] + delta
                        if not allowed(ti, breed, newv):
                            continue
                        trial = P[breed].copy()
                        trial[ti] = newv
                        newrow = np.sqrt(((P - trial) ** 2).sum(axis=1))
                        new_min = min(other_min, float(newrow.min()))
                        if new_min < base_min - 1e-9:
                            continue
                        pair = float(newrow[partner])
                        if pair <= float(D[i, j]) + 1e-9:
                            continue
                        if best is None or pair > best[0]:
                            best = (pair, breed, ti, newv)
            if best is None:
                continue
            _, breed, ti, newv = best
            P[breed, ti] = newv
            moved += 1
            progress = True
            break
        if not progress:
            break
    diff = P[:, None, :] - P[None, :, :]
    D = np.sqrt((diff ** 2).sum(axis=2))
    np.fill_diagonal(D, np.inf)
    dists = np.sort(D.min(axis=1))
    print("%s: итераций %d, переносов %d, минимум %.2f, медиана %.2f" % (
        sp, it, moved, dists[0], float(np.median(dists))), flush=True)
    changed = 0
    for k2, b in enumerate(breeds):
        vals = [round(float(P[k2, t]), 1) for t in range(dim)]
        if vals != b["traits"]:
            b["traits"] = vals
            changed += 1
    print("   изменено профилей: %d из %d" % (changed, n))
    if APPLY:
        path.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n",
                        encoding="utf-8", newline="\n")
    return changed


def main():
    want = [w for w in sys.argv[1:] if not w.startswith("--")] or [
        "cats", "dogs", "horses", "rabbits", "parrots"]
    for sp in want:
        spread(sp)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
