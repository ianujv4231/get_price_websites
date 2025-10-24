from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import json

# def extract_product_details(product_url: str) -> dict:
#     price = None
#     availability = "Available"
#     brand = "Walmart"
#     category = "General"

#     try:
#         with sync_playwright() as p:
#             browser = p.chromium.launch(headless=False, slow_mo=50)  # Set headless=True in prod
#             page = browser.new_page()
#             page.goto(product_url, timeout=60000)
#             page.wait_for_timeout(6000)

#             html = page.content()
#             soup = BeautifulSoup(html, "html.parser")

#             # ✅ Extract price
#             price_tag = soup.find("span", attrs={"data-seo-id": "hero-price"})
#             if price_tag:
#                 price = price_tag.get_text(strip=True)

#             # ❌ Check if sold out
#             if soup.find(string=lambda text: text and "out of stock" in text.lower()):
#                 availability = "Sold Out"
#                 price = None

#             # ✅ Extract brand
#             brand_dt = soup.find("dt", string=lambda t: t and "Brand" in t)
#             if brand_dt:
#                 brand_dd = brand_dt.find_next_sibling("dd")
#                 if brand_dd:
#                     brand = brand_dd.get_text(strip=True)

#             # ✅ Extract category from BreadcrumbList in JSON-LD
#             json_ld = soup.find("script", type="application/ld+json")
#             if json_ld:
#                 try:
#                     data = json.loads(json_ld.string)
#                     if isinstance(data, dict) and data.get("@type") == "BreadcrumbList":
#                         items = data.get("itemListElement", [])
#                         if isinstance(items, list) and items:
#                             last_item = items[-1]
#                             if "item" in last_item and "name" in last_item["item"]:
#                                 category = last_item["item"]["name"]
#                 except Exception:
#                     pass

#             browser.close()

#         return {
#             "price": price,
#             "brand": brand,
#             "availability": availability,
#             "category": category
#         }

#     except Exception as e:
#         return {"error": str(e)}


def extract_product_details(product_url: str) -> dict:
    price = ""
    availability = None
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

            # Extract price
            # price_tag = soup.find("span", attrs={"data-seo-id": "hero-price"})
            # if price_tag:
            #     price = price_tag.get_text(strip=True)
            #     availability = "Avaialble"

            # Check if sold out
            if soup.find(string=lambda text: text and "out of stock" in text.lower()):
                availability = "Sold Out"
                price = None

            # # Extract brand
            # brand_dt = soup.find("dt", string=lambda t: t and "Brand" in t)
            # if brand_dt:
            #     brand_dd = brand_dt.find_next_sibling("dd")
            #     if brand_dd:
            #         brand = brand_dd.get_text(strip=True)

            # Extract category from JSON-LD script tags
            script_tags = soup.find_all("script", type="application/ld+json")
            for script in script_tags:
                try:
                    if script.string:
                        data = json.loads(script.string)
                        if isinstance(data, dict) and data.get("@type") == "BreadcrumbList":
                            items = data.get("itemListElement", [])
                            if items and len(items) > 0:
                                # Get the last breadcrumb item which is typically the most specific category
                                last_item = items[-1]
                                if "item" in last_item and "name" in last_item["item"]:
                                    category = last_item["item"]["name"]
                                    break  # Found the category, exit the loop
                except Exception as e:
                    print(f"Error parsing JSON-LD: {e}")
                    continue

            browser.close()

        return {
            "price": price,
            "brand": brand,
            # "availability": availability,
            "category": category
        }

    except Exception as e:
        return {"error": str(e)}


