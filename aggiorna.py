import json
from playwright.sync_api import sync_playwright

URL = "https://www.tuttocampo.it/Lombardia/CO/Promozione/GironeD/Classifica"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        locale="it-IT"
    )
    page = context.new_page()
    page.goto(URL, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(4000)

    righe = page.evaluate("""() => {
        const tables = Array.from(document.querySelectorAll('table'));
        const target = tables.find(t => t.innerText.toUpperCase().includes('BRIANZA')) || tables[0];
        if (!target) return [];
        return Array.from(target.querySelectorAll('tr')).map(tr =>
            Array.from(tr.querySelectorAll('th, td')).map(td => td.innerText.trim().replace(/\\s+/g, ' '))
        ).filter(r => r.length >= 3);
    }""")
    browser.close()

with open("classifica.json", "w", encoding="utf-8") as f:
    json.dump(righe, f, ensure_ascii=False, indent=2)
