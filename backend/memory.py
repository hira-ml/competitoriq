import json
import os
from datetime import datetime
from pathlib import Path

MEMORY_DIR = Path("agent_memory")
MEMORY_DIR.mkdir(exist_ok=True)


def _safe_filename(url: str) -> str:
    """Turn a URL into a safe filename"""
    return (
        url.replace("https://", "")
        .replace("http://", "")
        .replace("/", "_")
        .replace(".", "_")[:80]
    )


def save_report(url: str, report: dict) -> str:
    """Save an agent report to disk with timestamp"""
    filename = _safe_filename(url)
    filepath = MEMORY_DIR / f"{filename}.json"

    # Load existing history
    history = []
    if filepath.exists():
        with open(filepath, "r") as f:
            existing = json.load(f)
            history = existing.get("history", [])

    # Add new entry
    entry = {
        "timestamp": datetime.now().isoformat(),
        "report": report,
    }
    history.append(entry)

    # Save
    data = {"url": url, "total_runs": len(history), "history": history}
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)

    print(f"  💾 Report saved to memory: {filepath}")
    return str(filepath)


def load_last_report(url: str) -> dict | None:
    """Load the most recent report for a URL"""
    filename = _safe_filename(url)
    filepath = MEMORY_DIR / f"{filename}.json"

    if not filepath.exists():
        return None

    with open(filepath, "r") as f:
        data = json.load(f)

    history = data.get("history", [])
    if not history:
        return None

    return history[-1]["report"]


def detect_changes(old_report: dict, new_report: dict) -> dict:
    """
    Compare two reports and find what changed.
    This is the change detection engine.
    """
    changes = {
        "has_changes": False,
        "changes_found": [],
        "new_features": [],
        "removed_features": [],
        "threat_score_change": 0,
        "pricing_changed": False,
        "tone_changed": False,
    }

    old_a = old_report.get("analysis", {})
    new_a = new_report.get("analysis", {})

    if not old_a or not new_a:
        return changes

    # Threat score change
    old_score = old_a.get("threat_score", 0)
    new_score = new_a.get("threat_score", 0)
    score_diff = new_score - old_score
    changes["threat_score_change"] = score_diff
    if abs(score_diff) >= 5:
        direction = "increased" if score_diff > 0 else "decreased"
        changes["changes_found"].append(
            f"Threat score {direction} by {abs(score_diff)} points ({old_score} → {new_score})"
        )
        changes["has_changes"] = True

    # Feature changes
    old_features = set(old_a.get("core_features", []))
    new_features = set(new_a.get("core_features", []))
    added = new_features - old_features
    removed = old_features - new_features

    if added:
        changes["new_features"] = list(added)
        changes["changes_found"].append(
            f"New features detected: {', '.join(list(added)[:3])}"
        )
        changes["has_changes"] = True

    if removed:
        changes["removed_features"] = list(removed)
        changes["changes_found"].append(
            f"Features no longer prominent: {', '.join(list(removed)[:3])}"
        )
        changes["has_changes"] = True

    # Pricing model change
    old_pricing = old_a.get("pricing_model", "")
    new_pricing = new_a.get("pricing_model", "")
    if old_pricing and new_pricing and old_pricing != new_pricing:
        changes["pricing_changed"] = True
        changes["changes_found"].append(
            f"Pricing model changed: {old_pricing} → {new_pricing}"
        )
        changes["has_changes"] = True

    # Messaging tone change
    old_tone = old_a.get("messaging_tone", "")
    new_tone = new_a.get("messaging_tone", "")
    if old_tone and new_tone and old_tone != new_tone:
        changes["tone_changed"] = True
        changes["changes_found"].append(
            f"Messaging tone shifted: {old_tone} → {new_tone}"
        )
        changes["has_changes"] = True

    # Threat level change
    old_level = old_a.get("overall_threat_level", "")
    new_level = new_a.get("overall_threat_level", "")
    if old_level and new_level and old_level != new_level:
        changes["changes_found"].append(
            f"Threat level changed: {old_level} → {new_level}"
        )
        changes["has_changes"] = True

    return changes


def list_tracked_competitors() -> list:
    """Return all competitors being tracked"""
    results = []
    for filepath in MEMORY_DIR.glob("*.json"):
        with open(filepath, "r") as f:
            data = json.load(f)
        history = data.get("history", [])
        if history:
            last = history[-1]
            results.append(
                {
                    "url": data.get("url"),
                    "total_runs": data.get("total_runs"),
                    "last_checked": last.get("timestamp"),
                    "competitor_name": last["report"]
                    .get("analysis", {})
                    .get("competitor_name", "Unknown"),
                    "threat_score": last["report"]
                    .get("analysis", {})
                    .get("threat_score", 0),
                    "threat_level": last["report"]
                    .get("analysis", {})
                    .get("overall_threat_level", "Unknown"),
                }
            )
    return results
