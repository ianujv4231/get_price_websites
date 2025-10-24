from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import time

def extract_product_details(product_url: str) -> dict:
    price = ""
    availability = "Available"
    brand = "Sephora"
    category = ""

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False, slow_mo=50)

            # ✅ Use mobile user-agent for more predictable layout
            context = browser.new_context(user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15A372 Safari/604.1")
            context.clear_cookies()

            page = context.new_page()

            print("🌐 Navigating to Sephora product page...")
            page.goto(product_url, timeout=10000, wait_until="domcontentloaded")

            # ❎ Handle geo-location modal (location request and geo-block)
            modal_selectors = [
                "button[data-at='modal_close']",  # geo-block close
                "button[aria-label='Close modal']",  # general close
                "button[data-at='close_button']"  # sign-in modal
            ]

            for selector in modal_selectors:
                try:
                    page.wait_for_selector(selector, timeout=4000)
                    page.click(selector)
                    print(f"🧹 Modal closed: {selector}")
                    # time.sleep(1)  # slight buffer
                except:
                    continue

            # ✅ Wait for price element to show up
            try:
                page.wait_for_selector(".css-tiq6la b", timeout=10000)
            except:
                print("⚠️ Price span not found immediately")

            # 🔁 Retry to grab page content in case of navigation delay
            for _ in range(3):
                try:
                    html = page.content()
                    break
                except:
                    print("⏳ Page still navigating... retrying")
                    time.sleep(1)
            else:
                raise Exception("❌ Failed to get page content after retries")

            soup = BeautifulSoup(html, "html.parser")

            # 💲 Extract price from visible bold tag
            try:
                price_block = soup.select_one(".css-tiq6la b")
                if price_block:
                    price = price_block.get_text(strip=True)
            except:
                pass


            try:
                brand_tag = soup.select_one("a[data-at='brand_name']")
                if brand_tag:
                    brand = brand_tag.get_text(strip=True)
            except:
                pass



            # ❌ Out of stock check
            try:
                if soup.find(string=lambda t: t and "Out of stock" in t):
                    availability = "Sold Out"
                    price = None
            except:
                pass

            # 🧭 Extract full breadcrumb-based category
            try:
                breadcrumbs = soup.select("ol.css-1an1ljp li a")
                if breadcrumbs:
                    category = " > ".join([el.get_text(strip=True) for el in breadcrumbs])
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



# /////



# from playwright.sync_api import sync_playwright
# from bs4 import BeautifulSoup

# def extract_product_details(product_url: str) -> dict:
#     price = None
#     availability = "Available"
#     brand = "Sephora"
#     category = "General"

#     try:
#         with sync_playwright() as p:
#             browser = p.chromium.launch(headless=True)
#             context = browser.new_context(
#                 user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
#             )
#             page = context.new_page()

#             print("🌐 Navigating to Sephora product page...")
#             page.goto(product_url, timeout=10000, wait_until="domcontentloaded")

#             # ❎ Handle modals if they appear
#             modal_selectors = [
#                 "button[data-at='modal_close']",
#                 "button[aria-label='Close modal']",
#                 "button[data-at='close_button']"
#             ]
#             for selector in modal_selectors:
#                 try:
#                     close_btn = page.locator(selector).first
#                     if close_btn.is_visible():
#                         close_btn.click(timeout=1500)
#                         print(f"🧹 Closed modal: {selector}")
#                 except:
#                     pass

#             page.wait_for_timeout(2000)  # Short stabilization wait
#             html = page.content()
#             soup = BeautifulSoup(html, "html.parser")

#             # 💲 Price extraction
#             price_node = soup.select_one(".css-tiq6la b")
#             if price_node:
#                 price = price_node.get_text(strip=True)

#             # ❌ Availability check
#             if soup.find(string=lambda t: t and "Out of stock" in t):
#                 availability = "Sold Out"
#                 price = None

#             # 🧭 Category extraction
#             breadcrumbs = soup.select("ol.css-1an1ljp li a")
#             if breadcrumbs:
#                 category = " > ".join([el.get_text(strip=True) for el in breadcrumbs])

#             browser.close()

#             return {
#                 "price": price,
#                 "brand": brand,
#                 "availability": availability,
#                 "category": category
#             }

#     except Exception as e:
#         return {"error": str(e)}





# from playwright.sync_api import sync_playwright
# from bs4 import BeautifulSoup
# import time

# def extract_product_details(product_url: str, max_retries: int = 2) -> dict:
#     def scrape_once(url: str) -> dict:
#         price = ""
#         availability = "Available"
#         brand = "Sephora"
#         category = ""

#         try:
#             with sync_playwright() as p:
#                 browser = p.chromium.launch(headless=True, slow_mo=50)

#                 # Use mobile agent to simplify layout
#                 context = browser.new_context(
#                     user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15A372 Safari/604.1"
#                 )
#                 context.clear_cookies()
#                 page = context.new_page()

#                 print(f"🌐 Navigating to: {url}")
#                 page.goto(url, timeout=60000, wait_until="domcontentloaded")
#                 page.wait_for_timeout(2000)

#                 # Close any modal popups
#                 modal_selectors = [
#                     "button[data-at='modal_close']",
#                     "button[aria-label='Close modal']",
#                     "button[data-at='close_button']"
#                 ]
#                 for selector in modal_selectors:
#                     try:
#                         page.wait_for_selector(selector, timeout=3000)
#                         page.click(selector)
#                         print(f"🧹 Modal closed: {selector}")
#                         page.wait_for_timeout(1000)
#                     except:
#                         continue

#                 # Wait for price
#                 try:
#                     page.wait_for_selector(".css-tiq6la b", timeout=10000)
#                 except:
#                     print("⚠️ Price element not found right away")

#                 # Retry content extraction
#                 html = None
#                 for attempt in range(3):
#                     try:
#                         html = page.content()
#                         break
#                     except:
#                         print(f"⏳ Waiting for page content (attempt {attempt+1})")
#                         page.wait_for_timeout(1000)

#                 if not html:
#                     raise Exception("❌ Failed to get page content after retries")

#                 soup = BeautifulSoup(html, "html.parser")

#                 # Price
#                 try:
#                     price_node = soup.select_one(".css-tiq6la b")
#                     if price_node:
#                         price = price_node.get_text(strip=True)
#                         print(f"💲 Price: {price}")
#                 except:
#                     print("⚠️ Price not found")

#                 # Sold Out
#                 if soup.find(string=lambda t: t and "Out of stock" in t):
#                     availability = "Sold Out"
#                     price = None
#                     print("❌ Product is out of stock")

#                 # Category from breadcrumbs
#                 try:
#                     breadcrumb_nodes = soup.select("ol.css-1an1ljp li a")
#                     if breadcrumb_nodes:
#                         category = " > ".join([node.get_text(strip=True) for node in breadcrumb_nodes])
#                         print(f"🧭 Category: {category}")
#                 except:
#                     print("⚠️ Failed to parse category")

#                 browser.close()

#                 return {
#                     "price": price,
#                     "brand": brand,
#                     # "availability": availability,
#                     "category": category
#                 }

#         except Exception as e:
#             print(f"🚨 Error: {e}")
#             return {"error": str(e)}

#     # Retry logic
#     for attempt in range(1, max_retries + 2):
#         result = scrape_once(product_url)
#         if result.get("price") is not None or result.get("availability") == "Sold Out":
#             print(f"✅ Success on attempt {attempt}")
#             return result
#         else:
#             print(f"🔁 Attempt {attempt} failed, retrying...\n")
#             time.sleep(2 + attempt)

#     return {"error": "All attempts failed."}
