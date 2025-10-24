from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import json

def extract_product_details(product_url: str) -> dict:
    price = ""
    availability = "Available"
    brand = ""
    category = ""

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False, slow_mo=50)  # Set headless=True in prod
            page = browser.new_page()
            page.goto(product_url, timeout=60000)
            page.wait_for_timeout(6000)

            html = page.content()
            soup = BeautifulSoup(html, "html.parser")

            # ✅ Extract price
            price_tag = soup.find("span", attrs={"data-seo-id": "hero-price"})
            if price_tag:
                price = price_tag.get_text(strip=True)

            # ❌ Check if sold out
            if soup.find(string=lambda text: text and "out of stock" in text.lower()):
                availability = "Sold Out"
                price = None

            # ✅ Extract brand
            brand_dt = soup.find("dt", string=lambda t: t and "Brand" in t)
            if brand_dt:
                brand_dd = brand_dt.find_next_sibling("dd")
                if brand_dd:
                    brand = brand_dd.get_text(strip=True)

            # ✅ Extract category from BreadcrumbList in JSON-LD
            json_ld = soup.find("script", type="application/ld+json")
            if json_ld:
                try:
                    data = json.loads(json_ld.string)
                    if isinstance(data, dict) and data.get("@type") == "BreadcrumbList":
                        items = data.get("itemListElement", [])
                        if isinstance(items, list) and items:
                            last_item = items[-1]
                            if "item" in last_item and "name" in last_item["item"]:
                                category = last_item["item"]["name"]
                except Exception:
                    pass

            browser.close()

        return {
            "price": price,
            "brand": brand,
            # "availability": availability,
            "category": category
        }

    except Exception as e:
        return {"error": str(e)}


# def extract_product_details(product_url: str) -> dict:
#     price = ""
#     availability = None
#     brand = ""
#     category = None

#     try:
#         with sync_playwright() as p:
#             browser = p.chromium.launch(headless=False, slow_mo=50)  # Set headless=True in prod
#             page = browser.new_page()
#             page.goto(product_url, timeout=60000)
#             page.wait_for_timeout(6000)

#             html = page.content()
#             soup = BeautifulSoup(html, "html.parser")

#             # Extract price
#             price_tag = soup.find("span", attrs={"data-seo-id": "hero-price"})
#             if price_tag:
#                 price = price_tag.get_text(strip=True)
#                 availability = "Avaialble"

#             # Check if sold out
#             if soup.find(string=lambda text: text and "out of stock" in text.lower()):
#                 availability = "Sold Out"
#                 price = None

#             # Extract brand
#             brand_dt = soup.find("dt", string=lambda t: t and "Brand" in t)
#             if brand_dt:
#                 brand_dd = brand_dt.find_next_sibling("dd")
#                 if brand_dd:
#                     brand = brand_dd.get_text(strip=True)

#             # Extract category from JSON-LD script tags
#             script_tags = soup.find_all("script", type="application/ld+json")
#             for script in script_tags:
#                 try:
#                     if script.string:
#                         data = json.loads(script.string)
#                         if isinstance(data, dict) and data.get("@type") == "BreadcrumbList":
#                             items = data.get("itemListElement", [])
#                             if items and len(items) > 0:
#                                 # Get the last breadcrumb item which is typically the most specific category
#                                 last_item = items[-1]
#                                 if "item" in last_item and "name" in last_item["item"]:
#                                     category = last_item["item"]["name"]
#                                     break  # Found the category, exit the loop
#                 except Exception as e:
#                     print(f"Error parsing JSON-LD: {e}")
#                     continue

#             browser.close()

#         return {
#             "price": price,
#             "brand": brand,
#             # "availability": availability,
#             "category": category
#         }

#     except Exception as e:
#         return {"error": str(e)}




# from playwright.sync_api import sync_playwright
# from bs4 import BeautifulSoup
# import json

# from playwright.sync_api import sync_playwright
# from bs4 import BeautifulSoup
# import json
# import time

# def extract_product_details(product_url: str, headless: bool = True, max_retries: int = 2) -> dict:
#     def scrape_once(url: str) -> dict:
#         price = ""
#         availability = "Available"
#         brand = ""
#         category = ""

#         try:
#             with sync_playwright() as p:
#                 browser = p.chromium.launch(headless=headless, slow_mo=50)
#                 page = browser.new_page()
#                 print(f"🌐 Navigating to: {product_url}")
#                 page.goto(url, timeout=60000)
#                 page.wait_for_timeout(6000)

#                 html = page.content()
#                 soup = BeautifulSoup(html, "html.parser")

#                 # ✅ Extract price
#                 try:
#                     price_tag = soup.find("span", attrs={"data-seo-id": "hero-price"})
#                     if price_tag:
#                         price = price_tag.get_text(strip=True)
#                         availability = "Available"
#                         print(f"💲 Price: {price}")
#                 except:
#                     print("⚠️ Price not found.")

#                 # ❌ Check if sold out
#                 if soup.find(string=lambda text: text and "out of stock" in text.lower()):
#                     availability = "Sold Out"
#                     price = None
#                     print("❗ Product marked as sold out.")

#                 # ✅ Extract brand
#                 try:
#                     brand_dt = soup.find("dt", string=lambda t: t and "Brand" in t)
#                     if brand_dt:
#                         brand_dd = brand_dt.find_next_sibling("dd")
#                         if brand_dd:
#                             brand = brand_dd.get_text(strip=True)
#                             print(f"🏷️ Brand: {brand}")
#                 except:
#                     print("⚠️ Brand not found.")

#                 # ✅ Extract category from JSON-LD
#                 script_tags = soup.find_all("script", type="application/ld+json")
#                 for script in script_tags:
#                     try:
#                         if script.string:
#                             data = json.loads(script.string)
#                             if isinstance(data, list):
#                                 data = next((d for d in data if d.get("@type") == "BreadcrumbList"), None)
#                             if data and data.get("@type") == "BreadcrumbList":
#                                 items = data.get("itemListElement", [])
#                                 if items and len(items) > 0:
#                                     last_item = items[-1]
#                                     if "item" in last_item and "name" in last_item["item"]:
#                                         category = last_item["item"]["name"]
#                                         print(f"📂 Category: {category}")
#                                         break
#                     except Exception as e:
#                         print(f"⚠️ JSON-LD parse failed: {e}")
#                         continue

#                 browser.close()

#                 return {
#                     "price": price,
#                     "brand": brand,
#                     # "availability": availability,
#                     "category": category
#                 }

#         except Exception as e:
#             print(f"🚨 Exception occurred: {e}")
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

#     print("❌ All attempts failed.")
#     return result
