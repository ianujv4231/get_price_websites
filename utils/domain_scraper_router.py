# utils/domain_scraper_router.py

import importlib
from constants import SUPPORTED_DOMAINS  # or define above

def get_scraper(domain: str):
    if domain not in SUPPORTED_DOMAINS:
        raise NotImplementedError(f"❌ Scraper not implemented for domain: {domain}")

    module_name = domain.replace(".", "_")
    try:
        scraper_module = importlib.import_module(f"retailer_scrapers.{module_name}")
        return scraper_module.extract_product_details
    except ModuleNotFoundError:
        raise NotImplementedError(f"❌ Scraper module missing for domain: {domain}")