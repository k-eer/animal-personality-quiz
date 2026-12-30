from playwright.sync_api import sync_playwright
import json, pathlib

URL = (pathlib.Path(__file__).resolve().parent.parent / 'download/cat-breed-quiz-fixed.html').as_uri()

with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 900, "height": 1100})
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.goto(URL, wait_until="load")
    page.wait_for_timeout(1000)

    page.evaluate("""() => {
        const b = BREEDS.find(x => x.id === 'savannah');
        openedFromCatalog = false;
        openBreedCard(b, 91, false);
    }""")
    page.wait_for_timeout(6000)
    page.screenshot(path="/tmp/card.png", full_page=False)

    page.evaluate("openCatalog()")
    page.wait_for_timeout(14000)
    info = page.evaluate("""() => {
        const items = [...document.querySelectorAll('#catalog-grid button[data-breed-id]')];
        return {
            total: items.length,
            loaded: items.filter(i => { const im = i.querySelector('.cat-thumb'); return im && im.naturalWidth > 0 && !im.classList.contains('hidden'); }).length,
            broken: items.filter(i => { const im = i.querySelector('.cat-thumb'); return im && im.classList.contains('hidden'); }).map(i => i.dataset.breedId)
        };
    }""")
    print("catalog", json.dumps(info, ensure_ascii=False))
    page.screenshot(path="/tmp/catalog.png", full_page=False)
    print("pageerrors", errs[:3])
    b.close()
