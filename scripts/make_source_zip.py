# -*- coding: utf-8 -*-
"""Собирает download/animal-quiz-source.zip — архив исходников для скачивания.

В архив попадают исходники сайта (шаблон, движок, данные) и скрипты,
кроме сборочных артефактов и кэша.

Запуск:
    python3 scripts/make_source_zip.py
"""
import pathlib
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'download/animal-quiz-source.zip'

SKIP_DIRS = {'__pycache__', '.git', 'node_modules', '.worktrees'}
SKIP_SUFFIX = {'.pyc', '.pyo'}


def collect():
    files = []
    for folder in (ROOT / 'src', ROOT / 'scripts'):
        for path in sorted(folder.rglob('*')):
            if not path.is_file():
                continue
            if any(part in SKIP_DIRS for part in path.parts):
                continue
            if path.suffix in SKIP_SUFFIX:
                continue
            if path.suffix not in {'.html', '.js', '.json', '.md', '.py', '.mjs'}:
                continue
            files.append(path)
    return files


def main() -> int:
    files = collect()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
        for path in files:
            z.write(path, path.relative_to(ROOT).as_posix())
    print(f'Архив: {OUT.name} — {len(files)} файлов, {OUT.stat().st_size / 1024:.0f} КБ')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
