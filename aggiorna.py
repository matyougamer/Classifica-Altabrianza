import json
from playwright.sync_api import sync_playwright

URL = "https://app.sprintesport.it/competizione/2026-2027-calcio-regionali-lombardia-promozione-girone-d-1-41-2-4?view=classifica"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
        locale="it-IT",
        viewport={"width": 1366, "height": 900}
    )
    page = context.new_page()
    page.goto(URL, wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(4000)

    # Chiude eventuale banner cookie se presente
    for parola in ["Accetta", "Accetto", "Acconsento", "Continua"]:
        try:
            page.locator(f"button:has-text('{parola}')").first.click(timeout=2000)
            page.wait_for_timeout(1000)
            break
        except:
            pass

    print("TITOLO PAGINA:", page.title())

    righe = page.evaluate("""() => {
        // 1. Cerca eventuale tabella HTML standard
        const tables = Array.from(document.querySelectorAll('table'));
        let target = tables.find(t => t.innerText.toUpperCase().includes('BRIANZA'));
        if (target) {
            return Array.from(target.querySelectorAll('tr')).map(tr =>
                Array.from(tr.querySelectorAll('th, td')).map(td => td.innerText.trim().replace(/\\s+/g, ' '))
            ).filter(r => r.length >= 3);
        }

        // 2. Fallback per layout moderno (app.sprintesport.it usa spesso div/grid)
        const testo = document.body.innerText;
        const linee = testo.split('\\n').map(l => l.trim()).filter(Boolean);
        const estratte = [['#', 'Squadra', 'PT']];
        for (let i = 0; i < linee.length - 2; i++) {
            const pos = parseInt(linee[i], 10);
            if (!isNaN(pos) && String(pos) === linee[i] && pos >= 1 && pos <= 20) {
                const squadra = linee[i + 1];
                const punti = linee[i + 2];
                if (isNaN(parseInt(squadra, 10)) && !isNaN(parseInt(punti, 10)) && squadra.length > 2) {
                    estratte.push([String(pos), squadra, punti]);
                }
            }
        }
        return estratte.length > 5 ? estratte : [];
    }""")

    print("RIGHE TROVATE:", len(righe))
    browser.close()

with open("classifica.json", "w", encoding="utf-8") as f:
    json.dump(righe, f, ensure_ascii=False, indent=2)
