from playwright.sync_api import sync_playwright
import json, pathlib

URL = (pathlib.Path(__file__).resolve().parent.parent / 'download/cat-breed-quiz-fixed.html').as_uri()

with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 900, "height": 1100}, accept_downloads=True)
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.goto(URL, wait_until="load")
    page.wait_for_timeout(800)

    # полный проход теста
    page.click("#btn-start")
    page.wait_for_timeout(300)
    for i in range(10):
        page.locator("#answers-list button").first.click()
        page.wait_for_timeout(350)
    page.wait_for_selector("#screen-result:not(.hidden)", timeout=10000)
    page.wait_for_timeout(5000)

    res = page.evaluate("""() => {
        const img = document.getElementById('cat-photo');
        const runner = [...document.querySelectorAll('#runner-ups-list .runner-img')];
        return {
            breed: document.getElementById('result-title').textContent,
            photoVisible: !img.classList.contains('hidden') && img.naturalWidth > 0,
            photoW: img.naturalWidth,
            errorShown: !document.getElementById('photo-error').classList.contains('hidden'),
            runners: runner.length,
            runnersLoaded: runner.filter(i => i.naturalWidth > 0 && !i.classList.contains('hidden')).length,
            downloadEnabled: !document.getElementById('btn-download').disabled
        };
    }""")
    print("result", json.dumps(res, ensure_ascii=False))
    page.screenshot(path="/tmp/quiz-result.png", full_page=False)

    try:
        with page.expect_download(timeout=15000) as dl:
            page.click("#btn-download")
        d = dl.value
        d.save_as("/tmp/quiz-card.png")
        import os
        print("png ok", os.path.getsize("/tmp/quiz-card.png"))
    except Exception as e:
        print("png FAILED", str(e)[:150])

    print("pageerrors", errs[:3])
    b.close()
