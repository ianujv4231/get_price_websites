from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import json


def extract_product_details(product_url: str) -> dict:
    price = ""
    availability = "Available"
    brand = "Target"
    category = ""

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False, slow_mo=50)
            context = browser.new_context()
            page = context.new_page()

            print("\U0001F310 Navigating to Target product page...")
            page.goto(product_url, timeout=60000)

            # ⏳ Wait for product container to load
            page.wait_for_timeout(8000)

            # 🏷️ Try multiple selectors for price
            price_selectors = [
                "[data-test='product-price']",
                "span[class*='pdp-pricing--highlight']",
                ".h-text-bold",  # fallback
            ]
# 18 producrts 1 min 1 mins 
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

            # ❌ Out of stock or not available check
            try:
                if page.locator("text=This item is not available").first.is_visible(timeout=1000):
                    availability = "Sold Out"
                    price = None
            except:
                pass

            try:
                if page.locator("text=Item not available").first.is_visible(timeout=1000):
                    availability = "Sold Out"
                    price = None
            except:
                pass

            # 🌐 Use BeautifulSoup for category & brand (if exposed)
            html = page.content()
            soup = BeautifulSoup(html, "html.parser")

            # Brand fallback (from meta)
            meta_brand = soup.find("meta", attrs={"property": "og:brand"})
            if meta_brand:
                brand = meta_brand.get("content", "Target")

            # Breadcrumb category (Target usually uses <nav> or aria-label)
            # breadcrumb_nav = soup.find("nav", attrs={"aria-label": "Breadcrumb"})
            # if breadcrumb_nav:
            #     crumbs = breadcrumb_nav.find_all("a")
            #     if crumbs:
            #         category = crumbs[-1].get_text(strip=True)

            # Breadcrumb category (Target usually uses <nav> or aria-label)
            breadcrumb_nav = soup.find("nav", attrs={"aria-label": "Breadcrumbs"})
            if breadcrumb_nav:
                crumbs = breadcrumb_nav.find_all("a", attrs={"data-test": "@web/Breadcrumbs/BreadcrumbLink"})
                if crumbs:
                    # Skip the first breadcrumb (usually "Target")
                    category = " > ".join([c.get_text(strip=True) for c in crumbs[1:] if c.get_text(strip=True)])



            browser.close()

    except Exception as e:
        return {"error": str(e)}

    return {
        "price": price,
        "brand": brand,
        # "availability": availability,
        "category": category
    }


# from playwright.sync_api import sync_playwright
# from bs4 import BeautifulSoup
# import time
# import json

# def extract_product_details(product_url: str, max_retries: int = 2) -> dict:
#     def scrape_once(url: str) -> dict:
#         price = ""
#         availability = "Available"
#         brand = "Target"
#         category = ""

#         try:
#             with sync_playwright() as p:
#                 browser = p.chromium.launch(headless=True, slow_mo=50)
#                 context = browser.new_context()
#                 page = context.new_page()

#                 print("🌐 Navigating to Target product page...")
#                 page.goto(url, timeout=60000)
#                 page.wait_for_timeout(8000)

#                 # 💲 Try multiple selectors for price
#                 price_selectors = [
#                     "[data-test='product-price']",
#                     "span[class*='pdp-pricing--highlight']",
#                     ".h-text-bold"
#                 ]

#                 for selector in price_selectors:
#                     try:
#                         price_node = page.locator(selector).first
#                         if price_node and price_node.is_visible(timeout=1000):
#                             raw = price_node.text_content()
#                             if raw:
#                                 price = raw.strip()
#                                 print(f"💲 Price: {price}")
#                                 break
#                     except:
#                         continue

#                 # ❌ Out of stock check
#                 try:
#                     if page.locator("text=This item is not available").first.is_visible(timeout=1000):
#                         availability = "Sold Out"
#                         price = None
#                 except:
#                     pass
#                 try:
#                     if page.locator("text=Item not available").first.is_visible(timeout=1000):
#                         availability = "Sold Out"
#                         price = None
#                 except:
#                     pass

                

                

#                 # 🧭 Brand & Category from soup
#                 html = page.content()
#                 soup = BeautifulSoup(html, "html.parser")

#                 meta_brand = soup.find("meta", attrs={"property": "og:brand"})
#                 if meta_brand and meta_brand.get("content"):
#                     brand = meta_brand["content"].strip()
#                     print(f"🏷️ Brand: {brand}")

#                 breadcrumb_nav = soup.find("nav", attrs={"aria-label": "Breadcrumb"})
#                 if breadcrumb_nav:
#                     crumbs = breadcrumb_nav.find_all("a")
#                     if crumbs:
#                         category = crumbs[-1].get_text(strip=True)
#                         print(f"🧭 Category: {category}")

#                 browser.close()

#                 return {
#                     "price": price,
#                     "brand": brand,
#                     # "availability": availability,
#                     "category": category
#                 }

#         except Exception as e:
#             print(f"🚨 Scrape error: {str(e)}")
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
