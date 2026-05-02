import requests
import json

print("🧪 Testing Competitor Intelligence Agent...\n")

payload = {
    "competitor_url": "https://notion.so",
    "your_company": "MyStartup",
    "your_product": "A productivity tool for remote teams",
}

print(f"📡 Analyzing: {payload['competitor_url']}")
print("⏳ This takes 20-40 seconds...\n")

response = requests.post("http://localhost:8000/analyze", json=payload)

if response.status_code == 200:
    data = response.json()
    analysis = data["analysis"]

    print("=" * 60)
    print(f"✅ SUCCESS!")
    print(f"🏢 Competitor: {analysis.get('competitor_name')}")
    print(f"💬 Tagline: {analysis.get('tagline')}")
    print(f"🎯 Target: {analysis.get('target_audience')}")
    print(f"⚠️  Threat Level: {analysis.get('overall_threat_level')}")
    print(f"📊 Threat Score: {analysis.get('threat_score')}/100")
    print(f"\n📋 Executive Summary:")
    print(f"{analysis.get('executive_summary')}")
    print(f"\n💪 Their Strengths:")
    for s in analysis.get("unique_strengths", []):
        print(f"  • {s}")
    print(f"\n🔓 Their Weaknesses:")
    for w in analysis.get("critical_weaknesses", []):
        print(f"  • {w}")
    print(f"\n🚀 Your Opportunities:")
    for o in analysis.get("opportunities_for_you", []):
        print(f"  • {o}")
    print(f"\n⚔️  Battle Card:")
    bc = analysis.get("battle_card", {})
    print(f"  Use us when: {bc.get('use_us_when')}")
    print(f"  Killer argument: {bc.get('your_killer_argument')}")
    print("=" * 60)

    # Save full output to file
    with open("test_output.json", "w") as f:
        json.dump(data, f, indent=2)
    print(f"\n💾 Full report saved to test_output.json")

else:
    print(f"❌ Error {response.status_code}: {response.text}")
