import os
from urllib.parse import urlsplit

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import sync_playwright

URL = "https://basvuru.kaski.gov.tr/isbasvuru/"


def check_page():
    target = urlsplit(URL)

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            response = page.goto(
                URL,
                wait_until="domcontentloaded",
                timeout=45_000,
            )
            landed = urlsplit(page.url)
            status = response.status if response is not None else "yanıt yok"
            print(f"HTTP {status}, son adres: {page.url}")

            return (
                response is not None
                and response.ok
                and landed.scheme == target.scheme
                and landed.netloc == target.netloc
                and landed.path.rstrip("/") == target.path.rstrip("/")
            )
        except PlaywrightError as error:
            print(f"Sayfa açılamadı: {str(error).splitlines()[0]}")
            return False
        finally:
            browser.close()


def main():
    available = check_page()
    result = f"available={str(available).lower()}"
    print(result)

    output_path = os.environ.get("GITHUB_OUTPUT")
    if output_path:
        with open(output_path, "a", encoding="utf-8") as output:
            print(result, file=output)


if __name__ == "__main__":
    main()
