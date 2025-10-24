# from playwright.sync_api import sync_playwright
# from bs4 import BeautifulSoup
# from urllib.parse import urlparse
# import re

# def extract_product_details(product_url: str) -> dict:
#     price = None
#     availability = "Available"
#     brand = "Cupshe"
#     category = "General"
#     description = None
#     retailer = "unknown"

#     try:
#         with sync_playwright() as p:
#             browser = p.chromium.launch(headless=False, slow_mo=50)
#             context = browser.new_context()
#             page = context.new_page()

#             print("🌐 Navigating to Cupshe product page...")
#             page.goto(product_url, wait_until="domcontentloaded", timeout=60000)

#             # ⏳ Allow time for redirects and canonical retailer
#             page.wait_for_timeout(5000)
#             current_url = page.url
#             parsed = urlparse(current_url)
#             if parsed.hostname:
#                 retailer = parsed.hostname.replace("www.", "")
#             print(f"🏷️ Retailer detected: {retailer}")

#             # 💲 Extract price
#             try:
#                 page.wait_for_selector('#pdp-price span[aria-hidden="true"]', timeout=8000)
#                 price_node = page.locator('#pdp-price span[aria-hidden="true"]').first
#                 if price_node.is_visible():
#                     raw_price = price_node.text_content().strip()
#                     price = "$ " + re.sub(r"[^\d.]", "", raw_price)
#                     print(f"💲 Price extracted: {price}")
#             except:
#                 print("⚠️ Price not found.")

#             # 🌐 Extract HTML content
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

#             # 🧭 Category via title-based keyword inference
#             try:
#                 title_node = soup.select_one('span.pdp-title-innerText')
#                 if title_node:
#                     title_text = title_node.get_text(strip=True).lower()
#                     if "jeans" in title_text:
#                         category = "Bottoms > Jeans"
#                     elif "dress" in title_text:
#                         category = "Dresses"
#                     elif "top" in title_text:
#                         category = "Tops"
#                     elif "skirt" in title_text:
#                         category = "Bottoms > Skirts"
#                     print(f"🧭 Category derived from title: {category}")
#             except Exception as e:
#                 print(f"⚠️ Category extraction failed: {str(e)}")

#             # 📄 Optional: placeholder for future description extraction
#             description = None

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



# from playwright.sync_api import sync_playwright
# from bs4 import BeautifulSoup
# from urllib.parse import urlparse
# import re

# def extract_product_details(product_url: str) -> dict:
#     price = None
#     availability = "Available"
#     brand = "Cupshe"
#     category = "General"
#     description = None
#     retailer = "unknown"

#     try:
#         with sync_playwright() as p:
#             browser = p.chromium.launch(headless=False, slow_mo=50)
#             context = browser.new_context()
#             page = context.new_page()

#             print("🌐 Navigating to Cupshe product page...")
#             page.goto(product_url, wait_until="domcontentloaded", timeout=60000)
#             page.wait_for_timeout(5000)

#             # 🏷️ Retailer from final URL
#             current_url = page.url
#             parsed = urlparse(current_url)
#             if parsed.hostname:
#                 retailer = parsed.hostname.replace("www.", "")
#             print(f"🏷️ Retailer detected: {retailer}")

#             # 💲 Extract price
#             try:
#                 page.wait_for_selector('#pdp-price span[aria-hidden="true"]', timeout=8000)
#                 price_node = page.locator('#pdp-price span[aria-hidden="true"]').first
#                 if price_node.is_visible():
#                     price_raw = price_node.text_content().strip()
#                     price = re.sub(r'\$[\s]*([0-9.,]+)', r'$ \1', price_raw)
#                     print(f"💲 Price extracted: {price}")
#             except:
#                 print("⚠️ Price not found.")

#             # 🌐 Get full HTML content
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

#             # 📄 Extract description
#             try:
#                 desc_node = soup.select_one('#product-description')
#                 if desc_node:
#                     description = desc_node.get_text(separator=" ", strip=True)
#                     print(f"📄 Description: {description[:80]}...")
#             except Exception as e:
#                 print(f"⚠️ Description extraction failed: {str(e)}")

#             # 🧭 Build category from product title
#             try:
#                 title_node = soup.select_one('span.pdp-title-innerText')
#                 if title_node:
#                     title_text = title_node.get_text(strip=True)
#                     print(f"📦 Title: {title_text}")

#                     category = "Bottoms"
#                     if "jean" in title_text.lower():
#                         category += " > Jeans"

#                     # Add modifiers like "Frayed Hem", "Straight Leg", etc.
#                     known_keywords = {
#                         "whiskered": "Whiskered",
#                         "frayed": "Frayed Hem",
#                         "distressed": "Distressed",
#                         "straight": "Straight Leg",
#                         "skinny": "Skinny",
#                         "wide": "Wide Leg",
#                         "bootcut": "Bootcut",
#                         "flare": "Flare",
#                         "cropped": "Cropped",
#                         "high": "High Rise",
#                         "mid": "Mid Rise",
#                         "low": "Low Rise"
#                     }

#                     for word in re.findall(r'\b[a-zA-Z]+\b', title_text.lower()):
#                         if word in known_keywords:
#                             mod = known_keywords[word]
#                             if mod not in category:
#                                 category += f" > {mod}"

#                     print(f"🧭 Category derived from title: {category}")
#             except Exception as e:
#                 print(f"⚠️ Title/category parsing failed: {str(e)}")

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


# from playwright.sync_api import sync_playwright
# from bs4 import BeautifulSoup
# from urllib.parse import urlparse
# import re

# def extract_product_details(product_url: str) -> dict:
#     price = None
#     availability = "Available"
#     brand = "Cupshe"
#     category = "General"
#     description = None
#     retailer = "unknown"

#     try:
#         with sync_playwright() as p:
#             browser = p.chromium.launch(headless=False, slow_mo=50)
#             context = browser.new_context()
#             page = context.new_page()

#             print("🌐 Navigating to Cupshe product page...")
#             page.goto(product_url, wait_until="domcontentloaded", timeout=60000)
#             page.wait_for_timeout(5000)  # Let JS hydrate components

#             # 🏷️ Canonical Retailer
#             current_url = page.url
#             parsed = urlparse(current_url)
#             if parsed.hostname:
#                 retailer = parsed.hostname.replace("www.", "")
#             print(f"🏷️ Retailer detected: {retailer}")

#             # 💲 Price Extraction with retries
#             try:
#                 for _ in range(3):
#                     try:
#                         price_node = page.locator('#pdp-price span[aria-hidden="true"]').first
#                         price_node.wait_for(timeout=4000)
#                         if price_node.is_visible():
#                             raw_price = price_node.text_content().strip()
#                             price = "$ " + re.sub(r"[^\d.]", "", raw_price)
#                             print(f"💲 Price extracted: {price}")
#                             break
#                     except:
#                         page.wait_for_timeout(1000)
#                 if not price:
#                     print("⚠️ Price not visible after retries.")
#             except Exception as e:
#                 print(f"⚠️ Price extraction failed: {str(e)}")

#             # 🌐 Grab HTML for further extraction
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

#             # 🧭 Category via title-based keyword inference
#             try:
#                 title_node = soup.select_one('span.pdp-title-innerText')
#                 if title_node:
#                     title_text = title_node.get_text(strip=True)
#                     print(f"📦 Title: {title_text}")

#                     category = "Bottoms"
#                     if "jean" in title_text.lower():
#                         category += " > Jeans"

#                     # Add keyword-based modifiers
#                     modifiers = {
#                         "whiskered": "Whiskered",
#                         "frayed": "Frayed Hem",
#                         "straight": "Straight Leg",
#                         "skinny": "Skinny",
#                         "wide": "Wide Leg",
#                         "bootcut": "Bootcut",
#                         "flare": "Flare",
#                         "high": "High Rise",
#                         "cropped": "Cropped"
#                     }

#                     for word in title_text.lower().split():
#                         if word in modifiers:
#                             mod = modifiers[word]
#                             if mod not in category:
#                                 category += f" > {mod}"
#                     print(f"🧭 Category derived from title: {category}")
#             except Exception as e:
#                 print(f"⚠️ Title/category parsing failed: {str(e)}")

#             # 📄 Optional future: description logic if Cupshe adds a description block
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

def extract_product_details(product_url: str, max_retries: int = 7) -> dict:
    def scrape_once(url: str) -> dict:
        price = ""
        availability = "Available"
        brand = "Cupshe"
        category = ""
        description = None
        retailer = "unknown"

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True, slow_mo=50)
                context = browser.new_context()
                page = context.new_page()

                print(f"\n🌐 Navigating to Cupshe product page: {url}")
                try:
                    response = page.goto(url, wait_until="load", timeout=60000)
                    print(f"✅ Final URL: {page.url}")

                    # 🔁 Redirect chain
                    req = response.request if response else None
                    redirect_chain = []
                    while req and req.redirected_from:
                        redirect_chain.append(req.url)
                        req = req.redirected_from
                    if redirect_chain:
                        print("🔁 Redirect chain:")
                        for r in reversed(redirect_chain):
                            print("   ↪", r)

                    page.wait_for_timeout(3000)  # Let JS hydrate

                    # 🏷️ Extract retailer from final domain
                    parsed = urlparse(page.url)
                    if parsed.hostname:
                        retailer = parsed.hostname.replace("www.", "")
                    print(f"🏷️ Retailer detected: {retailer}")

                    # 💲 Price extraction with retries
                    try:
                        for _ in range(3):
                            try:
                                price_node = page.locator('#pdp-price span[aria-hidden="true"]').first
                                price_node.wait_for(timeout=4000)
                                if price_node.is_visible():
                                    raw_price = price_node.text_content().strip()
                                    price = "$ " + re.sub(r"[^\d.]", "", raw_price)
                                    print(f"💲 Price extracted: {price}")
                                    break
                            except:
                                page.wait_for_timeout(1000)
                        if not price:
                            print("⚠️ Price not visible after retries.")
                    except Exception as e:
                        print(f"⚠️ Price extraction failed: {str(e)}")

                    # 🌐 Get HTML for fallback parsing
                    html = None
                    for _ in range(3):
                        try:
                            html = page.content()
                            break
                        except:
                            page.wait_for_timeout(1000)

                    if not html:
                        raise Exception("❌ Page content not available.")

                    soup = BeautifulSoup(html, "html.parser")

                    # 🧭 Infer category from title
                    try:
                        title_node = soup.select_one('span.pdp-title-innerText')
                        if title_node:
                            title_text = title_node.get_text(strip=True)
                            print(f"📦 Title: {title_text}")

                            category = "Bottoms"
                            if "jean" in title_text.lower():
                                category += " > Jeans"

                            # Keyword-based modifiers
                            modifiers = {
                                "whiskered": "Whiskered",
                                "frayed": "Frayed Hem",
                                "straight": "Straight Leg",
                                "skinny": "Skinny",
                                "wide": "Wide Leg",
                                "bootcut": "Bootcut",
                                "flare": "Flare",
                                "high": "High Rise",
                                "cropped": "Cropped"
                            }

                            for word in title_text.lower().split():
                                if word in modifiers:
                                    mod = modifiers[word]
                                    if mod not in category:
                                        category += f" > {mod}"
                            print(f"🧭 Category derived from title: {category}")
                    except Exception as e:
                        print(f"⚠️ Title/category parsing failed: {str(e)}")

                    # (Optional future block for description extraction)
                    return {
                        # "retailer": retailer,
                        "price": price,
                        "brand": brand,
                        # "availability": availability,
                        "category": category,
                        # "description": description
                    }

                finally:
                    browser.close()

        except Exception as e:
            print(f"🚨 Exception occurred: {str(e)}")
            return {"error": str(e)}

    # 🔁 Retry mechanism
    for attempt in range(1, max_retries + 2):
        result = scrape_once(product_url)
        if result.get("price"):
            print(f"✅ Success on attempt {attempt}")
            return result
        else:
            print(f"🔁 Attempt {attempt} failed. Retrying...\n")
            time.sleep(1)

    print("❌ All retries failed. Returning last result.")
    return result


# Example usage
if __name__ == "__main__":
    url = "https://www.cupshe.com/products/blue-high-waisted-wide-leg-jeans"
    result = extract_product_details(url)
    print("\n🧾 Final Product Details:")
    from pprint import pprint
    pprint(result)
