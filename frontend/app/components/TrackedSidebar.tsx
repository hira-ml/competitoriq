"use client";
import { useEffect, useState } from "react";
import { getTrackedCompetitors, TrackedCompetitor } from "../lib/api";

interface Props {
  onSelect: (url: string) => void;
}

export default function TrackedSidebar({ onSelect }: Props) {
  const [competitors, setCompetitors] = useState<TrackedCompetitor[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getTrackedCompetitors()
      .then(setCompetitors)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const threatColor = (level: string) => {
    if (level === "Critical" || level === "High") return "#f87171";
    if (level === "Medium") return "#fbbf24";
    return "#4ade80";
  };

  if (loading) return null;
  if (competitors.length === 0) return null;

  return (
    <div style={{
      background: "#1e293b", borderRadius: 16, border: "1px solid #334155",
      padding: 20, marginBottom: 20
    }}>
      <p style={{
        fontSize: 11, fontWeight: 600, color: "#64748b",
        letterSpacing: "0.08em", textTransform: "uppercase", marginBottom: 14
      }}>
        Previously tracked
      </p>
      <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
        {competitors.map((c, i) => (
          <button
            key={i}
            onClick={() => onSelect(c.url)}
            style={{
              display: "flex", alignItems: "center", justifyContent: "space-between",
              background: "#0f172a", border: "1px solid #1e293b",
              borderRadius: 10, padding: "10px 14px",
              cursor: "pointer", transition: "border-color 0.2s", width: "100%",
              textAlign: "left"
            }}
            onMouseEnter={e => (e.currentTarget.style.borderColor = "#334155")}
            onMouseLeave={e => (e.currentTarget.style.borderColor = "#1e293b")}
          >
            <div>
              <p style={{ fontSize: 13, fontWeight: 600, color: "#fff", margin: 0 }}>
                {c.competitor_name}
              </p>
              <p style={{ fontSize: 11, color: "#64748b", margin: "2px 0 0" }}>
                {c.total_runs} scan{c.total_runs !== 1 ? "s" : ""} · {new Date(c.last_checked).toLocaleDateString()}
              </p>
            </div>
            <div style={{ textAlign: "right" }}>
              <p style={{ fontSize: 16, fontWeight: 700, color: threatColor(c.threat_level), margin: 0 }}>
                {c.threat_score}
              </p>
              <p style={{ fontSize: 10, color: threatColor(c.threat_level), margin: "2px 0 0" }}>
                {c.threat_level}
              </p>
            </div>
          </button>
        ))}
      </div>
    </div>
  );
}