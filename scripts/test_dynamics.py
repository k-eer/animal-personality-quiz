# -*- coding: utf-8 -*-
"""Проверка динамического слоя: частицы, каскад карточек, счётчики, конфетти, reduced-motion."""
import json
import pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = (ROOT / 'download/animal-personality-quiz.html').as_uri()
OUT = pathlib.Path('/tmp/dynamics')
OUT.mkdir(parents=True, exist_ok=True)

report = {}
errors = []


def attach(page):
    page.on('pageerror', lambda e: errors.append(f'pageerror: {e}'))
    page.on('console', lambda m: errors.append(f'console {m.type}: {m.text}') if m.type == 'error' else None)


with sync_playwright() as p:
    browser = p.chromium.launch()

    # ---------- обычный режим ----------
    page = browser.new_page(viewport={'width': 900, 'height': 1000})
    attach(page)
    page.goto(URL)
    page.wait_for_timeout(1300)

    report['particles'] = page.locator('#particles .particle').count()
    report['ambient'] = page.locator('.ambient-layer').count()
    report['card_delays'] = page.eval_on_selector_all(
        '.species-card-in', 'els => els.map(e => getComputedStyle(e).animationDelay)')
    report['overflow_x'] = page.evaluate(
        '() => document.documentElement.scrollWidth - document.documentElement.clientWidth')
    page.screenshot(path=str(OUT / '01-start.png'), full_page=True)

    page.click('#species-grid [data-start="cats"]')
    page.wait_for_timeout(600)
    report['progress'] = page.eval_on_selector('#progress-bar', 'e => e.style.width')
    report['answer_delays'] = page.eval_on_selector_all(
        '#answers-list .answer-btn', 'els => els.map(e => getComputedStyle(e).animationDelay)')
    page.screenshot(path=str(OUT / '02-quiz.png'))

    for _ in range(30):
        if page.locator('#screen-result').is_visible():
            break
        btn = page.locator('#answers-list .answer-btn').first
        if btn.count() == 0 or not btn.is_visible():
            break
        btn.dispatch_event('click')  # анимированная кнопка: клик без actionability-проверок
        page.wait_for_timeout(230)

    page.wait_for_timeout(500)
    assert page.locator('#screen-result').is_visible(), 'результат не показан'

    # шкалы докручиваются: снимаем значение сразу и позже
    report['traits_early'] = page.eval_on_selector_all(
        '#traits-container span[id^="val-"]', 'els => els.map(e => e.textContent)')

    # конфетти живут несколько секунд — меряем сразу после результата
    report['confetti_pixels'] = page.evaluate("""() => {
        const c = document.getElementById('confetti-canvas');
        if (!c) return -1;
        const ctx = c.getContext('2d');
        const d = ctx.getImageData(0, 0, c.width, Math.min(c.height, 1400)).data;
        let n = 0;
        for (let i = 3; i < d.length; i += 4) if (d[i] > 0) n++;
        return n;
    }""")
    page.wait_for_timeout(1200)
    report['match'] = page.locator('#match-num').inner_text()
    report['traits_final'] = page.eval_on_selector_all(
        '#traits-container span[id^="val-"]', 'els => els.map(e => e.textContent)')
    page.screenshot(path=str(OUT / '03-result.png'), full_page=True)

    # каталог: каскад карточек
    page.click('#btn-open-catalog-result')
    page.wait_for_timeout(900)
    report['catalog_cards'] = page.locator('#catalog-grid > *').count()
    report['catalog_stagger'] = page.eval_on_selector_all(
        '#catalog-grid .catalog-card-in', 'els => els.slice(0, 3).map(e => getComputedStyle(e).animationDelay)')
    page.screenshot(path=str(OUT / '04-catalog.png'))
    page.close()

    # ---------- режим "меньше движения" ----------
    ctx2 = browser.new_context(viewport={'width': 900, 'height': 1000}, reduced_motion='reduce')
    page2 = ctx2.new_page()
    attach(page2)
    page2.goto(URL)
    page2.wait_for_timeout(900)
    report['reduced_particles'] = page2.locator('#particles .particle').count()

    page2.click('#species-grid [data-start="dogs"]')
    page2.wait_for_timeout(400)
    for _ in range(30):
        if page2.locator('#screen-result').is_visible():
            break
        btn = page2.locator('#answers-list .answer-btn').first
        if btn.count() == 0 or not btn.is_visible():
            break
        btn.dispatch_event('click')  # анимированная кнопка: клик без actionability-проверок
        page2.wait_for_timeout(180)
    page2.wait_for_timeout(400)
    report['reduced_match_immediate'] = page2.locator('#match-num').inner_text()
    report['reduced_confetti'] = page2.evaluate("""() => {
        const c = document.getElementById('confetti-canvas');
        const ctx = c.getContext('2d');
        const d = ctx.getImageData(0, 0, c.width, Math.min(c.height, 1400)).data;
        let n = 0;
        for (let i = 3; i < d.length; i += 4) if (d[i] > 0) n++;
        return n;
    }""")
    ctx2.close()
    browser.close()

print(json.dumps(report, ensure_ascii=False, indent=1))
print('ERRORS:', json.dumps(errors, ensure_ascii=False, indent=1))

if errors:
    raise SystemExit(1)
