import json
from playwright.sync_api import sync_playwright

URL = "https://www.tuttocampo.it/Lombardia/CO/Promozione/GironeD/Classifica"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        locale="it-IT",
        viewport={"width": 1280, "height": 900}
    )
    page = context.new_page()
    page.goto(URL, wait_until="networkidle", timeout=60000)

    # Chiude eventuale banner cookie se presente
    for btn_text in ["Accetta", "Accetto", "Acconsento", "Continua"]:
        try:
            page.get_by_role("button", name=btn_text).first.click(timeout=2000)
            break
        except:
            pass

    page.wait_for_timeout(3000)

    righe = page.evaluate("""() => {
        // Cerca prima le tabelle standard
        const tables = Array.from(document.querySelectorAll('table'));
        let target = tables.find(t => t.innerText.toUpperCase().includes('BRIANZA'));
        if (target) {
            return Array.from(target.querySelectorAll('tr')).map(tr =>
                Array.from(tr.querySelectorAll('th, td')).map(td => td.innerText.trim().replace(/\\s+/g, ' '))
            ).filter(r => r.length >= 3);
        }

        // Se Tuttocampo usa righe <div> anziché <table>, estrae direttamente le righe classifica
        const rows = Array.from(document.querySelectorAll('[class*="classifica"] tr, [class*="row"], .team-row'));
        const res = [['#', 'Squadra', 'PT']];
        rows.forEach(r => {
            const cols = Array.from(r.children).map(c => c.innerText.trim().replace(/\\s+/g, ' ')).filter(Boolean);
            if (cols.length >= 3 && !isNaN(parseInt(cols[0]))) {
                res.push(cols);
            }
        });
        return res.length > 1 ? res : [];
    }""")
    browser.close()

with open("classifica.json", "w", encoding="utf-8") as f:
    json.dump(righe, f, ensure_ascii=False, indent=2)
