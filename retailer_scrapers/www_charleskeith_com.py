# from playwright.sync_api import sync_playwright
# from bs4 import BeautifulSoup

# def extract_product_details(product_url: str) -> dict:
#     price = None
#     availability = "Available"
#     brand = "Charles & Keith"
#     category = "General"

#     try:
#         with sync_playwright() as p:
#             browser = p.chromium.launch(headless=False, slow_mo=50)
#             context = browser.new_context()
#             page = context.new_page()

#             print("🌐 Navigating to Charles & Keith product page...")
#             page.goto(product_url, timeout=60000)

#             # 👀 Wait for the main price block to appear
#             page.wait_for_selector(".pdp-prices", timeout=15000)

#             # ✅ Extract price using itemprop attribute or visible sales span
#             try:
#                 price_node = page.locator(".pdp-prices [itemprop='price']").first
#                 if price_node and price_node.is_visible(timeout=3000):
#                     price = price_node.get_attribute("content")
#                 else:
#                     visible_price = page.locator(".pdp-prices .sales").first
#                     if visible_price and visible_price.is_visible(timeout=3000):
#                         price = visible_price.text_content().strip()
#             except:
#                 pass

#             # ❌ Check for OOS or not found indicators
#             try:
#                 not_available_text = page.locator("text=This item is not available").first
#                 if not_available_text and not_available_text.is_visible(timeout=3000):
#                     availability = "Sold Out"
#                     price = None
#             except:
#                 pass

#             # 📍 Parse the rest via BeautifulSoup
#             html = page.content()
#             soup = BeautifulSoup(html, "html.parser")

#             # 👤 Brand via itemprop="brand"
#             try:
#                 brand_meta = soup.select_one("[itemprop='brand'] [itemprop='name']")
#                 if brand_meta and brand_meta.has_attr("content"):
#                     brand = brand_meta["content"].strip()
#             except:
#                 pass

#             # 🗺️ Category from final breadcrumb span
#             try:
#                 breadcrumb_span = soup.select_one(".breadcrumb--current")
#                 if breadcrumb_span:
#                     category = breadcrumb_span.get_text(strip=True)
#             except:
#                 pass

#             browser.close()

#         return {
#             "price": price,
#             "brand": brand,
#             "availability": availability,
#             "category": category
#         }

#     except Exception as e:
#         return {"error": str(e)}


from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

def extract_product_details(product_url: str) -> dict:
    price = ""
    availability = "Available"
    brand = "Charles & Keith"
    category = ""

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False, slow_mo=50)
            context = browser.new_context()
            page = context.new_page()

            print("🌐 Navigating to Charles & Keith product page...")
            page.goto(product_url, timeout=60000)

            # 👀 Wait for the main price block to appear
            page.wait_for_selector(".pdp-prices", timeout=15000)

            # ✅ Extract price using itemprop attribute or visible sales span
            try:
                price_node = page.locator(".pdp-prices [itemprop='price']").first
                if price_node and price_node.is_visible(timeout=3000):
                    price = price_node.get_attribute("content")
                else:
                    visible_price = page.locator(".pdp-prices .sales").first
                    if visible_price and visible_price.is_visible(timeout=3000):
                        price = visible_price.text_content().strip()
            except:
                pass

            # ❌ Check for OOS or not found indicators
            try:
                not_available_text = page.locator("text=This item is not available").first
                if not_available_text and not_available_text.is_visible(timeout=3000):
                    availability = "Sold Out"
                    price = None
            except:
                pass

            # 📍 Parse the rest via BeautifulSoup
            html = page.content()
            soup = BeautifulSoup(html, "html.parser")

            # 👤 Brand via itemprop="brand"
            try:
                brand_meta = soup.select_one("[itemprop='brand'] [itemprop='name']")
                if brand_meta and brand_meta.has_attr("content"):
                    brand = brand_meta["content"].strip()
            except:
                pass

            # 🗺️ Category from final breadcrumb span
            try:
                breadcrumb_spans = soup.select("ol.breadcrumb [itemprop='name']")
                if breadcrumb_spans:
                    breadcrumb_texts = [span.get_text(strip=True) for span in breadcrumb_spans]
                    # Skip "Sale" or the first item
                    if len(breadcrumb_texts) > 1:
                        category = " > ".join(breadcrumb_texts[1:])
                    else:
                        category = breadcrumb_texts[0] if breadcrumb_texts else "General"


            except:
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



# from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
# from bs4 import BeautifulSoup
# from urllib.parse import urlparse
# import time

# def extract_product_details(product_url: str, max_retries: int = 2) -> dict:
#     def scrape_once(url: str) -> dict:
#         price = ""
#         availability = "Available"
#         brand = "Charles & Keith"
#         category = ""
#         retailer = "unknown"

#         try:
#             with sync_playwright() as p:
#                 browser = p.chromium.launch(headless=True, slow_mo=50)
#                 context = browser.new_context()
#                 page = context.new_page()

#                 print(f"\n🌐 Navigating to Charles & Keith product page: {url}")
#                 try:
#                     response = page.goto(url, wait_until="load", timeout=60000)
#                     print(f"✅ Final URL: {page.url}")

#                     # 🔁 Redirect chain logging
#                     req = response.request if response else None
#                     redirect_chain = []
#                     while req and req.redirected_from:
#                         redirect_chain.append(req.url)
#                         req = req.redirected_from
#                     if redirect_chain:
#                         print("🔁 Redirect chain:")
#                         for r in reversed(redirect_chain):
#                             print("   ↪", r)

#                     # 🏷️ Domain retailer
#                     parsed = urlparse(page.url)
#                     if parsed.hostname:
#                         retailer = parsed.hostname.replace("www.", "")
#                     print(f"🏷️ Retailer detected: {retailer}")

#                     # 👀 Wait for main price block
#                     page.wait_for_selector(".pdp-prices", timeout=20000)

#                     # 💲 Price extraction (structured or visible)
#                     try:
#                         price_node = page.locator(".pdp-prices [itemprop='price']").first
#                         if price_node and price_node.is_visible(timeout=3000):
#                             price = price_node.get_attribute("content")
#                         else:
#                             fallback_node = page.locator(".pdp-prices .sales").first
#                             if fallback_node and fallback_node.is_visible(timeout=3000):
#                                 price = fallback_node.text_content().strip()
#                         if price:
#                             print(f"💲 Price: {price}")
#                     except:
#                         print("⚠️ Price not found")

#                     # ❌ Check for sold out status
#                     try:
#                         not_available = page.locator("text=This item is not available").first
#                         if not_available and not_available.is_visible(timeout=3000):
#                             availability = "Sold Out"
#                             price = None
#                             print("❌ Product marked as Sold Out")
#                     except:
#                         pass

#                     # 📄 Grab HTML for BS parsing
#                     html = page.content()
#                     soup = BeautifulSoup(html, "html.parser")

#                     # 👤 Brand via schema
#                     try:
#                         brand_meta = soup.select_one("[itemprop='brand'] [itemprop='name']")
#                         if brand_meta and brand_meta.has_attr("content"):
#                             brand = brand_meta["content"].strip()
#                     except:
#                         pass

#                     # 🧭 Breadcrumb-based category
#                     try:
#                         breadcrumb_spans = soup.select("ol.breadcrumb [itemprop='name']")
#                         if breadcrumb_spans:
#                             texts = [span.get_text(strip=True) for span in breadcrumb_spans]
#                             if len(texts) > 1:
#                                 category = " > ".join(texts[1:])
#                             elif texts:
#                                 category = texts[0]
#                             print(f"🧭 Category: {category}")
#                     except:
#                         pass

#                 finally:
#                     browser.close()

#         except Exception as e:
#             print(f"🚨 Exception occurred: {str(e)}")
#             return {"error": str(e)}

#         return {
#             # "retailer": retailer,
#             "price": price,
#             "brand": brand,
#             # "availability": availability,
#             "category": category
#         }

#     # 🔁 Retry loop
#     for attempt in range(1, max_retries + 2):
#         result = scrape_once(product_url)
#         if result.get("price") is not None or result.get("availability") == "Sold Out":
#             print(f"✅ Success on attempt {attempt}")
#             return result
#         else:
#             print(f"🔁 Attempt {attempt} failed. Retrying...\n")
#             time.sleep(1)

#     print("❌ All retries failed. Returning last attempt result.")
#     return result


# # Example usage
# if __name__ == "__main__":
#     url = "https://www.charleskeith.com/sg/sale/CK1-70900564-1_WHITE.html"
#     result = extract_product_details(url)
#     from pprint import pprint
#     print("\n🧾 Final Product Details:")
#     pprint(result)
