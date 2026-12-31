# -*- coding: utf-8 -*-
"""Обновление числа вопросов в текстах проекта.

Каждый вид теперь содержит 24 вопроса, суммарно 120.

Запуск: python scripts/_update_numbers.py [--apply]
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
APPLY = "--apply" in sys.argv

TOTAL = 120
PER_SPECIES = 24

LANDING = [
    ("5 тестов · 1858 пород и видов · 68 вопросов",
     f"5 тестов · 1858 пород и видов · {TOTAL} вопросов"),
    ("12–20 вопросов о бытовых ситуациях",
     f"{PER_SPECIES} вопроса о бытовых ситуациях"),
    ("217 пород и видов · 20 вопросов",
     f"217 пород и видов · {PER_SPECIES} вопроса"),
    ("563 породы · 12 вопросов",
     f"563 породы · {PER_SPECIES} вопроса"),
    ("481 порода · 12 вопросов",
     f"481 порода · {PER_SPECIES} вопроса"),
    ("193 породы · 12 вопросов",
     f"193 породы · {PER_SPECIES} вопроса"),
    ("404 вида · 12 вопросов",
     f"404 вида · {PER_SPECIES} вопроса"),
    ('data-count="68"', f'data-count="{TOTAL}"'),
    ("Двенадцать–двадцать вопросов — и порода, которая похожа на тебя по шести шкалам характера.",
     "Двадцать четыре вопроса — и порода, которая похожа на тебя по шести шкалам характера."),
    ("› 68 вопросов → 6 шкал → вектор профиля",
     f"› {TOTAL} вопросов → 6 шкал → вектор профиля"),
]

README = [
    ("12–20 вопросов            6 шкал характера            вектор профиля",
     "24 вопроса                6 шкал характера            вектор профиля"),
]

SRC_README = [
    ("217 пород и видов, 20 вопросов, профили, источники",
     f"217 пород и видов, {PER_SPECIES} вопроса, профили, источники"),
    ("563 породы, 12 вопросов (полный список википедии)",
     f"563 породы, {PER_SPECIES} вопроса (полный список википедии)"),
    ("481 порода, 12 вопросов", f"481 порода, {PER_SPECIES} вопроса"),
    ("193 пород, 12 вопросов", f"193 пород, {PER_SPECIES} вопроса"),
    ("404 видов, 12 вопросов", f"404 видов, {PER_SPECIES} вопроса"),
    ("217 пород и видов и 20 вопросов", f"217 пород и видов и {PER_SPECIES} вопроса"),
    ("questions (12–20 вопросов по 3–4 варианта с дельтами)",
     f"questions ({PER_SPECIES} вопроса по 3–4 варианта с дельтами)"),
]

TEMPLATE = [
    ("Шесть шкал характера, 12–20 вопросов и расчёт близости к профилям пород по евклидову расстоянию.",
     "Шесть шкал характера, 24 вопроса и расчёт близости к профилям пород по евклидову расстоянию."),
]


def apply_rules(path, rules):
    text = path.read_text(encoding="utf-8")
    for old, new in rules:
        if old not in text:
            print("  ! не найдено в %s: %s" % (path.name, old[:60]))
            continue
        text = text.replace(old, new)
        print("  %s: %s" % (path.name, old[:60]))
    if APPLY:
        path.write_text(text, encoding="utf-8", newline="\n")


def main():
    apply_rules(ROOT / "landing.html", LANDING)
    apply_rules(ROOT / "README.md", README)
    apply_rules(ROOT / "src" / "animal-quiz" / "README.md", SRC_README)
    apply_rules(ROOT / "src" / "animal-quiz" / "template.html", TEMPLATE)
    print("готово" if APPLY else "пробный запуск")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
