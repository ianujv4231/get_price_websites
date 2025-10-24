from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import requests
import re

def resolve_redirect_url(url: str) -> str:
    try:
        response = requests.head(url, allow_redirects=True, timeout=10)
        print(f"✨ Final redirected URL: {response.url}")
        return response.url
    except Exception as e:
        print(f"❌ Failed to resolve redirect: {str(e)}")
        return url

def extract_product_details(product_url: str) -> dict:
    price = ""
    availability = "Available"
    brand = "Swarovski"
    category = ""
    description = None
    retailer = "unknown"

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False, slow_mo=50)
            context = browser.new_context()
            page = context.new_page()

            print("🌐 Navigating to Swarovski product page...")
            final_url = resolve_redirect_url(product_url)
            page.goto(final_url, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(5000)

            parsed = urlparse(page.url)
            if parsed.hostname:
                retailer = parsed.hostname.replace("www.", "")
            print(f"🏷️ Retailer detected: {retailer}")

            # 💲 Extract price
            try:
                page.wait_for_selector("div.swa-product-information__price", timeout=8000)
                price_node = page.locator("div.swa-product-information__price").first
                if price_node.is_visible():
                    raw_price = price_node.text_content().strip()
                    price = "$ " + re.sub(r"[^\d.]", "", raw_price)
                    print(f"💲 Price extracted: {price}")
            except Exception as e:
                print(f"⚠️ Price not found: {str(e)}")

            # 🌐 Extract full HTML for soup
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

            # 📄 Description
            try:
                desc_div = soup.select_one("#product-details-ellipsis")
                if desc_div:
                    description = desc_div.get_text(strip=True)
                    print(f"📄 Description: {description[:80]}...")
            except Exception as e:
                print(f"⚠️ Description not found: {str(e)}")

            # 🌍 Category
            try:
                title_node = soup.select_one("h1.swa-heading--h1") or soup.find("title")
                if title_node:
                    title_text = title_node.get_text(strip=True).lower()
                    # Example: Matrix Tennis bracelet, Round cut, White, Rhodium plated
                    if "bracelet" in title_text:
                        category = "Jewelry > Bracelets"
                    elif "necklace" in title_text:
                        category = "Jewelry > Necklaces"
                    elif "earrings" in title_text:
                        category = "Jewelry > Earrings"
                    print(f"🔍 Category inferred: {category}")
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
        print(f"🚨 Exception occurred: {str(e)}")
        return {"error": str(e)}



# from playwright.sync_api import sync_playwright
# from bs4 import BeautifulSoup
# from urllib.parse import urlparse
# import requests
# import re
# import time

# def resolve_redirect_url(url: str) -> str:
#     try:
#         response = requests.head(url, allow_redirects=True, timeout=10)
#         print(f"✨ Final redirected URL: {response.url}")
#         return response.url
#     except Exception as e:
#         print(f"❌ Failed to resolve redirect: {str(e)}")
#         return url

# def extract_product_details(product_url: str, max_retries: int = 2) -> dict:
#     def scrape_once(url: str) -> dict:
#         price = None
#         availability = "Available"
#         brand = "Swarovski"
#         category = "General"
#         description = None
#         retailer = "unknown"

#         try:
#             with sync_playwright() as p:
#                 browser = p.chromium.launch(headless=True, slow_mo=50)
#                 context = browser.new_context()
#                 page = context.new_page()

#                 print("🌐 Navigating to Swarovski product page...")
#                 final_url = resolve_redirect_url(url)
#                 page.goto(final_url, wait_until="domcontentloaded", timeout=60000)
#                 page.wait_for_timeout(5000)

#                 # 🏷️ Extract domain
#                 parsed = urlparse(page.url)
#                 if parsed.hostname:
#                     retailer = parsed.hostname.replace("www.", "")
#                     print(f"🏷️ Retailer: {retailer}")

#                 # 💲 Price extraction
#                 try:
#                     page.wait_for_selector("div.swa-product-information__price", timeout=8000)
#                     price_node = page.locator("div.swa-product-information__price").first
#                     if price_node.is_visible():
#                         raw_price = price_node.text_content().strip()
#                         price = "$ " + re.sub(r"[^\d.]", "", raw_price)
#                         print(f"💲 Price extracted: {price}")
#                 except Exception as e:
#                     print(f"⚠️ Price not found: {str(e)}")

#                 # 🌐 Extract HTML
#                 html = None
#                 for _ in range(3):
#                     try:
#                         html = page.content()
#                         break
#                     except:
#                         page.wait_for_timeout(1000)
#                 if not html:
#                     raise Exception("❌ Page content unavailable")

#                 soup = BeautifulSoup(html, "html.parser")

#                 # 📄 Description extraction
#                 try:
#                     desc_div = soup.select_one("#product-details-ellipsis")
#                     if desc_div:
#                         description = desc_div.get_text(strip=True)
#                         print(f"📄 Description: {description[:80]}...")
#                 except Exception as e:
#                     print(f"⚠️ Description not found: {str(e)}")

#                 # 🧭 Category inference from title
#                 try:
#                     title_node = soup.select_one("h1.swa-heading--h1") or soup.find("title")
#                     if title_node:
#                         title_text = title_node.get_text(strip=True).lower()
#                         if "bracelet" in title_text:
#                             category = "Jewelry > Bracelets"
#                         elif "necklace" in title_text:
#                             category = "Jewelry > Necklaces"
#                         elif "earrings" in title_text:
#                             category = "Jewelry > Earrings"
#                         print(f"🧭 Category inferred: {category}")
#                 except Exception as e:
#                     print(f"⚠️ Category extraction failed: {str(e)}")

#                 browser.close()

#                 return {
#                     "retailer": retailer,
#                     "price": price,
#                     "brand": brand,
#                     "availability": availability,
#                     "category": category,
#                     "description": description
#                 }

#         except Exception as e:
#             print(f"🚨 Scrape failed: {str(e)}")
#             return {"error": str(e)}

#     # 🔁 Retry logic
#     for attempt in range(1, max_retries + 2):
#         result = scrape_once(product_url)
#         if result.get("price") or result.get("availability") == "Sold Out":
#             print(f"✅ Success on attempt {attempt}")
#             return result
#         else:
#             print(f"🔁 Retry {attempt} failed. Retrying...\n")
#             time.sleep(2 + attempt)

#     print("❌ All retries failed.")
#     return result



# from playwright.sync_api import sync_playwright
# from bs4 import BeautifulSoup
# from urllib.parse import urlparse
# import requests
# import re
# import time

# def resolve_redirect_url(url: str) -> str:
#     try:
#         response = requests.head(url, allow_redirects=True, timeout=10)
#         print(f"✨ Final redirected URL: {response.url}")
#         return response.url
#     except Exception as e:
#         print(f"❌ Failed to resolve redirect: {str(e)}")
#         return url

# def extract_product_details(product_url: str, max_retries: int = 2) -> dict:
#     def scrape_once(url: str) -> dict:
#         price = ""
#         availability = "Available"
#         brand = "Swarovski"
#         category = ""
#         description = None
#         retailer = "unknown"

#         try:
#             with sync_playwright() as p:
#                 browser = p.chromium.launch(headless=True, slow_mo=50)
#                 context = browser.new_context()
#                 page = context.new_page()

#                 print("🌐 Navigating to Swarovski product page...")
#                 final_url = resolve_redirect_url(url)
#                 page.goto(final_url, wait_until="domcontentloaded", timeout=60000)
#                 page.wait_for_timeout(5000)

#                 # 🏷️ Extract domain
#                 parsed = urlparse(page.url)
#                 if parsed.hostname:
#                     retailer = parsed.hostname.replace("www.", "")
#                     print(f"🏷️ Retailer: {retailer}")

#                 # 💲 Price extraction
#                 try:
#                     page.wait_for_selector("div.swa-product-information__price", timeout=8000)
#                     price_node = page.locator("div.swa-product-information__price").first
#                     if price_node.is_visible():
#                         raw_price = price_node.text_content().strip()
#                         price = "$ " + re.sub(r"[^\d.]", "", raw_price)
#                         print(f"💲 Price extracted: {price}")
#                 except Exception as e:
#                     print(f"⚠️ Price not found: {str(e)}")

#                 # 🌐 Extract HTML
#                 html = None
#                 for _ in range(3):
#                     try:
#                         html = page.content()
#                         break
#                     except:
#                         page.wait_for_timeout(1000)
#                 if not html:
#                     raise Exception("❌ Page content unavailable")

#                 soup = BeautifulSoup(html, "html.parser")

#                 # 📄 Description extraction
#                 try:
#                     desc_div = soup.select_one("#product-details-ellipsis")
#                     if desc_div:
#                         description = desc_div.get_text(strip=True)
#                         print(f"📄 Description: {description[:80]}...")
#                 except Exception as e:
#                     print(f"⚠️ Description not found: {str(e)}")

#                 # 🧭 Category inference from title
#                 try:
#                     title_node = soup.select_one("h1.swa-heading--h1") or soup.find("title")
#                     if title_node:
#                         title_text = title_node.get_text(strip=True).lower()
#                         if "bracelet" in title_text:
#                             category = "Jewelry > Bracelets"
#                         elif "necklace" in title_text:
#                             category = "Jewelry > Necklaces"
#                         elif "earrings" in title_text:
#                             category = "Jewelry > Earrings"
#                         print(f"🧭 Category inferred: {category}")
#                 except Exception as e:
#                     print(f"⚠️ Category extraction failed: {str(e)}")

#                 browser.close()

#                 return {
#                     # "retailer": retailer,
#                     "price": price,
#                     "brand": brand,
#                     # "availability": availability,
#                     "category": category,
#                     # "description": description
#                 }

#         except Exception as e:
#             print(f"🚨 Scrape failed: {str(e)}")
#             return {"error": str(e)}

#     # 🔁 Retry logic
#     for attempt in range(1, max_retries + 2):
#         result = scrape_once(product_url)
#         if result.get("price") or result.get("availability") == "Sold Out":
#             print(f"✅ Success on attempt {attempt}")
#             return result
#         else:
#             print(f"🔁 Retry {attempt} failed. Retrying...\n")
#             time.sleep(2 + attempt)

#     print("❌ All retries failed.")
#     return result
