# from playwright.sync_api import sync_playwright
# from bs4 import BeautifulSoup
# from urllib.parse import urlparse
# import re

# def extract_product_details(product_url: str) -> dict:
#     price = None
#     availability = "Available"
#     brand = "Quince"
#     category = "General"
#     description = None
#     retailer = "unknown"

#     try:
#         with sync_playwright() as p:
#             browser = p.chromium.launch(headless=False, slow_mo=50)
#             context = browser.new_context()
#             page = context.new_page()

#             print("🌐 Navigating to Quince product page...")
#             page.goto(product_url, wait_until="domcontentloaded", timeout=60000)

#             # Detect final resolved retailer
#             page.wait_for_timeout(3000)
#             current_url = page.url
#             parsed = urlparse(current_url)
#             if parsed.hostname:
#                 retailer = parsed.hostname.replace("www.", "")
#             print(f"🏷️ Retailer detected: {retailer}")

#             # Extract price
#             try:
#                 page.wait_for_selector('span.sales_price_selector_for_force_update', timeout=8000)
#                 price_node = page.locator('span.sales_price_selector_for_force_update').first
#                 if price_node.is_visible():
#                     raw_price = price_node.text_content().strip()
#                     price = "$ " + re.sub(r"[^\d.]", "", raw_price)
#                     print(f"💲 Price extracted: {price}")
#             except:
#                 print("⚠️ Price not found.")

#             # Extract HTML for soup parsing
#             html = page.content()
#             soup = BeautifulSoup(html, "html.parser")

#             # Extract category from breadcrumb
#             try:
#                 breadcrumb_items = soup.select("ol.breadCrumb_breadCrumbList__AKm3F li")
#                 if breadcrumb_items and len(breadcrumb_items) >= 2:
#                     category = " > ".join(
#                         item.get_text(strip=True).replace("/", "").strip()
#                         for item in breadcrumb_items[:2]
#                     )
#                     print(f"🧭 Category extracted: {category}")
#             except Exception as e:
#                 print(f"⚠️ Category extraction failed: {str(e)}")

#             browser.close()

#         return {
#             "retailer": retailer,
#             "price": price,
#             "brand": brand,
#             "availability": availability,
#             "category": category,
#             "description": description
#         }

#     except Exception as e:
#         print(f"🚨 Exception occurred: {str(e)}")
#         return {"error": str(e)}




from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import re
import time

def extract_product_details(product_url: str, max_retries: int = 2) -> dict:
    def scrape_once(url: str) -> dict:
        price = ""
        availability = "Available"
        brand = "Quince"
        category = ""
        description = None
        retailer = "unknown"

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True, slow_mo=50)
                context = browser.new_context()
                page = context.new_page()

                print(f"🌐 Navigating to Quince product page...")
                response = page.goto(url, wait_until="domcontentloaded", timeout=60000)
                page.wait_for_timeout(3000)

                # Resolve final domain
                final_url = page.url
                parsed = urlparse(final_url)
                if parsed.hostname:
                    retailer = parsed.hostname.replace("www.", "")
                    print(f"🏷️ Retailer: {retailer}")

                # Price extraction
                try:
                    page.wait_for_selector("span.sales_price_selector_for_force_update", timeout=8000)
                    price_node = page.locator("span.sales_price_selector_for_force_update").first
                    if price_node and price_node.is_visible():
                        raw = price_node.text_content().strip()
                        price = "$ " + re.sub(r"[^\d.]", "", raw)
                        print(f"💲 Price extracted: {price}")
                except:
                    print("⚠️ Price not found")

                # HTML for parsing
                html = page.content()
                soup = BeautifulSoup(html, "html.parser")

                # Breadcrumb category extraction
                try:
                    breadcrumb_items = soup.select("ol.breadCrumb_breadCrumbList__AKm3F li")
                    if breadcrumb_items and len(breadcrumb_items) >= 2:
                        category = " > ".join(
                            item.get_text(strip=True).replace("/", "").strip()
                            for item in breadcrumb_items[:2]
                        )
                        print(f"🧭 Category: {category}")
                except Exception as e:
                    print(f"⚠️ Category extraction failed: {str(e)}")

                browser.close()

                return {
                    # "retailer": retailer,
                    "price": price,
                    "brand": brand,
                    # "availability": availability,
                    "category": category,
                    # "description": description
                }

        except Exception as e:
            print(f"🚨 Scrape failed: {str(e)}")
            return {"error": str(e)}

    # Retry logic
    for attempt in range(1, max_retries + 2):
        result = scrape_once(product_url)
        if result.get("price") or result.get("availability") == "Sold Out":
            print(f"✅ Success on attempt {attempt}")
            return result
        else:
            print(f"🔁 Retry {attempt} failed. Retrying...\n")
            time.sleep(2 + attempt)

    print("❌ All retries failed.")
    return result
