# -*- coding: utf-8 -*-
"""Разрешение породных профилей: насколько породы различимы между собой.

Если два профиля совпадают (или почти), их нельзя разделить ни одним
способом сопоставления: ответы, подходящие одному, подходят и другому.

Запуск: python scripts/_profile_separation.py
"""
import json
import math
import pathlib
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "src" / "animal-quiz" / "data"


def main():
    for sp in ["cats", "dogs", "horses", "rabbits", "parrots"]:
        d = json.loads((DATA / (sp + ".json")).read_text(encoding="utf-8"))
        breeds = d["breeds"]
        n = len(breeds)
        P = [b["traits"] for b in breeds]
        best = [None] * n
        for i in range(n):
            bi = 1e9
            for j in range(n):
                if i == j:
                    continue
                s = sum((P[i][k] - P[j][k]) ** 2 for k in range(6))
                if s < bi:
                    bi = s
            best[i] = bi
        dists = sorted(math.sqrt(x) for x in best)
        buckets = Counter()
        for x in dists:
            if x == 0:
                buckets["0 (полное совпадение)"] += 1
            elif x < 1:
                buckets["<1"] += 1
            elif x < 2:
                buckets["1-2"] += 1
            elif x < 4:
                buckets["2-4"] += 1
            elif x < 8:
                buckets["4-8"] += 1
            elif x < 16:
                buckets["8-16"] += 1
            else:
                buckets[">=16"] += 1
        print("%s: пород %d; ближайший сосед: медиана %.1f, минимум %.1f" % (
            sp, n, dists[n // 2], dists[0]))
        print("   распределение расстояний: " + ", ".join("%s: %d" % (k, v) for k, v in sorted(buckets.items())))
        close = [(breeds[i]["ru"], round(math.sqrt(best[i]), 2)) for i in range(n) if math.sqrt(best[i]) < 4]
        if close:
            print("   почти неразличимые (<4): " + ", ".join("%s(%s)" % (a, b) for a, b in close[:14]))


if __name__ == "__main__":
    raise SystemExit(main())
