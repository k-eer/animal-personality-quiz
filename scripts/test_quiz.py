import json
import pathlib
from playwright.sync_api import sync_playwright

URL = (pathlib.Path(__file__).resolve().parent.parent / 'download/animal-personality-quiz.html').as_uri()
OUT = pathlib.Path('/tmp/render')
OUT.mkdir(parents=True, exist_ok=True)

SPECIES = ['cats', 'dogs', 'horses', 'rabbits', 'parrots']
results = {}
errors = []

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={'width': 900, 'height': 1000}, device_scale_factor=1)
    page.on('console', lambda m: errors.append(f'console {m.type}: {m.text}') if m.type == 'error' else None)
    page.on('pageerror', lambda e: errors.append(f'pageerror: {e}'))

    page.goto(URL)
    page.wait_for_timeout(1200)
    page.screenshot(path=str(OUT / '01-start.png'), full_page=True)

    cards = page.locator('#species-grid .species-card')
    assert cards.count() == 5, f'expected 5 species cards, got {cards.count()}'

    for idx, sid in enumerate(SPECIES):
        page.click(f'#species-grid [data-start="{sid}"]')
        page.wait_for_timeout(400)
        assert page.locator('#screen-quiz').is_visible(), f'{sid}: quiz not visible'
        if idx == 0:
            page.screenshot(path=str(OUT / '02-question.png'), full_page=True)

        # отвечаем первым вариантом на каждый вопрос
        for _ in range(30):
            if page.locator('#screen-result').is_visible():
                break
            btn = page.locator('#answers-list .answer-btn').first
            if btn.count() == 0 or not btn.is_visible():
                break
            btn.dispatch_event('click')  # анимированная кнопка: клик без actionability-проверок
            page.wait_for_timeout(260)

        page.wait_for_timeout(900)
        assert page.locator('#screen-result').is_visible(), f'{sid}: result not visible'
        title = page.locator('#result-title').inner_text()
        science = page.locator('#science-list li').count()
        traits = page.locator('#traits-container > div').count()
        results[sid] = {'title': title, 'science': science, 'traits': traits}
        if idx == 0:
            page.screenshot(path=str(OUT / '03-result-cats.png'), full_page=True)
        if idx == 1:
            page.screenshot(path=str(OUT / '04-result-dogs.png'), full_page=True)

        # каталог этого вида
        page.click('#btn-open-catalog-result')
        page.wait_for_timeout(700)
        assert page.locator('#screen-catalog').is_visible(), f'{sid}: catalog not visible'
        items = page.locator('#catalog-grid > *').count()
        results[sid]['catalog_items'] = items
        if idx == 1:
            page.screenshot(path=str(OUT / '05-catalog-dogs.png'), full_page=True)

        # домой через бренд
        page.click('#btn-catalog-home')
        page.wait_for_timeout(400)

    browser.close()

print(json.dumps(results, ensure_ascii=False, indent=1))
print('ERRORS:', json.dumps(errors, ensure_ascii=False, indent=1))

if errors:
    raise SystemExit(1)
