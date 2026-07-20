# ⚡ Helium CRO Opportunity Engine

Helium CRO is a Conversional Rate Optimization (CRO) audit and benchmark tool designed specifically for Shopify ecommerce brands. It crawls catalog structures and layout details from target and competitor stores, runs a rigorous heuristic analysis via a Groq LLM (Llama-3.3), and yields a prioritized optimization backlog, visual charts, A/B testing briefs, and downloadable reports.

---

## 🚀 Key Features

* **Instant Audit & Shopify Diagnostics**: Input any Shopify URL and detect homepage announcement grids, search bar structures, PDP CTA visibility, express checkout setups, review widgets (Judge.me, Yotpo, Loox, Okendo), and trust badges.
* **Catalog Inventory Analysis**: Pulls and audits up to 25 items from public Shopify `/products.json` API feeds to analyze price ranges, average item costs, discount density, tag configurations, image-per-item averages, title lengths, and unformatted descriptions.
* **Competitor Benchmark Comparison**: Audit your store directly against a competitor. Generate pricing comparison charts, compare side-by-side layout signals, and extract strategic gaps and competitive advantages.
* **Impact vs. Effort Quadrant Matrix**: View your opportunities mapped on a Plotly interactive scatter plot, helping ecommerce managers prioritize "Quick Wins" (High Impact, Low Effort).
* **Detailed A/B Experiment Briefs**: Generates A/B testing briefs containing clear hypotheses, control vs. variant setups, and target primary/secondary success metrics for the top 3 recommendations.
* **Downloadable Reports**: Export findings instantly as clean Markdown (perfect for Notion, Jira, or Slack) or styled HTML. The HTML version is fully printable and renders as a formatted PDF in the browser.
* **Fail-Safe Synthetic Demo Selector**: Incorporates a built-in synthetic Shopify generator. If a brand blocks scraping (via Cloudflare/WAF) or does not have active public APIs, the engine generates realistic catalog details for popular brands (e.g. Gymshark, Kylie Cosmetics, Death Wish Coffee) so the tool remains testable under any condition.

---

## 🛠️ Project Directory Structure

```
helium-cro/
│
├── app.py              # Main Streamlit UI, styling definitions, and layout orchestration
├── scraper.py          # Shopify API fetchers, homepage/PDP HTML parser, and synthetic generator
├── analyzer.py         # LLM integration using Langchain Groq (handling API connection and parsing)
├── prompts.py          # System prompts, JSON format instructions, and templates
├── report.py           # Report generators (Markdown string builder and HTML print-ready report CSS)
├── utils.py            # Visual charts generator using Plotly (matrices, scores, pricing comparison)
├── requirements.txt    # Python library requirements
└── README.md           # Documentation and setup instructions
```

---

## 📦 Setup & Installation Instructions

### 1. Prerequisite
Ensure you have **Python 3.8+** installed. You will also need a **Groq API Key**. (A default key is pre-configured in the UI for instant testing).

### 2. Install Dependencies
Open your terminal, navigate to the `helium-cro/` directory, and install requirements:

```bash
pip install -r requirements.txt
```

### 3. Run the App
Launch the Streamlit dashboard:

```bash
streamlit run app.py
```

Streamlit will compile and open the web dashboard in your default browser at `http://localhost:8501`.

---

## 🧪 Technical Strategy

### Scraping Engine (`scraper.py`)
Shopify stores are standardized, which allows this tool to fetch raw data two ways:
1. **HTML Parsing**: Scans homepage and PDP (product detail page) HTML structures using `BeautifulSoup` to trace tags, widget endpoints, and elements.
2. **API Data Extraction**: Pulls public endpoints `/products.json` and `/collections.json` which bypass standard browser layout discrepancies and fetch raw, clean merchant catalogs directly.

### Generative AI Audit (`analyzer.py`)
The tool interfaces with Groq's high-speed inference endpoints using Llama-3.3-70B. To guarantee structured rendering:
- The system instructions dictate strict formatting constraints and request a custom JSON output schema.
- Custom regex decoders in `analyzer.py` extract and clean JSON structures, handling markdown backtick blocks and trailing commas gracefully if they occur.
