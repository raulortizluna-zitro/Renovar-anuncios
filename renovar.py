import os
import random
import sys
import time

from playwright.sync_api import sync_playwright

EMAIL = os.environ["MA_EMAIL"]
PASSWORD = os.environ["MA_PASSWORD"]

LOGIN_URL = "https://www.milanuncios.com/login"
ADS_URL = "https://www.milanuncios.com/mis-anuncios/"
SEL_COOKIES = "button:has-text('Aceptar')"
SEL_EMAIL = "input[type='email']"
SEL_PASSWORD = "input[type='password']"
SEL_SUBMIT = "button[type='submit']"
SEL_RENEW = "button:has-text('Renovar')"


def pausa(a=2, b=5):
    time.sleep(random.uniform(a, b))


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(
            locale="es-ES",
            viewport={"width": 1280, "height": 900},
        )
        page = ctx.new_page()
        try:
            page.goto(LOGIN_URL, wait_until="domcontentloaded")
            pausa()
            try:
                page.click(SEL_COOKIES, timeout=5000)
            except Exception:
                pass
            page.fill(SEL_EMAIL, EMAIL, timeout=10000)
            pausa(1, 2)
            page.fill(SEL_PASSWORD, PASSWORD)
            pausa(1, 2)
            page.click(SEL_SUBMIT)
            page.wait_for_load_state("networkidle")
            pausa()

            page.goto(ADS_URL, wait_until="networkidle")
            pausa()

            total = page.locator(SEL_RENEW).count()
            print(f"Botones 'Renovar' encontrados: {total}")
            renovados = 0
            for i in range(total):
                b = page.locator(SEL_RENEW).nth(i)
                if b.is_visible() and b.is_enabled():
                    b.click()
                    renovados += 1
                    print(f"Renovado {renovados}")
                    pausa(3, 7)
            print(f"Listo. Renovados: {renovados}/{total}")
            page.screenshot(path="resultado.png", full_page=True)
        except Exception as e:
            print("ERROR:", str(e)[:300])
            print("URL:", page.url)
            print("TITLE:", page.title())
            try:
                txt = page.inner_text("body")[:600].replace("\n", " | ")
                print("TEXTO:", txt)
                print("INPUTS:", page.eval_on_selector_all(
                    "input", "els => els.map(e => e.type + ':' + (e.name||e.id))"))
            except Exception:
                pass
            page.screenshot(path="error.png", full_page=True)
            sys.exit(1)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
