"use client";
import { ReportData } from "../lib/api";
import ThreatMeter from "./ThreatMeter";
import { useState } from "react";

interface Props { report: ReportData; }

const card = {
  background: "#1e293b", borderRadius: 16,
  border: "1px solid #334155", padding: 20,
} as React.CSSProperties;

const sectionLabel = {
  fontSize: 11, fontWeight: 600, color: "#64748b",
  letterSpacing: "0.08em", textTransform: "uppercase" as const,
  marginBottom: 14,
};

const Pill = ({ text, color }: { text: string; color: "red"|"green"|"blue"|"amber"|"purple" }) => {
  const map = {
    red:    { bg: "rgba(239,68,68,0.12)",   color: "#f87171", border: "rgba(239,68,68,0.25)" },
    green:  { bg: "rgba(34,197,94,0.12)",   color: "#4ade80", border: "rgba(34,197,94,0.25)" },
    blue:   { bg: "rgba(99,102,241,0.12)",  color: "#818cf8", border: "rgba(99,102,241,0.25)" },
    amber:  { bg: "rgba(245,158,11,0.12)",  color: "#fbbf24", border: "rgba(245,158,11,0.25)" },
    purple: { bg: "rgba(168,85,247,0.12)",  color: "#c084fc", border: "rgba(168,85,247,0.25)" },
  };
  const c = map[color];
  return (
    <span style={{
      display: "inline-block", padding: "4px 10px", borderRadius: 8,
      fontSize: 12, fontWeight: 500, marginRight: 6, marginBottom: 6,
      background: c.bg, color: c.color, border: `1px solid ${c.border}`
    }}>{text}</span>
  );
};

const ListItem = ({ text, accent }: { text: string; accent: string }) => (
  <div style={{ display: "flex", gap: 10, marginBottom: 10, alignItems: "flex-start" }}>
    <span style={{ color: accent, flexShrink: 0, marginTop: 2, fontSize: 14 }}>▸</span>
    <span style={{ fontSize: 13, color: "#cbd5e1", lineHeight: 1.6 }}>{text}</span>
  </div>
);

export default function ReportCard({ report }: Props) {
  const { analysis, confidence, changes, scraped_meta, pages_analyzed } = report;
  const [tab, setTab] = useState<"overview"|"battle"|"actions">("overview");

  const threatColor = (s: number) =>
    s >= 80 ? "#ef4444" : s >= 60 ? "#f97316" : s >= 40 ? "#eab308" : "#22c55e";

  const tc = threatColor(analysis.threat_score);

  return (
    <div className="count-up" style={{ display: "flex", flexDirection: "column", gap: 16 }}>

      {/* ── Header card ── */}
      <div style={{ ...card }}>
        <div style={{ display: "flex", gap: 20, alignItems: "flex-start" }}>
          <div style={{ flex: 1 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 6 }}>
              <h2 style={{ fontSize: 24, fontWeight: 700, color: "#fff", margin: 0 }}>
                {analysis.competitor_name}
              </h2>
              <span style={{
                fontSize: 11, padding: "3px 8px", borderRadius: 6,
                background: "#334155", color: "#94a3b8"
              }}>{analysis.company_size_guess}</span>
            </div>
            <p style={{ fontSize: 13, color: "#818cf8", marginBottom: 10 }}>{analysis.tagline}</p>
            <p style={{ fontSize: 14, color: "#cbd5e1", lineHeight: 1.7, marginBottom: 14 }}>
              {analysis.executive_summary}
            </p>
            <div>
              <Pill text={`Tone: ${analysis.messaging_tone}`} color="blue" />
              <Pill text={`Pricing: ${analysis.pricing_model}`} color="amber" />
              <Pill text={`${pages_analyzed} pages analyzed`} color="green" />
              {analysis.free_tier && <Pill text="Free tier" color="purple" />}
            </div>
          </div>
          <div style={{ flexShrink: 0 }}>
            <ThreatMeter score={analysis.threat_score} level={analysis.overall_threat_level} />
          </div>
        </div>

        {/* Confidence bar */}
        <div style={{ marginTop: 16, paddingTop: 16, borderTop: "1px solid #334155" }}>
          <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 6 }}>
            <span style={{ fontSize: 12, color: "#64748b" }}>Analysis confidence</span>
            <span style={{ fontSize: 12, color: "#cbd5e1", fontWeight: 500 }}>
              {confidence.confidence_level} — {confidence.confidence_score}/100
            </span>
          </div>
          <div style={{ height: 6, background: "#0f172a", borderRadius: 4, overflow: "hidden" }}>
            <div style={{
              height: "100%", borderRadius: 4, background: "#6366f1",
              width: `${confidence.confidence_score}%`, transition: "width 1s ease"
            }} />
          </div>
          {confidence.warnings[0] && (
            <p style={{ fontSize: 12, color: "#fbbf24", marginTop: 6 }}>
              ⚠ {confidence.warnings[0]}
            </p>
          )}
        </div>

        {/* Reliability badge */}
        {(report as any).validation && (
          <div style={{
            marginTop: 14, paddingTop: 14,
            borderTop: "1px solid #334155",
            display: "flex", alignItems: "center",
            justifyContent: "space-between", flexWrap: "wrap", gap: 8,
          }}>
            <div>
              <p style={{ fontSize: 11, color: "#64748b", margin: "0 0 4px",
                          fontWeight: 600, textTransform: "uppercase",
                          letterSpacing: "0.06em" }}>
                Data reliability
              </p>
              <p style={{ fontSize: 12, color: "#94a3b8", margin: 0 }}>
                {(report as any).validation.features_verified}/
                {(report as any).validation.features_total} features
                verified in scraped content
              </p>
            </div>
            <span style={{
              padding: "4px 12px", borderRadius: 20, fontSize: 12, fontWeight: 600,
              background: (report as any).validation.reliability_level === "High"
                ? "rgba(34,197,94,0.1)"   : "rgba(245,158,11,0.1)",
              color: (report as any).validation.reliability_level === "High"
                ? "#4ade80" : "#fbbf24",
              border: `1px solid ${
                (report as any).validation.reliability_level === "High"
                  ? "rgba(34,197,94,0.2)" : "rgba(245,158,11,0.2)"
              }`,
            }}>
              {(report as any).validation.reliability_level} reliability
            </span>

            {(report as any).validation.issues?.length > 0 && (
              <div style={{
                width: "100%", marginTop: 8, padding: "8px 12px",
                background: "rgba(239,68,68,0.06)",
                border: "1px solid rgba(239,68,68,0.15)",
                borderRadius: 8,
              }}>
                {(report as any).validation.issues.map((issue: string, i: number) => (
                  <p key={i} style={{ fontSize: 11, color: "#f87171", margin: i > 0 ? "4px 0 0" : 0 }}>
                    ⚠ {issue}
                  </p>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Changes alert */}
        {changes?.has_changes && (
          <div style={{
            marginTop: 14, padding: "12px 14px",
            background: "rgba(245,158,11,0.08)", border: "1px solid rgba(245,158,11,0.2)",
            borderRadius: 10
          }}>
            <p style={{ fontSize: 12, fontWeight: 600, color: "#fbbf24", marginBottom: 6 }}>
              Changes detected since last scan
            </p>
            {changes.changes_found.map((c, i) => (
              <p key={i} style={{ fontSize: 12, color: "#fcd34d" }}>• {c}</p>
            ))}
          </div>
        )}
      </div>

      {/* ── Metric cards ── */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(4,1fr)", gap: 12 }}>
        {[
          { label: "Threat score", value: analysis.threat_score, sub: "out of 100", valueColor: tc },
          { label: "Threat level", value: analysis.overall_threat_level, sub: "watch closely", valueColor: tc },
          { label: "Pages analyzed", value: pages_analyzed, sub: "deep crawl", valueColor: "#fff" },
          { label: "Confidence", value: confidence.confidence_score, sub: confidence.confidence_level, valueColor: "#fff" },
        ].map((m, i) => (
          <div key={i} style={{
            background: "#0f172a", borderRadius: 14, border: "1px solid #1e293b",
            padding: "16px 14px"
          }}>
            <p style={{ fontSize: 11, color: "#64748b", marginBottom: 6 }}>{m.label}</p>
            <p style={{ fontSize: 22, fontWeight: 700, color: m.valueColor, margin: 0 }}>{m.value}</p>
            <p style={{ fontSize: 11, color: "#475569", marginTop: 3 }}>{m.sub}</p>
          </div>
        ))}
      </div>

      {/* ── Tabs ── */}
      <div style={{
        display: "flex", gap: 4, background: "#0f172a",
        padding: 4, borderRadius: 14, border: "1px solid #1e293b"
      }}>
        {(["overview","battle","actions"] as const).map(t => (
          <button key={t} onClick={() => setTab(t)} style={{
            flex: 1, padding: "9px 0", borderRadius: 10, border: "none", cursor: "pointer",
            fontSize: 13, fontWeight: 500, transition: "all 0.2s",
            background: tab === t ? "#1e293b" : "transparent",
            color: tab === t ? "#fff" : "#64748b",
          }}>
            {t.charAt(0).toUpperCase() + t.slice(1)}
          </button>
        ))}
      </div>

      {/* ── Tab: Overview ── */}
      {tab === "overview" && (
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14 }}>
          <div style={card}>
            <p style={sectionLabel}>Core features</p>
            {analysis.core_features.map((f,i) => <ListItem key={i} text={f} accent="#818cf8" />)}
          </div>
          <div style={card}>
            <p style={sectionLabel}>Weaknesses to exploit</p>
            {analysis.critical_weaknesses.map((w,i) => <ListItem key={i} text={w} accent="#f87171" />)}
          </div>
          <div style={card}>
            <p style={sectionLabel}>Your opportunities</p>
            {analysis.opportunities_for_you.map((o,i) => <ListItem key={i} text={o} accent="#4ade80" />)}
          </div>
          <div style={card}>
            <p style={sectionLabel}>Top SEO keywords</p>
            <div>{analysis.top_seo_keywords.map((k,i) => <Pill key={i} text={k} color="blue" />)}</div>
            <div style={{ marginTop: 14, paddingTop: 14, borderTop: "1px solid #334155" }}>
              <p style={{ fontSize: 12, color: "#64748b", marginBottom: 6 }}>Social presence</p>
              <Pill
                text={analysis.social_presence}
                color={analysis.social_presence === "strong" ? "red" : analysis.social_presence === "moderate" ? "amber" : "green"}
              />
            </div>
          </div>
        </div>
      )}

      {/* ── Tab: Battle Card ── */}
      {tab === "battle" && (
        <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
          <div style={{
            background: "rgba(99,102,241,0.08)", border: "1px solid rgba(99,102,241,0.2)",
            borderRadius: 16, padding: 20
          }}>
            <p style={{ fontSize: 11, fontWeight: 600, color: "#818cf8", letterSpacing: "0.08em", textTransform: "uppercase", marginBottom: 10 }}>
              Killer argument
            </p>
            <p style={{ fontSize: 16, fontWeight: 600, color: "#fff", lineHeight: 1.6 }}>
              "{analysis.battle_card.your_killer_argument}"
            </p>
          </div>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14 }}>
            <div style={card}>
              <p style={sectionLabel}>Use your product when</p>
              <p style={{ fontSize: 13, color: "#cbd5e1", lineHeight: 1.7 }}>{analysis.battle_card.use_us_when}</p>
            </div>
            <div style={card}>
              <p style={sectionLabel}>They win when</p>
              <p style={{ fontSize: 13, color: "#cbd5e1", lineHeight: 1.7 }}>{analysis.battle_card.they_win_when}</p>
            </div>
          </div>
          <div style={card}>
            <p style={sectionLabel}>Do not compare on this</p>
            <p style={{ fontSize: 13, color: "#fbbf24", lineHeight: 1.7 }}>⚠ {analysis.battle_card.avoid_comparing}</p>
          </div>
          <div style={card}>
            <p style={sectionLabel}>Threats to watch</p>
            {analysis.threats_to_watch.map((t,i) => <ListItem key={i} text={t} accent="#fbbf24" />)}
          </div>
        </div>
      )}

      {/* ── Tab: Actions ── */}
      {tab === "actions" && (
        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          {analysis.recommended_actions.map((action, i) => {
            const cfg = [
              { label: "This week",     bg: "rgba(239,68,68,0.08)",   border: "rgba(239,68,68,0.2)",   color: "#f87171" },
              { label: "This month",    bg: "rgba(245,158,11,0.08)",  border: "rgba(245,158,11,0.2)",  color: "#fbbf24" },
              { label: "Next quarter",  bg: "rgba(34,197,94,0.08)",   border: "rgba(34,197,94,0.2)",   color: "#4ade80" },
            ][i] ?? { label: `Action ${i+1}`, bg: "rgba(99,102,241,0.08)", border: "rgba(99,102,241,0.2)", color: "#818cf8" };
            return (
              <div key={i} style={{ background: cfg.bg, border: `1px solid ${cfg.border}`, borderRadius: 14, padding: 18 }}>
                <p style={{ fontSize: 11, fontWeight: 600, color: cfg.color, textTransform: "uppercase", letterSpacing: "0.08em", marginBottom: 8 }}>
                  {cfg.label}
                </p>
                <p style={{ fontSize: 14, color: "#e2e8f0", lineHeight: 1.7 }}>{action}</p>
              </div>
            );
          })}
        </div>
      )}

      {/* ── Footer ── */}
      <div style={{ display: "flex", gap: 12, flexWrap: "wrap", fontSize: 12, color: "#475569", paddingTop: 4 }}>
        <span>Generated: {new Date(report.generated_at).toLocaleString()}</span>
        <span>•</span>
        <span>Pages: {report.pages_list.join(", ")}</span>
        {scraped_meta.emails_found.length > 0 && <><span>•</span><span>Emails: {scraped_meta.emails_found.join(", ")}</span></>}
      </div>
    </div>
  );
}