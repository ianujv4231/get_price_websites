# from playwright.sync_api import sync_playwright
# from bs4 import BeautifulSoup
# from urllib.parse import urlparse
# import re

# def extract_product_details(product_url: str) -> dict:
#     price = None
#     availability = "Available"
#     brand = "Yves Saint Laurent"
#     category = "General"
#     description = None
#     retailer = "unknown"

#     try:
#         with sync_playwright() as p:
#             browser = p.chromium.launch(headless=False, slow_mo=50)
#             context = browser.new_context()
#             page = context.new_page()

#             print("🌐 Navigating to YSL product page...")
#             page.goto(product_url, wait_until="domcontentloaded", timeout=60000)

#             # ⏳ Allow time for final redirects and canonical URL
#             page.wait_for_timeout(5000)  # Wait 5 seconds to ensure canonical URL is loaded
#             current_url = page.url
#             parsed = urlparse(current_url)
#             if parsed.hostname:
#                 retailer = parsed.hostname.replace("www.", "")
#             print(f"🏷️ Retailer detected: {retailer}")

#             # 💲 Wait for price node and extract
#             try:
#                 page.wait_for_selector('span.c-product-price__value[data-js-saleprice]', timeout=8000)
#                 price_node = page.locator('span.c-product-price__value[data-js-saleprice]').first
#                 if price_node.is_visible():
#                     price_raw = price_node.text_content().strip()
#                     price = re.sub(r'[\xa0\u00a0\s]*\$[\s]*([0-9.,]+)', r'$ \1', price_raw)  # Normalize to "$ 165.00"
#                     print(f"💲 Price extracted: {price}")
#             except:
#                 print("⚠️ Price not found.")

#             # 🌐 Grab page content
#             html = None
#             for _ in range(3):
#                 try:
#                     html = page.content()
#                     break
#                 except:
#                     print("⏳ Waiting for HTML...")
#                     page.wait_for_timeout(1000)

#             if not html:
#                 raise Exception("❌ Page content not available.")

#             soup = BeautifulSoup(html, "html.parser")

#             # 🧭 Extract category from breadcrumb
#             try:
#                 breadcrumb_items = soup.select("ol.c-breadcrumbs__list li.c-breadcrumbs__item span.c-breadcrumbs__text")
#                 if breadcrumb_items:
#                     categories = [item.get_text(strip=True) for item in breadcrumb_items[:-1]]  # Skip product title
#                     category = " > ".join(categories)
#                     print(f"🧭 Category derived: {category}")
#             except Exception as e:
#                 print(f"⚠️ Category extraction failed: {str(e)}")

#             # 📄 Extract product description from accordion
#             try:
#                 desc_section = soup.select_one('section[data-id="ProductDescriptionAccordion"] div.rich-text-wgY')
#                 if desc_section:
#                     paragraphs = desc_section.find_all("p")
#                     description = " ".join(p.get_text(strip=True) for p in paragraphs)
#                     print(f"📄 Description found: {description[:80]}...")
#             except Exception as e:
#                 print(f"⚠️ Description extraction failed: {str(e)}")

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

def extract_product_details(product_url: str, max_retries: int = 3) -> dict:
    price = ""
    availability = "Available"
    brand = "Yves Saint Laurent"
    category = ""
    description = None
    retailer = "unknown"

    for attempt in range(max_retries):
        try:
            print(f"\n🚀 Attempt {attempt + 1} of {max_retries}")
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=False, slow_mo=50)
                context = browser.new_context()
                page = context.new_page()

                print("🌐 Navigating to YSL product page...")
                page.goto(product_url, wait_until="domcontentloaded", timeout=60000)

                # ⏳ Allow time for final redirects
                page.wait_for_timeout(3000)
                current_url = page.url
                parsed = urlparse(current_url)
                if parsed.hostname:
                    retailer = parsed.hostname.replace("www.", "")
                print(f"🏷️ Retailer detected: {retailer}")

                # 💲 Price Extraction
                try:
                    page.wait_for_selector('span.c-product-price__value[data-js-saleprice]', timeout=8000)
                    price_node = page.locator('span.c-product-price__value[data-js-saleprice]').first
                    if price_node.is_visible():
                        price_raw = price_node.text_content().strip()
                        price = re.sub(r'[\xa0\u00a0\s]*\$[\s]*([0-9.,]+)', r'$ \1', price_raw)
                        print(f"💲 Price extracted: {price}")
                except PlaywrightTimeoutError:
                    print("⚠️ Price selector not found.")
                except Exception as e:
                    print(f"⚠️ Price extraction error: {e}")

                # 🌐 Extract HTML content
                html = None
                for _ in range(3):
                    try:
                        html = page.content()
                        break
                    except:
                        print("⏳ Waiting for HTML content...")
                        page.wait_for_timeout(1000)

                if not html:
                    raise Exception("❌ Failed to fetch HTML content.")

                soup = BeautifulSoup(html, "html.parser")

                # 🧭 Category from Breadcrumb
                try:
                    breadcrumb_items = soup.select("ol.c-breadcrumbs__list li.c-breadcrumbs__item span.c-breadcrumbs__text")
                    if breadcrumb_items:
                        categories = [item.get_text(strip=True) for item in breadcrumb_items[:-1]]
                        category = " > ".join(categories)
                        print(f"🧭 Category derived: {category}")
                except Exception as e:
                    print(f"⚠️ Category extraction failed: {str(e)}")

                # 📄 Description from Accordion
                try:
                    desc_section = soup.select_one('section[data-id="ProductDescriptionAccordion"] div.rich-text-wgY')
                    if desc_section:
                        paragraphs = desc_section.find_all("p")
                        description = " ".join(p.get_text(strip=True) for p in paragraphs)
                        print(f"📄 Description found: {description[:80]}...")
                except Exception as e:
                    print(f"⚠️ Description extraction failed: {str(e)}")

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
            print(f"🚨 Exception in attempt {attempt + 1}: {e}")
            time.sleep(1.5 * (attempt + 1))  # Simple backoff before retry

    return {"error": f"All {max_retries} attempts failed."}
