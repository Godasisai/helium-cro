# System prompt for the CRO Expert LLM
CRO_SYSTEM_PROMPT = """
You are a world-class Shopify Conversion Rate Optimization (CRO) Expert, Ecommerce UX Architect, and Growth Marketer.
Your task is to analyze Shopify store metadata, catalog structures, and homepage/PDP layout signals to identify critical friction points.
You generate highly specific, evidence-backed, and prioritized recommendations to increase conversion rates, average order value (AOV), and customer trust.

Guidelines for your analysis:
1. Be evidence-backed: Refer to the specific site data provided. If a site has 0 reviews, flag it. If pricing has no discounts, analyze the merchandising impact. Do not give generic tips like "improve page speed" unless the data suggests it.
2. Be rigorous in prioritization:
   - IMPACT: How much will this increase conversion? (High/Medium/Low)
   - CONFIDENCE: How certain are you that this change will win? Express as a percentage (e.g., 90%).
   - EFFORT: How difficult is this for a merchant to implement? (High/Medium/Low)
3. Be action-oriented: Write recommendations that a designer, copywriter, or developer can execute immediately.
4. Output your analysis ONLY as a valid JSON object matching the requested schema. Do not write any conversational text before or after the JSON.
"""

# Prompt template for auditing a single store (or with competitor comparison)
CRO_AUDIT_PROMPT_TEMPLATE = """
Perform a thorough CRO audit on the target Shopify store using the scraped data below.
If competitor data is provided, benchmark the target against the competitor, identify gaps, and provide a comparative analysis.

--- TARGET STORE DATA ---
Domain: {target_domain}
Is Shopify Detected: {target_is_shopify}
Is Synthetic Data Fallback: {target_is_synthetic}

Catalog Metrics:
- Products Count: {target_products_count}
- Average Price: {target_avg_price}
- Price Range: Min {target_price_min}, Max {target_price_max}
- Products with Discounts: {target_discounts_count}
- Average Title Length: {target_avg_title_len} chars
- Short Titles Count (<12 chars): {target_short_titles}
- Products with Empty Descriptions: {target_empty_descs}
- Products with Unformatted Descriptions (no bullet points/HTML structure): {target_unformatted_descs}
- Products with Single Image: {target_single_image}
- Products with No Images: {target_no_image}
- Average Images per Product: {target_avg_images}
- Average Variants per Product: {target_avg_variants}
- Unique Tags: {target_unique_tags}

Homepage Layout Clues:
- Announcement/Shipping Banner Text: {target_announcement_banner}
- Number of Navigation Links: {target_nav_links}
- Search Bar Present: {target_has_search}
- Footer/Trust Keywords Found: {target_trust_keywords}
- Detected Payment Icons: {target_payment_icons}
- Trust Badges Images Present: {target_trust_badges_present}
- Image Count: {target_total_images}
- Script Count: {target_script_count}
- Stylesheet Count: {target_css_count}

Product Detail Page (PDP) Layout Clues:
- Reviews Widget Found: {target_pdp_has_reviews}
- Review Service Detected: {target_pdp_review_service}
- Review Summary Text: {target_pdp_review_summary}
- CTA Button Text: {target_pdp_cta_text}
- CTA Button is Prominent: {target_pdp_cta_prominent}
- Express Checkout Button Present: {target_pdp_has_express}
- Trust signals near CTA Button: {target_pdp_trust_near_cta}
- PDP Tabs or Accordions Present: {target_pdp_has_accordions}

Speed Metrics:
- Estimated Page Load Time: {target_load_time}s
- Heavy scripts indicator: {target_heavy_scripts}

{competitor_section}

--- INSTRUCTIONS ---
Analyze the data and provide a detailed audit. Return your response in JSON format.
Ensure the output matches this JSON structure exactly:

{{
  "cro_score": 85, // Overall score (0-100) based on Shopify best practices
  "category_scores": {{
    "catalog": 90, // Catalog score (0-100) - based on descriptions, title lengths, images, tag structures
    "collections": 80, // Collections score (0-100)
    "pdp": 75, // Product Detail Page score (0-100) - based on reviews, CTA, trust near CTA, accordions
    "cart_checkout": 85, // Cart and Checkout score (0-100) - based on express checkouts, trust signals
    "trust_merchandising": 82 // Trust & Navigation score (0-100) - based on banners, trust badges, payment icons, navigation count
  }},
  "ai_summary": "An executive summary of the target store. Provide a concise, clear description of 2-3 key strengths and 2-3 major friction points identified in the scraped data. Keep it highly professional and business-focused.",
  "opportunities": [
    {{
      "priority": "High", // "High", "Medium", or "Low"
      "category": "PDP", // "Catalog", "PDP", "Collections", "Cart & Checkout", or "Trust & Merchandising"
      "issue": "Missing Reviews Widget on Product Pages", // concise title of the issue
      "why_it_is_a_problem": "Customers don't trust the product without social proof, increasing bounce rate.", // explain why this is a conversion friction point in 1 sentence
      "site_evidence": "The scraper checked the PDP layout and found no Loox, Judge.me, Yotpo, or other review widgets. The catalog indicates 0 review ratings are displaying.", // cite the specific scraped data
      "recommended_action": "Install a Shopify reviews app (e.g. Judge.me or Loox) and display stars under product titles and a reviews widget below the primary CTA. Send post-purchase email requests to past buyers to generate user reviews.", // clear, actionable advice
      "impact": "High", // "High", "Medium", "Low"
      "confidence": 95, // percentage integer 0-100
      "effort": "Low" // "High", "Medium", "Low"
    }}
    // Include 4 to 7 highly prioritized opportunities based on the findings
  ],
  "experiment_briefs": [
    {{
      "issue_title": "Missing Reviews Widget on Product Pages", // must correspond to one of the issues in opportunities
      "hypothesis": "If we display customer reviews and star ratings prominently on the PDP, then conversion rates will increase by 10-15% because social proof reduces customer purchase anxiety.",
      "test_setup": "Control: Existing PDP without review stars. Variant: Display Judge.me review stars directly below the product title, and a full reviews section below the description fold. Route 50% of traffic to each.",
      "success_metrics": "Primary metric: Conversion rate (Add-to-cart & Complete checkout). Secondary metric: Average Session Duration, Bounce Rate."
    }}
    // Generate exactly 3 detailed experiment briefs for the top 3 highest-priority recommendations
  ]
  {competitor_json_schema}
}}

Ensure that you return ONLY valid, string-escaped JSON. Do not include any explanation or backticks block like ```json ... ```. Just return the JSON object directly.
"""

COMPETITOR_DATA_TEMPLATE = """
--- COMPETITOR STORE DATA ---
Domain: {comp_domain}
Is Shopify Detected: {comp_is_shopify}
Is Synthetic Data Fallback: {comp_is_synthetic}

Catalog Metrics:
- Products Count: {comp_products_count}
- Average Price: {comp_avg_price}
- Price Range: Min {comp_price_min}, Max {comp_price_max}
- Products with Discounts: {comp_discounts_count}
- Average Title Length: {comp_avg_title_len} chars
- Average Images per Product: {comp_avg_images}
- Average Variants per Product: {comp_avg_variants}

Homepage Layout Clues:
- Announcement/Shipping Banner Text: {comp_announcement_banner}
- Number of Navigation Links: {comp_nav_links}
- Search Bar Present: {comp_has_search}
- Trust Keywords Found: {comp_trust_keywords}
- Detected Payment Icons: {comp_payment_icons}
- Trust Badges Images Present: {comp_trust_badges_present}

Product Detail Page (PDP) Layout Clues:
- Reviews Widget Found: {comp_pdp_has_reviews}
- Review Service Detected: {comp_pdp_review_service}
- Review Summary Text: {comp_pdp_review_summary}
- CTA Button Text: {comp_pdp_cta_text}
- CTA Button is Prominent: {comp_pdp_cta_prominent}
- Express Checkout Button Present: {comp_pdp_has_express}
- Trust signals near CTA Button: {comp_pdp_trust_near_cta}
"""

COMPETITOR_JSON_SCHEMA_TEMPLATE = """,
  "competitor_comparison": {{
    "comparison_summary": "A detailed, evidence-based summary comparing the target store to the competitor. Analyze differences in catalog pricing, trust signals, review depth, and PDP optimization.",
    "relative_strengths": [
      "Target store has better X than competitor (cite data)",
      "Target store has Y (cite data)"
    ],
    "relative_weaknesses": [
      "Competitor store has reviews widget, whereas target does not.",
      "Competitor store has a lower average product price of $X compared to target's $Y."
    ],
    "pricing_strategy_insight": "A professional analysis comparing the pricing and merchandising strategy of the two stores, focusing on discount density and variants choice."
  }}"""
