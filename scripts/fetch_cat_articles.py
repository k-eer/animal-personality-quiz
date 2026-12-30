#!/usr/bin/env python3
"""Скачивает русские названия и лид-абзацы статей Википедии для пород и видов кошек.

Приоритет источников:
  1. русская таблица «Список пород кошек» — точные русские названия (src/.../ru_cat_breeds.json);
  2. langlinks en→ru — если статья не редирект;
  3. ручной словарь в scripts/cat_ru_names.py — для экспериментальных и гибридных пород.

Результат кэшируется в src/animal-quiz/data/cat_articles.json.

Запуск:
    python scripts/fetch_cat_articles.py
"""
import json
import pathlib
import re
import time
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'src' / 'animal-quiz' / 'data'
OUT = DATA / 'cat_articles.json'
UA = 'k-eer-quiz-builder/1.0 (https://github.com/k-eer/animal-personality-quiz)'
PAUSE = 1.0

# страницы-списки: их текст нельзя использовать как описание породы
LIST_PAGES = {
    'List of cat breeds', 'List of experimental cat breeds', 'List of felids',
    'Felid hybrids', 'Panthera hybrid', 'Cat', 'List of largest felids',
}


def api(url: str) -> dict:
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read().decode('utf-8'))
        except Exception as exc:  # noqa: BLE001
            if attempt == 3:
                print(f'  ! {exc}')
                return {}
            time.sleep(4 * (attempt + 1))
    return {}


def langlinks(lang: str, titles: list[str], target: str) -> dict:
    """{заголовок статьи lang -> заголовок статьи на языке target}."""
    out = {}
    for i in range(0, len(titles), 20):
        chunk = titles[i:i + 20]
        params = urllib.parse.urlencode({
            'action': 'query', 'prop': 'langlinks', 'lllang': target,
            'redirects': '1', 'titles': '|'.join(chunk),
            'format': 'json', 'formatversion': '2',
        })
        data = api(f'https://{lang}.wikipedia.org/w/api.php?{params}')
        query = data.get('query', {})
        redirects = {r['from']: r['to'] for r in query.get('redirects', [])}
        normalized = {n['from']: n['to'] for n in query.get('normalized', [])}
        for page in query.get('pages', []):
            resolved = page.get('title', '')
            links = [l['title'] for l in page.get('langlinks', [])
                     if l.get('lang') == target]
            if not links:
                continue
            for original, target_title in redirects.items():
                if target_title == resolved:
                    out[original] = links[0]
            for original, target_title in normalized.items():
                if target_title == resolved:
                    out.setdefault(original, links[0])
            out.setdefault(resolved, links[0])
        time.sleep(PAUSE)
    return out


def extracts(lang: str, titles: list[str]) -> dict:
    """Лид-абзацы статей по точным заголовкам."""
    out = {}
    for i in range(0, len(titles), 20):
        chunk = titles[i:i + 20]
        params = urllib.parse.urlencode({
            'action': 'query', 'prop': 'extracts', 'exintro': '1',
            'explaintext': '1', 'redirects': '1',
            'titles': '|'.join(chunk), 'format': 'json', 'formatversion': '2',
        })
        data = api(f'https://{lang}.wikipedia.org/w/api.php?{params}')
        query = data.get('query', {})
        redirects = {r['from']: r['to'] for r in query.get('redirects', [])}
        for page in query.get('pages', []):
            resolved = page.get('title', '')
            text = (page.get('extract') or '').strip()
            if not text:
                continue
            out[resolved] = text
            for original, target in redirects.items():
                if target == resolved:
                    out[original] = text
        time.sleep(PAUSE)
    return out


def main() -> int:
    en = json.loads((DATA / 'en_cat_breeds.json').read_text(encoding='utf-8'))
    exp = json.loads((DATA / 'en_cat_experimental.json').read_text(encoding='utf-8'))
    ru_rows = json.loads((DATA / 'ru_cat_breeds.json').read_text(encoding='utf-8'))
    species = json.loads((DATA / 'wild_cat_species.json').read_text(encoding='utf-8'))
    cat_path = DATA / 'en_cat_categories.json'
    categories = json.loads(cat_path.read_text(encoding='utf-8')) if cat_path.exists() else []

    pool = {}
    for b in en:
        pool.setdefault(b['wiki'], b['en'])
    for e in exp:
        pool.setdefault(e['wiki'], e['en'])
    for t in categories:
        pool.setdefault(t, t)
    for s in species:
        pool.setdefault(s['wiki'], s['en'])

    titles = sorted(pool.keys())
    print(f'Английских заголовков: {len(titles)}', flush=True)

    # 1. ru-таблица: русские заголовки -> соответствующие en-заголовки
    ru_titles = []
    for r in ru_rows:
        wiki = r['wiki']
        if wiki.startswith(':en:'):
            ru_titles.append(r['ru'])
        elif re.search(r'[А-Яа-яЁё]', wiki):
            ru_titles.append(wiki)
    ru_titles = sorted(set(ru_titles))
    print(f'Русских статей из таблицы: {len(ru_titles)}', flush=True)
    ru_to_en = langlinks('ru', ru_titles, 'en')

    # 2. en -> ru для статей без редиректов
    en_to_ru = langlinks('en', titles, 'ru')
    en_extracts = extracts('en', titles)
    print(f'Английских лидов: {len(en_extracts)}', flush=True)

    # 3. собираем все ru-заголовки, которые нам понадобятся
    need_ru = set(ru_to_en.keys())
    need_ru.update(v for v in en_to_ru.values())
    need_ru = sorted(need_ru)
    print(f'Русских статей к загрузке: {len(need_ru)}', flush=True)
    ru_data = extracts('ru', need_ru)
    print(f'Русских лидов: {len(ru_data)}', flush=True)

    articles = {}
    for original in titles:
        ru_title = en_to_ru.get(original)
        # русская таблица — приоритет: ищем строку, чей en-заголовок совпадает
        articles[original] = {
            'en': pool[original],
            'ru_title': ru_title,
            'ru_extract': ru_data.get(ru_title, '') if ru_title else '',
            'en_extract': en_extracts.get(original, ''),
        }

    # карта «en-заголовок -> русский заголовок» по ru-таблице
    table_map = {}
    for r in ru_rows:
        wiki = r['wiki']
        if wiki.startswith(':en:'):
            en_key = wiki[4:]
        else:
            en_key = ru_to_en.get(wiki)
        if en_key:
            table_map.setdefault(en_key, r['ru'])

    (DATA / 'cat_table_map.json').write_text(
        json.dumps(table_map, ensure_ascii=False, indent=1), encoding='utf-8')
    OUT.write_text(json.dumps(articles, ensure_ascii=False, indent=1), encoding='utf-8')

    print(f'Таблица дала названий: {len(table_map)}')
    print(f'Всего записей в кэше: {len(articles)}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())