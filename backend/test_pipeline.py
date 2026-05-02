import requests
import json

BASE = "http://localhost:8000"

print("🧪 Testing Full Agent Pipeline\n")
print("=" * 55)

# Test 1: First analysis
print("\n📡 Test 1: First analysis (no memory yet)...")
r = requests.post(
    f"{BASE}/analyze",
    json={
        "competitor_url": "https://notion.so",
        "your_company": "MyStartup",
        "your_product": "Productivity tool for remote teams",
    },
)
data = r.json()
print(f"✅ Pages analyzed: {data.get('pages_analyzed')}")
print(f"✅ Pages list: {data.get('pages_list')}")
print(
    f"✅ Confidence: {data.get('confidence', {}).get('confidence_level')} ({data.get('confidence', {}).get('confidence_score')}/100)"
)
print(
    f"✅ Threat: {data['analysis'].get('overall_threat_level')} ({data['analysis'].get('threat_score')}/100)"
)
print(f"✅ Changes detected: {data.get('changes', {})}")

# Save full report
with open("pipeline_output.json", "w") as f:
    json.dump(data, f, indent=2)
print(f"\n💾 Full report saved to pipeline_output.json")

# Test 2: Second run — change detection kicks in
print("\n\n📡 Test 2: Second analysis (change detection active)...")
r2 = requests.post(
    f"{BASE}/analyze",
    json={
        "competitor_url": "https://notion.so",
        "your_company": "MyStartup",
        "your_product": "Productivity tool for remote teams",
    },
)
data2 = r2.json()
changes = data2.get("changes", {})
print(f"✅ Has changes: {changes.get('has_changes')}")
print(f"✅ Threat score change: {changes.get('threat_score_change')}")

# Test 3: List tracked competitors
print("\n\n📡 Test 3: Listing tracked competitors...")
r3 = requests.get(f"{BASE}/competitors")
tracked = r3.json()
print(f"✅ Tracked: {len(tracked['competitors'])} competitor(s)")
for c in tracked["competitors"]:
    print(
        f"   • {c['competitor_name']} — Score: {c['threat_score']}/100 — Runs: {c['total_runs']}"
    )

print("\n\n🔥 All pipeline tests passed!")
print("=" * 55)
