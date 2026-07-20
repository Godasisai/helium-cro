from scraper import get_store_cro_data
import json

def run_test():
    print("Testing Shopify CRO Scraper...")
    
    # Test Gymshark
    test_domain = "gymshark.com"
    data = get_store_cro_data(test_domain)
    
    print(f"\n--- Scraping Result for: {test_domain} ---")
    print(f"Domain: {data['domain']}")
    print(f"Is Shopify Detected: {data['is_shopify']}")
    print(f"Is Synthetic Data: {data['is_synthetic']}")
    
    catalog = data['catalog']
    print(f"Total Products Audited: {catalog['products_count']}")
    print(f"Average Price: ${catalog['average_price']}")
    print(f"Discounts Count: {catalog['discounts_count']}")
    
    homepage = data['homepage']
    print(f"Announcement Banner: {homepage['announcement_banner']}")
    print(f"Navigation Links: {homepage['navigation_links_count']}")
    
    pdp = data['pdp']
    print(f"Reviews Found: {pdp['has_reviews']} ({pdp['review_widget_detected']})")
    print(f"CTA Button Text: {pdp['cta_button_text']}")
    print(f"Trust Badges Near CTA: {pdp['has_trust_signals_near_cta']}")
    
    print("\nScraper check completed successfully!")

if __name__ == "__main__":
    run_test()
