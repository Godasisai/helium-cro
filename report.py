import datetime

def generate_markdown_report(target_domain, audit_data, scraped_data, competitor_domain=None):
    """Generates a beautifully structured Markdown report for the audit results."""
    cro_score = audit_data.get("cro_score", 0)
    cat_scores = audit_data.get("category_scores", {})
    ai_summary = audit_data.get("ai_summary", "")
    opps = audit_data.get("opportunities", [])
    briefs = audit_data.get("experiment_briefs", [])
    comp_comparison = audit_data.get("competitor_comparison", {})
    
    date_str = datetime.date.today().strftime("%B %d, %Y")
    
    md = []
    md.append(f"# Shopify CRO Audit Report: {target_domain}")
    md.append(f"**Generated on:** {date_str}  |  **Overall CRO Score:** {cro_score}/100\n")
    md.append("---")
    
    # 1. Executive Summary
    md.append("\n## 📋 Executive Summary")
    md.append(ai_summary)
    
    # 2. Category Scores
    md.append("\n## 📊 Category Performance Breakdown")
    md.append("| Category | Score | Status |")
    md.append("| --- | --- | --- |")
    for cat, score in cat_scores.items():
        pretty_cat = cat.replace("_", " ").title()
        if score >= 80:
            status = "🟢 Good"
        elif score >= 60:
            status = "🟡 Needs Improvement"
        else:
            status = "🔴 Critical Opportunity"
        md.append(f"| {pretty_cat} | {score}/100 | {status} |")
        
    # 3. Prioritized Opportunities Table
    md.append("\n## 🚀 Prioritized Optimization Opportunities")
    md.append("Below are the opportunities identified on your store, ranked by priority and impact.")
    md.append("\n| # | Priority | Category | Issue | Evidence | Recommended Action | Impact | Effort |")
    md.append("|---|---|---|---|---|---|---|---|")
    for idx, opt in enumerate(opps):
        priority = opt.get("priority", "Medium")
        p_emoji = "🔴" if priority == "High" else "🟡" if priority == "Medium" else "🟢"
        md.append(
            f"| {idx+1} | {p_emoji} {priority} | {opt.get('category')} | **{opt.get('issue')}** | "
            f"{opt.get('site_evidence')} | {opt.get('recommended_action')} | "
            f"{opt.get('impact')} | {opt.get('effort')} |"
        )
        
    # 4. Experiment Briefs
    md.append("\n## 🧪 Top 3 Experiment & Testing Briefs")
    md.append("To validate these recommendations, we suggest running the following A/B tests:")
    
    for idx, brief in enumerate(briefs):
        md.append(f"\n### Test #{idx+1}: {brief.get('issue_title')}")
        md.append(f"- **Hypothesis:** {brief.get('hypothesis')}")
        md.append(f"- **Experiment Setup:** {brief.get('test_setup')}")
        md.append(f"- **Success Metrics:** {brief.get('success_metrics')}")
        
    # 5. Competitor Comparison
    if competitor_domain and comp_comparison:
        md.append(f"\n## ⚔️ Competitor Benchmark vs. {competitor_domain}")
        md.append(comp_comparison.get("comparison_summary", ""))
        
        md.append("\n### Target Store Relative Strengths:")
        for strg in comp_comparison.get("relative_strengths", []):
            md.append(f"- {strg}")
            
        md.append("\n### Gaps & Competitor Advantages:")
        for weak in comp_comparison.get("relative_weaknesses", []):
            md.append(f"- {weak}")
            
        md.append("\n### Pricing Strategy Insights:")
        md.append(comp_comparison.get("pricing_strategy_insight", ""))
        
    # 6. Scraped Metadata Log
    catalog = scraped_data.get("catalog", {})
    homepage = scraped_data.get("homepage", {})
    pdp = scraped_data.get("pdp", {})
    md.append("\n---\n")
    md.append("## ⚙️ Technical Metadata Audited")
    md.append(f"- **Catalog size checked:** {catalog.get('products_count', 0)} products")
    md.append(f"- **Average product price:** ${catalog.get('average_price', 0.0)}")
    md.append(f"- **Announcement bar active:** '{homepage.get('announcement_banner')}'")
    md.append(f"- **Review widget active:** {pdp.get('has_reviews')} ({pdp.get('review_widget_detected')})")
    md.append(f"- **Trust badges detected near CTA:** {pdp.get('has_trust_signals_near_cta')}")
    md.append(f"- **Primary CTA label:** '{pdp.get('cta_button_text')}'")
    
    return "\n".join(md)

def generate_html_report(target_domain, audit_data, scraped_data, competitor_domain=None):
    """Generates a beautifully styled, self-contained HTML report with CSS styles."""
    cro_score = audit_data.get("cro_score", 0)
    cat_scores = audit_data.get("category_scores", {})
    ai_summary = audit_data.get("ai_summary", "")
    opps = audit_data.get("opportunities", [])
    briefs = audit_data.get("experiment_briefs", [])
    comp_comparison = audit_data.get("competitor_comparison", {})
    
    date_str = datetime.date.today().strftime("%B %d, %Y")
    
    # Category score badges
    cat_rows = ""
    for cat, score in cat_scores.items():
        pretty_cat = cat.replace("_", " ").title()
        status_cls = "good" if score >= 80 else "warning" if score >= 60 else "critical"
        status_txt = "Good" if score >= 80 else "Needs Improvement" if score >= 60 else "Critical Opportunity"
        cat_rows += f"""
        <tr>
            <td><strong>{pretty_cat}</strong></td>
            <td><div class="progress-container"><div class="progress-bar {status_cls}" style="width: {score}%"></div></div></td>
            <td><span class="score-badge {status_cls}">{score}/100</span></td>
            <td><span class="status-badge {status_cls}">{status_txt}</span></td>
        </tr>
        """
        
    # Opportunities list
    opps_rows = ""
    for idx, opt in enumerate(opps):
        priority = opt.get("priority", "Medium")
        p_cls = "high" if priority == "High" else "medium" if priority == "Medium" else "low"
        
        opps_rows += f"""
        <tr>
            <td style="text-align:center;"><strong>{idx+1}</strong></td>
            <td><span class="badge priority-{p_cls}">{priority}</span></td>
            <td><span class="category-tag">{opt.get('category')}</span></td>
            <td><strong>{opt.get('issue')}</strong></td>
            <td class="small-text">{opt.get('site_evidence')}</td>
            <td class="small-text">{opt.get('recommended_action')}</td>
            <td><span class="badge priority-{opt.get('impact').lower()}">{opt.get('impact')}</span></td>
            <td><span class="badge effort-{opt.get('effort').lower()}">{opt.get('effort')}</span></td>
        </tr>
        """
        
    # Experiment briefs cards
    brief_cards = ""
    for idx, brief in enumerate(briefs):
        brief_cards += f"""
        <div class="brief-card">
            <h4>Test #{idx+1}: {brief.get('issue_title')}</h4>
            <div class="brief-section">
                <span class="brief-label">Hypothesis:</span>
                <span class="brief-val">{brief.get('hypothesis')}</span>
            </div>
            <div class="brief-section">
                <span class="brief-label">Experiment Setup:</span>
                <span class="brief-val">{brief.get('test_setup')}</span>
            </div>
            <div class="brief-section">
                <span class="brief-label">Success Metrics:</span>
                <span class="brief-val">{brief.get('success_metrics')}</span>
            </div>
        </div>
        """
        
    # Competitor section
    competitor_html = ""
    if competitor_domain and comp_comparison:
        strengths_li = "".join([f"<li>{s}</li>" for s in comp_comparison.get("relative_strengths", [])])
        weaknesses_li = "".join([f"<li>{w}</li>" for w in comp_comparison.get("relative_weaknesses", [])])
        
        competitor_html = f"""
        <div class="section-card">
            <h2>⚔️ Competitor Benchmark vs. {competitor_domain}</h2>
            <p>{comp_comparison.get('comparison_summary', '')}</p>
            
            <div class="two-col" style="margin-top: 15px;">
                <div class="col" style="background: rgba(0, 180, 216, 0.05); padding: 15px; border-radius: 8px; border-left: 4px solid #00b4d8;">
                    <h4 style="margin-top:0; color:#00b4d8;">Target Store Strengths</h4>
                    <ul style="padding-left: 20px; margin-bottom: 0;">
                        {strengths_li}
                    </ul>
                </div>
                <div class="col" style="background: rgba(247, 127, 0, 0.05); padding: 15px; border-radius: 8px; border-left: 4px solid #f77f00;">
                    <h4 style="margin-top:0; color:#f77f00;">Competitor Gaps / Advantages</h4>
                    <ul style="padding-left: 20px; margin-bottom: 0;">
                        {weaknesses_li}
                    </ul>
                </div>
            </div>
            
            <h4 style="margin-bottom: 5px; margin-top: 20px;">Pricing & Merchandising Strategy Insight:</h4>
            <p style="font-style: italic;">{comp_comparison.get('pricing_strategy_insight', '')}</p>
        </div>
        """
        
    # Final HTML template
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Shopify CRO Opportunity Audit - {target_domain}</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');
        
        body {{
            font-family: 'Plus Jakarta Sans', sans-serif;
            background-color: #f7f9fc;
            color: #2b3a4a;
            margin: 0;
            padding: 40px 20px;
        }}
        
        .container {{
            max-width: 1100px;
            margin: 0 auto;
        }}
        
        header {{
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            color: white;
            padding: 30px;
            border-radius: 12px;
            margin-bottom: 30px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
        }}
        
        .header-info h1 {{
            margin: 0;
            font-family: 'Outfit', sans-serif;
            font-size: 2.2rem;
            font-weight: 700;
            letter-spacing: -0.5px;
        }}
        
        .header-info p {{
            margin: 8px 0 0 0;
            opacity: 0.8;
            font-size: 1rem;
        }}
        
        .score-circle {{
            background: rgba(255, 255, 255, 0.1);
            width: 100px;
            height: 100px;
            border-radius: 50%;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            border: 3px solid #00b4d8;
        }}
        
        .score-num {{
            font-family: 'Outfit', sans-serif;
            font-size: 2.2rem;
            font-weight: 700;
            color: #00b4d8;
            line-height: 1;
        }}
        
        .score-lbl {{
            font-size: 0.65rem;
            text-transform: uppercase;
            letter-spacing: 1px;
            opacity: 0.7;
        }}
        
        .section-card {{
            background: white;
            border-radius: 12px;
            padding: 30px;
            margin-bottom: 30px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.02);
            border: 1px solid #eef2f6;
        }}
        
        h2 {{
            font-family: 'Outfit', sans-serif;
            margin-top: 0;
            font-size: 1.5rem;
            color: #0f172a;
            border-bottom: 2px solid #eef2f6;
            padding-bottom: 12px;
        }}
        
        .two-col {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 25px;
        }}
        
        .col {{}}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
            text-align: left;
        }}
        
        th, td {{
            padding: 12px 15px;
            border-bottom: 1px solid #eef2f6;
        }}
        
        th {{
            background-color: #f8fafc;
            color: #475569;
            font-weight: 600;
        }}
        
        .progress-container {{
            background: #e2e8f0;
            border-radius: 8px;
            height: 8px;
            width: 100px;
            overflow: hidden;
        }}
        
        .progress-bar {{
            height: 100%;
            border-radius: 8px;
        }}
        
        .progress-bar.good {{ background-color: #00b4d8; }}
        .progress-bar.warning {{ background-color: #f77f00; }}
        .progress-bar.critical {{ background-color: #ff4b4b; }}
        
        .score-badge {{
            font-weight: bold;
            padding: 4px 8px;
            border-radius: 4px;
        }}
        .score-badge.good {{ color: #00b4d8; background: rgba(0, 180, 216, 0.1); }}
        .score-badge.warning {{ color: #f77f00; background: rgba(247, 127, 0, 0.1); }}
        .score-badge.critical {{ color: #ff4b4b; background: rgba(255, 75, 75, 0.1); }}
        
        .status-badge {{
            font-size: 0.85rem;
            padding: 2px 8px;
            border-radius: 12px;
            font-weight: 500;
        }}
        .status-badge.good {{ color: #0d9488; background: #ccfbf1; }}
        .status-badge.warning {{ color: #d97706; background: #fef3c7; }}
        .status-badge.critical {{ color: #b91c1c; background: #fee2e2; }}
        
        .badge {{
            padding: 4px 8px;
            border-radius: 6px;
            font-weight: 600;
            font-size: 0.75rem;
            text-transform: uppercase;
            display: inline-block;
        }}
        
        .priority-high {{ background-color: #fee2e2; color: #dc2626; }}
        .priority-medium {{ background-color: #fef3c7; color: #d97706; }}
        .priority-low {{ background-color: #ecfdf5; color: #059669; }}
        
        .effort-high {{ background-color: #f1f5f9; color: #475569; }}
        .effort-medium {{ background-color: #f1f5f9; color: #475569; }}
        .effort-low {{ background-color: #ecfdf5; color: #059669; }}
        
        .category-tag {{
            background-color: #f1f5f9;
            color: #475569;
            padding: 2px 6px;
            border-radius: 4px;
            font-size: 0.8rem;
        }}
        
        .small-text {{
            font-size: 0.85rem;
            line-height: 1.4;
        }}
        
        .brief-card {{
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 20px;
        }}
        
        .brief-card h4 {{
            margin-top: 0;
            margin-bottom: 15px;
            font-family: 'Outfit', sans-serif;
            font-size: 1.15rem;
            color: #1e293b;
        }}
        
        .brief-section {{
            margin-bottom: 10px;
            font-size: 0.9rem;
            line-height: 1.4;
        }}
        
        .brief-label {{
            font-weight: 600;
            color: #475569;
            display: block;
            margin-bottom: 2px;
        }}
        
        .brief-val {{
            color: #334155;
        }}
        
        /* Print Styles */
        @media print {{
            body {{
                background-color: white;
                color: black;
                padding: 0;
            }}
            .section-card {{
                box-shadow: none;
                border: none;
                page-break-inside: avoid;
            }}
            header {{
                background: white;
                color: black;
                border-bottom: 3px solid #00b4d8;
                box-shadow: none;
                padding: 20px 0;
            }}
            .score-circle {{
                border-color: #00b4d8;
            }}
            .score-num {{
                color: #00b4d8;
            }}
            .brief-card {{
                page-break-inside: avoid;
            }}
            th {{
                background-color: #f1f5f9 !important;
                -webkit-print-color-adjust: exact;
                print-color-adjust: exact;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div class="header-info">
                <h1>Shopify CRO Audit Report</h1>
                <p><strong>Target Store:</strong> {target_domain} | <strong>Generated:</strong> {date_str}</p>
            </div>
            <div class="score-circle">
                <span class="score-num">{cro_score}</span>
                <span class="score-lbl">Score</span>
            </div>
        </header>
        
        <div class="section-card">
            <h2>📋 Executive Summary</h2>
            <p style="line-height: 1.6; font-size: 1.05rem;">{ai_summary}</p>
        </div>
        
        <div class="two-col">
            <div class="section-card" style="grid-column: span 2;">
                <h2>📊 Category Performance Breakdown</h2>
                <table>
                    <thead>
                        <tr>
                            <th style="width: 25%;">Category</th>
                            <th style="width: 35%;">Strength</th>
                            <th style="width: 15%;">Score</th>
                            <th style="width: 25%;">Status</th>
                        </tr>
                    </thead>
                    <tbody>
                        {cat_rows}
                    </tbody>
                </table>
            </div>
        </div>
        
        <div class="section-card">
            <h2>🚀 Prioritized Optimization Opportunities</h2>
            <p style="margin-bottom: 20px;">The opportunities below are prioritized based on estimated conversion lift vs implementation complexity.</p>
            <table>
                <thead>
                    <tr>
                        <th style="width: 3%; text-align:center;">#</th>
                        <th style="width: 8%;">Priority</th>
                        <th style="width: 12%;">Category</th>
                        <th style="width: 20%;">Issue Found</th>
                        <th style="width: 23%;">Scraped Site Evidence</th>
                        <th style="width: 23%;">Recommended Action</th>
                        <th style="width: 5%;">Impact</th>
                        <th style="width: 6%;">Effort</th>
                    </tr>
                </thead>
                <tbody>
                    {opps_rows}
                </tbody>
            </table>
        </div>
        
        <div class="section-card">
            <h2>🧪 Top A/B Experiment & Testing Briefs</h2>
            <p style="margin-bottom: 20px;">We recommend validating the high-priority recommendations through controlled experiments before coding permanent templates.</p>
            {brief_cards}
        </div>
        
        {competitor_html}
        
        <div class="section-card" style="background-color: #fafbfc; border: 1px dashed #cbd5e1;">
            <h3 style="margin-top: 0; font-family: 'Outfit', sans-serif;">🛡️ Auditing Parameters & Disclaimers</h3>
            <p class="small-text" style="color: #64748b; margin-bottom: 0;">
                This audit is generated programmatically by Helium CRO Engine using a combination of catalog metadata, rendered DOM structures, and generative intelligence. 
                Scores are comparative metrics based on established conversion optimization rules. Estimated load times represent server response metrics rather than absolute Lighthouse values.
            </p>
        </div>
    </div>
</body>
</html>
"""
    return html_content
