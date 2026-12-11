import json
import re
from playwright.sync_api import sync_playwright
from playwright_stealth import Stealth

URL = "https://www.tuttocampo.it/Lombardia/CO/Promozione/GironeD/Classifica"

with Stealth().use_sync(sync_playwright()) as p:
    browser = p.chromium.launch(
        headless=True,
        args=["--disable-blink-features=AutomationControlled", "--no-sandbox"]
    )
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
        locale="it-IT",
        viewport={"width": 1366, "height": 900}
    )
    page = context.new_page()
    page.goto(URL, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(8000)

    print("TITOLO PAGINA:", page.title())

    # Prova a chiudere eventuali banner cookie
    for parola in ["Accetta", "Accetto", "Acconsento", "Continua senza accettare"]:
        try:
            page.locator(f"button:has-text('{parola}')").first.click(timeout=2000)
            page.wait_for_timeout(1500)
            break
        except:
            pass

    # Estrae prima da eventuali <table> HTML
    righe = page.evaluate("""() => {
        const tables = Array.from(document.querySelectorAll('table'));
        let target = tables.find(t => t.innerText.toUpperCase().includes('BRIANZA'));
        if (!target) return [];
        return Array.from(target.querySelectorAll('tr')).map(tr =>
            Array.from(tr.querySelectorAll('th, td')).map(td => td.innerText.trim().replace(/\\s+/g, ' '))
        ).filter(r => r.length >= 3);
    }""")

    # Fallback: se Tuttocampo usa <div> invece di <table>, legge il testo visibile della classifica
    if not righe:
        testo = page.inner_text("body")
        linee = [l.strip() for l in testo.split("\n") if l.strip()]
        estratte = [["#", "Squadra", "PT"]]
        for i in range(len(linee) - 2):
            if linee[i].isdigit() and 1 <= int(linee[i]) <= 20:
                squadra = linee[i + 1]
                punti = linee[i + 2]
                if not squadra.isdigit() and punti.isdigit() and len(squadra) > 2:
                    estratte.append([linee[i], squadra, punti])
        if len(estratte) > 5:
            righe = estratte

    print("RIGHE TROVATE:", len(righe))
    browser.close()

with open("classifica.json", "w", encoding="utf-8") as f:
    json.dump(righe, f, ensure_ascii=False, indent=2)
