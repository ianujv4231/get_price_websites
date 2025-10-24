# from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
# from bs4 import BeautifulSoup
# import time
# import random

# def extract_product_details(product_url: str, max_retries: int = 1) -> dict:
#     def scrape_with_playwright(url: str) -> dict:
#         price = ""
#         brand = ""
#         category = ""

#         user_agents = [
#             "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
#             "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
#             "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:123.0) Gecko/20100101 Firefox/123.0"
#         ]

#         with sync_playwright() as p:
#             browser = p.chromium.launch(headless=True)
#             context = browser.new_context(
#                 user_agent=random.choice(user_agents),
#                 viewport={"width": 1280, "height": 800},
#                 java_script_enabled=True,
#             )

#             # 🧹 Block unnecessary resources (images, fonts)
#             context.route("**/*", lambda route, request: route.abort()
#                           if request.resource_type in ["image", "stylesheet", "font", "media"] else route.continue_())

#             page = context.new_page()
#             page.set_default_navigation_timeout(8000)

#             print(f"\n🔍 Navigating to: {url}")
#             try:
#                 page.goto(url, wait_until="domcontentloaded", timeout=8000)
#                 page.wait_for_load_state("domcontentloaded", timeout=5000)

#                 html = page.content()
#                 soup = BeautifulSoup(html, "html.parser")

#                 # --- Category Extraction (Only the category!) ---
#                 breadcrumb_tags = soup.select("ul.a-unordered-list.a-horizontal.a-size-small li span.a-list-item a")
#                 if not breadcrumb_tags:
#                     # fallback selector if Amazon changes structure
#                     breadcrumb_tags = soup.select("nav.a-breadcrumb li span a")

#                 categories = [tag.get_text(strip=True) for tag in breadcrumb_tags]
#                 if categories:
#                     category = " > ".join(categories)

#                 print(f"✅ Extracted Category: {category}")

#             except PlaywrightTimeoutError:
#                 print("⚠️ Timeout while loading the page")
#             except Exception as e:
#                 print(f"🚨 Scraping error: {e}")
#             finally:
#                 browser.close()

#         return {
#             "price": price,
#             "brand": brand,
#             "category": category
#         }

#     # 🔁 Retry logic for robustness
#     for attempt in range(1, max_retries + 2):
#         result = scrape_with_playwright(product_url)
#         if result["category"]:
#             print(f"✅ Success on attempt {attempt}")
#             return result
#         else:
#             print(f"🔁 Retry attempt {attempt} - category missing, retrying")
#             time.sleep(2)

#     print("❌ Final fallback: returning last attempt result")
#     return result




from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from bs4 import BeautifulSoup
import time
import random

def extract_product_details(product_url: str, max_retries: int = 1) -> dict:
    user_agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:123.0) Gecko/20100101 Firefox/123.0"
    ]

    result = {
        "price": "",
        "brand": "",
        "category": ""
    }

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent=random.choice(user_agents),
            viewport={"width": 1280, "height": 800},
            java_script_enabled=True,
        )

        # 🧹 Block unnecessary resources (images, fonts)
        context.route("**/*", lambda route, request: route.abort()
                      if request.resource_type in ["image", "stylesheet", "font", "media"]
                      else route.continue_())

        page = context.new_page()
        page.set_default_navigation_timeout(8000)

        for attempt in range(1, max_retries + 2):
            print(f"\n🔍 Attempt {attempt}: Navigating to {product_url}")
            try:
                page.goto(product_url, wait_until="domcontentloaded", timeout=8000)
                page.wait_for_load_state("domcontentloaded", timeout=5000)

                html = page.content()
                soup = BeautifulSoup(html, "html.parser")

                # --- Category Extraction (Only the category!) ---
                breadcrumb_tags = soup.select("ul.a-unordered-list.a-horizontal.a-size-small li span.a-list-item a")
                if not breadcrumb_tags:
                    # fallback selector if Amazon changes structure
                    breadcrumb_tags = soup.select("nav.a-breadcrumb li span a")

                categories = [tag.get_text(strip=True) for tag in breadcrumb_tags]
                if categories:
                    result["category"] = " > ".join(categories)
                    print(f"✅ Extracted Category: {result['category']}")
                    break  # ✅ Successful extraction, exit retry loop

            except PlaywrightTimeoutError:
                print(f"⚠️ Timeout on attempt {attempt}")
            except Exception as e:
                print(f"🚨 Scraping error on attempt {attempt}: {e}")

            # If failed, wait and retry
            print(f"🔁 Retry attempt {attempt} - category missing")
            time.sleep(2)

        browser.close()

    if not result["category"]:
        print("❌ Final fallback: returning last attempt result with empty category")

    return result
