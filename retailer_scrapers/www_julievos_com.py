# import requests
# from bs4 import BeautifulSoup
# import re

# headers = {
#     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
#     "Accept-Language": "en-US,en;q=0.9"
# }

# def extract_product_details(product_url: str) -> dict:
#     try:
#         response = requests.get(product_url, headers=headers, timeout=30)
#         soup = BeautifulSoup(response.text, "html.parser")

#         price = None
#         compare_price = None
#         availability = "Available"
#         brand = "Julie Vos"
#         category = "Jewelry"

#         # Detect sold out message
#         sold_out_div = soup.find("div", class_=re.compile(r"\brte\b"))
#         if sold_out_div and "no longer available" in sold_out_div.get_text(strip=True).lower():
#             availability = "Sold Out"

#         # Only extract price if available
#         if availability == "Available":
#             # Regular price
#             variant_price_tag = soup.find("variant-price")
#             if variant_price_tag:
#                 price_text = variant_price_tag.get_text(strip=True)
#                 if price_text:
#                     price = price_text

#             # Sale/Compare price
#             compare_price_tag = soup.find("variant-compare-price")
#             if compare_price_tag:
#                 compare_text = compare_price_tag.get_text(strip=True)
#                 if compare_text:
#                     compare_price = compare_text

#         # Final price logic
#         if price and compare_price:
#             final_price = f"{price} (was {compare_price})"
#         elif price:
#             final_price = price
#         else:
#             final_price = None  # Explicitly return None if no price is found

#         return {
#             "price": final_price,
#             "brand": brand,
#             "availability": availability,
#             "category": category
#         }

#     except Exception as e:
#         return {"error": str(e)}




import requests
from bs4 import BeautifulSoup
import re
import time

headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9"
}

def extract_product_details(product_url: str, max_retries: int = 2) -> dict:
    for attempt in range(1, max_retries + 2):
        try:
            print(f"🌐 Attempt {attempt}: Fetching {product_url}")
            response = requests.get(product_url, headers=headers, timeout=30)
            if response.status_code != 200:
                raise Exception(f"Request failed with status code {response.status_code}")

            soup = BeautifulSoup(response.text, "html.parser")

            price = ""
            compare_price = None
            availability = "Available"
            brand = "Julie Vos"
            category = "Jewelry"

            # ❌ Detect sold out
            sold_out_div = soup.find("div", class_=re.compile(r"\brte\b"))
            if sold_out_div and "no longer available" in sold_out_div.get_text(strip=True).lower():
                availability = "Sold Out"

            # 💲 Extract prices
            if availability == "Available":
                price_tag = soup.find("variant-price")
                if price_tag:
                    price_text = price_tag.get_text(strip=True)
                    if price_text:
                        price = price_text

                compare_tag = soup.find("variant-compare-price")
                if compare_tag:
                    compare_text = compare_tag.get_text(strip=True)
                    if compare_text:
                        compare_price = compare_text

            # Final formatting
            if price and compare_price:
                final_price = f"{price} (was {compare_price})"
            elif price:
                final_price = price
            else:
                final_price = None

            # ✅ Success condition: price exists or clearly Sold Out
            if final_price or availability == "Sold Out":
                print(f"✅ Success on attempt {attempt}")
                return {
                    "price": final_price,
                    "brand": brand,
                    # "availability": availability,
                    "category": category
                }

            raise Exception("Price not found and product not marked as Sold Out.")

        except Exception as e:
            print(f"⚠️ Attempt {attempt} failed: {str(e)}")
            if attempt < max_retries + 1:
                time.sleep(2 + attempt)  # basic backoff
            else:
                return {"error": str(e)}



# if __name__ == "__main__":
#     url = "https://www.julievos.com/products/soho-pearl-hinge-cuff-gold-pearl"
#     from pprint import pprint
#     pprint(extract_product_details(url))