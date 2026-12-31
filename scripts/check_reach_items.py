# -*- coding: utf-8 -*-
"""Достижимость пород при предметной модели сопоставления.

Модель повторяет движок: для каждой породы считается ожидаемый ответ на
каждый вопрос (softmax по соответствию профилю), затем сумма квадратов
разностей между ответами человека и ожиданиями породы. Дополнительно
учитывается расстояние по шести шкалам как разрешение ничьих.

Порода достижима, если существует набор ответов, при котором она строго
лучше всех остальных.

Параметры по умолчанию совпадают с движком: ITEM_BETA = 2 (резкость
softmax) и ITEM_TRAIT_W = 0,002 (вес расстояния по шкалам).

Запуск: python scripts/check_reach_items.py [вид...]
"""
import json
import os
import pathlib
import sys
import time

import numpy as np

BETA = float(os.environ.get("ITEM_BETA", "2"))
TRAIT_W = float(os.environ.get("ITEM_TRAIT_W", "0.002"))
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "src" / "animal-quiz" / "data"


def load(sp):
    return json.loads((DATA / (sp + ".json")).read_text(encoding="utf-8"))


def build(sp):
    d = load(sp)
    keys = d["traitKeys"]
    dim = len(keys)
    qs = d["questions"]
    mats = []
    for q in qs:
        mats.append(np.array([[o["d"].get(k, 0) for k in keys] for o in q["options"]], dtype=float))
    lo = np.zeros(dim)
    hi = np.zeros(dim)
    for m in mats:
        lo += m.min(axis=0)
        hi += m.max(axis=0)
    return d, keys, dim, qs, mats, lo, hi


def expectations(B, mats, dim):
    n = B.shape[0]
    nq = len(mats)
    E = np.zeros((n, nq, dim))
    for j, m in enumerate(mats):
        mean = m.mean(axis=0)
        spread = m.max(axis=0) - m.min(axis=0)
        norm = float(np.linalg.norm(spread)) or 1.0
        pref = (B - 50.0) / 50.0
        a = ((m - mean) @ pref.T) / norm
        a = a - a.max(axis=0, keepdims=True)
        p = np.exp(BETA * a)
        p = p / p.sum(axis=0, keepdims=True)
        E[:, j, :] = (p.T @ m)
    return E

def reach(sp):
    t0 = time.time()
    d, keys, dim, qs, mats, lo, hi = build(sp)
    breeds = d["breeds"]
    B = np.array([b["traits"] for b in breeds], dtype=float)
    n = len(breeds)
    nq = len(mats)
    E = expectations(B, mats, dim)
    C = []
    for j, m in enumerate(mats):
        row = []
        for r in range(len(m)):
            row.append(((m[r][None, :] - E[:, j, :]) ** 2).sum(axis=1))
        C.append(row)
    span = np.where(hi - lo == 0, 1.0, hi - lo)
    scale = 100.0 / span

    def user_vec(pat):
        s = np.zeros(dim)
        for j, r in enumerate(pat):
            s += mats[j][r]
        return 100.0 * (s - lo) / span

    def scores(pat):
        cost = np.zeros(n)
        for j, r in enumerate(pat):
            cost = cost + C[j][r]
        uv = user_vec(pat)
        td = ((uv[None, :] - B) ** 2).sum(axis=1)
        return cost + TRAIT_W * td, cost

    ok = 0
    fails = []
    for b in range(n):
        pat = [int(np.argmin([C[j][r][b] for r in range(len(mats[j]))]))
               for j in range(nq)]
        sc, _ = scores(pat)
        best_margin = -1e18
        cur = list(pat)
        cur_sc = sc
        for _ in range(6):
            margin = cur_sc[b] - np.min(np.delete(cur_sc, b))
            if margin > best_margin:
                best_margin = margin
            improved = False
            for j in range(nq):
                for r in range(len(mats[j])):
                    if r == cur[j]:
                        continue
                    delta_cost = C[j][r] - C[j][cur[j]]
                    dvec = (mats[j][r] - mats[j][cur[j]]) * scale
                    uv = user_vec(cur)
                    new_uv = uv + dvec
                    new_td = ((new_uv[None, :] - B) ** 2).sum(axis=1)
                    old_td = ((uv[None, :] - B) ** 2).sum(axis=1)
                    cand = cur_sc + delta_cost + TRAIT_W * (new_td - old_td)
                    m2 = cand[b] - np.min(np.delete(cand, b))
                    if m2 > best_margin + 1e-9:
                        best_margin = m2
                        cur[j] = r
                        cur_sc = cand
                        improved = True
                        break
                if improved:
                    break
            if not improved:
                break
        if best_margin > 0:
            ok += 1
        else:
            fails.append(breeds[b]["ru"])
    print("%s: достижимо %d из %d (%.1f %%) за %.0f с" % (
        sp, ok, n, 100.0 * ok / n, time.time() - t0), flush=True)
    if fails:
        print("   недостижимы: " + ", ".join(fails[:12]), flush=True)
    return {sp: {"breeds": n, "reachable": ok, "fail": fails[:60]}}


def main():
    want = [w for w in sys.argv[1:] if not w.startswith("--")] or [
        "cats", "dogs", "horses", "rabbits", "parrots"]
    out = {}
    for sp in want:
        out.update(reach(sp))
    (ROOT / "scripts" / "_reach_items.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
