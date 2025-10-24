# # test_scraper_router.py

from utils.domain_scraper_router import get_scraper

product_url ="https://www.amazon.com/FUNYYZO-Elastic-Business-Trousers-Straight/dp/B0BKSTG9RV/ref=mp_s_a_1_1_sspa?crid=2SVAOFMRQGF2G&dib=eyJ2IjoiMSJ9.ofwHYxf7YpC9InvdsNgOI1DMIaIGOm6sa0uWKLBVrx7MNY0Vve9MBZK3X3chWNEe9MXG7FxDf7j9HcbWqaJ0i7cKz8exZCe1tQm6atyUN6WoOuPF1oHR6D-5D6sgrUhUqOI5HnsQjK9DLKOxnla9dt03zTiOPI7PWjnaAcw4q0zb3xTc2Jlra6i-o_MEYWmdDQCFaJqm20_5r38hxKKJSNof4Q6ccFr_NTmrwsTAs3Hcq1wwlfNnArQ6SVIeMkUnGjkO1ia-nL68ny5l6Izy9qAsSH2wYoCRS_qE3Tg7FSk.FTolKOWeLZntgU5c9sKYQeQ6p1LNU6iDgQmiHCqY0LU&dib_tag=se&keywords=funyzo+pants&qid=1732774947&sprefix=funyzo+pants%2Caps%2C162&sr=8-1-spons&sp_csd=d2lkZ2V0TmFtZT1zcF9waG9uZV9zZWFyY2hfYXRm&psc=1"
# product_url= "https://www.walmart.com/ip/GKhair-Global-Keratin-GK-Hair-Moisturizing-Shampoo-Conditioner-300ml-ThermalStyleHer-100ml3-4oz-Heat-Styling-Protection-Anti-Frizz-Hair/723751249?clickid=VRTS6axPVxycWF2S1h1IlWhsUksUvARCTQiOSU0&irgwc=1&sourceid=imp_VRTS6axPVxycWF2S1h1IlWhsUksUvARCTQiOSU0&veh=aff&wmlspartner=imp_116548&affiliates_ad_id=565706&campaign_id=9383&sharedid=RSLTKTest1"
# product_url="https://www.sephora.com/product/paula-s-choice-skin-perfecting-2-bha-liquid-exfoliant-P469502?om_mmc=aff-linkshare-redirect-QFGLnEolOWg&c3ch=Linkshare&c3nid=QFGLnEolOWg&affid=QFGLnEolOWg-RkjzYknzTuzEou_CDcMApw&ranEAID=QFGLnEolOWg&ranMID=2417&ranSiteID=QFGLnEolOWg-RkjzYknzTuzEou_CDcMApw&ranLinkID=10-1&browserdefault=true&skuId=2421360"
domain = "www.amazon.com"

scraper_func = get_scraper(domain)
result = scraper_func(product_url)

print("🔍 Scraper Output:")
print(result)
