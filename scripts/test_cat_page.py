from playwright.sync_api import sync_playwright
import json, pathlib

URL = (pathlib.Path(__file__).resolve().parent.parent / 'download/cat-breed-quiz-fixed.html').as_uri()

with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 900, "height": 1000}, accept_downloads=True)
    errs = []
    page.on("pageerror", lambda e: errs.append(f"pageerror: {e}"))
    page.goto(URL, wait_until="load")
    page.wait_for_timeout(1500)

    def check(breed_id, wait=8000):
        page.evaluate("""(id) => {
            const b = BREEDS.find(x => x.id === id);
            openedFromCatalog = false;
            openBreedCard(b, 88, false);
        }""", breed_id)
        page.wait_for_timeout(wait)
        return page.evaluate("""() => {
            const img = document.getElementById('cat-photo');
            const err = document.getElementById('photo-error');
            return {
                visible: !img.classList.contains('hidden') && img.naturalWidth > 0,
                src: img.src.slice(0, 80),
                errorShown: !err.classList.contains('hidden'),
                photos: activePhotos.length,
                cors: activePhotoCorsOk
            };
        }""")

    for bid in ["british_shorthair", "siamese", "savannah", "persian", "norwegian_forest"]:
        print(bid, json.dumps(check(bid), ensure_ascii=False))

    # проверка экспорта PNG
    page.evaluate("""() => {
        const b = BREEDS.find(x => x.id === 'british_shorthair');
        openBreedCard(b, 88, false);
    }""")
    page.wait_for_timeout(3500)
    try:
        with page.expect_download(timeout=15000) as dl:
            page.click("#btn-download")
        d = dl.value
        path = "/tmp/card-test.png"
        d.save_as(path)
        import os
        print("download ok", d.suggested_filename, os.path.getsize(path))
    except Exception as e:
        print("download FAILED", type(e).__name__, str(e)[:200])

    page.evaluate("openCatalog()")
    page.wait_for_timeout(9000)
    cat = page.evaluate("""() => {
        const imgs = [...document.querySelectorAll('#catalog-grid .cat-thumb')];
        return {
            total: document.querySelectorAll('#catalog-grid button[data-breed-id]').length,
            loaded: imgs.filter(i => i.naturalWidth > 0 && !i.classList.contains('hidden')).length
        };
    }""")
    print("catalog", json.dumps(cat))
    print("pageerrors", json.dumps(errs[:5], ensure_ascii=False))
    b.close()
