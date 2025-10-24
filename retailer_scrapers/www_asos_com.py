# from playwright.sync_api import sync_playwright
# from bs4 import BeautifulSoup
# import json

# # def extract_product_details(product_url: str) -> dict:
# #     price = None
# #     availability = "Available"
# #     brand = "ASOS"
# #     category = "General"

# #     try:
# #         with sync_playwright() as p:
# #             browser = p.chromium.launch(headless=False, slow_mo=50)
# #             context = browser.new_context()
# #             page = context.new_page()

# #             print("🌐 Navigating to ASOS product page...")
# #             page.goto(product_url, timeout=60000)

# #             # 👀 Wait for product section
# #             page.wait_for_selector("#pdp-react-critical-app [data-testid='product-price']", timeout=15000)

# #             # ✅ Extract price directly via Playwright
# #             price_node = page.locator("#pdp-react-critical-app [data-testid='current-price']").first
# #             if price_node:
# #                 price_text = price_node.text_content()
# #                 if price_text:
# #                     price = price_text.strip()

# #             # Now get rest using BeautifulSoup
# #             html = page.content()
# #             soup = BeautifulSoup(html, "html.parser")
# #             main_container = soup.select_one("#pdp-react-critical-app")

# #             # ❌ Check out-of-stock inside variant dropdown
# #             variant_selector = main_container.find("select", id="variantSelector")
# #             if variant_selector and "out of stock" in variant_selector.get_text(strip=True).lower():
# #                 availability = "Sold Out"
# #                 price = None

# #             # 🏷️ Brand (accordion)
# #             brand_section = main_container.find("div", id="productDescriptionBrand")
# #             if brand_section:
# #                 brand_link = brand_section.find("a")
# #                 if brand_link:
# #                     brand = brand_link.get_text(strip=True)

# #             # 🧭 Category (accordion)
# #             details_section = main_container.find("div", id="productDescriptionDetails")
# #             if details_section:
# #                 category_link = details_section.find("a")
# #                 if category_link:
# #                     category = category_link.get_text(strip=True)

# #             browser.close()

# #         return {
# #             "price": price,
# #             "brand": brand,
# #             "availability": availability,
# #             "category": category
# #         }

# #     except Exception as e:
# #         return {"error": str(e)}

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import json
import time

def extract_product_details(product_url: str) -> dict:
    price = ""
    availability = "Available"
    brand = "ASOS"
    category = ""
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False, slow_mo=50)
            context = browser.new_context()
            page = context.new_page()
            
            print("🌐 Navigating to ASOS product page...")
            page.goto(product_url, timeout=60000)
            
            # Try multiple price selectors to handle different page structures
            price_selectors = [
                "[data-testid='current-price']",
                "[data-test-id='current-price']",
                "[data-id='current-price']",
                ".current-price",
                ".product-price span",
                ".product-price-amount",
                ".product__price"
            ]
            
            # Wait for any content to load first
            page.wait_for_selector("#pdp-react-critical-app", timeout=15000)
            
            # Try each price selector
            for selector in price_selectors:
                price_node = page.locator(selector).first
                try:
                    if price_node and price_node.is_visible(timeout=1000):
                        price_text = price_node.text_content()
                        if price_text:
                            price = price_text.strip()
                            break
                except:
                    continue
            
            # Check for out-of-stock status in various ways
            try:
                # Method 1: Check for out of stock text anywhere on the page
                out_of_stock_text = page.locator("text=Out of stock").first
                if out_of_stock_text and out_of_stock_text.is_visible(timeout=1000):
                    availability = "Sold Out"
                
                # Method 2: Check the button text
                button = page.locator("button:has-text('Out of stock')").first
                if button and button.is_visible(timeout=1000):
                    availability = "Sold Out"
                
                # Method 3: Check if size selector has out of stock items
                size_selector = page.locator("select option:has-text('out of stock')").first
                if size_selector and size_selector.is_visible(timeout=1000):
                    availability = "Sold Out"
            except:
                pass
            
            # Now get rest using BeautifulSoup
            html = page.content()
            soup = BeautifulSoup(html, "html.parser")
            
            # Brand extraction - try multiple methods
            try:
                # Method 1: Look for brand in breadcrumbs
                breadcrumbs = soup.select(".breadcrumb a")
                if breadcrumbs and len(breadcrumbs) > 1:
                    brand = breadcrumbs[1].get_text(strip=True)
                
                # Method 2: Look for brand in product title
                title = soup.select_one("h1")
                if title:
                    title_text = title.get_text(strip=True)
                    if " by " in title_text:
                        brand = title_text.split(" by ")[1].strip()
                
                # Method 3: Check specific brand section
                brand_section = soup.find("div", id="productDescriptionBrand") or soup.find("section", {"data-testid": "brand-section"})
                if brand_section:
                    brand_link = brand_section.find("a")
                    if brand_link:
                        brand = brand_link.get_text(strip=True)
            except:
                pass
            
            # Category extraction - try multiple methods
            try:
                # Method 1: Get from breadcrumbs
                breadcrumbs = soup.select(".breadcrumb a")
                if breadcrumbs and len(breadcrumbs) > 2:
                    category = breadcrumbs[2].get_text(strip=True)
                
                # Method 2: Look in details section
                details_section = soup.find("div", id="productDescriptionDetails")
                if details_section:
                    category_link = details_section.find("a")
                    if category_link:
                        category = category_link.get_text(strip=True)
            except:
                pass
            
            browser.close()
    
    except Exception as e:
        return {"error": str(e)}
    
    return {
        "price": price,
        "brand": brand,
        # "availability": availability,
        "category": category
    }






# from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
# from bs4 import BeautifulSoup
# import json
# import time

# def extract_product_details(product_url: str, max_retries: int = 2) -> dict:
#     def scrape_once(url: str) -> dict:
#         price = ""
#         availability = "Available"
#         brand = "ASOS"
#         category = "General"

#         try:
#             with sync_playwright() as p:
#                 browser = p.chromium.launch(headless=True, slow_mo=50)
#                 context = browser.new_context()
#                 page = context.new_page()

#                 print(f"\n🌐 Navigating to ASOS product page: {url}")
#                 try:
#                     response = page.goto(url, wait_until="load", timeout=60000)
#                     print(f"✅ Final URL: {page.url}")

#                     # Trace redirect chain
#                     req = response.request if response else None
#                     redirect_chain = []
#                     while req and req.redirected_from:
#                         redirect_chain.append(req.url)
#                         req = req.redirected_from
#                     if redirect_chain:
#                         print("🔁 Redirect chain:")
#                         for r in reversed(redirect_chain):
#                             print("   ↪", r)

#                     # Wait for main container
#                     page.wait_for_selector("#pdp-react-critical-app", timeout=20000)

#                     # Try multiple price selectors
#                     price_selectors = [
#                         "[data-testid='current-price']",
#                         "[data-test-id='current-price']",
#                         "[data-id='current-price']",
#                         ".current-price",
#                         ".product-price span",
#                         ".product-price-amount",
#                         ".product__price"
#                     ]
#                     for selector in price_selectors:
#                         try:
#                             price_node = page.locator(selector).first
#                             if price_node and price_node.is_visible(timeout=1000):
#                                 price_text = price_node.text_content()
#                                 if price_text:
#                                     price = price_text.strip()
#                                     break
#                         except:
#                             continue

#                     # Check out-of-stock
#                     try:
#                         if page.locator("text=Out of stock").first.is_visible(timeout=1000):
#                             availability = "Sold Out"
#                         elif page.locator("button:has-text('Out of stock')").first.is_visible(timeout=1000):
#                             availability = "Sold Out"
#                         elif page.locator("select option:has-text('out of stock')").first.is_visible(timeout=1000):
#                             availability = "Sold Out"
#                     except:
#                         pass

#                     # Fallbacks via BeautifulSoup
#                     html = page.content()
#                     soup = BeautifulSoup(html, "html.parser")

#                     # Brand fallback
#                     try:
#                         breadcrumbs = soup.select(".breadcrumb a")
#                         if breadcrumbs and len(breadcrumbs) > 1:
#                             brand = breadcrumbs[1].get_text(strip=True)
#                         title = soup.select_one("h1")
#                         if title and " by " in title.get_text(strip=True):
#                             brand = title.get_text(strip=True).split(" by ")[1].strip()
#                         brand_section = soup.find("div", id="productDescriptionBrand") or soup.find("section", {"data-testid": "brand-section"})
#                         if brand_section:
#                             brand_link = brand_section.find("a")
#                             if brand_link:
#                                 brand = brand_link.get_text(strip=True)
#                     except:
#                         pass

#                     # Category fallback
#                     try:
#                         if breadcrumbs and len(breadcrumbs) > 2:
#                             category = breadcrumbs[2].get_text(strip=True)
#                         details_section = soup.find("div", id="productDescriptionDetails")
#                         if details_section:
#                             category_link = details_section.find("a")
#                             if category_link:
#                                 category = category_link.get_text(strip=True)
#                     except:
#                         pass

#                 finally:
#                     browser.close()

#         except Exception as e:
#             print(f"🚨 Scraper failed: {e}")
#             return {"error": str(e)}

#         return {
#             "price": price,
#             "brand": brand,
#             "availability": availability,
#             "category": category
#         }

#     # 🔁 Retry logic if price wasn't found
#     for attempt in range(1, max_retries + 2):
#         result = scrape_once(product_url)
#         if result.get("price"):
#             print(f"✅ Scraped successfully on attempt {attempt}")
#             return result
#         else:
#             print(f"🔁 Attempt {attempt} failed. Retrying...\n")
#             time.sleep(1)

#     print("❌ All retries failed. Returning last attempt result.")
#     return result


# # Example usage
# if __name__ == "__main__":
#     url = "https://www.asos.com/us/asos-design/asos-design-relaxed-suit-blazer-in-black/prd/201987306"
#     result = extract_product_details(url)
#     print("\n🧾 Final Product Details:")
#     print(json.dumps(result, indent=2))
