from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import re

def extract_product_details(product_url: str) -> dict:
    price = ""
    availability = "Available"
    brand = "Tory Burch"
    category = ""
    description = None
    retailer = "Unknown"

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False, slow_mo=50)
            context = browser.new_context()
            page = context.new_page()

            print("🌐 Navigating to Tory Burch product page...")
            page.goto(product_url, wait_until="domcontentloaded", timeout=10000)

            # 🚫 Handle the signup popup
            try:
                print("🔍 Checking for popup...")
                popup_close_button = page.locator("#emailSignUpDrawer-close button").first
                popup_close_button.wait_for(timeout=8000)
                popup_close_button.click()
                print("✅ Popup closed.")
                page.wait_for_timeout(1000)
            except:
                print("⚠️ No popup appeared or failed to close it.")

            # 💲 Wait for price and extract
            try:
                page.wait_for_selector(".price-item--product-info-ZWW", timeout=10000)
                price_node = page.locator(".price-item--product-info-ZWW").first
                if price_node.is_visible():
                    price = price_node.text_content().strip()
                    print(f"💲 Price extracted: {price}")
            except:
                print("⚠️ Price not found or not visible.")

            # ❌ Out of stock?
            try:
                oos = page.locator("text=Out of Stock")
                if oos and oos.is_visible():
                    availability = "Sold Out"
                    price = None
                    print("❗ Product is sold out.")
            except:
                print("ℹ️ No explicit out-of-stock tag found.")

            # 🧭 Determine retailer from final URL
            try:
                final_url = page.url
                parsed_url = urlparse(final_url)
                if parsed_url.hostname:
                    retailer = parsed_url.hostname.replace("www.", "")
                    print(f"🏪 Retailer: {retailer}")
            except Exception as e:
                print(f"⚠️ Retailer parsing failed: {str(e)}")

            # 🧭 Extract category from URL
            try:
                path = urlparse(page.url).path
                segments = [seg for seg in path.split("/") if seg]
                if "en-us" in segments:
                    segments = segments[segments.index("en-us") + 1:]
                if len(segments) > 1:
                    category = " > ".join(seg.capitalize().replace("-", " ") for seg in segments[:-1])
                    print(f"🧭 Category derived: {category}")
            except Exception as e:
                print(f"⚠️ Category extraction failed: {str(e)}")

            # 📝 Extract description from accordion
            try:
                page.wait_for_selector("section[data-id='ProductDescriptionAccordion']", timeout=10000)
                html = page.content()
                soup = BeautifulSoup(html, "html.parser")
                desc_section = soup.find("section", {"data-id": "ProductDescriptionAccordion"})
                if desc_section:
                    desc_div = desc_section.find("div", {"data-id": "ShortenedShortDescription"})
                    if desc_div:
                        paragraphs = desc_div.find_all("p", class_="accordion__long-desc--small-text-E5n")
                        description = "\n".join(p.get_text(strip=True) for p in paragraphs if p)
                        print("📝 Description extracted.")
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
        print(f"🚨 Exception occurred: {str(e)}")
        return {"error": str(e)}



# from playwright.sync_api import sync_playwright
# from bs4 import BeautifulSoup
# from urllib.parse import urlparse
# import time

# def extract_product_details(product_url: str, max_retries: int = 2, headless: bool = True) -> dict:
#     def scrape_once(url: str) -> dict:
#         price = ""
#         availability = "Available"
#         brand = "Tory Burch"
#         category = ""
#         description = None
#         retailer = "Unknown"

#         try:
#             with sync_playwright() as p:
#                 browser = p.chromium.launch(headless=headless, slow_mo=50)
#                 context = browser.new_context()
#                 page = context.new_page()

#                 print("🌐 Navigating to Tory Burch product page...")
#                 page.goto(url, wait_until="domcontentloaded", timeout=60000)
#                 page.wait_for_timeout(2000)

#                 # 🚫 Handle modal popup
#                 try:
#                     popup_btn = page.locator("#emailSignUpDrawer-close button").first
#                     popup_btn.wait_for(timeout=5000)
#                     popup_btn.click()
#                     print("✅ Closed popup.")
#                     page.wait_for_timeout(1000)
#                 except:
#                     print("ℹ️ No popup or failed to close.")

#                 # 💲 Extract price
#                 try:
#                     page.wait_for_selector(".price-item--product-info-ZWW", timeout=10000)
#                     price_node = page.locator(".price-item--product-info-ZWW").first
#                     if price_node and price_node.is_visible():
#                         price = price_node.text_content().strip()
#                         print(f"💲 Price: {price}")
#                 except:
#                     print("⚠️ Price not found.")

#                 # ❌ Check out of stock
#                 try:
#                     if page.locator("text=Out of Stock").first.is_visible():
#                         availability = "Sold Out"
#                         price = None
#                         print("❌ Sold out detected.")
#                 except:
#                     print("ℹ️ No 'Out of Stock' tag.")

#                 # 🏪 Extract retailer domain
#                 try:
#                     parsed = urlparse(page.url)
#                     if parsed.hostname:
#                         retailer = parsed.hostname.replace("www.", "")
#                         print(f"🏷️ Retailer: {retailer}")
#                 except:
#                     pass

#                 # 🧭 Category from URL path
#                 try:
#                     path_parts = [seg for seg in urlparse(page.url).path.split("/") if seg]
#                     if "en-us" in path_parts:
#                         path_parts = path_parts[path_parts.index("en-us") + 1:]
#                     if len(path_parts) > 1:
#                         category = " > ".join(seg.capitalize().replace("-", " ") for seg in path_parts[:-1])
#                         print(f"🧭 Category: {category}")
#                 except Exception as e:
#                     print(f"⚠️ Failed to infer category: {str(e)}")

#                 # 📝 Description
#                 try:
#                     page.wait_for_selector("section[data-id='ProductDescriptionAccordion']", timeout=10000)
#                     html = page.content()
#                     soup = BeautifulSoup(html, "html.parser")
#                     desc_section = soup.find("section", {"data-id": "ProductDescriptionAccordion"})
#                     if desc_section:
#                         desc_div = desc_section.find("div", {"data-id": "ShortenedShortDescription"})
#                         if desc_div:
#                             paragraphs = desc_div.find_all("p", class_="accordion__long-desc--small-text-E5n")
#                             description = "\n".join(p.get_text(strip=True) for p in paragraphs if p)
#                             print("📝 Description extracted.")
#                 except Exception as e:
#                     print(f"⚠️ Description scrape failed: {str(e)}")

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
#             print(f"🚨 Scrape error: {str(e)}")
#             return {"error": str(e)}

#     # 🔁 Retry logic
#     for attempt in range(1, max_retries + 2):
#         result = scrape_once(product_url)
#         if result.get("price") or result.get("availability") == "Sold Out":
#             print(f"✅ Success on attempt {attempt}")
#             return result
#         print(f"🔁 Attempt {attempt} failed. Retrying...")
#         time.sleep(2 + attempt)

#     print("❌ All attempts failed.")
#     return result
