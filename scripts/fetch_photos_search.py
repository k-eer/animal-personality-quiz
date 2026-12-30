#!/usr/bin/env python3
"""Собирает статические ссылки на фото пород через z-ai image-search.

Запасной вариант на случай, когда runtime-запрос к Википедии заблокирован
(CORS при открытии файла с диска или rate limit). Результат пишется в
src/animal-quiz/data/photo_urls.json и подмешивается в данные при сборке.
"""
import json
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'src' / 'animal-quiz' / 'data'
OUT = DATA / 'photo_urls.json'
ORDER = ['dogs', 'horses', 'rabbits', 'parrots']
NOUN = {'dogs': 'dog', 'horses': 'horse', 'rabbits': 'rabbit', 'parrots': 'parrot'}


def search(query: str) -> str | None:
    try:
        proc = subprocess.run(
            ['z-ai', 'image-search', '-q', query, '--count', '1', '--no-rank'],
            capture_output=True, text=True, timeout=60
        )
        out = proc.stdout
        i = out.find('{')
        if i < 0:
            return None
        data = json.loads(out[i:])
        results = data.get('results') or []
        return results[0]['original_url'] if results else None
    except Exception as e:
        print(f'    ! {e}', file=sys.stderr)
        return None


def main(species_arg: str | None = None) -> int:
    existing = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
    order = [species_arg] if species_arg else ORDER
    changed = 0
    for sid in order:
        data = json.loads((DATA / f'{sid}.json').read_text(encoding='utf-8'))
        bucket = existing.setdefault(sid, {})
        for b in data['breeds']:
            if bucket.get(b['id']):
                continue
            query = f"{b['en']} {NOUN[sid]} portrait"
            print(f'{sid}/{b["id"]}: {query}', flush=True)
            url = search(query)
            if url:
                bucket[b['id']] = url
                changed += 1
                print(f'    OK {url}')
            time.sleep(0.8)
        OUT.write_text(json.dumps(existing, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'Готово. Новых: {changed}. Всего: {sum(len(v) for v in existing.values())}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else None))
