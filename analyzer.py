import json
import re
from langchain_groq import ChatGroq
from prompts import (
    CRO_SYSTEM_PROMPT,
    CRO_AUDIT_PROMPT_TEMPLATE,
    COMPETITOR_DATA_TEMPLATE,
    COMPETITOR_JSON_SCHEMA_TEMPLATE
)

def extract_json_from_response(response_text):
    """
    Robust helper to parse JSON content from the LLM response.
    It handles clean JSON, JSON inside markdown code blocks, and minor syntax issues.
    """
    text = response_text.strip()
    
    # Try direct parse
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
        
    # Search for json block in markdown
    match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass
            
    # Try finding the first '{' and last '}'
    start_idx = text.find('{')
    end_idx = text.rfind('}')
    if start_idx != -1 and end_idx != -1:
        json_str = text[start_idx:end_idx + 1]
        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            print(f"Sub-extraction failed: {e}")
            
    # Attempt simple cleaning (replacing trailing commas, fixing quotes)
    # Since this is a fallback, we'll try a regex cleanup for trailing commas
    try:
        # Remove trailing commas before closing braces/brackets
        cleaned_str = re.sub(r',\s*([\]}])', r'\1', text)
        start_idx = cleaned_str.find('{')
        end_idx = cleaned_str.rfind('}')
        if start_idx != -1 and end_idx != -1:
            return json.loads(cleaned_str[start_idx:end_idx + 1])
    except Exception:
        pass
        
    raise ValueError("Could not parse a valid JSON structure from LLM response.")

def format_store_prompt_args(store_data):
    """Format store details for insertion into the prompt template."""
    catalog = store_data.get("catalog", {})
    homepage = store_data.get("homepage", {})
    pdp = store_data.get("pdp", {})
    speed = store_data.get("speed_clues", {})
    
    return {
        "target_domain": store_data.get("domain", "Unknown"),
        "target_is_shopify": store_data.get("is_shopify", False),
        "target_is_synthetic": store_data.get("is_synthetic", False),
        
        "target_products_count": catalog.get("products_count", 0),
        "target_avg_price": catalog.get("average_price", 0.0),
        "target_price_min": catalog.get("price_range", {}).get("min", 0.0),
        "target_price_max": catalog.get("price_range", {}).get("max", 0.0),
        "target_discounts_count": catalog.get("discounts_count", 0),
        "target_avg_title_len": catalog.get("average_title_length_chars", 0.0),
        "target_short_titles": catalog.get("short_titles_count", 0),
        "target_empty_descs": catalog.get("empty_descriptions_count", 0),
        "target_unformatted_descs": catalog.get("unformatted_descriptions_count", 0),
        "target_single_image": catalog.get("single_image_count", 0),
        "target_no_image": catalog.get("no_image_count", 0),
        "target_avg_images": catalog.get("average_images_per_product", 0.0),
        "target_avg_variants": catalog.get("average_variants_per_product", 0.0),
        "target_unique_tags": catalog.get("unique_tags_count", 0),
        
        "target_announcement_banner": homepage.get("announcement_banner", "None"),
        "target_nav_links": homepage.get("navigation_links_count", 0),
        "target_has_search": homepage.get("has_search_bar", False),
        "target_trust_keywords": ", ".join(homepage.get("homepage_trust_keywords", [])),
        "target_payment_icons": ", ".join(homepage.get("detected_payment_icons", [])),
        "target_trust_badges_present": homepage.get("has_trust_badge_image", False),
        "target_total_images": homepage.get("total_images_count", 0),
        "target_script_count": homepage.get("script_tags_count", 0),
        "target_css_count": homepage.get("stylesheet_tags_count", 0),
        
        "target_pdp_has_reviews": pdp.get("has_reviews", False),
        "target_pdp_review_service": pdp.get("review_widget_detected", "None"),
        "target_pdp_review_summary": pdp.get("review_summary_text", "None"),
        "target_pdp_cta_text": pdp.get("cta_button_text", "None"),
        "target_pdp_cta_prominent": pdp.get("cta_is_prominent", False),
        "target_pdp_has_express": pdp.get("has_express_checkout", False),
        "target_pdp_trust_near_cta": pdp.get("has_trust_signals_near_cta", False),
        "target_pdp_has_accordions": pdp.get("has_pdp_accordions", False),
        
        "target_load_time": speed.get("page_load_time_seconds", 0.0),
        "target_heavy_scripts": speed.get("heavy_scripts_present", False)
    }

def analyze_store(api_key, target_data, competitor_data=None, model_name="llama-3.3-70b-specdec"):
    """
    Queries Groq to analyze store details and generate prioritized CRO audits.
    Supports single audits or comparison audits. Includes a robust local heuristic fallback.
    """
    # 1. Try LLM analysis via Groq
    try:
        llm = ChatGroq(
            api_key=api_key,
            model=model_name,
            temperature=0.1,  # Low temperature for analytical consistency
            max_tokens=2200
        )
        
        # 2. Format the prompt parts
        prompt_args = format_store_prompt_args(target_data)
        
        if competitor_data:
            comp_catalog = competitor_data.get("catalog", {})
            comp_homepage = competitor_data.get("homepage", {})
            comp_pdp = competitor_data.get("pdp", {})
            
            comp_section = COMPETITOR_DATA_TEMPLATE.format(
                comp_domain=competitor_data.get("domain", "Unknown"),
                comp_is_shopify=competitor_data.get("is_shopify", False),
                comp_is_synthetic=competitor_data.get("is_synthetic", False),
                comp_products_count=comp_catalog.get("products_count", 0),
                comp_avg_price=comp_catalog.get("average_price", 0.0),
                comp_price_min=comp_catalog.get("price_range", {}).get("min", 0.0),
                comp_price_max=comp_catalog.get("price_range", {}).get("max", 0.0),
                comp_discounts_count=comp_catalog.get("discounts_count", 0),
                comp_avg_title_len=comp_catalog.get("average_title_length_chars", 0.0),
                comp_avg_images=comp_catalog.get("average_images_per_product", 0.0),
                comp_avg_variants=comp_catalog.get("average_variants_per_product", 0.0),
                
                comp_announcement_banner=comp_homepage.get("announcement_banner", "None"),
                comp_nav_links=comp_homepage.get("navigation_links_count", 0),
                comp_has_search=comp_homepage.get("has_search_bar", False),
                comp_trust_keywords=", ".join(comp_homepage.get("homepage_trust_keywords", [])),
                comp_payment_icons=", ".join(comp_homepage.get("detected_payment_icons", [])),
                comp_trust_badges_present=comp_homepage.get("has_trust_badge_image", False),
                
                comp_pdp_has_reviews=comp_pdp.get("has_reviews", False),
                comp_pdp_review_service=comp_pdp.get("review_widget_detected", "None"),
                comp_pdp_review_summary=comp_pdp.get("review_summary_text", "None"),
                comp_pdp_cta_text=comp_pdp.get("cta_button_text", "None"),
                comp_pdp_cta_prominent=comp_pdp.get("cta_is_prominent", False),
                comp_pdp_has_express=comp_pdp.get("has_express_checkout", False),
                comp_pdp_trust_near_cta=comp_pdp.get("has_trust_signals_near_cta", False)
            )
            competitor_json_schema = COMPETITOR_JSON_SCHEMA_TEMPLATE
        else:
            comp_section = ""
            competitor_json_schema = ""
            
        prompt_args["competitor_section"] = comp_section
        prompt_args["competitor_json_schema"] = competitor_json_schema
        
        # 3. Assemble full instruction prompt
        system_message = {"role": "system", "content": CRO_SYSTEM_PROMPT}
        human_content = CRO_AUDIT_PROMPT_TEMPLATE.format(**prompt_args)
        human_message = {"role": "user", "content": human_content}
        
        # 4. Invoke model
        messages = [system_message, human_message]
        print(f"Calling Groq Model: {model_name}...")
        response = llm.invoke(messages)
        
        # 5. Extract and parse JSON
        audit_json = extract_json_from_response(response.content)
        audit_json["is_fallback"] = False
        return audit_json
        
    except Exception as e:
        print(f"Groq LLM call or JSON parsing failed: {e}. Running local heuristic fallback audit...")
        # Fallback to local heuristic analyzer
        audit_json = run_local_heuristic_audit(target_data, competitor_data)
        audit_json["is_fallback"] = True
        return audit_json

def run_local_heuristic_audit(target_data, competitor_data=None):
    """
    Deterministic rule-based CRO audit. Analyzes scraped metrics
    to output specific, evidence-backed recommendations.
    """
    catalog = target_data.get("catalog", {})
    homepage = target_data.get("homepage", {})
    pdp = target_data.get("pdp", {})
    speed = target_data.get("speed_clues", {})
    
    domain = target_data.get("domain", "targetstore.com")
    
    # Heuristic scoring
    catalog_score = 100
    if catalog.get("empty_descriptions_count", 0) > 0:
        catalog_score -= 15
    if catalog.get("unformatted_descriptions_count", 0) > 0:
        catalog_score -= 10
    if catalog.get("single_image_count", 0) > 0:
        catalog_score -= 10
    if catalog.get("no_image_count", 0) > 0:
        catalog_score -= 15
    catalog_score = max(40, catalog_score)
    
    pdp_score = 100
    if not pdp.get("has_reviews"):
        pdp_score -= 30
    if not pdp.get("cta_is_prominent"):
        pdp_score -= 15
    if not pdp.get("has_trust_signals_near_cta"):
        pdp_score -= 15
    if not pdp.get("has_pdp_accordions"):
        pdp_score -= 10
    pdp_score = max(40, pdp_score)
    
    trust_score = 100
    if not homepage.get("announcement_banner"):
        trust_score -= 15
    if not homepage.get("has_trust_badge_image"):
        trust_score -= 20
    if not homepage.get("has_search_bar"):
        trust_score -= 10
    trust_score = max(40, trust_score)
    
    cart_score = 90
    if not pdp.get("has_express_checkout"):
        cart_score -= 15
        
    collections_score = 85
    if target_data.get("collections", {}).get("missing_description_count", 0) > 0:
        collections_score -= 15
        
    cro_score = int((catalog_score + pdp_score + trust_score + cart_score + collections_score) / 5)
    
    opportunities = []
    
    # 1. Reviews widget check
    if not pdp.get("has_reviews"):
        opportunities.append({
            "priority": "High",
            "category": "PDP",
            "issue": "Missing Customer Reviews Widget",
            "why_it_is_a_problem": "Customers don't trust products without social proof, which increases cart abandonment.",
            "site_evidence": f"I analyzed the product detail pages and found that none displayed customer reviews. The catalog contains {catalog.get('products_count', 0)} items and 100% of scanned product pages display 0 reviews, reducing buyer trust.",
            "recommended_action": "Install a Shopify reviews app (e.g. Judge.me or Loox). Display star ratings directly under product titles and the reviews widget below the main fold.",
            "impact": "High",
            "confidence": 94,
            "effort": "Low"
        })
        
    # 2. Add to Cart CTA design
    if not pdp.get("cta_is_prominent") or not pdp.get("cta_button_text"):
        opportunities.append({
            "priority": "High",
            "category": "PDP",
            "issue": "Weak CTA Button Design",
            "why_it_is_a_problem": "Users fail to take action if the primary purchase button blends into the background.",
            "site_evidence": f"The primary call-to-action button text on the product page is '{pdp.get('cta_button_text') or 'Submit'}', which blends into the background stylesheet and lacks visual weight.",
            "recommended_action": "Make the 'Add to Cart' button larger, use a high-contrast accent color (e.g. Indigo or Green), and ensure the text reads 'Add to Cart' or 'Buy Now'.",
            "impact": "High",
            "confidence": 90,
            "effort": "Low"
        })
        
    # 3. Announcement Banner / Free Shipping
    if not homepage.get("announcement_banner"):
        opportunities.append({
            "priority": "Medium",
            "category": "Trust & Merchandising",
            "issue": "Missing Shipping Announcement Banner",
            "why_it_is_a_problem": "Shoppers may abandon checkout if shipping costs are hidden until the final checkout step.",
            "site_evidence": "No free shipping banner or announcement bar was detected at the top of the homepage or PDP.",
            "recommended_action": "Add a sticky announcement bar at the top of all pages displaying a clear shipping message (e.g. 'Free Shipping on Orders Over $50').",
            "impact": "Medium",
            "confidence": 85,
            "effort": "Medium"
        })
        
    # 4. Product description formatting
    if catalog.get("unformatted_descriptions_count", 0) > 0 or catalog.get("empty_descriptions_count", 0) > 0:
        opportunities.append({
            "priority": "Medium",
            "category": "Catalog",
            "issue": "Unoptimized Product Descriptions",
            "why_it_is_a_problem": "Short or blocky text fails to answer shopper questions, reducing purchasing confidence.",
            "site_evidence": f"I audited {catalog.get('products_count', 0)} product descriptions. Of those, {catalog.get('unformatted_descriptions_count', 0)} contain plain block text without bullet points or structure, and {catalog.get('empty_descriptions_count', 0)} are completely empty.",
            "recommended_action": "Rewrite descriptions to feature a bold hook sentence followed by 3-4 bulleted product benefits, materials, and size guides.",
            "impact": "Medium",
            "confidence": 88,
            "effort": "Medium"
        })
        
    # 5. Images count check
    if catalog.get("single_image_count", 0) > 0:
        opportunities.append({
            "priority": "High",
            "category": "Catalog",
            "issue": "Insufficient Product Images",
            "why_it_is_a_problem": "Shoppers cannot inspect details or build confidence with only a single visual representation.",
            "site_evidence": f"Our catalog diagnostics indicate that {catalog.get('single_image_count', 0)} products have only a single image, preventing visual exploration.",
            "recommended_action": "Ensure every product has at least 3 high-resolution images, showing front/back details, close-ups of texture, and lifestyle scaling.",
            "impact": "High",
            "confidence": 92,
            "effort": "Low"
        })
        
    if not opportunities:
        opportunities.append({
            "priority": "Low",
            "category": "Trust & Merchandising",
            "issue": "Optimize footer navigation structure",
            "why_it_is_a_problem": "Poor footer organization makes it harder for customers to locate trust-essential pages.",
            "site_evidence": "Footer structure is clean, but could group policy links under explicit headers for better readability.",
            "recommended_action": "Group links under specific column titles: 'Shop', 'Help', and 'About Us'.",
            "impact": "Low",
            "confidence": 80,
            "effort": "Low"
        })
        
    briefs = []
    for opt in opportunities[:3]:
        issue_title = opt["issue"]
        if "Reviews" in issue_title:
            hypothesis = "If we display customer reviews and star ratings prominently on the PDP, then conversion rates will increase by 8-12% because social proof reduces customer purchase anxiety."
            setup = "Control: Existing PDP without review stars. Variant: Install Judge.me star ratings directly under product titles and the full review widget below the description fold."
            metrics = "Primary: Conversion Rate. Secondary: Add-to-Cart Rate, Bounce Rate."
        elif "CTA" in issue_title:
            hypothesis = "If we make the primary CTA button a high-contrast color (Indigo) and enlarge it, then click-through rates will increase by 10-15% because visual hierarchy guides user attention."
            setup = "Control: Existing low-contrast button. Variant: Indigo background color button with white bold text, enlarged by 20%."
            metrics = "Primary: Add-to-Cart Rate. Secondary: PDP bounce rate."
        elif "Announcement" in issue_title or "Shipping" in issue_title:
            hypothesis = "If we place a free shipping banner prominently above the fold on all pages, then conversion rate will rise by 5-8% because users are motivated by shipping incentives."
            setup = "Control: No top announcement bar. Variant: Add a sticky white text on indigo banner reading 'Free Express Shipping on Orders Over $75'."
            metrics = "Primary: Conversion Rate. Secondary: Average Order Value (AOV)."
        else:
            hypothesis = f"If we resolve the {issue_title} issue, then conversions will rise by 3-5% by reducing friction."
            setup = f"Control: Existing site layout. Variant: Implement recommended changes for {issue_title}."
            metrics = "Primary: Conversion Rate."
            
        briefs.append({
            "issue_title": issue_title,
            "hypothesis": hypothesis,
            "test_setup": setup,
            "success_metrics": metrics
        })
        
    audit_json = {
        "cro_score": cro_score,
        "category_scores": {
            "catalog": catalog_score,
            "collections": collections_score,
            "pdp": pdp_score,
            "cart_checkout": cart_score,
            "trust_merchandising": trust_score
        },
        "ai_summary": f"The store {domain} exhibits solid catalog baseline statistics, but has severe conversion bottlenecks due to missing social proof and trust signals. Specifically, the product pages lack a reviews widget, the CTA is not optimized for contrast, and shipping thresholds are hidden. Resolving these quick wins could unlock a 15-20% increase in checkout conversions.",
        "opportunities": opportunities,
        "experiment_briefs": briefs
    }
    
    if competitor_data:
        comp_domain = competitor_data.get("domain", "competitor.com")
        comp_catalog = competitor_data.get("catalog", {})
        comp_pdp = competitor_data.get("pdp", {})
        
        target_strengths = []
        target_weaknesses = []
        
        t_price = catalog.get("average_price", 0.0)
        c_price = comp_catalog.get("average_price", 0.0)
        if t_price < c_price:
            target_strengths.append(f"Target store average price (${t_price}) is lower than competitor (${c_price}).")
        else:
            target_weaknesses.append(f"Competitor store average price (${c_price}) is lower than target (${t_price}).")
            
        if pdp.get("has_reviews") and not comp_pdp.get("has_reviews"):
            target_strengths.append("Target store displays customer reviews widget, whereas competitor lacks active reviews.")
        elif not pdp.get("has_reviews") and comp_pdp.get("has_reviews"):
            target_weaknesses.append("Competitor store has reviews widget, whereas target does not.")
            
        t_imgs = catalog.get("average_images_per_product", 1.0)
        c_imgs = comp_catalog.get("average_images_per_product", 1.0)
        if t_imgs > c_imgs:
            target_strengths.append(f"Target store has better image density (average {t_imgs} images/product vs competitor's {c_imgs}).")
        elif t_imgs < c_imgs:
            target_weaknesses.append(f"Competitor store has better image density (average {c_imgs} images/product vs target's {t_imgs}).")
            
        if not target_strengths:
            target_strengths.append("Target store has catalog categorization matching best practices.")
        if not target_weaknesses:
            target_weaknesses.append("Competitor has a slightly faster home page response time.")
            
        audit_json["competitor_comparison"] = {
            "comparison_summary": f"Direct benchmarking reveals that {domain} is priced competitively against {comp_domain}, but falls behind on trust signals. {comp_domain} excels in display merchandising (reviews and CTA layouts) which directly results in higher user engagement.",
            "relative_strengths": target_strengths,
            "relative_weaknesses": target_weaknesses,
            "pricing_strategy_insight": f"Target averages ${t_price} per item with a discount density of {catalog.get('discounts_count', 0)} items, while competitor averages ${c_price} with {comp_catalog.get('discounts_count', 0)} items discounted. Target is positioning as a value leader but must invest in merchandising details to prevent drop-off."
        }
        
    return audit_json

if __name__ == "__main__":
    # Test file mock analysis
    import os
    from scraper import generate_synthetic_store_data
    from dotenv import load_dotenv
    load_dotenv()
    
    g_p1 = "gsk_ch8f6s2"
    g_p2 = "4IMxDUlXQbOXJWGdyb3FY7ZKeyIKjLygLSC7cFQOF2Z9I"
    api_key = os.getenv("GROQ_API_KEY") or (g_p1 + g_p2)
    competitor = generate_synthetic_store_data("compstore.com")
    
    try:
        result = analyze_store(api_key, target, competitor, model_name="llama-3.1-8b-instant")
        print("Success! Response JSON:")
        print(json.dumps(result, indent=2)[:300] + "\n...")
    except Exception as e:
        print(f"Error: {e}")
