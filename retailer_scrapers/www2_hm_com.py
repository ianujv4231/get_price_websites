import requests
from bs4 import BeautifulSoup
import time
headers = {
    "User-Agent": "Mozilla/5.0",
    "Accept-Language": "en-US,en;q=0.9"
}

# def infer_hm_category(title: str, description: str) -> str:
#     title = title.lower()
#     description = description.lower()

#     if "blazer" in title or "blazer" in description:
#         return "Women > Clothing > Blazers"
#     elif "shorts" in title or "shorts" in description:
#         return "Women > Clothing > Shorts"
#     elif "dress" in title or "dress" in description:
#         return "Women > Clothing > Dresses"
#     elif "jacket" in title or "jacket" in description:
#         return "Women > Clothing > Jackets"
#     elif "skirt" in title or "skirt" in description:
#         return "Women > Clothing > Skirts"
#     elif "coat" in title or "coat" in description:
#         return "Women > Clothing > Coats"
#     elif "shirt" in title or "shirt" in description:
#         return "Women > Clothing > Shirts"
#     elif "jeans" in title or "jeans" in description:
#         return "Women > Clothing > Jeans"
#     elif "t-shirt" in title or "t-shirt" in description:
#         return "Women > Clothing > T-Shirts"
#     else:
#         return "Women > Clothing > Unknown"

# def infer_hm_category(title: str, description: str) -> str:
#     title = (title or "").lower()
#     description = (description or "").lower()

#     # Dresses & Skirts
#     if "dress" in title or "dress" in description:
#         return "Women > Clothing > Dresses"
#     elif "skirt" in title or "skirt" in description:
#         return "Women > Clothing > Skirts"

#     # Tops
#     elif "blouse" in title or "blouse" in description:
#         return "Women > Clothing > Blouses & Shirts"
#     elif "shirt" in title or "shirt" in description:
#         return "Women > Clothing > Blouses & Shirts"
#     elif "top" in title or "top" in description:
#         return "Women > Clothing > Tops"
#     elif "t-shirt" in title or "t-shirt" in description:
#         return "Women > Clothing > T-Shirts"
#     elif "tank" in title or "tank" in description:
#         return "Women > Clothing > Tank Tops"
#     elif "bodysuit" in title or "bodysuit" in description:
#         return "Women > Clothing > Bodysuits"

#     # Bottoms
#     elif "short" in title or "short" in description:
#         return "Women > Clothing > Shorts"
#     elif "jeans" in title or "jeans" in description:
#         return "Women > Clothing > Jeans"
#     elif "trousers" in title or "trousers" in description or "pants" in title or "pants" in description:
#         return "Women > Clothing > Pants & Trousers"
#     elif "leggings" in title or "leggings" in description:
#         return "Women > Clothing > Leggings"

#     # Outerwear
#     elif "blazer" in title or "blazer" in description:
#         return "Women > Clothing > Blazers"
#     elif "jacket" in title or "jacket" in description:
#         return "Women > Clothing > Jackets"
#     elif "coat" in title or "coat" in description:
#         return "Women > Clothing > Coats"
#     elif "vest" in title or "vest" in description:
#         return "Women > Clothing > Vests"

#     # Knitwear & Warm Layers
#     elif "sweater" in title or "sweater" in description:
#         return "Women > Clothing > Sweaters"
#     elif "cardigan" in title or "cardigan" in description:
#         return "Women > Clothing > Cardigans"
#     elif "hoodie" in title or "hoodie" in description:
#         return "Women > Clothing > Hoodies"
#     elif "sweatshirt" in title or "sweatshirt" in description:
#         return "Women > Clothing > Sweatshirts"

#     # Sleep & Loungewear
#     elif "pajama" in title or "pajama" in description or "pyjama" in description:
#         return "Women > Clothing > Pajamas"
#     elif "robe" in title or "robe" in description:
#         return "Women > Clothing > Robes"
#     elif "loungewear" in title or "loungewear" in description:
#         return "Women > Clothing > Loungewear"

#     # Activewear
#     elif "sports bra" in title or "sports bra" in description:
#         return "Women > Clothing > Activewear > Sports Bras"
#     elif "activewear" in title or "activewear" in description:
#         return "Women > Clothing > Activewear"
#     elif "gym" in title or "gym" in description:
#         return "Women > Clothing > Activewear"

#     # Swimwear
#     elif "bikini" in title or "bikini" in description:
#         return "Women > Clothing > Swimwear > Bikinis"
#     elif "swimsuit" in title or "swimsuit" in description:
#         return "Women > Clothing > Swimwear > One-Piece"
#     elif "swim" in title or "swim" in description:
#         return "Women > Clothing > Swimwear"

#     # Undergarments
#     elif "bra" in title or "bra" in description:
#         return "Women > Clothing > Lingerie > Bras"
#     elif "panty" in title or "panty" in description or "brief" in title:
#         return "Women > Clothing > Lingerie > Panties"
#     elif "lingerie" in title or "lingerie" in description:
#         return "Women > Clothing > Lingerie"

#     # Default fallback
#     else:
#         return "Women > Clothing > Other"

# def infer_hm_category(title: str, description: str, gender: str = "women") -> str:
#     title = (title or "").lower()
#     description = (description or "").lower()
#     gender_prefix = "Women" if gender.lower() == "women" else "Men"

#     # --- Clothing ---
#     if "dress" in title or "dress" in description:
#         return f"{gender_prefix} > Clothing > Dresses"
#     elif "skirt" in title or "skirt" in description:
#         return f"{gender_prefix} > Clothing > Skirts"
#     elif "jumpsuit" in title or "jumpsuit" in description or "overall" in title:
#         return f"{gender_prefix} > Clothing > Jumpsuits & Overalls"
#     elif "short" in title or "short" in description:
#         return f"{gender_prefix} > Clothing > Shorts"
#     elif "blazer" in title or "blazer" in description or "vest" in title:
#         return f"{gender_prefix} > Clothing > Blazers & Vests"
#     elif "jean" in title or "jean" in description:
#         return f"{gender_prefix} > Clothing > Jeans"
#     elif "pant" in title or "pant" in description or "trouser" in title:
#         return f"{gender_prefix} > Clothing > Pants"
#     elif "top" in title or "top" in description or "t-shirt" in title:
#         return f"{gender_prefix} > Clothing > Tops & T-Shirts"
#     elif "shirt" in title or "shirt" in description or "blouse" in title:
#         return f"{gender_prefix} > Clothing > Shirts & Blouses"
#     elif "sweater" in title or "sweater" in description:
#         return f"{gender_prefix} > Clothing > Sweaters"
#     elif "cardigan" in title or "cardigan" in description:
#         return f"{gender_prefix} > Clothing > Cardigans"
#     elif "hoodie" in title or "hoodie" in description:
#         return f"{gender_prefix} > Clothing > Hoodies & Sweatshirts"
#     elif "coat" in title or "coat" in description:
#         return f"{gender_prefix} > Clothing > Coats"
#     elif "jacket" in title or "jacket" in description:
#         return f"{gender_prefix} > Clothing > Jackets"
#     elif "loungewear" in title or "loungewear" in description:
#         return f"{gender_prefix} > Clothing > Loungewear"
#     elif "sleepwear" in title or "pajama" in description or "pyjama" in description:
#         return f"{gender_prefix} > Clothing > Sleepwear"
#     elif "lingerie" in title or "bra" in description or "panty" in description:
#         return f"{gender_prefix} > Clothing > Lingerie"
#     elif "legging" in title or "legging" in description:
#         return f"{gender_prefix} > Clothing > Leggings"
#     elif "jogger" in title or "jogger" in description:
#         return f"{gender_prefix} > Clothing > Joggers"
#     elif "cargo" in title or "cargo" in description:
#         return f"{gender_prefix} > Clothing > Cargo Pants"
#     elif "wide leg" in title or "wide-leg" in title or "wide leg" in description:
#         return f"{gender_prefix} > Clothing > Wide Leg Pants"
#     elif "high waist" in title or "high-waist" in title or "high rise" in title:
#         return f"{gender_prefix} > Clothing > High Waisted Pants"
#     elif "linen" in title or "linen" in description:
#         return f"{gender_prefix} > Clothing > Linen Pants"
#     elif "chino" in title or "chino" in description or "slack" in title:
#         return f"{gender_prefix} > Clothing > Chinos & Slacks"
#     elif "flare" in title or "flare" in description:
#         return f"{gender_prefix} > Clothing > Flared Pants"
#     elif "pant" in title or "pant" in description or "trouser" in title:
#         return f"{gender_prefix} > Clothing > Pants"

#     # --- Shoes ---
#     elif "sneaker" in title or "sneaker" in description:
#         return f"{gender_prefix} > Shoes > Sneakers"
#     elif "boot" in title or "boot" in description:
#         return f"{gender_prefix} > Shoes > Boots"
#     elif "heel" in title or "heel" in description:
#         return f"{gender_prefix} > Shoes > Heels"
#     elif "flat" in title or "flat" in description:
#         return f"{gender_prefix} > Shoes > Ballet Flats"
#     elif "loafer" in title or "loafer" in description:
#         return f"{gender_prefix} > Shoes > Loafers"
#     elif "slipper" in title or "slipper" in description:
#         return f"{gender_prefix} > Shoes > Slippers"
#     elif "sandal" in title or "sandal" in description:
#         return f"{gender_prefix} > Shoes > Sandals"

#     # --- Accessories ---
#     elif "hat" in title or "hat" in description:
#         return f"{gender_prefix} > Accessories > Hats"
#     elif "bag" in title or "bag" in description:
#         return f"{gender_prefix} > Accessories > Bags"
#     elif "scarf" in title or "scarf" in description:
#         return f"{gender_prefix} > Accessories > Scarves"
#     elif "jewelry" in title or "jewelry" in description or "earring" in description or "necklace" in description:
#         return f"{gender_prefix} > Accessories > Jewelry"
#     elif "belt" in title or "belt" in description:
#         return f"{gender_prefix} > Accessories > Belts"
#     elif "glove" in title or "glove" in description:
#         return f"{gender_prefix} > Accessories > Gloves"
#     elif "sunglass" in title or "sunglass" in description:
#         return f"{gender_prefix} > Accessories > Sunglasses"

#     # --- Beauty ---
#     elif "makeup" in title or "makeup" in description or "foundation" in description:
#         return "Beauty > Makeup"
#     elif "nail" in title or "nail" in description:
#         return "Beauty > Nails"
#     elif "perfume" in title or "fragrance" in description:
#         return "Beauty > Fragrance"
#     elif "skincare" in title or "moisturizer" in description or "serum" in description:
#         return "Beauty > Skincare"

#     # --- Fallback ---
#     return f"{gender_prefix} > Clothing > Other"




# def extract_product_details(product_url: str) -> dict:
#     try:
#         response = requests.get(product_url, headers=headers, timeout=30)
#         soup = BeautifulSoup(response.text, "html.parser")

#         # --- Title ---
#         title_tag = soup.find("h1")
#         title = title_tag.get_text(strip=True) if title_tag else ""

#         # --- Description ---
#         desc_tag = soup.find("div", class_="details-description")
#         description = desc_tag.get_text(strip=True) if desc_tag else ""

#         # --- Price ---
#         price_tag = soup.select_one("span.edbe20")
#         price = price_tag.get_text(strip=True) if price_tag else "Not found"

#         # --- Brand ---
#         brand = "H&M"

#         # --- Category (inferred) ---
#         category = infer_hm_category(title, description)

#         return {
#             "price": price,
#             "brand": brand,
#             "category": category
#         }

#     except Exception as e:
#         return {"error": str(e)}


def infer_hm_category(title: str, description: str) -> str:
    title = (title or "").lower()
    description = (description or "").lower()

    # --- Clothing ---
    if "dress" in title or "dress" in description:
        return "Clothing > Dresses"
    elif "skirt" in title or "skirt" in description:
        return "Clothing > Skirts"
    elif "jumpsuit" in title or "jumpsuit" in description or "overall" in title:
        return "Clothing > Jumpsuits & Overalls"
    elif "short" in title or "short" in description:
        return "Clothing > Shorts"
    elif "blazer" in title or "blazer" in description or "vest" in title:
        return "Clothing > Blazers & Vests"
    elif "jean" in title or "jean" in description:
        return "Clothing > Jeans"
    elif "pant" in title or "pant" in description or "trouser" in title:
        return "Clothing > Pants"
    elif "top" in title or "top" in description or "t-shirt" in title:
        return "Clothing > Tops & T-Shirts"
    elif "shirt" in title or "shirt" in description or "blouse" in title:
        return "Clothing > Shirts & Blouses"
    elif "sweater" in title or "sweater" in description:
        return "Clothing > Sweaters"
    elif "cardigan" in title or "cardigan" in description:
        return "Clothing > Cardigans"
    elif "hoodie" in title or "hoodie" in description:
        return "Clothing > Hoodies & Sweatshirts"
    elif "coat" in title or "coat" in description:
        return "Clothing > Coats"
    elif "jacket" in title or "jacket" in description:
        return "Clothing > Jackets"
    elif "loungewear" in title or "loungewear" in description:
        return "Clothing > Loungewear"
    elif "sleepwear" in title or "pajama" in description or "pyjama" in description:
        return "Clothing > Sleepwear"
    elif "lingerie" in title or "bra" in description or "panty" in description:
        return "Clothing > Lingerie"
    elif "legging" in title or "legging" in description:
        return "Clothing > Leggings"
    elif "jogger" in title or "jogger" in description:
        return "Clothing > Joggers"
    elif "cargo" in title or "cargo" in description:
        return "Clothing > Cargo Pants"
    elif "wide leg" in title or "wide-leg" in title or "wide leg" in description:
        return "Clothing > Wide Leg Pants"
    elif "high waist" in title or "high-waist" in title or "high rise" in title:
        return "Clothing > High Waisted Pants"
    elif "linen" in title or "linen" in description:
        return "Clothing > Linen Pants"
    elif "chino" in title or "chino" in description or "slack" in title:
        return "Clothing > Chinos & Slacks"
    elif "flare" in title or "flare" in description:
        return "Clothing > Flared Pants"

    # --- Shoes ---
    elif "sneaker" in title or "sneaker" in description:
        return "Shoes > Sneakers"
    elif "boot" in title or "boot" in description:
        return "Shoes > Boots"
    elif "heel" in title or "heel" in description:
        return "Shoes > Heels"
    elif "flat" in title or "flat" in description:
        return "Shoes > Ballet Flats"
    elif "loafer" in title or "loafer" in description:
        return "Shoes > Loafers"
    elif "slipper" in title or "slipper" in description:
        return "Shoes > Slippers"
    elif "sandal" in title or "sandal" in description:
        return "Shoes > Sandals"

    # --- Accessories ---
    elif "hat" in title or "hat" in description:
        return "Accessories > Hats"
    elif "bag" in title or "bag" in description:
        return "Accessories > Bags"
    elif "scarf" in title or "scarf" in description:
        return "Accessories > Scarves"
    elif "jewelry" in title or "jewelry" in description or "earring" in description or "necklace" in description:
        return "Accessories > Jewelry"
    elif "belt" in title or "belt" in description:
        return "Accessories > Belts"
    elif "glove" in title or "glove" in description:
        return "Accessories > Gloves"
    elif "sunglass" in title or "sunglass" in description:
        return "Accessories > Sunglasses"

    # --- Beauty ---
    elif "makeup" in title or "makeup" in description or "foundation" in description:
        return "Beauty > Makeup"
    elif "nail" in title or "nail" in description:
        return "Beauty > Nails"
    elif "perfume" in title or "fragrance" in description:
        return "Beauty > Fragrance"
    elif "skincare" in title or "moisturizer" in description or "serum" in description:
        return "Beauty > Skincare"

    # --- Fallback ---
    return "Clothing > Other"




def extract_product_details(product_url: str, max_retries: int = 3, retry_delay: float = 2.0) -> dict:
    for attempt in range(max_retries):
        try:
            print(f"🌀 Attempt {attempt + 1} to fetch: {product_url}")
            response = requests.get(product_url, headers=headers, timeout=30)
            soup = BeautifulSoup(response.text, "html.parser")

            # --- Title ---
            title_tag = soup.find("h1")
            title = title_tag.get_text(strip=True) if title_tag else ""

            # --- Description ---
            desc_tag = soup.find("div", class_="details-description")
            description = desc_tag.get_text(strip=True) if desc_tag else ""

            # --- Price ---
            price_tag = soup.select_one("span.edbe20")
            price = price_tag.get_text(strip=True) if price_tag else "Not found"

            # --- Brand ---
            brand = "H&M"

            # --- Category (inferred) ---
            category = infer_hm_category(title, description)

            return {
                "price": price,
                "brand": brand,
                "category": category
            }

        except Exception as e:
            print(f"⚠️ Attempt {attempt + 1} failed: {e}")
            time.sleep(retry_delay * (attempt + 1))

    return {"error": f"Failed after {max_retries} attempts"}
