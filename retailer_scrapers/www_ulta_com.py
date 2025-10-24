# from playwright.sync_api import sync_playwright
# from bs4 import BeautifulSoup
# from urllib.parse import urlparse
# import json
# import re

# def extract_product_details(product_url: str) -> dict:
#     price = None
#     availability = "Available"
#     brand = "Unknown"
#     category = "General"
#     description = None
#     retailer = "unknown"

#     try:
#         with sync_playwright() as p:
#             browser = p.chromium.launch(headless=False, slow_mo=50)
#             context = browser.new_context()
#             page = context.new_page()

#             print("🌐 Navigating to Ulta product page...")
#             page.goto(product_url, wait_until="domcontentloaded", timeout=60000)

#             # Wait for final URL after redirects
#             page.wait_for_timeout(5000)
#             current_url = page.url
#             parsed = urlparse(current_url)
#             if parsed.hostname:
#                 retailer = parsed.hostname.replace("www.", "")
#             print(f"🏷️ Retailer detected: {retailer}")

#             # Extract price
#             try:
#                 page.wait_for_selector('div.ProductPricing span.Text-ds', timeout=8000)
#                 price_node = page.locator('div.ProductPricing span.Text-ds').first
#                 if price_node.is_visible():
#                     raw_price = price_node.text_content().strip()
#                     price = "$ " + re.sub(r"[^\d.]", "", raw_price)
#                     print(f"💲 Price extracted: {price}")
#             except:
#                 print("⚠️ Price not found.")

#             # Get full page HTML
#             html = None
#             for _ in range(3):
#                 try:
#                     html = page.content()
#                     break
#                 except:
#                     page.wait_for_timeout(1000)
#             if not html:
#                 raise Exception("❌ Page content not available.")
#             soup = BeautifulSoup(html, "html.parser")

#             # Extract category from breadcrumb JSON (starting from Gifts etc.)
#             try:
#                 script_tag = soup.find("script", type="application/ld+json")
#                 if script_tag:
#                     breadcrumb_data = json.loads(script_tag.string)
#                     if breadcrumb_data.get("@type") == "BreadcrumbList":
#                         items = breadcrumb_data.get("itemListElement", [])
#                         filtered = [item["item"]["name"] for item in items[1:]]  # skip "Home"
#                         category = " > ".join(filtered)
#                         print(f"🧭 Category extracted: {category}")
#             except Exception as e:
#                 print(f"⚠️ Category extraction failed: {str(e)}")

#             # Extract brand from anchor tag
#             try:
#                 brand_tag = soup.select_one('a[href*="/brand/"]')
#                 if brand_tag:
#                     brand = brand_tag.text.strip()
#                     print(f"🏷️ Brand extracted: {brand}")
#             except Exception as e:
#                 print(f"⚠️ Brand extraction failed: {str(e)}")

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



from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import json
import re
import time

def extract_product_details(product_url: str, max_retries: int = 2) -> dict:
    def scrape_once(url: str) -> dict:
        price = ""
        availability = "Available"
        brand = ""
        category = ""
        description = None
        retailer = "unknown"

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True, slow_mo=50)
                context = browser.new_context()
                page = context.new_page()

                print("🌐 Navigating to Ulta product page...")
                page.goto(url, wait_until="domcontentloaded", timeout=60000)
                page.wait_for_timeout(5000)

                # 🏷️ Extract final retailer domain
                current_url = page.url
                parsed = urlparse(current_url)
                if parsed.hostname:
                    retailer = parsed.hostname.replace("www.", "")
                    print(f"🏪 Retailer detected: {retailer}")

                # 💲 Price extraction
                try:
                    page.wait_for_selector('div.ProductPricing span.Text-ds', timeout=8000)
                    price_node = page.locator('div.ProductPricing span.Text-ds').first
                    if price_node and price_node.is_visible():
                        raw_price = price_node.text_content().strip()
                        price = "$ " + re.sub(r"[^\d.]", "", raw_price)
                        print(f"💲 Price extracted: {price}")
                except Exception as e:
                    print(f"⚠️ Price not found: {str(e)}")

                # 🌐 Get page content
                html = None
                for _ in range(3):
                    try:
                        html = page.content()
                        break
                    except:
                        page.wait_for_timeout(1000)

                if not html:
                    raise Exception("❌ Page content unavailable")

                soup = BeautifulSoup(html, "html.parser")

                # 🧭 Category from breadcrumb JSON-LD
                try:
                    script_tag = soup.find("script", type="application/ld+json")
                    if script_tag:
                        data = json.loads(script_tag.string)
                        if data.get("@type") == "BreadcrumbList":
                            items = data.get("itemListElement", [])
                            names = [i["item"]["name"] for i in items[1:]]  # skip Home
                            if names:
                                category = " > ".join(names)
                                print(f"🧭 Category: {category}")
                except Exception as e:
                    print(f"⚠️ Category parse failed: {str(e)}")

                # 🏷️ Brand from brand URL pattern
                try:
                    brand_tag = soup.select_one('a[href*="/brand/"]')
                    if brand_tag:
                        brand = brand_tag.get_text(strip=True)
                        print(f"🏷️ Brand: {brand}")
                except Exception as e:
                    print(f"⚠️ Brand parse failed: {str(e)}")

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
            print(f"🚨 Scrape error: {str(e)}")
            return {"error": str(e)}

    # 🔁 Retry logic
    for attempt in range(1, max_retries + 2):
        result = scrape_once(product_url)
        if result.get("price") or result.get("availability") == "Sold Out":
            print(f"✅ Success on attempt {attempt}")
            return result
        else:
            print(f"🔁 Retry {attempt} failed, retrying...\n")
            time.sleep(2 + attempt)

    print("❌ All attempts failed.")
    return result
