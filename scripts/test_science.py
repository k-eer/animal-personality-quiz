from playwright.sync_api import sync_playwright
import json, pathlib

URL = (pathlib.Path(__file__).resolve().parent.parent / 'download/cat-breed-quiz-science.html').as_uri()

with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 900, "height": 1150}, accept_downloads=True)
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.goto(URL, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(1000)

    page.screenshot(path="/tmp/start-science.png", full_page=False)

    page.click("#btn-start")
    page.wait_for_timeout(300)
    total = page.locator("#answers-list button").count()
    print("options per question:", total)

    for i in range(20):
        page.locator("#answers-list button").nth(i % 4).click()
        page.wait_for_timeout(250)
    page.wait_for_selector("#screen-result:not(.hidden)", timeout=15000)
    page.wait_for_timeout(5000)

    res = page.evaluate("""() => {
        const img = document.getElementById('cat-photo');
        const why = document.getElementById('why-text');
        const sci = document.getElementById('science-list');
        const traits = [...document.querySelectorAll('#traits-container > div')];
        return {
            breed: document.getElementById('result-title').textContent,
            photoVisible: !img.classList.contains('hidden') && img.naturalWidth > 0,
            errorShown: !document.getElementById('photo-error').classList.contains('hidden'),
            descWords: document.getElementById('result-description').textContent.split(/\\s+/).length,
            whyWords: why.textContent.split(/\\s+/).length,
            scienceItems: sci.children.length,
            scienceWords: sci.textContent.split(/\\s+/).length,
            traitBlocks: traits.length,
            userVals: traits.map(t => (t.textContent.match(/твой ответ: (\\d+)%/) || [])[1] || null),
            whyVisible: !document.getElementById('result-why').classList.contains('hidden'),
            nextPhoto: document.getElementById('btn-next-photo-text').textContent
        };
    }""")
    print("result", json.dumps(res, ensure_ascii=False))
    page.screenshot(path="/tmp/result-science.png", full_page=False)

    try:
        with page.expect_download(timeout=15000) as dl:
            page.click("#btn-download")
        d = dl.value
        d.save_as("/tmp/card-science.png")
        import os
        print("png ok", os.path.getsize("/tmp/card-science.png"))
    except Exception as e:
        print("png FAILED", str(e)[:150])

    print("pageerrors", errs[:5])
    b.close()
