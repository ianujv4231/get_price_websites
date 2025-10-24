# from playwright.sync_api import sync_playwright
# from bs4 import BeautifulSoup
# from urllib.parse import urlparse
# import re

# def extract_product_details(product_url: str) -> dict:
#     price = None
#     availability = "Available"
#     brand = "Gucci"
#     category = "General"
#     description = None
#     retailer = "unknown"

#     try:
#         with sync_playwright() as p:
#             browser = p.chromium.launch(headless=False, slow_mo=50)
#             context = browser.new_context()
#             page = context.new_page()

#             print("🌐 Navigating to Gucci product page...")
#             page.goto(product_url, wait_until="domcontentloaded", timeout=60000)
#             page.wait_for_load_state("networkidle")  # Ensure redirect completes
#             page.wait_for_timeout(8000)  # Extra delay for slow networks

#             current_url = page.url
#             parsed = urlparse(current_url)
#             print(f"🔗 Final redirected URL: {current_url}")

#             if parsed.hostname:
#                 retailer = parsed.hostname.replace("www.", "")
#             print(f"🏷️ Retailer detected: {retailer}")

#             # Retry-safe HTML extraction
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

#             # 🏷️ Price
#             try:
#                 price_node = soup.select_one("span#markedDown_full_Price")
#                 if price_node:
#                     raw_price = price_node.get_text(strip=True)
#                     price = re.sub(r"[\xa0\s]*[£₹$€]?\s*([\d.,]+)", r"$ \1", raw_price)
#                     print(f"💲 Price extracted: {price}")
#             except:
#                 print("⚠️ Price not found.")

#             # 🧭 Category from URL
#             try:
#                 path_parts = parsed.path.strip("/").split("/")
#                 if "women" in path_parts:
#                     idx = path_parts.index("women")
#                     category_parts = []
#                     for part in path_parts[idx + 1:]:
#                         if part.startswith("p-"):  # end of category trail
#                             break
#                         category_parts.append(part.replace("-", " ").title())
#                     if category_parts:
#                         category = " > ".join(category_parts)
#                         print(f"🧭 Category extracted: {category}")
#             except Exception as e:
#                 print(f"⚠️ Category parsing failed: {str(e)}")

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


# from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
# from bs4 import BeautifulSoup
# from urllib.parse import urlparse
# import re
# import random
# import time

# def extract_product_details(product_url: str) -> dict:
#     price = None
#     availability = "Available"
#     brand = "Gucci"
#     category = "General"
#     description = None
#     retailer = "unknown"
    
#     # List of common user agents
#     user_agents = [
#         "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
#         "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0 Safari/605.1.15",
#         "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36 Edg/92.0.902.55",
#         "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36"
#     ]
    
#     # Maximum number of retries for the whole process
#     max_retries = 2
#     retry_count = 0
    
#     while retry_count <= max_retries:
#         try:
#             with sync_playwright() as p:
#                 browser_type = p.chromium
                
#                 # Launch with more realistic browser settings
#                 browser = browser_type.launch(
#                     headless=False,
#                     slow_mo=100,
#                     args=[
#                         '--disable-blink-features=AutomationControlled',
#                         '--no-sandbox',
#                         '--disable-dev-shm-usage',
#                         '--disable-accelerated-2d-canvas',
#                         '--disable-gpu'
#                     ]
#                 )
                
#                 # Create a context with a random user agent
#                 context = browser.new_context(
#                     user_agent=random.choice(user_agents),
#                     viewport={'width': 1366, 'height': 768}
#                 )
                
#                 # Emulate human-like behavior
#                 context.set_default_timeout(120000)  # Increase default timeout to 2 minutes
#                 page = context.new_page()
                
#                 # Add some randomization to appear more human-like
#                 page.set_default_navigation_timeout(90000)  # 90 seconds for navigation
                
#                 print(f"🌐 Attempt {retry_count + 1}: Navigating to Gucci product page...")
                
#                 try:
#                     # Navigate with extended timeout
#                     page.goto(product_url, wait_until="domcontentloaded", timeout=60000)
                    
#                     # Wait for network activity to settle
#                     try:
#                         page.wait_for_load_state("networkidle", timeout=45000)
#                     except PlaywrightTimeoutError:
#                         print("⚠️ Network didn't reach idle state, but continuing...")
                    
#                     # Add additional wait time with small random variation
#                     wait_time = 10000 + random.randint(0, 2000)
#                     print(f"⏳ Waiting {wait_time/1000} seconds for page to stabilize...")
#                     page.wait_for_timeout(wait_time)
                    
#                     # Scroll down and up to trigger lazy loading content
#                     page.evaluate("window.scrollTo(0, document.body.scrollHeight * 0.5)")
#                     page.wait_for_timeout(2000)
#                     page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
#                     page.wait_for_timeout(2000)
#                     page.evaluate("window.scrollTo(0, 0)")
#                     page.wait_for_timeout(1000)
                    
#                     current_url = page.url
#                     parsed = urlparse(current_url)
#                     print(f"🔗 Final redirected URL: {current_url}")
                    
#                     if parsed.hostname:
#                         retailer = parsed.hostname.replace("www.", "")
#                     print(f"🏷️ Retailer detected: {retailer}")
                    
#                     # Take screenshot for debugging if needed
#                     screenshot_path = f"debug_screenshot_{retry_count}.png"
#                     page.screenshot(path=screenshot_path)
#                     print(f"📸 Debug screenshot saved to {screenshot_path}")
                    
#                     # Extract HTML with retries
#                     html = None
#                     for attempt in range(3):
#                         try:
#                             html = page.content()
#                             break
#                         except Exception as html_error:
#                             print(f"⚠️ HTML extraction attempt {attempt + 1} failed: {str(html_error)}")
#                             page.wait_for_timeout(2000)
                    
#                     if not html:
#                         raise Exception("❌ Page content extraction failed after multiple attempts")
                    
#                     soup = BeautifulSoup(html, "html.parser")
                    
#                     # Save HTML for debugging
#                     with open(f"page_content_{retry_count}.html", "w", encoding="utf-8") as f:
#                         f.write(html)
#                     print(f"📄 HTML content saved to page_content_{retry_count}.html")
                    
#                     # Price extraction with multiple selectors
#                     price_selectors = [
#                         "span#markedDown_full_Price",
#                         ".price-line span",
#                         ".product-price",
#                         "span.price",
#                         "[data-test-id='price']",
#                         "[data-component='Price']",
#                         ".product-info-price .price"
#                     ]
                    
#                     for selector in price_selectors:
#                         try:
#                             price_nodes = soup.select(selector)
#                             if price_nodes:
#                                 for node in price_nodes:
#                                     raw_price = node.get_text(strip=True)
#                                     if re.search(r'[$€£¥]|\d+[.,]\d+', raw_price):
#                                         price = re.sub(r'[\xa0\s]*([£₹$€¥])?[\s]*([\d.,]+)', r'$ \2', raw_price)
#                                         print(f"💲 Price extracted: {price} (using selector: {selector})")
#                                         break
#                                 if price:
#                                     break
#                         except Exception as price_error:
#                             print(f"⚠️ Price extraction error with selector {selector}: {str(price_error)}")
                    
#                     # Category extraction from URL and breadcrumbs
#                     try:
#                         # Try breadcrumbs first
#                         breadcrumb_selectors = [
#                             ".breadcrumbs", 
#                             "nav[aria-label='breadcrumb']", 
#                             ".breadcrumb"
#                         ]
                        
#                         for selector in breadcrumb_selectors:
#                             breadcrumbs = soup.select(f"{selector} li, {selector} a")
#                             if breadcrumbs:
#                                 category_parts = [crumb.get_text(strip=True) for crumb in breadcrumbs 
#                                                 if crumb.get_text(strip=True) and 
#                                                 "home" not in crumb.get_text(strip=True).lower()]
#                                 if category_parts:
#                                     category = " > ".join(category_parts)
#                                     print(f"🧭 Category extracted from breadcrumbs: {category}")
#                                     break
                        
#                         # If no breadcrumbs, try URL
#                         if category == "General":
#                             path_parts = parsed.path.strip("/").split("/")
#                             category_indicators = ["women", "men", "kids", "children", "jewelry", "home"]
                            
#                             for indicator in category_indicators:
#                                 if indicator in path_parts:
#                                     idx = path_parts.index(indicator)
#                                     category_parts = [indicator.title()]
#                                     for part in path_parts[idx + 1:]:
#                                         if part.startswith("p-") or "-p-" in part:  # end of category trail
#                                             break
#                                         if part and not part.startswith("id-"):
#                                             category_parts.append(part.replace("-", " ").title())
                                    
#                                     if len(category_parts) > 1:
#                                         category = " > ".join(category_parts)
#                                         print(f"🧭 Category extracted from URL: {category}")
#                                     break
#                     except Exception as category_error:
#                         print(f"⚠️ Category parsing failed: {str(category_error)}")
                    
#                     # Description extraction
#                     description_selectors = [
#                         ".product-description", 
#                         "[data-test-id='description']",
#                         ".product-info-description",
#                         "#product-details"
#                     ]
                    
#                     for selector in description_selectors:
#                         try:
#                             desc_node = soup.select_one(selector)
#                             if desc_node:
#                                 description = desc_node.get_text(strip=True)
#                                 if description:
#                                     description = description[:500] + "..." if len(description) > 500 else description
#                                     print(f"📝 Description extracted: {description[:50]}...")
#                                     break
#                         except Exception as desc_error:
#                             print(f"⚠️ Description extraction error with selector {selector}: {str(desc_error)}")
                    
#                     # Successfully extracted data, break out of retry loop
#                     break
                    
#                 except PlaywrightTimeoutError as timeout_err:
#                     print(f"⏱️ Timeout error: {str(timeout_err)}")
#                     # Take screenshot even on timeout
#                     try:
#                         page.screenshot(path=f"timeout_screenshot_{retry_count}.png")
#                         print(f"📸 Timeout screenshot saved to timeout_screenshot_{retry_count}.png")
#                     except:
#                         pass
#                     # Let the retry mechanism handle this
#                     raise
                    
#                 finally:
#                     browser.close()
            
#             # If we got here without an exception, we're done
#             return {
#                 "retailer": retailer,
#                 "price": price,
#                 "brand": brand,
#                 "availability": availability,
#                 "category": category,
#                 "description": description
#             }
                
#         except Exception as e:
#             retry_count += 1
#             print(f"🚨 Attempt {retry_count} failed with error: {str(e)}")
            
#             if retry_count <= max_retries:
#                 # Add exponential backoff between retries
#                 wait_time = 5 + (retry_count * 5)
#                 print(f"⏳ Waiting {wait_time} seconds before retry...")
#                 time.sleep(wait_time)
#             else:
#                 print("❌ All retry attempts exhausted")
#                 return {"error": str(e)}




# //////
# # Example usage
# if __name__ == "__main__":
#     # Replace with your Gucci product URL
#     test_url = "https://www.gucci.com/us/en/pr/women/handbags/shoulder-bags-for-women/gg-marmont-small-shoulder-bag-p-447632DTD1T1000"
#     result = extract_product_details(test_url)
#     print("\n🔍 Scraper Output:")
#     for key, value in result.items():
#         print(f"{key}: {value}")



from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import re
import time
import random

def extract_product_details(product_url: str) -> dict:
    price = ""
    availability = "Available"
    brand = "Gucci"
    category = ""
    description = None
    retailer = "unknown"

    user_agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0 Safari/605.1.15",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36 Edg/92.0.902.55",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36"
    ]

    max_retries = 2
    retry_count = 0

    while retry_count <= max_retries:
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(
                    headless=False,
                    slow_mo=100,
                    args=[
                        '--disable-blink-features=AutomationControlled',
                        '--no-sandbox',
                        '--disable-dev-shm-usage',
                        '--disable-accelerated-2d-canvas',
                        '--disable-gpu'
                    ]
                )
                context = browser.new_context(
                    user_agent=random.choice(user_agents),
                    viewport={'width': 1366, 'height': 768}
                )
                context.set_default_timeout(120000)
                page = context.new_page()
                page.set_default_navigation_timeout(90000)

                print(f"🌐 Attempt {retry_count + 1}: Navigating to Gucci product page...")
                page.goto(product_url, wait_until="domcontentloaded", timeout=60000)


                # page.wait_for_timeout(1500) 

                try:
                    page.locator("button#onetrust-accept-btn-handler").click(timeout=3000)
                    print("🍪 Accepted cookie consent")
                except:
                    print("🍪 No cookie banner present")
                
                page.wait_for_timeout(3000)
                # ✅ 2. Close Newsletter Pop-up if Present


                try:
                    print("📩 Handling newsletter popup...")
                    page.wait_for_timeout(3000)  # Give it time to appear
                    
                    # Try multiple approaches in sequence
                    popup_closed = False
                    
                    # 1. Try to click the SVG directly (sometimes more reliable than the wrapper)
                    try:
                        svg = page.locator("a.bx-close svg.bx-close-xsvg")
                        if svg.is_visible(timeout=1000):
                            svg.click(force=True)
                            page.wait_for_timeout(500)
                            popup_closed = not page.locator("a.bx-close").is_visible(timeout=1000)
                            if popup_closed:
                                print("✅ Closed popup by clicking SVG")
                    except Exception as svg_err:
                        print(f"⚠️ SVG click failed: {svg_err}")
                    
                    # 2. If still not closed, try more aggressive JavaScript approach
                    if not popup_closed:
                        try:
                            page.evaluate("""() => {
                                // Try multiple selectors
                                const selectors = [
                                    'a.bx-close',
                                    'a.bx-close-link',
                                    'a[id^="bx-close-inside-"]',
                                    '.bx-close',
                                    '.bx-close-inside',
                                    'svg.bx-close-xsvg'
                                ];
                                
                                for (const selector of selectors) {
                                    const elements = document.querySelectorAll(selector);
                                    for (const el of elements) {
                                        el.click();
                                        // Also try to remove the element and its container
                                        try {
                                            const modal = el.closest('.modal-container, .popup, .newsletter-popup, [class*="popup"]');
                                            if (modal) {
                                                modal.style.display = 'none';
                                                modal.remove();
                                            }
                                        } catch (e) {}
                                    }
                                }
                                
                                // Last resort: remove all possible popup/modal elements
                                document.querySelectorAll('.modal, .popup, .overlay, .newsletter, [class*="modal"], [class*="popup"]')
                                    .forEach(el => {
                                        el.style.display = 'none';
                                        el.remove();
                                    });
                            }""")
                            page.wait_for_timeout(500)
                            popup_closed = not page.locator("a.bx-close").is_visible(timeout=1000)
                            if popup_closed:
                                print("✅ Closed popup with aggressive JavaScript")
                            else:
                                print("⚠️ Popup might still be visible after JavaScript removal")
                        except Exception as js_err:
                            print(f"⚠️ Advanced JavaScript approach failed: {js_err}")
                    
                    # 3. If all else fails, try keyboard shortcuts and continue anyway
                    if not popup_closed:
                        try:
                            # Try Escape key
                            page.keyboard.press("Escape")
                            page.wait_for_timeout(500)
                            
                            # Try tab + enter (to focus and click the close button)
                            for _ in range(5):  # Try tabbing a few times to find the close button
                                page.keyboard.press("Tab")
                                page.wait_for_timeout(100)
                            page.keyboard.press("Enter")
                            
                            print("📍 Tried keyboard shortcuts - continuing with extraction anyway")
                        except Exception as key_err:
                            print(f"⚠️ Keyboard shortcuts failed: {key_err}")
                            
                except Exception as e:
                    print(f"❌ Error while handling newsletter popup: {e}")

                # Continue with your main extraction regardless of popup status
                print("🔍 Continuing with main extraction process...")



                # try 1 

                # try:
                #     print("📩 Waiting for newsletter modal to render...")
                #     page.wait_for_timeout(2500)  # Give it time to appear
                    
                #     # First try JavaScript approach - often works even when elements are not technically "visible"
                #     try:
                #         page.evaluate("""() => {
                #             const closeButtons = document.querySelectorAll('a.bx-close.bx-close-link.bx-close-inside');
                #             if (closeButtons.length > 0) {
                #                 closeButtons[0].click();
                #                 return true;
                #             }
                #             return false;
                #         }""")
                #         print("✅ Clicked modal close button with JavaScript")
                #     except Exception as js_err:
                #         print(f"⚠️ JavaScript click failed: {js_err}")
                        
                #         # If JavaScript fails, try direct Playwright approach
                #         try:
                #             close_button = page.locator("a.bx-close.bx-close-link.bx-close-inside").first
                #             close_button.wait_for(state="visible", timeout=5000)
                #             close_button.click(force=True, timeout=3000)
                #             print("✅ Clicked modal close button with Playwright")
                #         except Exception as pw_err:
                #             print(f"⚠️ Playwright click failed: {pw_err}")
                            
                #             # Try with the specific ID if we can extract it from the HTML
                #             try:
                #                 # Look for elements with ID starting with "bx-close-inside-"
                #                 close_with_id = page.locator("a[id^='bx-close-inside-']")
                #                 if close_with_id.count() > 0:
                #                     close_with_id.first.click(force=True, timeout=3000)
                #                     print("✅ Clicked modal close button by ID pattern")
                #                 else:
                #                     # Last resort - try pressing ESC key
                #                     page.keyboard.press("Escape")
                #                     print("📍 Tried closing modal with ESC key")
                #             except Exception as id_err:
                #                 print(f"⚠️ ID-based and ESC approaches failed: {id_err}")
                                
                # except Exception as e:
                #     print(f"❌ Error while handling newsletter popup: {e}")

            #  try 2

                # try:
                #     print("📩 Waiting for newsletter modal to render...")
                #     page.wait_for_timeout(2500)  # give it time to appear

                #     # Match the <a> wrapping the <svg> close button
                #     close_buttons = page.locator("a.bx-close.bx-close-link.bx-close-inside")
                #     close_buttons.wait_for(state="visible", timeout=5000)
                #     count = close_buttons.count()
                #     if count > 0:
                #         print(f"📩 Found {count} close button(s) for newsletter popup.")
                #         for i in range(count):
                #             try:
                #                 close_buttons.nth(i).click(force=True, timeout=2000)
                #                 print(f"✅ Clicked modal close button #{i+1}")
                #             except Exception as inner_err:
                #                 print(f"⚠️ Failed to click modal close button #{i+1}: {inner_err}")
                #     else:
                #         print("📭 No close buttons found for newsletter popup.")

                # except Exception as e:
                #     print(f"❌ Error while handling newsletter popup: {e}")









                # try:
                #     page.wait_for_load_state("networkidle")
                # except PlaywrightTimeoutError:
                #     print("⚠️ Network didn't reach idle state, but continuing...")

                wait_time = 0 + random.randint(0, 2000)
                print(f"⏳ Waiting {wait_time/1000:.2f}s for page to stabilize...")
                page.wait_for_timeout(wait_time)

                # Scroll to trigger lazy-loaded elements
                page.evaluate("window.scrollTo(0, document.body.scrollHeight * 0.5)")
                page.wait_for_timeout(2000)
                # page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                # page.wait_for_timeout(2000)
                # page.evaluate("window.scrollTo(0, 0)")
                # page.wait_for_timeout(1000)

                current_url = page.url
                parsed = urlparse(current_url)
                print(f"🔗 Final redirected URL: {current_url}")

                if parsed.hostname:
                    retailer = parsed.hostname.replace("www.", "")
                print(f"🏷️ Retailer detected: {retailer}")

                screenshot_path = f"debug_screenshot_{retry_count}.png"
                page.screenshot(path=screenshot_path)
                print(f"📸 Screenshot saved: {screenshot_path}")

                html = None
                for attempt in range(1):
                    try:
                        html = page.content()
                        break
                    except Exception as html_error:
                        print(f"⚠️ HTML extract attempt {attempt + 1} failed: {str(html_error)}")
                        page.wait_for_timeout(2000)

                if not html:
                    raise Exception("❌ Failed to extract HTML after retries")

                soup = BeautifulSoup(html, "html.parser")

                with open(f"page_content_{retry_count}.html", "w", encoding="utf-8") as f:
                    f.write(html)
                print(f"📄 HTML saved: page_content_{retry_count}.html")

                # Price
                price_selectors = [
                    "span#markedDown_full_Price",
                    ".price-line span",
                    ".product-price",
                    "span.price",
                    "[data-test-id='price']",
                    "[data-component='Price']",
                    ".product-info-price .price"
                ]
                for selector in price_selectors:
                    try:
                        price_nodes = soup.select(selector)
                        if price_nodes:
                            for node in price_nodes:
                                raw_price = node.get_text(strip=True)
                                if re.search(r'[$€£¥]|\d+[.,]\d+', raw_price):
                                    price = re.sub(r'[\xa0\s]*([£₹$€¥])?[\s]*([\d.,]+)', r'$ \2', raw_price)
                                    print(f"💲 Price: {price} (via {selector})")
                                    break
                            if price:
                                break
                    except Exception as e:
                        print(f"⚠️ Price error in selector {selector}: {str(e)}")

                # Category via breadcrumbs or URL
                try:
                    breadcrumb_selectors = [
                        ".breadcrumbs", 
                        "nav[aria-label='breadcrumb']", 
                        ".breadcrumb"
                    ]
                    for selector in breadcrumb_selectors:
                        crumbs = soup.select(f"{selector} li, {selector} a")
                        if crumbs:
                            category_parts = [
                                crumb.get_text(strip=True)
                                for crumb in crumbs
                                if crumb.get_text(strip=True) and "home" not in crumb.get_text(strip=True).lower()
                            ]
                            if category_parts:
                                category = " > ".join(category_parts)
                                print(f"🧭 Category (breadcrumbs): {category}")
                                break

                    if category == "General":
                        path_parts = parsed.path.strip("/").split("/")
                        category_indicators = ["women", "men", "kids", "children", "jewelry", "home"]
                        for indicator in category_indicators:
                            if indicator in path_parts:
                                idx = path_parts.index(indicator)
                                category_parts = [indicator.title()]
                                for part in path_parts[idx + 1:]:
                                    if part.startswith("p-") or "-p-" in part:
                                        break
                                    category_parts.append(part.replace("-", " ").title())
                                if len(category_parts) > 1:
                                    category = " > ".join(category_parts)
                                    print(f"🧭 Category (URL): {category}")
                                break
                except Exception as e:
                    print(f"⚠️ Category parsing failed: {str(e)}")

                # Description
                description_selectors = [
                    ".product-description", 
                    "[data-test-id='description']",
                    ".product-info-description",
                    "#product-details"
                ]
                for selector in description_selectors:
                    try:
                        desc_node = soup.select_one(selector)
                        if desc_node:
                            description = desc_node.get_text(strip=True)
                            if description:
                                description = description[:500] + "..." if len(description) > 500 else description
                                print(f"📝 Description: {description[:50]}...")
                                break
                    except Exception as e:
                        print(f"⚠️ Description error ({selector}): {str(e)}")

                browser.close()

                # ✅ SUCCESS RETURN
                return {
                    # "retailer": retailer,
                    "price": price,
                    "brand": brand,
                    # "availability": availability,
                    "category": category,
                    # "description": description
                }

        except Exception as e:
            retry_count += 1
            print(f"🚨 Attempt {retry_count} failed: {str(e)}")
            if retry_count <= max_retries:
                wait = 5 + retry_count * 5
                print(f"🔁 Retrying in {wait} seconds...")
                time.sleep(wait)
            else:
                print("❌ Max retries reached. Giving up.")
                return {"error": str(e)}




# from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
# from bs4 import BeautifulSoup
# from urllib.parse import urlparse
# import re
# import time
# import random
# import json

# def extract_product_details(product_url: str) -> dict:
#     price = ""
#     availability = "Available"
#     brand = "Gucci"
#     category = ""
#     description = None
#     retailer = "unknown"

#     user_agents = [
#         "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
#         "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0 Safari/605.1.15",
#         "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36 Edg/92.0.902.55",
#         "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36"
#     ]

#     max_retries = 2
#     for retry_count in range(max_retries + 1):
#         try:
#             with sync_playwright() as p:
#                 browser = p.chromium.launch(
#                     headless=True,
#                     slow_mo=100,
#                     args=[
#                         '--disable-blink-features=AutomationControlled',
#                         '--no-sandbox',
#                         '--disable-dev-shm-usage'
#                     ]
#                 )
#                 context = browser.new_context(
#                     user_agent=random.choice(user_agents),
#                     viewport={'width': 1366, 'height': 768}
#                 )
#                 page = context.new_page()
#                 print(f"🌐 Attempt {retry_count + 1}: Navigating to Gucci product page...")
#                 response = page.goto(product_url, wait_until="domcontentloaded", timeout=60000)

#                 try:
#                     page.wait_for_load_state("networkidle", timeout=45000)
#                 except PlaywrightTimeoutError:
#                     print("⚠️ Network idle timeout, continuing...")

#                 # Simulate scroll for lazy-loaded content
#                 page.evaluate("window.scrollTo(0, document.body.scrollHeight * 0.5)")
#                 page.wait_for_timeout(2000)
#                 page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
#                 page.wait_for_timeout(2000)

#                 current_url = page.url
#                 parsed = urlparse(current_url)
#                 print(f"🔗 Final redirected URL: {current_url}")
#                 retailer = parsed.hostname.replace("www.", "") if parsed.hostname else "unknown"

#                 # HTML content
#                 html = page.content()
#                 soup = BeautifulSoup(html, "html.parser")

#                 # Save snapshot (optional debug)
#                 with open(f"page_content_{retry_count}.html", "w", encoding="utf-8") as f:
#                     f.write(html)

#                 # 💲 Price
#                 price_selectors = [
#                     "span#markedDown_full_Price",
#                     ".price-line span",
#                     ".product-price",
#                     "span.price",
#                     "[data-test-id='price']",
#                     "[data-component='Price']",
#                     ".product-info-price .price"
#                 ]
#                 for selector in price_selectors:
#                     price_nodes = soup.select(selector)
#                     for node in price_nodes:
#                         raw = node.get_text(strip=True)
#                         if re.search(r'[$€£¥]|\d+[.,]\d+', raw):
#                             price = re.sub(r'[\xa0\s]*([£₹$€¥])?[\s]*([\d.,]+)', r'$ \2', raw)
#                             break
#                     if price:
#                         print(f"💲 Price found: {price}")
#                         break

#                 # 📍 Category
#                 breadcrumb_selectors = [".breadcrumbs", "nav[aria-label='breadcrumb']", ".breadcrumb"]
#                 for selector in breadcrumb_selectors:
#                     crumbs = soup.select(f"{selector} li, {selector} a")
#                     category_parts = [
#                         c.get_text(strip=True) for c in crumbs
#                         if c.get_text(strip=True) and "home" not in c.get_text(strip=True).lower()
#                     ]
#                     if category_parts:
#                         category = " > ".join(category_parts)
#                         print(f"🧭 Category from breadcrumbs: {category}")
#                         break

#                 # Fallback: Infer category from URL
#                 if category == "General":
#                     path_parts = parsed.path.strip("/").split("/")
#                     known = ["women", "men", "kids", "shoes", "jewelry"]
#                     for i, part in enumerate(path_parts):
#                         if part in known:
#                             category_parts = [part.title()]
#                             for next_part in path_parts[i+1:]:
#                                 if next_part.startswith("p-") or "-p-" in next_part:
#                                     break
#                                 category_parts.append(next_part.replace("-", " ").title())
#                             if category_parts:
#                                 category = " > ".join(category_parts)
#                                 break

#                 # 📝 Description
#                 desc_selectors = [
#                     ".product-description", 
#                     "[data-test-id='description']",
#                     ".product-info-description",
#                     "#product-details"
#                 ]
#                 for selector in desc_selectors:
#                     desc_node = soup.select_one(selector)
#                     if desc_node:
#                         description = desc_node.get_text(strip=True)
#                         if description:
#                             description = description[:500] + "..." if len(description) > 500 else description
#                             break

#                 browser.close()

#                 return {
#                     # "retailer": retailer,
#                     "price": price,
#                     "brand": brand,
#                     # "availability": availability,
#                     "category": category,
#                     # "description": description  # Uncomment if needed
#                 }

#         except Exception as e:
#             print(f"🚨 Attempt {retry_count + 1} failed: {str(e)}")
#             if retry_count < max_retries:
#                 time.sleep(3 + retry_count * 3)
#             else:
#                 return {"error": str(e)}
