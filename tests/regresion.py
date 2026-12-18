"""Prueba local de la caja en Chromium. Todas las solicitudes quedan interceptadas."""

from datetime import datetime, timedelta, timezone
from pathlib import Path
import re
import shutil

from playwright.sync_api import expect, sync_playwright


ORIGEN = "https://prueba.invalid/Caja/"
HTML = Path(__file__).resolve().parents[1] / "index.html"
AHORA = datetime(2026, 5, 12, 15, 30, tzinfo=timezone(timedelta(hours=-5)))


def interceptar(ruta):
    if ruta.request.url == ORIGEN:
        ruta.fulfill(path=HTML, content_type="text/html")
    else:
        # Incluye los SDK, las fuentes y cualquier intento de acceder a Firebase.
        ruta.abort()


def muestra():
    dias = {}

    def venta(hora, total, metodo, ayer=False, **datos):
        t = AHORA.replace(hour=hora, minute=10) - timedelta(days=int(ayer))
        fecha = t.date().isoformat()
        dia = dias.setdefault(fecha, {"fecha": fecha, "ventas": {}})
        uid = str(int(t.timestamp() * 1000))
        dia["ventas"][uid] = {
            "id": uid, "fecha": fecha, "t": int(uid), "estado": "ok",
            "metodo": metodo, "sub": total, "total": total,
            "recibido": total, "vuelto": 0, "fac": None,
            "items": [{"p": "d01", "n": "Copia B/N carta", "q": 1, "u": total}],
            **datos,
        }

    venta(9, 5000, "Efectivo", ayer=True)
    venta(18, 100000, "Nequi", ayer=True)
    venta(11, 10000, "Mixto", pagos=[
        {"m": "Efectivo", "v": 4000}, {"m": "Nequi", "v": 6000}
    ])
    venta(14, 80000, "Efectivo", estado="anulada")
    return {
        "days": dias,
        "prods": [{"id": "d01", "precio": 200, "tramos": [{"min": 10, "precio": 150}]}],
    }


def probar(p):
    p.clock.set_fixed_time(AHORA)
    p.goto(ORIGEN)
    p.evaluate("v => localStorage.setItem('papelcalc.v1', JSON.stringify(v))", muestra())
    p.locator("#bLocal").click()
    expect(p.locator('#qFreq [data-pid="d01"] .sold')).to_have_text("0 vendidas")
    expect(p.locator("#qSummary b")).to_have_text("$ 10.000")
    expect(p.locator("#qSummary .delta")).to_have_text("↑ 100 %")
    p.locator('.tabs a[href="#historial"]').click()
    for campo, valor in [("total", 10000), ("ef", 4000), ("dg", 6000), ("n", 1)]:
        texto = p.locator(f"#kpis [data-stat={campo}] b").inner_text()
        assert int(re.sub(r"\D", "", texto)) == valor
    expect(p.locator("#kpis [data-stat=dg] .delta")).to_have_text("Sin base")
    p.locator("#byM .dlr", has_text="Nequi").click()
    expect(p.locator(".drill button")).to_have_count(1)
    p.keyboard.press("Escape")

    p.keyboard.press("Alt+1")
    expect(p.locator("#v-rapida")).to_be_visible()
    p.keyboard.type("3*1500+200")
    expect(p.locator("#qRs")).to_have_text("$ 4.700")
    p.keyboard.press("n")
    expect(p.locator("#qRs")).to_have_text("$ 0")
    p.keyboard.press("PageUp")
    expect(p.locator("#qRs")).to_have_text("$ 4.700")
    p.keyboard.press("F2")
    expect(p.locator("#search")).to_be_focused()
    p.locator("#search").fill("10 copia bn carta")
    p.keyboard.press("Enter")
    expect(p.locator("#tot")).to_have_text("$ 1.500")
    ficha = p.locator('#grid [data-pid="d01"]')
    expect(ficha).to_have_class(re.compile(r"\bin-ticket\b"))
    assert ficha.evaluate("""card => {
        const nombre = getComputedStyle(card.querySelector('.cn'))
        const precio = getComputedStyle(card.querySelector('.cp'))
        const recibo = getComputedStyle(document.querySelector('#lines .nm'))
        return parseFloat(nombre.fontSize) > parseFloat(precio.fontSize)
            && nombre.color !== precio.color && nombre.color === recibo.color
    }""")
    p.locator('#dtoT [data-v="%"]').click()
    p.locator("#dto").fill("10")
    expect(p.locator("#tot")).to_have_text("$ 1.350")
    expect(p.locator("#rSub")).to_have_text("$ 1.500")
    expect(p.locator("#mTot")).to_have_text("$ 1.350")
    p.locator("#mixOn").click()
    p.locator("#mixV").fill("350")
    p.locator("#rec").fill("2000")
    expect(p.locator("#vuV")).to_have_text("$ 1.000")
    p.reload()
    p.locator("#bLocal").click()
    expect(p.locator("#tot")).to_have_text("$ 1.350")
    vendidas = p.locator('#grid [data-pid="d01"] .sold')
    expect(vendidas).to_have_text("0 vendidas")
    p.keyboard.press("F4")
    expect(vendidas).to_have_text("10 vendidas")
    expect(p.locator("#grid .in-ticket")).to_have_count(0)
    expect(p.locator("#hTot")).to_have_text("$ 11.350")
    p.keyboard.press("F8")
    expect(p.locator("#iPv")).to_contain_text("FAC-0001")
    p.keyboard.press("Escape")

    p.locator('#grid [data-pid="d01"]').click()
    p.locator("#fiaBtn").click()
    p.locator("#fdN").fill("Prueba local")
    p.locator("#fdA").fill("50")
    p.locator("#fdF .pri").click()
    expect(vendidas).to_have_text("11 vendidas")
    p.keyboard.press("Alt+1")
    expect(p.locator('#qFreq [data-pid="d01"] .sold')).to_have_text("11 vendidas")
    p.keyboard.press("Alt+4")
    expect(p.locator("#fK .main b")).to_have_text("$ 150")
    p.locator("[data-pay]").click()
    p.locator("#pyF .pri").click()
    expect(p.locator("#fK .main b")).to_have_text("$ 0")

    p.set_viewport_size({"width": 390, "height": 844})
    p.evaluate("location.hash='caja'")
    expect(ficha).to_be_in_viewport()
    ficha.click()
    p.locator("#jumpReceipt").click()
    expect(p.locator("#lines .nm")).to_be_in_viewport()
    p.locator("#backCatalog").click()
    expect(ficha).to_be_in_viewport()
    p.locator("#jumpTicket").click()
    expect(p.locator("#tot")).to_be_in_viewport()

    for ancho, alto in [(320, 640), (390, 844), (820, 1080), (1366, 768)]:
        p.set_viewport_size({"width": ancho, "height": alto})
        for vista in ["caja", "rapida", "historial", "clientes", "fiados", "precios", "ajustes"]:
            p.evaluate("v => location.hash = v", vista)
            expect(p.locator(f"#v-{vista}")).to_be_visible()
            assert p.locator(".view.on").evaluate("el => el.scrollWidth <= el.clientWidth + 1")
    assert p.evaluate("document.getAnimations().length") == 0
    ids = p.locator("[id]").evaluate_all("els => els.map(el => el.id)")
    assert len(set(ids)) == len(ids)


if __name__ == "__main__":
    with sync_playwright() as pw:
        navegador = pw.chromium.launch(executable_path=shutil.which("chromium"))
        contexto = navegador.new_context(
            locale="es-CO", timezone_id="America/Bogota",
            service_workers="block", reduced_motion="reduce",
        )
        contexto.route("**/*", interceptar)
        pagina = contexto.new_page()
        errores = []
        pagina.on("pageerror", lambda error: errores.append(str(error)))
        try:
            probar(pagina)
            assert not errores, errores
            print("Pruebas locales de PapelCalc completadas.")
        finally:
            navegador.close()
