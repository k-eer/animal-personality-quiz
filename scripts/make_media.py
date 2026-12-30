# Генерирует скриншоты и демо-GIF для README репозитория
import pathlib, shutil
from playwright.sync_api import sync_playwright

SRC = (pathlib.Path(__file__).resolve().parent.parent / 'download/cat-breed-quiz-science.html').as_uri()
OUT = pathlib.Path(__file__).resolve().parent.parent / 'docs'
OUT.mkdir(parents=True, exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 860, "height": 980}, record_video_dir=str(OUT / "_video"), record_video_size={"width": 560, "height": 640})
    page = ctx.new_page()
    page.route("**/fonts.googleapis.com/**", lambda r: r.abort())
    page.route("**/fonts.gstatic.com/**", lambda r: r.abort())
    page.goto(SRC, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(900)

    page.screenshot(path=str(OUT / "screen-start.png"))

    page.click("#btn-start")
    page.wait_for_timeout(400)
    page.screenshot(path=str(OUT / "screen-quiz.png"))

    # 4 вопроса для видеоролика
    for i in range(4):
        page.locator("#answers-list button").nth(i % 4).click()
        page.wait_for_timeout(450)

    # быстрый переход к результату
    page.evaluate("finishQuiz()")
    page.wait_for_timeout(2600)
    page.screenshot(path=str(OUT / "screen-result.png"), full_page=False)

    page.evaluate("""() => { const t=document.getElementById('result-science'); if(t) t.scrollIntoView(); }""")
    page.wait_for_timeout(700)
    page.evaluate("""() => { const t=document.getElementById('traits-container'); if(t) t.scrollIntoView(); }""")
    page.wait_for_timeout(700)

    page.evaluate("openCatalog()")
    page.wait_for_timeout(2500)
    page.screenshot(path=str(OUT / "screen-catalog.png"))

    ctx.close()
    b.close()

# склеиваем видео в GIF
video = next((OUT / "_video").glob("*.webm"))
print("video:", video)
