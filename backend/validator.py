def validate_analysis(analysis: dict, scraped_context: str) -> dict:
    """
    Cross-check AI output against scraped content.
    Flags hallucinated features and unreliable scores.
    """
    issues = []
    warnings = []
    score = 100  # starts perfect, deducted for issues

    context_lower = scraped_context.lower()

    # Check each claimed feature exists in scraped content
    verified_features = []
    unverified_features = []

    for feature in analysis.get("core_features", []):
        # Extract key words from feature claim
        key_words = [
            w
            for w in feature.lower().split()
            if len(w) > 4
            and w
            not in {
                "their",
                "with",
                "that",
                "this",
                "have",
                "from",
                "for",
                "and",
                "the",
                "are",
                "you",
                "your",
            }
        ]

        # Check if at least 1 key word appears in scraped content
        found = any(kw in context_lower for kw in key_words)
        if found:
            verified_features.append(feature)
        else:
            unverified_features.append(feature)
            score -= 8

    if unverified_features:
        issues.append(
            f"Unverified features (not found in scraped content): "
            f"{', '.join(unverified_features[:3])}"
        )

    # Check threat score is within formula range
    threat_score = analysis.get("threat_score", 0)
    breakdown = analysis.get("threat_score_breakdown", {})
    calculated = breakdown.get("total", threat_score)

    if abs(threat_score - calculated) > 15:
        warnings.append(
            f"Threat score ({threat_score}) differs from breakdown "
            f"({calculated}) — using breakdown total"
        )
        analysis["threat_score"] = calculated
        score -= 5

    # Check for suspiciously confident pricing claims
    pricing = analysis.get("pricing_insight", "")
    pricing_evidence = analysis.get("pricing_evidence", "")
    if (
        "$" in pricing or "free" in pricing.lower()
    ) and pricing_evidence == "no pricing info found":
        warnings.append("Pricing claim not supported by evidence — marked as uncertain")
        analysis["pricing_insight"] = "Unclear — no pricing data found on scraped pages"
        score -= 5

    # Check executive summary length (too short = lazy)
    summary = analysis.get("executive_summary", "")
    if len(summary.split()) < 30:
        warnings.append("Executive summary too brief — may lack depth")
        score -= 5

    # Check opportunities are specific
    opps = analysis.get("opportunities_for_you", [])
    generic_phrases = ["improve", "better", "focus on", "consider", "could"]
    vague_opps = [o for o in opps if all(p in o.lower() for p in generic_phrases[:2])]
    if len(vague_opps) > 1:
        warnings.append("Some opportunities are generic — specificity may be low")
        score -= 5

    # Final reliability rating
    if score >= 85:
        reliability = "High"
    elif score >= 65:
        reliability = "Medium"
    else:
        reliability = "Low — treat with caution"

    return {
        "reliability_score": max(score, 0),
        "reliability_level": reliability,
        "verified_features": verified_features,
        "unverified_features": unverified_features,
        "issues": issues,
        "warnings": warnings,
        "features_verified": len(verified_features),
        "features_total": len(analysis.get("core_features", [])),
    }
