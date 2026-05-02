def score_confidence(scraped_data: dict, analysis: dict) -> dict:
    """
    Score how confident we are in this analysis.
    Based on how much data we actually found.
    """
    score = 0
    reasons = []
    warnings = []

    hp = scraped_data.get("homepage", {})

    # Data richness checks
    if hp.get("title"):
        score += 10
    else:
        warnings.append("No page title found")

    if hp.get("meta_description"):
        score += 10
    else:
        warnings.append("No meta description — site may be JS-heavy")

    if len(hp.get("h2s", [])) >= 3:
        score += 15
        reasons.append("Good heading structure found")
    else:
        warnings.append("Few headings found — limited content extracted")

    if len(hp.get("paragraphs", [])) >= 5:
        score += 15
        reasons.append("Rich body content extracted")
    else:
        warnings.append("Little body text — site may use JavaScript rendering")

    if hp.get("ctas"):
        score += 10
        reasons.append("CTAs detected — messaging analyzed")

    if scraped_data.get("subpages"):
        score += 20
        reasons.append(f"Sub-pages scraped: {list(scraped_data['subpages'].keys())}")
    else:
        warnings.append("Only homepage scraped — pricing/features pages not found")

    if hp.get("social_links"):
        score += 5
        reasons.append("Social media presence confirmed")

    if analysis.get("threat_score", 0) > 0:
        score += 10
        reasons.append("AI analysis completed successfully")

    if analysis.get("battle_card", {}).get("your_killer_argument"):
        score += 5
        reasons.append("Battle card generated")

    # Cap at 100
    score = min(score, 100)

    if score >= 80:
        level = "High"
    elif score >= 55:
        level = "Medium"
    else:
        level = "Low"

    return {
        "confidence_score": score,
        "confidence_level": level,
        "reasons": reasons,
        "warnings": warnings,
    }
