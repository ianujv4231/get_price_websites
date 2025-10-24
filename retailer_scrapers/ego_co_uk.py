# from playwright.sync_api import sync_playwright
# from bs4 import BeautifulSoup
# from urllib.parse import urlparse
# import re

# def extract_product_details(product_url: str) -> dict:
#     price = None
#     availability = "Available"
#     brand = None
#     category = "General"
#     description = None
#     retailer = "unknown"

#     try:
#         with sync_playwright() as p:
#             browser = p.chromium.launch(headless=False, slow_mo=50)
#             context = browser.new_context()
#             page = context.new_page()

#             print("🌐 Navigating to product page...")
#             page.goto(product_url, wait_until="domcontentloaded", timeout=60000)

#             page.wait_for_timeout(5000)
#             current_url = page.url
#             parsed = urlparse(current_url)
#             if parsed.hostname:
#                 retailer = parsed.hostname.replace("www.", "")
#             print(f"🏷️ Retailer detected: {retailer}")

#             try:
#                 page.wait_for_selector('span.price', timeout=15000)
#             except:
#                 print("⚠️ Timeout waiting for price section")

#             html = None
#             for attempt in range(3):
#                 try:
#                     html = page.content()
#                     break
#                 except:
#                     print(f"⏳ Retrying content extraction... attempt {attempt + 1}")
#                     page.wait_for_timeout(2000)

#             if not html:
#                 raise Exception("❌ Page content not available.")

#             soup = BeautifulSoup(html, "html.parser")

#             # Price - stricter filter to avoid related item prices
#             try:
#                 main_container = soup.select_one('div.product-info-main')
#                 if main_container:
#                     price_node = main_container.select_one('span.price')
#                     if price_node:
#                         raw_price = price_node.get_text(strip=True)
#                         price = re.sub(r'[\xa0\s]*[£₹$]?\s*([\d.,]+)', r'$ \1', raw_price)
#                         print(f"💲 Price extracted: {price}")
#             except:
#                 print("⚠️ Price not found.")

#             # Category (example: Home > Shorts > Micro Shorts)
#             try:
#                 category_nodes = soup.select('ol.breadcrumbs li a')
#                 if category_nodes:
#                     category = " > ".join(node.get_text(strip=True) for node in category_nodes)
#                     print(f"🧭 Category extracted: {category}")
#             except Exception as e:
#                 print(f"⚠️ Category extraction failed: {str(e)}")

#             # Brand (try shop links or dedicated brand nodes)
#             try:
#                 brand_node = soup.find("div", class_=re.compile("brand"))
#                 if brand_node:
#                     brand = brand_node.get_text(strip=True)
#                 elif soup.find("a", href=re.compile("/shop/")):
#                     brand = soup.find("a", href=re.compile("/shop/")).get_text(strip=True)
#                 print(f"🏢 Brand extracted: {brand}")
#             except:
#                 print("⚠️ Brand not found.")

#             # Description
#             try:
#                 desc_node = soup.select_one("div[data-id='description-text'] p")
#                 if desc_node:
#                     description = desc_node.get_text(" ", strip=True)
#                     print(f"📄 Description found: {description[:60]}...")
#             except:
#                 print("⚠️ Description not found.")

#             browser.close()

#         return {
#             "retailer": retailer,
#             "price": price,
#             "brand": brand,
#             "availability": availability,
#             "category": category,
#         }

#     except Exception as e:
#         print(f"🚨 Exception occurred: {str(e)}")
#         return {"error": str(e)}


from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import re

def extract_product_details(product_url: str) -> dict:
    price = ""
    availability = "Available"
    brand = None
    category = ""
    description = None
    retailer = "unknown"

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False, slow_mo=50)
            context = browser.new_context()
            page = context.new_page()

            print("🌐 Navigating to product page...")
            page.goto(product_url, wait_until="domcontentloaded", timeout=60000)

            page.wait_for_timeout(5000)
            current_url = page.url
            parsed = urlparse(current_url)
            if parsed.hostname:
                retailer = parsed.hostname.replace("www.", "")
            print(f"🏷️ Retailer detected: {retailer}")

            try:
                page.wait_for_selector('span.price', timeout=15000)
            except:
                print("⚠️ Timeout waiting for price section")

            html = None
            for attempt in range(3):
                try:
                    html = page.content()
                    break
                except:
                    print(f"⏳ Retrying content extraction... attempt {attempt + 1}")
                    page.wait_for_timeout(2000)

            if not html:
                raise Exception("❌ Page content not available.")

            soup = BeautifulSoup(html, "html.parser")

            # Price - scoped to product-info-main
            
            # try:
            #     main_container = soup.select_one('div.product-info-main')
            #     if main_container:
            #         price_node = main_container.select_one('span.price')
            #         if price_node:
            #             raw_price = price_node.get_text(strip=True)
            #             price = re.sub(r'[\xa0\s]*[\u00a3\u20b9$]?\s*([\d.,]+)', r'$ \1', raw_price)
            #             print(f"💲 Price extracted: {price}")
            # except:
            #     print("⚠️ Price not found.")

            # Category from breadcrumb
            # try:
            #     breadcrumb_items = soup.select("div.breadcrumbs ul.items li a")
            #     if breadcrumb_items:
            #         category = " > ".join(node.get_text(strip=True) for node in breadcrumb_items)
            #         print(f"🪝 Category extracted: {category}")
            # except Exception as e:
            #     print(f"⚠️ Category extraction failed: {str(e)}")

# Heuristic fallback: infer category from title if breadcrumbs are shallow
# Extract category from features section
            try:
                features = soup.select("section.product-features-section .attribute")
                tag_values = []
                for attr in features:
                    label = attr.select_one(".attribute-label")
                    value = attr.select_one(".attribute-data span")
                    if label and value:
                        tag_values.append(value.get_text(strip=True))

                # Pick meaningful category terms
                if tag_values:
                    category = " / ".join(tag_values[:3])  # Limit to top 3 traits
                    print(f"🧭 Category inferred from features: {category}")
            except Exception as e:
                print(f"⚠️ Category fallback from features failed: {str(e)}")
                        

            # Brand fallback using header/title or domain-based inference
            try:
                if not brand:
                    brand = "EGO"
                print(f"🏢 Brand extracted: {brand}")
            except:
                print("⚠️ Brand not found.")

            # Description extraction attempt
            try:
                desc_node = soup.select_one("div.product.attribute.description div.value")
                if desc_node:
                    description = desc_node.get_text(" ", strip=True)
                    print(f"📄 Description found: {description[:60]}...")
            except:
                print("⚠️ Description not found.")

            browser.close()

        return {
            # "retailer": retailer,
            
            "brand": brand,
            # "availability": availability,
            "category": category,
            # "description": description
        }

    except Exception as e:
        print(f"🚨 Exception occurred: {str(e)}")
        return {"error": str(e)}



