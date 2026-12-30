# -*- coding: utf-8 -*-
"""Генерирует медиа для репозитория: GIF-демо, скриншоты, hero-обложку и OG-картинку.

Запуск:
    python3 scripts/make_media.py
Результат:
    docs/demo.gif, docs/screen-*.png, docs/hero.png, docs/og.png
"""
import pathlib
import subprocess
import sys

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / 'docs'
DOCS.mkdir(parents=True, exist_ok=True)
SITE = ROOT / 'index.html'

HERO_HTML = """<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Nunito:wght@800;900&display=swap" rel="stylesheet">
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { width: 1200px; height: 420px; font-family: Inter, system-ui, sans-serif; overflow: hidden; }
  .wrap { position: relative; width: 1200px; height: 420px; display: flex; align-items: center;
          padding: 0 64px; background: linear-gradient(120deg, #FFFDF9 0%, #FDF6EC 45%, #F8E8D4 100%); }
  .blob { position: absolute; border-radius: 50%; filter: blur(46px); }
  .b1 { width: 380px; height: 380px; right: -70px; top: -110px; background: rgba(229,138,101,.42); }
  .b2 { width: 300px; height: 300px; right: 190px; bottom: -130px; background: rgba(240,212,180,.75); }
  .b3 { width: 240px; height: 240px; left: -90px; bottom: -120px; background: rgba(92,71,61,.16); }
  .left { position: relative; z-index: 2; width: 640px; }
  .eyebrow { display: inline-block; padding: 7px 16px; border-radius: 999px; font-size: 15px; font-weight: 600;
             color: #C05B36; background: rgba(229,138,101,.16); border: 1px solid rgba(229,138,101,.4); }
  h1 { font-family: Nunito, system-ui, sans-serif; font-size: 64px; line-height: 1.04; color: #2A1F1A;
       margin: 18px 0 12px; font-weight: 900; letter-spacing: -1.5px; }
  h1 span { color: #D9724B; }
  .sub { font-size: 19px; color: #5C473D; opacity: .85; line-height: 1.45; max-width: 540px; }
  .stats { display: flex; gap: 10px; margin-top: 26px; }
  .chip { display: flex; align-items: center; gap: 7px; padding: 9px 15px; border-radius: 14px;
          background: rgba(255,253,249,.9); border: 1px solid rgba(240,212,180,.85); font-size: 15px;
          font-weight: 600; color: #3E2F28; box-shadow: 0 6px 16px -10px rgba(92,71,61,.4); }
  .right { position: relative; z-index: 2; flex: 1; display: flex; align-items: center; justify-content: center; }
  .paws { font-size: 120px; line-height: 1; filter: drop-shadow(0 18px 26px rgba(92,71,61,.28)); }
  .ring { position: absolute; width: 330px; height: 330px; border-radius: 50%;
          border: 2px dashed rgba(217,114,75,.42); animation: spin 26s linear infinite; }
  @keyframes spin { to { transform: rotate(360deg); } }
  .dot { position: absolute; font-size: 34px; }
  .d1 { top: 8px; left: 42px; }
  .d2 { bottom: 4px; right: 26px; }
  .d3 { top: 46%; right: -6px; }
</style></head>
<body>
  <div class="wrap">
    <div class="blob b1"></div><div class="blob b2"></div><div class="blob b3"></div>
    <div class="left">
      <span class="eyebrow">🐾 Научно мотивированные тесты личности</span>
      <h1>Кто ты <span>из животных</span>?</h1>
      <p class="sub">Пять тестов о характере: кошки, собаки, лошади, кролики и попугаи. Отвечаешь про себя — получаешь породу с похожим профилем.</p>
      <div class="stats">
        <div class="chip">🐾 5 тестов</div>
        <div class="chip">🏷 742 породы и вида</div>
        <div class="chip">📚 Научная база</div>
      </div>
    </div>
    <div class="right">
      <div class="ring"></div>
      <div class="paws">🐾</div>
      <div class="dot d1">🐈</div><div class="dot d2">🐕</div><div class="dot d3">🦜</div>
    </div>
  </div>
</body></html>"""

OG_HTML = """<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Nunito:wght@800;900&display=swap" rel="stylesheet">
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { width: 1200px; height: 630px; font-family: Inter, system-ui, sans-serif; overflow: hidden; }
  .wrap { position: relative; width: 1200px; height: 630px; display: flex; flex-direction: column;
          justify-content: center; padding: 0 84px; background: linear-gradient(130deg, #FFFDF9 0%, #FDF6EC 40%, #F8E8D4 100%); }
  .blob { position: absolute; border-radius: 50%; filter: blur(58px); }
  .b1 { width: 460px; height: 460px; right: -90px; top: -120px; background: rgba(229,138,101,.45); }
  .b2 { width: 360px; height: 360px; right: 250px; bottom: -170px; background: rgba(240,212,180,.8); }
  h1 { position: relative; font-family: Nunito, system-ui, sans-serif; font-size: 84px; line-height: 1.02;
       color: #2A1F1A; font-weight: 900; letter-spacing: -2px; }
  h1 span { color: #D9724B; }
  .sub { position: relative; font-size: 26px; color: #5C473D; opacity: .85; margin-top: 18px; max-width: 760px; line-height: 1.4; }
  .row { position: relative; display: flex; gap: 14px; margin-top: 40px; }
  .chip { padding: 14px 22px; border-radius: 18px; background: rgba(255,253,249,.92);
          border: 1px solid rgba(240,212,180,.9); font-size: 22px; font-weight: 600; color: #3E2F28;
          box-shadow: 0 10px 24px -14px rgba(92,71,61,.45); }
  .paw { position: absolute; right: 70px; bottom: 40px; font-size: 150px; filter: drop-shadow(0 20px 30px rgba(92,71,61,.3)); }
</style></head>
<body>
  <div class="wrap">
    <div class="blob b1"></div><div class="blob b2"></div>
    <h1>Кто ты <span>из животных</span>?</h1>
    <p class="sub">5 тестов о характере · 742 породы и вида · научная база</p>
    <div class="row">
      <div class="chip">🐈 Кошки</div><div class="chip">🐕 Собаки</div><div class="chip">🐴 Лошади</div>
      <div class="chip">🐰 Кролики</div><div class="chip">🦜 Попугаи</div>
    </div>
    <div class="paw">🐾</div>
  </div>
</body></html>"""


def run_to_result(page):
    '''Проходим тест кликами по первому варианту до экрана результата.'''
    for _ in range(40):
        if page.locator('#screen-result').is_visible():
            return True
        btn = page.locator('#answers-list .answer-btn').first
        if btn.count() == 0 or not btn.is_visible():
            break
        btn.dispatch_event('click')
        page.wait_for_timeout(260)
    return page.locator('#screen-result').is_visible()


def make_gif():
    video_dir = DOCS / '_video'
    video_dir.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={'width': 880, 'height': 1000}, record_video_dir=str(video_dir),
                            record_video_size={'width': 660, 'height': 760})
        page = ctx.new_page()
        page.goto(SITE.as_uri())
        page.wait_for_timeout(2200)          # фон и частицы
        page.click('#species-grid [data-start="cats"]')
        page.wait_for_timeout(900)
        for i in range(3):
            page.locator('#answers-list .answer-btn').nth(i % 3).dispatch_event('click')
            page.wait_for_timeout(700)
        run_to_result(page)
        page.wait_for_timeout(1800)          # конфетти и счётчики
        page.click('#btn-open-catalog-result')
        page.wait_for_timeout(1600)
        ctx.close()
        b.close()
    video = next(video_dir.glob('*.webm'))
    gif = DOCS / 'demo.gif'
    subprocess.run([
        'ffmpeg', '-y', '-i', str(video),
        '-vf', 'fps=10,scale=500:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse=dither=bayer:bayer_scale=3',
        '-loop', '0', str(gif)
    ], check=True, capture_output=True)
    for f in video_dir.glob('*'):
        f.unlink()
    video_dir.rmdir()
    print(f'GIF: {gif.name} — {gif.stat().st_size / 1024:.0f} КБ')


def make_screens():
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={'width': 900, 'height': 1100}, device_scale_factor=1.5)
        page.goto(SITE.as_uri())
        page.wait_for_timeout(2000)
        page.screenshot(path=str(DOCS / 'screen-start.png'), full_page=True)

        page.click('#species-grid [data-start="dogs"]')
        page.wait_for_timeout(1000)
        page.screenshot(path=str(DOCS / 'screen-quiz.png'))

        run_to_result(page)
        page.wait_for_timeout(2600)
        page.screenshot(path=str(DOCS / 'screen-result.png'))

        page.click('#btn-open-catalog-result')
        page.wait_for_timeout(2400)
        page.screenshot(path=str(DOCS / 'screen-catalog.png'))
        b.close()
    print('скриншоты готовы')


def make_covers():
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={'width': 1200, 'height': 420}, device_scale_factor=1)
        page.set_content(HERO_HTML, wait_until='networkidle')
        page.wait_for_timeout(1200)
        page.screenshot(path=str(DOCS / 'hero.png'))

        page2 = b.new_page(viewport={'width': 1200, 'height': 630}, device_scale_factor=1)
        page2.set_content(OG_HTML, wait_until='networkidle')
        page2.wait_for_timeout(1200)
        page2.screenshot(path=str(DOCS / 'og.png'))
        b.close()
    print('hero.png и og.png готовы')


if __name__ == '__main__':
    make_screens()
    make_covers()
    make_gif()
