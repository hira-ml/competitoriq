import { ReportData } from "./api";

export function copyReportAsText(report: ReportData): string {
  const a = report.analysis;
  const lines = [
    `COMPETITOR INTELLIGENCE REPORT`,
    `Generated: ${new Date(report.generated_at).toLocaleString()}`,
    `${"=".repeat(50)}`,
    ``,
    `COMPETITOR: ${a.competitor_name}`,
    `Tagline: ${a.tagline}`,
    `Target: ${a.target_audience}`,
    `Pricing: ${a.pricing_model}`,
    `Threat Level: ${a.overall_threat_level} (${a.threat_score}/100)`,
    ``,
    `EXECUTIVE SUMMARY`,
    a.executive_summary,
    ``,
    `CORE FEATURES`,
    ...a.core_features.map(f => `  • ${f}`),
    ``,
    `CRITICAL WEAKNESSES`,
    ...a.critical_weaknesses.map(w => `  • ${w}`),
    ``,
    `YOUR OPPORTUNITIES`,
    ...a.opportunities_for_you.map(o => `  • ${o}`),
    ``,
    `BATTLE CARD`,
    `  Killer argument: ${a.battle_card.your_killer_argument}`,
    `  Use us when: ${a.battle_card.use_us_when}`,
    `  They win when: ${a.battle_card.they_win_when}`,
    `  Avoid comparing: ${a.battle_card.avoid_comparing}`,
    ``,
    `RECOMMENDED ACTIONS`,
    ...a.recommended_actions.map((r, i) => {
      const labels = ["This week", "This month", "Next quarter"];
      return `  [${labels[i] ?? `Action ${i+1}`}] ${r}`;
    }),
    ``,
    `Pages analyzed: ${report.pages_list.join(", ")}`,
    `Confidence: ${report.confidence.confidence_level} (${report.confidence.confidence_score}/100)`,
  ];
  return lines.join("\n");
}