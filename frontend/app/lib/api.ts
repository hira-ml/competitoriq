import axios from "axios";

export const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface AnalyzeRequest {
  competitor_url: string;
  your_company: string;
  your_product: string;
}

export interface BattleCard {
  use_us_when: string;
  they_win_when: string;
  your_killer_argument: string;
  avoid_comparing: string;
}

export interface Analysis {
  competitor_name: string;
  tagline: string;
  one_liner: string;
  target_audience: string;
  company_size_guess: string;
  core_features: string[];
  unique_strengths: string[];
  critical_weaknesses: string[];
  pricing_model: string;
  pricing_insight: string;
  free_tier: boolean;
  messaging_tone: string;
  primary_emotion: string;
  top_seo_keywords: string[];
  social_presence: string;
  opportunities_for_you: string[];
  threats_to_watch: string[];
  battle_card: BattleCard;
  overall_threat_level: string;
  threat_score: number;
  executive_summary: string;
  recommended_actions: string[];
}

export interface Confidence {
  confidence_score: number;
  confidence_level: string;
  reasons: string[];
  warnings: string[];
}

export interface Changes {
  has_changes: boolean;
  changes_found: string[];
  threat_score_change: number;
}

export interface ReportData {
  success: boolean;
  competitor_url: string;
  generated_at: string;
  pages_analyzed: number;
  pages_list: string[];
  scraped_meta: {
    title: string;
    social_links: Record<string, string>;
    emails_found: string[];
    ctas_found: string[];
  };
  analysis: Analysis;
  confidence: Confidence;
  changes: Changes | null;
}

export interface TrackedCompetitor {
  url: string;
  total_runs: number;
  last_checked: string;
  competitor_name: string;
  threat_score: number;
  threat_level: string;
}

export const analyzeCompetitor = async (req: AnalyzeRequest): Promise<ReportData> => {
  const res = await axios.post(`${API_BASE}/analyze`, req);
  return res.data;
};

export const getTrackedCompetitors = async (): Promise<TrackedCompetitor[]> => {
  const res = await axios.get(`${API_BASE}/competitors`);
  return res.data.competitors;
};

export const downloadPDF = async (report: ReportData): Promise<void> => {
  const response = await fetch(`${API_BASE}/generate-pdf`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(report),
  });

  if (!response.ok) throw new Error("PDF generation failed");

  const blob = await response.blob();
  const url  = URL.createObjectURL(blob);
  const a    = document.createElement("a");
  const name = report.analysis.competitor_name.toLowerCase().replace(/\s+/g, "_");
  a.href     = url;
  a.download = `${name}_intel_report.pdf`;
  a.click();
  URL.revokeObjectURL(url);
};