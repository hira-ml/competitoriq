"use client";
import { ReportData } from "../lib/api";

interface Props {
  reports: ReportData[];
  onRemove: (index: number) => void;
}

const threatColor = (s: number) =>
  s >= 80 ? "#ef4444" : s >= 60 ? "#f97316" : s >= 40 ? "#eab308" : "#22c55e";

export default function CompareView({ reports, onRemove }: Props) {
  if (reports.length < 2) return null;

  const maxScore = Math.max(...reports.map(r => r.analysis.threat_score));

  return (
    <div className="animate-fade-up" style={{
      background: "#1e293b", borderRadius: 20,
      border: "1px solid #334155", padding: 24, marginBottom: 20,
    }}>
      <div style={{ display: "flex", alignItems: "center",
                    justifyContent: "space-between", marginBottom: 20 }}>
        <div>
          <h3 style={{ color: "#fff", fontSize: 16, fontWeight: 600, margin: 0 }}>
            Competitor comparison
          </h3>
          <p style={{ color: "#64748b", fontSize: 12, margin: "3px 0 0" }}>
            {reports.length} competitors side by side
          </p>
        </div>
        <span style={{
          padding: "4px 10px", borderRadius: 20,
          background: "rgba(99,102,241,0.1)", border: "1px solid rgba(99,102,241,0.2)",
          fontSize: 11, color: "#818cf8", fontWeight: 600,
        }}>LIVE</span>
      </div>

      {/* Threat score bars */}
      <div style={{ display: "flex", flexDirection: "column", gap: 12, marginBottom: 20 }}>
        {reports.map((r, i) => {
          const score = r.analysis.threat_score;
          const col   = threatColor(score);
          return (
            <div key={i}>
              <div style={{ display: "flex", justifyContent: "space-between",
                            alignItems: "center", marginBottom: 5 }}>
                <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                  <span style={{ fontSize: 13, fontWeight: 600, color: "#fff" }}>
                    {r.analysis.competitor_name}
                  </span>
                  {score === maxScore && (
                    <span style={{
                      fontSize: 10, padding: "2px 6px", borderRadius: 4,
                      background: "rgba(239,68,68,0.12)", color: "#f87171",
                      border: "1px solid rgba(239,68,68,0.2)", fontWeight: 600,
                    }}>HIGHEST THREAT</span>
                  )}
                </div>
                <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                  <span style={{ fontSize: 13, fontWeight: 700, color: col }}>
                    {score}/100
                  </span>
                  <button
                    onClick={() => onRemove(i)}
                    style={{ background: "none", border: "none",
                             color: "#475569", cursor: "pointer", fontSize: 14 }}
                  >✕</button>
                </div>
              </div>
              <div style={{ height: 8, background: "#0f172a",
                            borderRadius: 4, overflow: "hidden" }}>
                <div style={{
                  height: "100%", borderRadius: 4, background: col,
                  width: `${score}%`,
                  transition: "width 1s ease",
                }} />
              </div>
            </div>
          );
        })}
      </div>

      {/* Side by side grid */}
      <div style={{
        display: "grid",
        gridTemplateColumns: `repeat(${reports.length}, 1fr)`,
        gap: 12,
      }}>
        {reports.map((r, i) => (
          <div key={i} style={{
            background: "#0f172a", borderRadius: 12,
            border: "1px solid #1e293b", padding: 14,
          }}>
            <p style={{ fontSize: 12, fontWeight: 700, color: "#fff",
                        margin: "0 0 10px" }}>
              {r.analysis.competitor_name}
            </p>

            <p style={{ fontSize: 10, color: "#64748b", margin: "0 0 4px",
                        fontWeight: 600, textTransform: "uppercase",
                        letterSpacing: "0.06em" }}>
              Top weakness
            </p>
            <p style={{ fontSize: 12, color: "#f87171", margin: "0 0 10px",
                        lineHeight: 1.5 }}>
              {r.analysis.critical_weaknesses[0]}
            </p>

            <p style={{ fontSize: 10, color: "#64748b", margin: "0 0 4px",
                        fontWeight: 600, textTransform: "uppercase",
                        letterSpacing: "0.06em" }}>
              Your opportunity
            </p>
            <p style={{ fontSize: 12, color: "#4ade80", margin: "0 0 10px",
                        lineHeight: 1.5 }}>
              {r.analysis.opportunities_for_you[0]}
            </p>

            <p style={{ fontSize: 10, color: "#64748b", margin: "0 0 4px",
                        fontWeight: 600, textTransform: "uppercase",
                        letterSpacing: "0.06em" }}>
              Pricing
            </p>
            <p style={{ fontSize: 12, color: "#fbbf24", margin: 0 }}>
              {r.analysis.pricing_model}
            </p>
          </div>
        ))}
      </div>
    </div>
  );
}