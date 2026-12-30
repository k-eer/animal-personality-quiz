# -*- coding: utf-8 -*-
"""Синхронизирует корневые страницы сайта с исходниками.

  landing.html                        -> index.html  (лендинг, его отдаёт GitHub Pages по корню)
  download/animal-personality-quiz.html -> quiz.html (собранное приложение)

Запуск:
    python3 scripts/build_quiz.py
    python3 scripts/update_docs.py
    python3 scripts/sync_site.py
"""
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent

PAIRS = [
    (ROOT / 'landing.html', ROOT / 'index.html'),
    (ROOT / 'download' / 'animal-personality-quiz.html', ROOT / 'quiz.html'),
]


def main() -> int:
    for src, dst in PAIRS:
        if not src.exists():
            print(f'нет {src.name} — пропускаю')
            continue
        shutil.copyfile(src, dst)
        kb = dst.stat().st_size / 1024
        print(f'{dst.name} <- {src.relative_to(ROOT).as_posix()} ({kb:.0f} КБ)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
