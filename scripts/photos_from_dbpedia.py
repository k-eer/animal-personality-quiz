#!/usr/bin/env python3
"""Берёт фото пород из DBpedia (один SPARQL-запрос) и обновляет photo_urls.json.

DBpedia отдаётstable-ссылки вида Special:FilePath/<файл>?width=300 —
это редирект на Commons, который не попадает под rate limit API Википедии.
"""
import json
import pathlib
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'src' / 'animal-quiz' / 'data'
OUT = DATA / 'photo_urls.json'
ORDER = ['dogs', 'horses', 'rabbits', 'parrots']


def main() -> int:
    photos = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
    species = {sid: json.loads((DATA / f'{sid}.json').read_text(encoding='utf-8')) for sid in ORDER}

    values = []
    for sid in ORDER:
        for b in species[sid]['breeds']:
            values.append(f'<http://dbpedia.org/resource/{b["wiki"].replace(" ", "_")}>')
    query = ('SELECT ?b ?t WHERE { VALUES ?b { ' + ' '.join(values) + ' } '
             '?b <http://dbpedia.org/ontology/thumbnail> ?t }')
    url = 'https://dbpedia.org/sparql?' + urllib.parse.urlencode({'query': query})
    req = urllib.request.Request(url, headers={'Accept': 'application/sparql-results+json',
                                               'User-Agent': 'AnimalQuizBuilder/1.0'})
    with urllib.request.urlopen(req, timeout=90) as r:
        data = json.load(r)

    found = {}
    for row in data['results']['bindings']:
        res = row['b']['value'].rsplit('/', 1)[-1]
        thumb = row['t']['value'].replace('width=300', 'width=1200')
        found[res] = thumb

    updated = 0
    for sid in ORDER:
        bucket = photos.setdefault(sid, {})
        for b in species[sid]['breeds']:
            key = b['wiki'].replace(' ', '_')
            if key in found and not bucket.get(b['id']):
                bucket[b['id']] = found[key]
                updated += 1
    OUT.write_text(json.dumps(photos, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'DBPedia: найдено {len(found)} из {len(values)}; обновлено {updated}')
    missing = [b['id'] for sid in ORDER for b in species[sid]['breeds']
               if b['wiki'].replace(' ', '_') not in found]
    print('Без фото из DBpedia:', missing)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
