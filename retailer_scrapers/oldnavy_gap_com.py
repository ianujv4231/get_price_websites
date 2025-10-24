# from playwright.sync_api import sync_playwright
# from bs4 import BeautifulSoup

# from playwright.sync_api import sync_playwright
# from bs4 import BeautifulSoup
# import json


# def extract_product_details(product_url: str) -> dict:
#     price = None
#     availability = "Available"
#     brand = "Old Navy"
#     category = "General"

#     try:
#         with sync_playwright() as p:
#             browser = p.chromium.launch(headless=False, slow_mo=50)
#             context = browser.new_context()
#             page = context.new_page()

#             print("\U0001F310 Navigating to Old Navy product page...")
#             page.goto(product_url, timeout=60000)

#             # Ensure main container is present
#             page.wait_for_selector(".pdp-pricing--highlight", timeout=15000)

#             # Try multiple selectors for price
#             price_selectors = [
#                 "span.pdp-pricing--highlight",
#                 "span.pdp-pricing__selected",
#                 ".pdp-pricing--highlight.pdp-pricing__selected"
#             ]

#             for selector in price_selectors:
#                 price_node = page.locator(selector).first
#                 try:
#                     if price_node and price_node.is_visible(timeout=1000):
#                         price_text = price_node.text_content()
#                         if price_text:
#                             price = price_text.strip()
#                             break
#                 except:
#                     continue

#             # Check if page has sold out text or "Add to bag" is missing
#             try:
#                 if page.locator("text=SOLD OUT").first.is_visible():
#                     availability = "Sold Out"
#                     price = None
#             except:
#                 pass

#             html = page.content()
#             soup = BeautifulSoup(html, "html.parser")

#             # Brand fallback (meta, nav, etc.)
#             brand_meta = soup.find("meta", {"property": "og:brand"})
#             if brand_meta and brand_meta.get("content"):
#                 brand = brand_meta["content"]

#             # Category fallback (breadcrumb, script, etc.)
#             try:
#                 script_ld = soup.find("script", type="application/ld+json")
#                 if script_ld:
#                     data = json.loads(script_ld.string)
#                     if isinstance(data, dict) and "category" in data:
#                         category = data["category"]
#             except:
#                 pass

#             browser.close()

#     except Exception as e:
#         return {"error": str(e)}

#     return {
#         "price": price,
#         "brand": brand,
#         "availability": availability,
#         "category": category
#     }





from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from bs4 import BeautifulSoup
import json
import time

def extract_product_details(product_url: str, max_retries: int = 7) -> dict:
    def scrape_once(url: str) -> dict:
        price = ""
        availability = "Available"
        brand = "Old Navy"
        category = ""

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True, slow_mo=50)
                context = browser.new_context()
                page = context.new_page()

                print(f"\n🌐 Navigating to Old Navy product page: {url}")
                try:
                    response = page.goto(url, wait_until="load", timeout=60000)
                    print(f"✅ Final URL: {page.url}")

                    # 🔁 Redirect chain logging
                    req = response.request if response else None
                    redirect_chain = []
                    while req and req.redirected_from:
                        redirect_chain.append(req.url)
                        req = req.redirected_from
                    if redirect_chain:
                        print("🔁 Redirect chain:")
                        for r in reversed(redirect_chain):
                            print("   ↪", r)

                    # Ensure main pricing section is present
                    page.wait_for_selector(".pdp-pricing--highlight", timeout=20000)

                    # Try multiple price selectors
                    price_selectors = [
                        "span.pdp-pricing--highlight",
                        "span.pdp-pricing__selected",
                        ".pdp-pricing--highlight.pdp-pricing__selected"
                    ]

                    for selector in price_selectors:
                        try:
                            price_node = page.locator(selector).first
                            if price_node and price_node.is_visible(timeout=1000):
                                price_text = price_node.text_content()
                                if price_text:
                                    price = price_text.strip()
                                    break
                        except:
                            continue

                    # Sold Out detection
                    try:
                        if page.locator("text=SOLD OUT").first.is_visible(timeout=1000):
                            availability = "Sold Out"
                            price = None
                    except:
                        pass

                    # HTML fallback parsing
                    html = page.content()
                    soup = BeautifulSoup(html, "html.parser")

                    # Brand fallback (meta tag)
                    brand_meta = soup.find("meta", {"property": "og:brand"})
                    if brand_meta and brand_meta.get("content"):
                        brand = brand_meta["content"]

                    # Category fallback (from structured data)
                    try:
                        script_ld = soup.find("script", type="application/ld+json")
                        if script_ld:
                            data = json.loads(script_ld.string)
                            if isinstance(data, dict) and "category" in data:
                                category = data["category"]
                    except:
                        pass

                finally:
                    browser.close()

        except Exception as e:
            print(f"🚨 Scraper failed: {e}")
            return {"error": str(e)}

        return {
            "price": price,
            "brand": brand,
            # "availability": availability,
            "category": category
        }

    # 🔁 Retry mechanism
    for attempt in range(1, max_retries + 2):
        result = scrape_once(product_url)
        if result.get("price") not in [None, ""]:
            print(f"✅ Success on attempt {attempt}")
            return result
        else:
            print(f"🔁 Retry {attempt} failed: {result}")
            time.sleep(1)

    print("❌ All retries failed. Returning last result.")
    return result


# # Example usage
# if __name__ == "__main__":
#     url = "https://oldnavy.gap.com/browse/product.do?pid=799463002"
#     result = extract_product_details(url)
#     print("\n🧾 Final Product Details:")
#     print(json.dumps(result, indent=2))
