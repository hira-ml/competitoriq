"use client";
import { useEffect, useState } from "react";
import { API_BASE } from "../lib/api";

interface Props { url: string; competitorName: string; }

export default function HistoryTimeline({ url, competitorName }: Props) {
  const [runs, setRuns]     = useState<any[]>([]);
  const [open, setOpen]     = useState(false);
  const [loading, setLoading] = useState(false);

  const fetch_history = async () => {
    setLoading(true);
    try {
      const r = await fetch(
        `${API_BASE}/competitors/last-report?url=${encodeURIComponent(url)}`
      );
      const data = await r.json();
      if (data?.analysis) setRuns([data]);
    } catch {}
    finally { setLoading(false); }
  };

  useEffect(() => { if (open) fetch_history(); }, [open]);

  const threatColor = (s: number) =>
    s >= 80 ? "#ef4444" : s >= 60 ? "#f97316" : s >= 40 ? "#eab308" : "#22c55e";

  return (
    <div style={{ marginTop: 12 }}>
      <button
        onClick={() => setOpen(!open)}
        style={{
          background: "none", border: "none",
          color: "#64748b", cursor: "pointer",
          fontSize: 12, padding: 0, display: "flex",
          alignItems: "center", gap: 6,
        }}
      >
        <span style={{ transform: open ? "rotate(90deg)" : "rotate(0deg)",
                       transition: "transform 0.2s", display: "inline-block" }}>▶</span>
        View scan history
      </button>

      {open && (
        <div className="animate-fade-up" style={{ marginTop: 10 }}>
          {loading ? (
            <p style={{ fontSize: 12, color: "#475569" }}>Loading...</p>
          ) : runs.length === 0 ? (
            <p style={{ fontSize: 12, color: "#475569" }}>No history yet</p>
          ) : (
            <div style={{ position: "relative", paddingLeft: 16 }}>
              <div style={{
                position: "absolute", left: 6, top: 0, bottom: 0,
                width: 1, background: "#1e293b",
              }} />
              {runs.map((run, i) => (
                <div key={i} style={{
                  position: "relative", paddingLeft: 16, marginBottom: 12,
                }}>
                  <div style={{
                    position: "absolute", left: -4, top: 4,
                    width: 8, height: 8, borderRadius: "50%",
                    background: threatColor(run.analysis?.threat_score || 0),
                    border: "2px solid #0a0a0f",
                  }} />
                  <p style={{ fontSize: 11, color: "#64748b", margin: "0 0 2px" }}>
                    {new Date(run.generated_at).toLocaleString()}
                  </p>
                  <p style={{ fontSize: 12, color: "#94a3b8", margin: 0 }}>
                    Score: <span style={{
                      color: threatColor(run.analysis?.threat_score || 0),
                      fontWeight: 600,
                    }}>
                      {run.analysis?.threat_score}/100
                    </span>
                    {" · "}{run.analysis?.overall_threat_level}
                    {" · "}{run.pages_analyzed} pages
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}