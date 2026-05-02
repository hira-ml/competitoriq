import os
import json
import re
from groq import Groq
from dotenv import load_dotenv
from scraper import scrape_competitor
from crawler import smart_crawl, build_deep_context
from memory import save_report, load_last_report, detect_changes
from retry import with_retry, safe_execute
from confidence import score_confidence
from datetime import datetime

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def analyze_with_ai(context: str, your_company: str, your_product: str) -> dict:
    """Core AI analysis with strict evidence-based requirements"""

    prompt = f"""
You are an elite competitive intelligence analyst. You ONLY report what you can 
DIRECTLY VERIFY from the website data provided. 

STRICT RULES — FOLLOW EXACTLY:
1. NEVER invent features not mentioned in the data
2. NEVER guess pricing unless you see actual numbers or clear signals
3. If you are uncertain about something, say "unclear from available data"
4. Every feature listed MUST appear somewhere in the scraped content
5. Threat score MUST follow the formula below — not your intuition

YOUR CLIENT:
Company: {your_company}
Product: {your_product}

COMPETITOR WEBSITE DATA (VERIFIED SCRAPED CONTENT):
{context}

THREAT SCORE FORMULA — use this exactly:
- Start at 0
- Market presence strong (big brand, many features mentioned): +20
- Pricing is competitive or has free tier: +15  
- Strong SEO / content marketing evidence: +10
- Direct feature overlap with {your_product}: +20
- Active product development (changelog/blog evidence): +10
- Enterprise features mentioned: +10
- Weak spots found (poor UX, limited features, complaints): -15
- Niche/limited market: -10
- Max score: 100

CONFIDENCE RULES for features:
- Only list a feature if it is EXPLICITLY mentioned in the scraped headings or body text
- If a feature is implied but not stated, put it in "inferred_features" not "core_features"
- If pricing page was scraped and has no prices, say "pricing unclear — likely enterprise"

Respond ONLY with valid JSON. No markdown. No backticks. No explanation.

{{
  "competitor_name": "exact name from page title or h1",
  "tagline": "exact tagline from the page — do not paraphrase",
  "one_liner": "one sentence summary based only on their own words",
  "target_audience": "who they target — only from evidence in text",
  "company_size_guess": "startup/small/mid-size/enterprise — based on clues like team size, funding mentions, customer logos",
  "founded_guess": "year if mentioned, else Unknown",

  "core_features": [
    "feature 1 — MUST be explicitly mentioned in scraped content",
    "feature 2 — MUST be explicitly mentioned in scraped content",
    "feature 3 — MUST be explicitly mentioned in scraped content"
  ],
  "inferred_features": [
    "feature implied but not explicitly stated"
  ],

  "unique_strengths": [
    "strength backed by specific evidence from the page",
    "strength backed by specific evidence from the page"
  ],
  "critical_weaknesses": [
    "gap or weakness — based on what is MISSING from their content or what they don't mention",
    "gap or weakness"
  ],

  "pricing_model": "freemium/subscription/one-time/enterprise/unknown — only from evidence",
  "pricing_insight": "specific insight — if prices found state them, if not say what signals exist",
  "pricing_evidence": "exact text or signal that revealed pricing info, or 'no pricing info found'",
  "free_tier": true,

  "messaging_tone": "professional/casual/technical/aggressive — based on actual word choices seen",
  "primary_emotion": "trust/excitement/urgency/fear — based on their actual CTAs and headlines",

  "top_seo_keywords": [
    "keyword found in their headings or meta tags",
    "keyword found in their headings or meta tags",
    "keyword found in their headings or meta tags"
  ],

  "social_presence": "strong/moderate/weak — based on social links found",
  "social_platforms": ["list of platforms actually found"],

  "opportunities_for_you": [
    "specific gap in their offering that {your_product} can fill",
    "specific audience segment they are not serving based on their content",
    "specific feature or angle completely absent from their messaging"
  ],

  "threats_to_watch": [
    "specific threat based on their strengths",
    "specific threat based on their growth signals"
  ],

  "battle_card": {{
    "use_us_when": "specific scenario based on their actual weaknesses",
    "they_win_when": "specific scenario based on their actual strengths",
    "your_killer_argument": "the most powerful thing to say — based on a real gap you found",
    "avoid_comparing": "area where they are clearly stronger — be honest"
  }},

  "threat_score": 0,
  "threat_score_breakdown": {{
    "market_presence": 0,
    "pricing_competitiveness": 0,
    "seo_strength": 0,
    "feature_overlap": 0,
    "product_development": 0,
    "enterprise_features": 0,
    "weaknesses_discount": 0,
    "total": 0
  }},
  "overall_threat_level": "Low/Medium/High/Critical",

  "data_quality": "high/medium/low — how much content was actually scraped",
  "scrape_limitations": "any limitations in the data — e.g. JS-heavy site, login required",

  "executive_summary": "4-5 sentences. Only facts from the scraped data. No fluff.",

  "recommended_actions": [
    "this week: specific action based on a real finding",
    "this month: specific action based on a real finding",
    "next quarter: strategic move based on a real finding"
  ]
}}
"""

    def call_ai():
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a strict competitive intelligence analyst. "
                        "You NEVER hallucinate. You ONLY report what exists in the data. "
                        "If data is missing you say so honestly. "
                        "You always follow the threat score formula exactly."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.1,  # Very low — less creative = less hallucination
            max_tokens=3000,
        )
        raw = response.choices[0].message.content.strip()
        raw = re.sub(r"```json|```", "", raw).strip()
        return json.loads(raw)

    try:
        analysis = with_retry(
            call_ai, max_attempts=3, delay_seconds=2.0, label="AI Analysis"
        )
        return {"success": True, "analysis": analysis}
    except Exception as e:
        return {"success": False, "error": str(e)}


def run_agent(competitor_url: str, your_company: str, your_product: str) -> dict:
    """
    Full agentic pipeline:
    1. Check memory for previous reports
    2. Smart multi-page crawl
    3. AI analysis with retry
    4. Validation of AI output
    5. Confidence scoring
    6. Change detection vs last report
    7. Save to memory
    """

    print(f"\n🚀 Agent starting for: {competitor_url}")
    print(f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 55)

    # Step 1: Check memory
    print("\n🧠 Step 1: Checking agent memory...")
    previous_report = safe_execute(
        lambda: load_last_report(competitor_url), fallback=None, label="Memory load"
    )
    if previous_report:
        print(f"  📂 Found previous report — change detection will run")
    else:
        print(f"  📂 No previous report — this is first analysis")

    # Step 2: Scrape homepage
    print("\n📡 Step 2: Scraping homepage...")
    scraped = safe_execute(
        lambda: scrape_competitor(competitor_url),
        fallback={"homepage": {"success": False, "error": "Scraping failed"}},
        label="Homepage scrape",
    )

    hp = scraped.get("homepage", {})
    if not hp.get("success"):
        return {
            "success": False,
            "error": hp.get("error", "Failed to scrape website"),
            "competitor_url": competitor_url,
        }

    print(f"   Title: {hp.get('title', 'No title')}")
    print(f"   CTAs found: {hp.get('ctas', [])[:3]}")

    # Step 3: Deep crawl
    print("\n🕷️  Step 3: Deep crawling site...")
    crawled_pages = safe_execute(
        lambda: smart_crawl(competitor_url, max_pages=4),
        fallback={},
        label="Deep crawl",
    )
    pages_found = list(crawled_pages.keys())
    print(f"   Extra pages scraped: {pages_found}")

    # Step 4: Build rich context
    print("\n🔧 Step 4: Building AI context...")
    context = build_deep_context(hp, crawled_pages)
    print(f"   Context: {len(context)} characters from {1 + len(crawled_pages)} pages")

    # Step 5: AI analysis with retry
    print("\n🧠 Step 5: AI analyzing competitor...")
    result = analyze_with_ai(context, your_company, your_product)

    if not result["success"]:
        return {
            "success": False,
            "error": result.get("error", "AI analysis failed"),
            "competitor_url": competitor_url,
        }

    analysis = result["analysis"]
    print(f"   Competitor: {analysis.get('competitor_name')}")
    print(
        f"   Threat: {analysis.get('overall_threat_level')} ({analysis.get('threat_score')}/100)"
    )

    # Step 5b: Validate AI output
    print("\n🔎 Step 5b: Validating AI output...")
    from validator import validate_analysis

    validation = validate_analysis(analysis, context)
    print(
        f"   Reliability: {validation['reliability_level']} ({validation['reliability_score']}/100)"
    )
    print(
        f"   Features verified: {validation['features_verified']}/{validation['features_total']}"
    )
    if validation["issues"]:
        for issue in validation["issues"]:
            print(f"    {issue}")
    if validation["warnings"]:
        for warning in validation["warnings"]:
            print(f"   {warning}")

    # Step 6: Confidence scoring
    print("\n Step 6: Scoring confidence...")
    confidence = score_confidence(scraped, analysis)
    print(
        f"   Confidence: {confidence['confidence_level']} ({confidence['confidence_score']}/100)"
    )
    if confidence["warnings"]:
        for w in confidence["warnings"]:
            print(f"  ⚠️  {w}")

    # Step 7: Build final report
    final_report = {
        "success": True,
        "competitor_url": competitor_url,
        "generated_at": datetime.now().isoformat(),
        "pages_analyzed": 1 + len(crawled_pages),
        "pages_list": ["homepage"] + pages_found,
        "scraped_meta": {
            "title": hp.get("title"),
            "social_links": hp.get("social_links", {}),
            "emails_found": hp.get("emails", []),
            "ctas_found": hp.get("ctas", []),
        },
        "analysis": analysis,
        "confidence": confidence,
        "validation": validation,  # ← ADDED validation field
        "changes": None,
    }

    # Step 8: Change detection
    if previous_report:
        print("\n🔍 Step 7: Detecting changes...")
        changes = detect_changes(previous_report, final_report)
        final_report["changes"] = changes
        if changes["has_changes"]:
            print(f"  🚨 Changes detected!")
            for c in changes["changes_found"]:
                print(f"     • {c}")
        else:
            print(f"   No significant changes detected")

    # Step 9: Save to memory
    print("\n💾 Step 8: Saving to agent memory...")
    save_report(competitor_url, final_report)

    print("\n Agent pipeline complete!")
    print("=" * 55)

    return final_report
