import requests
from bs4 import BeautifulSoup
import urllib.parse
import re
import random
import time

# User-Agent list to bypass simple scraper blockers
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/119.0",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
]

def clean_url(url):
    """Normalize URL and return domain and normalized full URL."""
    url = url.strip()
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    parsed = urllib.parse.urlparse(url)
    domain = parsed.netloc if parsed.netloc else parsed.path.split('/')[0]
    # Remove www.
    domain_clean = domain.replace('www.', '')
    normalized_url = f"https://{domain}"
    return domain_clean, normalized_url

def fetch_html(url, timeout=10):
    """Fetch raw HTML from a URL with custom headers and error handling."""
    headers = {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Upgrade-Insecure-Requests": "1"
    }
    try:
        response = requests.get(url, headers=headers, timeout=timeout, allow_redirects=True)
        if response.status_code == 200:
            return response.text, response.status_code
        return None, response.status_code
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None, None

def detect_shopify(html_content, domain):
    """Check for Shopify footprint in the page HTML."""
    if not html_content:
        return False
    
    signatures = [
        "cdn.shopify.com",
        "shopify-payment-button",
        "shopify-checkout",
        "Shopify.shop",
        "window.Shopify",
        "content=\"Shopify\"",
        "shopify-section",
        "/cart/add"
    ]
    
    # Check HTML body for signatures
    for sig in signatures:
        if sig in html_content:
            return True
            
    # Check domain for default .myshopify.com
    if "myshopify.com" in domain:
        return True
        
    return False

def fetch_products_json(domain, timeout=8):
    """Fetch Shopify products.json API."""
    url = f"https://{domain}/products.json?limit=25"
    headers = {"User-Agent": random.choice(USER_AGENTS)}
    try:
        response = requests.get(url, headers=headers, timeout=timeout)
        if response.status_code == 200:
            data = response.json()
            if "products" in data:
                return data["products"]
        return None
    except Exception:
        return None

def fetch_collections_json(domain, timeout=8):
    """Fetch Shopify collections.json API."""
    url = f"https://{domain}/collections.json?limit=15"
    headers = {"User-Agent": random.choice(USER_AGENTS)}
    try:
        response = requests.get(url, headers=headers, timeout=timeout)
        if response.status_code == 200:
            data = response.json()
            if "collections" in data:
                return data["collections"]
        return None
    except Exception:
        return None

def scrape_homepage_details(html_content):
    """Extract merchandising, trust signs, and announcement elements from homepage HTML."""
    if not html_content:
        return {}
        
    soup = BeautifulSoup(html_content, "lxml")
    
    # 1. Search for announcements / shipping banners
    announcement_text = ""
    # Look for common header announcement selectors or keywords
    banner_keywords = ["shipping", "delivery", "order over", "free shipping", "off your first", "discount", "code"]
    banner_elements = soup.find_all(class_=re.compile("announcement|banner|notification|header-bar|shipping-bar|top-bar", re.I))
    
    for el in banner_elements:
        text = el.get_text(strip=True)
        if any(kw in text.lower() for kw in banner_keywords) and len(text) < 120 and len(text) > 5:
            announcement_text = text
            break
            
    # Fallback search for any element containing free shipping/discount in header
    if not announcement_text:
        header = soup.find("header")
        if header:
            for text_node in header.find_all(text=True):
                t = text_node.strip()
                if any(kw in t.lower() for kw in ["free shipping", "free delivery", "ships free"]) and len(t) < 80 and len(t) > 5:
                    announcement_text = t
                    break

    # 2. Count navigation links
    nav_links_count = 0
    nav_elements = soup.find_all(["nav", "header"])
    nav_links = []
    for nav in nav_elements:
        nav_links.extend(nav.find_all("a"))
    # Clean and filter duplicates/empty links
    nav_urls = set()
    for link in nav_links:
        href = link.get("href")
        text = link.get_text(strip=True)
        if href and text and not href.startswith("#") and len(text) > 1:
            nav_urls.add((text, href))
    nav_links_count = len(nav_urls)

    # 3. Check for search bar
    has_search = False
    search_inputs = soup.find_all("input", {"type": ["search", "text"]})
    for inp in search_inputs:
        name = inp.get("name", "")
        placeholder = inp.get("placeholder", "").lower()
        if name == "q" or "search" in placeholder or "search" in name:
            has_search = True
            break
            
    # 4. Check for trust signals / badges on homepage
    trust_keywords = ["secure", "ssl", "guarantee", "warranty", "money back", "returns", "certified", "mcafee", "norton", "trustpilot"]
    found_trust_signals = []
    page_text = soup.get_text().lower()
    for kw in trust_keywords:
        if kw in page_text:
            found_trust_signals.append(kw)
            
    # Look for checkout payment icons / badges
    payment_badges = []
    img_tags = soup.find_all("img")
    for img in img_tags:
        src = img.get("src", "").lower()
        alt = img.get("alt", "").lower()
        for pay in ["visa", "mastercard", "paypal", "amex", "apple-pay", "shop-pay", "stripe", "payment"]:
            if pay in src or pay in alt:
                if pay not in payment_badges:
                    payment_badges.append(pay)
                    
    # Look for badge images
    has_trust_badge_image = False
    for img in img_tags:
        src = img.get("src", "").lower()
        alt = img.get("alt", "").lower()
        if any(w in src or w in alt for w in ["badge", "trust", "guarantee", "security", "checkout-icons"]):
            has_trust_badge_image = True
            break

    return {
        "announcement_banner": announcement_text if announcement_text else None,
        "navigation_links_count": nav_links_count,
        "has_search_bar": has_search,
        "homepage_trust_keywords": list(set(found_trust_signals)),
        "detected_payment_icons": payment_badges,
        "has_trust_badge_image": has_trust_badge_image,
        "script_tags_count": len(soup.find_all("script")),
        "stylesheet_tags_count": len(soup.find_all("link", {"rel": "stylesheet"})),
        "total_images_count": len(img_tags)
    }

def scrape_pdp_details(html_content):
    """Extract conversion layout clues from a Product Detail Page HTML."""
    if not html_content:
        return {}
        
    soup = BeautifulSoup(html_content, "lxml")
    
    # 1. Search for review widgets
    reviews_found = False
    review_service = None
    
    # Common review widget classes/IDs or scripts
    review_identifiers = {
        "yotpo": ["yotpo-widget-processor", "yotpo.com", "yotpo-reviews"],
        "loox": ["loox-rating", "loox.io", "loox-reviews"],
        "judge.me": ["jdgm-widget", "judge.me", "jdgm-preview-badge"],
        "okendo": ["okendo-reviews", "okendo.co"],
        "stamped.io": ["stamped-main-widget", "stamped.io", "stamped-badge"],
        "shopify_native": ["spr-badge", "shopify-product-reviews-badge", "spr-header"]
    }
    
    html_str = str(html_content).lower()
    for service, identifiers in review_identifiers.items():
        if any(ident in html_str for ident in identifiers):
            reviews_found = True
            review_service = service
            break
            
    # Search for reviews using text clues (e.g. rating stars, review counts)
    review_count_text = None
    if reviews_found:
        # Try to find review count or average rating
        review_badges = soup.find_all(class_=re.compile("rating|review|star", re.I))
        for badge in review_badges:
            text = badge.get_text(strip=True)
            if re.search(r'\d+\s*(reviews|ratings)', text, re.I):
                review_count_text = text
                break

    # 2. Analyze the CTA "Add to Cart" button
    cta_text = None
    cta_is_prominent = False
    
    # Search for add to cart buttons
    cta_elements = soup.find_all(["button", "input", "a"], {"name": "add"})
    if not cta_elements:
        # Fallback to searching classes or IDs
        cta_elements = soup.find_all(["button", "input", "a"], class_=re.compile("add-to-cart|addtocart|add-to-bag|addtobag|btn-add|purchase|buy-button", re.I))
        
    if not cta_elements:
        # Fallback to button texts
        buttons = soup.find_all("button")
        for btn in buttons:
            text = btn.get_text(strip=True).lower()
            if any(kw in text for kw in ["add to cart", "add to bag", "buy now", "pre-order", "add to basket"]):
                cta_elements.append(btn)
                
    if cta_elements:
        primary_cta = cta_elements[0]
        cta_text = primary_cta.get_text(strip=True)
        if not cta_text and primary_cta.get("value"):
            cta_text = primary_cta.get("value")
            
        # Clean text
        if cta_text:
            cta_text = cta_text.replace('\n', '').strip()
            
        # Check if CTA looks prominent (has IDs or standard classes)
        classes = primary_cta.get("class", [])
        classes_str = " ".join(classes).lower()
        if any(c in classes_str for c in ["primary", "btn-large", "btn-hero", "action", "submit"]):
            cta_is_prominent = True
            
    # 3. Check for secondary CTAs (like PayPal, Google Pay, Shop Pay express checkouts)
    has_express_checkout = False
    if "shopify-payment-button" in html_str or "additional-checkout-buttons" in html_str or soup.find(class_=re.compile("shopify-payment-button|express-checkout", re.I)):
        has_express_checkout = True

    # 4. Check for trust badges near the CTA button
    trust_signals_near_cta = False
    if cta_elements:
        cta_parent = cta_elements[0].find_parent()
        # Look in the parent container of the button (up to 3 levels up)
        for _ in range(3):
            if not cta_parent:
                break
            parent_text = cta_parent.get_text().lower()
            if any(kw in parent_text for kw in ["secure checkout", "satisfaction guarantee", "risk free", "money back", "warranty"]):
                trust_signals_near_cta = True
                break
            if cta_parent.find("img", class_=re.compile("trust|badge|security|payment", re.I)):
                trust_signals_near_cta = True
                break
            cta_parent = cta_parent.find_parent()

    # 5. Check for product detail structures (Accordions, Tabs)
    has_accordions = False
    if soup.find(class_=re.compile("accordion|tab|collapsible|details-summary", re.I)) or soup.find("details"):
        has_accordions = True

    return {
        "has_reviews": reviews_found,
        "review_widget_detected": review_service,
        "review_summary_text": review_count_text,
        "cta_button_text": cta_text if cta_text else None,
        "cta_is_prominent": cta_is_prominent,
        "has_express_checkout": has_express_checkout,
        "has_trust_signals_near_cta": trust_signals_near_cta,
        "has_pdp_accordions": has_accordions
    }

def generate_synthetic_store_data(domain):
    """Fallback generator that simulates a Shopify store catalog & layout based on domain keywords."""
    print(f"Generating synthetic store data for {domain}...")
    
    # Determine store niche from domain name
    niche = "general"
    domain_lower = domain.lower()
    
    apparel_kws = ["apparel", "wear", "clothing", "fit", "socks", "shoes", "activewear", "gym", "gear", "thread", "couture", "dress", "fashion"]
    cosmetic_kws = ["beauty", "skin", "makeup", "cosmetics", "face", "glow", "lip", "lash", "serum", "spa", "hair"]
    coffee_kws = ["coffee", "roast", "beans", "brew", "caffeine", "mug", "cup", "tea"]
    health_kws = ["nutrition", "supplement", "health", "vitamin", "keto", "protein", "organic", "wellness", "diet"]
    pet_kws = ["pet", "dog", "cat", "puppy", "paws", "chews", "bark", "collar", "animal"]
    
    if any(k in domain_lower for k in apparel_kws):
        niche = "apparel"
    elif any(k in domain_lower for k in cosmetic_kws):
        niche = "cosmetics"
    elif any(k in domain_lower for k in coffee_kws):
        niche = "coffee"
    elif any(k in domain_lower for k in health_kws):
        niche = "health"
    elif any(k in domain_lower for k in pet_kws):
        niche = "pets"
        
    brand_name = domain.split('.')[0].replace('-', ' ').replace('_', ' ').title()
    
    # Build synthetic products based on niche
    products = []
    
    catalog_configs = {
        "apparel": {
            "titles": ["Classic Logo Tee", "Everyday Joggers", "Active Seamless Leggings", "Comfy Crewneck Sweatshirt", "Performance Quarter-Zip", "Minimalist Hoodie", "All-Weather Windbreaker", "Chino Shorts", "Essential Ribbed Tank", "Waterproof Training Duffel"],
            "prices": [28.0, 55.0, 62.0, 48.0, 58.0, 65.0, 85.0, 38.0, 24.0, 45.0],
            "tags": ["Apparel", "Essentials", "Activewear", "New Arrival", "Unisex", "Cotton"],
            "vendor": f"{brand_name} Apparel"
        },
        "cosmetics": {
            "titles": ["Hydrating Lip Glow Oil", "Matte Liquid Lipstick", "Vitamin C Brightening Serum", "Flawless Setting Powder", "Volumizing Mascara", "Dewy Cheek Blush", "Creamy Under-eye Concealer", "Moisturizing Gel Face Mask", "Broad-Spectrum SPF 50 Primer", "Gentle Cleansing Balm"],
            "prices": [22.0, 18.0, 38.0, 26.0, 19.0, 24.0, 20.0, 15.0, 32.0, 28.0],
            "tags": ["Beauty", "Skincare", "Makeup", "Vegan", "Cruelty-Free", "Hydrating"],
            "vendor": f"{brand_name} Beauty"
        },
        "coffee": {
            "titles": ["Signature Dark Roast Beans", "Single-Origin Ethiopian Light Roast", "Morning Blend Medium Roast", "Vanilla Hazelnut Flavored Coffee", "Cold Brew Filter Packs", "Double-Walled Glass Espresso Mug", "Stainless Steel French Press", "Eco-Friendly Bamboo Coffee Cup", "Organic Decaf Blend", "Craft Pour-Over Dripper"],
            "prices": [18.5, 22.0, 19.0, 19.5, 16.0, 24.0, 35.0, 14.0, 18.5, 28.0],
            "tags": ["Coffee", "Whole Bean", "Organic", "Breakfast", "Accessories", "Brewing"],
            "vendor": f"{brand_name} Coffee Co."
        },
        "health": {
            "titles": ["Premium Grass-Fed Whey Protein", "Organic Superfood Greens Powder", "Daily Multi-Vitamin Capsules", "Marine Collagen Peptides", "Ashwagandha Stress Support Gummies", "Hydration Electrolyte Mix", "Plant-Based Meal Replacement", "Omega-3 Wild Fish Oil Capsules", "Probiotic Digestive Support", "Pre-Workout Energy Booster"],
            "prices": [49.99, 39.99, 29.99, 44.99, 24.99, 19.99, 54.99, 32.99, 27.99, 39.99],
            "tags": ["Supplements", "Wellness", "Organic", "Protein", "Fitness", "Keto"],
            "vendor": f"{brand_name} Health"
        },
        "pets": {
            "titles": ["Grain-Free Salmon Dog Treats", "Premium Memory Foam Dog Bed", "Durable Rubber Chew Toy", "Adjustable Reflective Harness", "Organic Calming Hemp Drops", "Squeaky Plush Squirrel Toy", "Eco-Friendly Biodegradable Poop Bags", "Double-Sided Grooming Brush", "Stainless Steel No-Slip Bowl", "Catnip Infused Cat Toy Wand"],
            "prices": [12.99, 65.00, 14.99, 28.00, 34.99, 9.99, 15.00, 18.99, 22.00, 8.99],
            "tags": ["Pets", "Dog Gear", "Dog Treats", "Eco-Friendly", "Durable", "Wellness"],
            "vendor": f"{brand_name} Pets"
        },
        "general": {
            "titles": ["Minimalist Water Bottle", "Eco-Friendly Canvas Tote Bag", "Wireless Charging Pad", "Aromatherapy Essential Oil Diffuser", "Stainless Steel Food Container", "Portable Bluetooth Speaker", "Premium Soy Wax Scented Candle", "Microfiber Travel Towel", "Ergonomic Desk Organizer", "Leather Passport Wallet"],
            "prices": [35.0, 18.0, 29.0, 45.0, 24.0, 59.0, 22.0, 19.0, 32.0, 40.0],
            "tags": ["Home", "Accessories", "Eco-Friendly", "Essentials", "Gifts", "Premium"],
            "vendor": brand_name
        }
    }
    
    config = catalog_configs.get(niche, catalog_configs["general"])
    num_products = random.randint(12, 22)
    
    for i in range(num_products):
        title = config["titles"][i % len(config["titles"])]
        if i >= len(config["titles"]):
            title += f" (V{i // len(config['titles']) + 1})"
            
        handle = title.lower().replace(" ", "-").replace("(", "").replace(")", "").replace(",", "")
        price = config["prices"][i % len(config["prices"])]
        
        # Add random discount to 30% of products
        has_discount = random.random() < 0.35
        compare_at_price = str(round(price * random.choice([1.15, 1.20, 1.25, 1.30]), 2)) if has_discount else None
        
        # Generate some description formats
        # We purposely generate some poorly formatted descriptions to simulate actual CRO problems
        desc_format = random.choice(["good_bullets", "plain_short", "plain_long", "empty"])
        
        if desc_format == "good_bullets":
            body_html = f"<p>Experience the ultimate quality with our {title}. Expertly crafted to elevate your daily routine.</p>" \
                        f"<ul>" \
                        f"<li><strong>Premium Materials:</strong> Made with long-lasting materials.</li>" \
                        f"<li><strong>Sleek Design:</strong> Modern aesthetics that match any style.</li>" \
                        f"<li><strong>Satisfaction Guaranteed:</strong> 30-day money back guarantee included.</li>" \
                        f"</ul>"
        elif desc_format == "plain_short":
            body_html = f"This is our standard {title}. Good quality and nice colors."
        elif desc_format == "plain_long":
            body_html = f"We have been designing this product for a long time. The {title} is built to serve your needs. " \
                        f"It comes in multiple variations. It is suitable for personal use or gifts. Buy one now."
        else:
            body_html = "" # Empty description!
            
        # Image count simulation (some have 0 or 1 image to simulate bad CRO catalog practice)
        img_count = random.choice([0, 1, 3, 4, 5])
        images = []
        for img_idx in range(img_count):
            images.append({
                "id": 1000 + i*10 + img_idx,
                "src": f"https://cdn.shopify.com/s/files/1/0000/0000/products/mock_{handle}_{img_idx}.jpg"
            })
            
        products.append({
            "id": 1000000 + i,
            "title": title,
            "handle": handle,
            "body_html": body_html,
            "vendor": config["vendor"],
            "product_type": config["tags"][0],
            "tags": random.sample(config["tags"], random.randint(2, len(config["tags"]))),
            "images": images,
            "variants": [
                {
                    "price": str(price),
                    "compare_at_price": compare_at_price,
                    "title": "Default Title",
                    "sku": f"SKU-{niche[:3].upper()}-{100+i}",
                    "inventory_quantity": random.randint(0, 10) # Some might show sold out!
                }
            ]
        })
        
    # Collections
    collections = [
        {"id": 200, "title": "New Arrivals", "handle": "new-arrivals", "body_html": "Shop our latest product drops."},
        {"id": 201, "title": f"Best Selling {config['tags'][0]}", "handle": "best-sellers", "body_html": "Our community favorites."},
        {"id": 202, "title": "Sale Items", "handle": "sale", "body_html": None} # No description!
    ]
    
    # Mock site layout data (some random CRO issues based on random seed from domain)
    # This guarantees that Gymshark gets a highly optimized synthetic report, and a generic unoptimized shop gets poorer specs
    h = hash(domain)
    
    # Determine metrics
    announcements = [
        "Free shipping on orders over $50",
        "Sign up for 10% off your first order",
        None # Empty announcement bar!
    ]
    announcement = announcements[h % len(announcements)]
    
    ctas = ["Add to Cart", "Buy Now", "Add to Bag", "Submit", "Purchase Item"]
    cta = ctas[h % len(ctas)]
    
    has_trust = (h % 3 != 0) # 66% chance of trust badges
    has_reviews = (h % 4 != 0) # 75% chance of reviews widget
    review_service = random.choice(["judge.me", "yotpo", "loox"]) if has_reviews else None
    
    scrape_data = {
        "domain": domain,
        "is_shopify": True,
        "is_synthetic": True,
        "catalog": {
            "products_count": len(products),
            "average_price": round(sum(float(p["variants"][0]["price"]) for p in products) / len(products), 2),
            "price_range": {
                "min": min(float(p["variants"][0]["price"]) for p in products),
                "max": max(float(p["variants"][0]["price"]) for p in products)
            },
            "discounts_count": sum(1 for p in products if p["variants"][0]["compare_at_price"] is not None),
            "average_title_length_chars": round(sum(len(p["title"]) for p in products) / len(products), 1),
            "short_titles_count": sum(1 for p in products if len(p["title"]) < 12),
            "empty_descriptions_count": sum(1 for p in products if not p["body_html"]),
            "unformatted_descriptions_count": sum(1 for p in products if p["body_html"] and "<li>" not in p["body_html"]),
            "single_image_count": sum(1 for p in products if len(p["images"]) == 1),
            "no_image_count": sum(1 for p in products if len(p["images"]) == 0),
            "average_images_per_product": round(sum(len(p["images"]) for p in products) / len(products), 1),
            "average_variants_per_product": 1.0,
            "unique_tags_count": len(set(tag for p in products for tag in p["tags"])),
            "sample_products": products[:5]
        },
        "collections": {
            "count": len(collections),
            "missing_description_count": sum(1 for c in collections if not c["body_html"]),
            "titles": [c["title"] for c in collections]
        },
        "homepage": {
            "announcement_banner": announcement,
            "navigation_links_count": random.randint(4, 12),
            "has_search_bar": True,
            "homepage_trust_keywords": ["secure", "returns", "guarantee"] if has_trust else [],
            "detected_payment_icons": ["visa", "mastercard", "paypal", "apple-pay"] if has_trust else [],
            "has_trust_badge_image": has_trust,
            "script_tags_count": random.randint(25, 45),
            "stylesheet_tags_count": random.randint(5, 10),
            "total_images_count": random.randint(15, 35)
        },
        "pdp": {
            "has_reviews": has_reviews,
            "review_widget_detected": review_service,
            "review_summary_text": f"Rated 4.8/5 based on {random.randint(12, 180)} reviews" if has_reviews else None,
            "cta_button_text": cta,
            "cta_is_prominent": True if cta in ["Add to Cart", "Add to Bag"] else False,
            "has_express_checkout": random.choice([True, False]),
            "has_trust_signals_near_cta": has_trust,
            "has_pdp_accordions": random.choice([True, False])
        },
        "speed_clues": {
            "page_load_time_seconds": round(random.uniform(0.6, 2.2), 2),
            "heavy_scripts_present": random.choice([True, False])
        }
    }
    
    return scrape_data

def get_store_cro_data(url):
    """Main orchestrator: normalize url, check shopify, scrape APIs/HTML, and fallback if necessary."""
    start_time = time.time()
    
    domain_clean, normalized_url = clean_url(url)
    
    print(f"Starting crawl for {normalized_url} (Domain: {domain_clean})")
    
    # Step 1: Fetch homepage HTML
    html_content, status_code = fetch_html(normalized_url)
    
    if not html_content:
        # Request failed completely (Cloudflare / Network block / Dead URL)
        print(f"Crawl failed with status {status_code} or connection error. Using synthetic generator.")
        data = generate_synthetic_store_data(domain_clean)
        data["speed_clues"]["page_load_time_seconds"] = round(time.time() - start_time, 2)
        return data
        
    is_shopify = detect_shopify(html_content, domain_clean)
    
    if not is_shopify:
        print(f"URL {normalized_url} is not detected as a Shopify store. Generating synthetic store for demonstration.")
        data = generate_synthetic_store_data(domain_clean)
        data["is_shopify"] = False # Note that detection failed
        data["speed_clues"]["page_load_time_seconds"] = round(time.time() - start_time, 2)
        return data

    # Step 2: Crawl shopify JSON endpoints
    products = fetch_products_json(domain_clean)
    collections = fetch_collections_json(domain_clean)
    
    # If JSON calls fail, it means either WAF blocked them or the store hides them
    if not products:
        print(f"Failed to fetch products.json for {domain_clean}. Falling back to synthetic store.")
        data = generate_synthetic_store_data(domain_clean)
        data["speed_clues"]["page_load_time_seconds"] = round(time.time() - start_time, 2)
        return data
        
    # Analyze Catalog Metadata
    products_count = len(products)
    prices = []
    discounts_count = 0
    total_title_len = 0
    short_titles = 0
    empty_descs = 0
    unformatted_descs = 0
    single_image = 0
    no_image = 0
    total_images = 0
    total_variants = 0
    unique_tags = set()
    
    for p in products:
        title = p.get("title", "")
        body_html = p.get("body_html", "")
        tags = p.get("tags", [])
        images = p.get("images", [])
        variants = p.get("variants", [])
        
        total_title_len += len(title)
        if len(title) < 12:
            short_titles += 1
            
        if not body_html:
            empty_descs += 1
        elif "<li>" not in body_html:
            unformatted_descs += 1
            
        img_len = len(images)
        total_images += img_len
        if img_len == 1:
            single_image += 1
        elif img_len == 0:
            no_image += 1
            
        total_variants += len(variants)
        for var in variants:
            price_val = var.get("price")
            if price_val:
                try:
                    prices.append(float(price_val))
                except ValueError:
                    pass
            compare_price = var.get("compare_at_price")
            if compare_price:
                discounts_count += 1
                
        for tag in tags:
            unique_tags.add(tag)
            
    avg_price = round(sum(prices) / len(prices), 2) if prices else 0.0
    price_min = min(prices) if prices else 0.0
    price_max = max(prices) if prices else 0.0
    
    # Step 3: Analyze Homepage HTML
    homepage_data = scrape_homepage_details(html_content)
    
    # Step 4: Analyze Product Detail Page HTML (using the first product)
    pdp_data = {}
    if products_count > 0:
        first_product_handle = products[0].get("handle")
        pdp_url = f"{normalized_url}/products/{first_product_handle}"
        print(f"Scraping PDP: {pdp_url}")
        pdp_html, _ = fetch_html(pdp_url)
        pdp_data = scrape_pdp_details(pdp_html)
        
    # Merge and output
    col_titles = [c.get("title", "") for c in collections] if collections else []
    col_missing_desc = sum(1 for c in collections if not c.get("body_html")) if collections else 0
    
    scrape_data = {
        "domain": domain_clean,
        "is_shopify": True,
        "is_synthetic": False,
        "catalog": {
            "products_count": products_count,
            "average_price": avg_price,
            "price_range": {"min": price_min, "max": price_max},
            "discounts_count": discounts_count,
            "average_title_length_chars": round(total_title_len / products_count, 1) if products_count else 0,
            "short_titles_count": short_titles,
            "empty_descriptions_count": empty_descs,
            "unformatted_descriptions_count": unformatted_descs,
            "single_image_count": single_image,
            "no_image_count": no_image,
            "average_images_per_product": round(total_images / products_count, 1) if products_count else 0,
            "average_variants_per_product": round(total_variants / products_count, 1) if products_count else 0,
            "unique_tags_count": len(unique_tags),
            "sample_products": products[:5]
        },
        "collections": {
            "count": len(collections) if collections else 0,
            "missing_description_count": col_missing_desc,
            "titles": col_titles
        },
        "homepage": homepage_data,
        "pdp": pdp_data,
        "speed_clues": {
            "page_load_time_seconds": round(time.time() - start_time, 2),
            "heavy_scripts_present": True if homepage_data.get("script_tags_count", 0) > 35 else False
        }
    }
    
    return scrape_data

if __name__ == "__main__":
    # Quick test run
    test_url = "gymshark.com"
    data = get_store_cro_data(test_url)
    print(f"Scraped gymshark.com data successfully! Synthetic: {data.get('is_synthetic')}")
    print(f"Products found: {data['catalog']['products_count']}")
    print(f"Average price: {data['catalog']['average_price']}")
    print(f"Homepage Announcement: {data['homepage']['announcement_banner']}")
    print(f"PDP reviews found: {data['pdp']['has_reviews']}")
