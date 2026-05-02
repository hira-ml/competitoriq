"use client";
import { useState, useCallback, useRef } from "react";
import { analyzeCompetitor, downloadPDF, ReportData } from "./lib/api";
import { copyReportAsText } from "./lib/export";
import { useKeyboard } from "./lib/useKeyboard";
import ProgressFeed from "./components/ProgressFeed";
import ReportCard from "./components/ReportCard";
import SkeletonLoader from "./components/SkeletonLoader";
import Toast from "./components/Toast";
import TrackedSidebar from "./components/TrackedSidebar";
import MonitorPanel from "./components/MonitorPanel";
import ParticleBackground from "./components/ParticleBackground";
import CompareView from "./components/CompareView";
import ShortcutsModal from "./components/ShortcutsModal";

interface ToastState { message: string; type: "success"|"error"|"info"; id: number; }

export default function Home() {
  const [url, setUrl]           = useState("");
  const [company, setCompany]   = useState("");
  const [product, setProduct]   = useState("");
  const [loading, setLoading]   = useState(false);
  const [showSkeleton, setShowSkeleton] = useState(false);
  const [report, setReport]     = useState<ReportData | null>(null);
  const [error, setError]       = useState("");
  const [toasts, setToasts]     = useState<ToastState[]>([]);
  const [copied, setCopied]     = useState(false);
  const [pdfLoading, setPdfLoading] = useState(false);
  const [compareList, setCompareList] = useState<ReportData[]>([]);
  const [showShortcuts, setShowShortcuts] = useState(false);
  const urlInputRef = useRef<HTMLInputElement>(null);

  const addToast = useCallback((message: string, type: ToastState["type"]) => {
    setToasts(prev => [...prev, { message, type, id: Date.now() }]);
  }, []);

  const removeToast = useCallback((id: number) => {
    setToasts(prev => prev.filter(t => t.id !== id));
  }, []);

  // Keyboard shortcuts
  useKeyboard([
    { key: "k", ctrl: true, action: () => urlInputRef.current?.focus(), description: "Focus URL" },
    { key: "d", ctrl: true, action: () => report && handleDownloadPDF(), description: "Download PDF" },
    { key: "?", action: () => setShowShortcuts(true), description: "Show shortcuts" },
    { key: "Escape", action: () => setShowShortcuts(false), description: "Close" },
  ]);

  const handleAnalyze = async () => {
    if (!url || !company || !product) {
      setError("Please fill in all three fields.");
      addToast("Fill in all fields first.", "error");
      return;
    }
    const cleanUrl = url.trim();
    if (!cleanUrl.startsWith("http://") && !cleanUrl.startsWith("https://")) {
      setError("URL must start with https://");
      return;
    }
    setError("");
    setLoading(true);
    setReport(null);

    const skeletonTimer = setTimeout(() => setShowSkeleton(true), 10000);
    addToast(`Analyzing ${new URL(cleanUrl).hostname}...`, "info");

    try {
      const data = await analyzeCompetitor({
        competitor_url: cleanUrl,
        your_company: company,
        your_product: product,
      });
      clearTimeout(skeletonTimer);
      setReport(data);
      addToast(
        `Done! ${data.analysis.competitor_name} — ${data.analysis.threat_score}/100 threat`,
        "success"
      );
    } catch (e: any) {
      clearTimeout(skeletonTimer);
      const msg = e?.response?.data?.detail || "Something went wrong.";
      setError(msg);
      addToast(msg, "error");
    } finally {
      setLoading(false);
      setShowSkeleton(false);
    }
  };

  const handleCopy = () => {
    if (!report) return;
    navigator.clipboard.writeText(copyReportAsText(report));
    setCopied(true);
    addToast("Report copied!", "success");
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownloadPDF = async () => {
    if (!report) return;
    setPdfLoading(true);
    addToast("Generating PDF...", "info");
    try {
      await downloadPDF(report);
      addToast("PDF downloaded!", "success");
    } catch {
      addToast("PDF failed — is backend running?", "error");
    } finally { setPdfLoading(false); }
  };

  const handleAddToCompare = () => {
    if (!report) return;
    if (compareList.find(r => r.competitor_url === report.competitor_url)) {
      addToast("Already in comparison", "info");
      return;
    }
    if (compareList.length >= 3) {
      addToast("Max 3 competitors in comparison", "info");
      return;
    }
    setCompareList(prev => [...prev, report]);
    addToast(`${report.analysis.competitor_name} added to comparison`, "success");
  };

  const inputStyle: React.CSSProperties = {
    width: "100%", background: "#0f172a",
    border: "1px solid #334155", borderRadius: 12,
    padding: "11px 14px", color: "#fff",
    fontSize: 14, outline: "none",
    transition: "all 0.2s",
  };

  return (
    <>
      <ParticleBackground />

      <main style={{
        background: "transparent", minHeight: "100vh",
        padding: "48px 16px", position: "relative", zIndex: 1,
      }}>
        <div style={{ maxWidth: 720, margin: "0 auto" }}>

          {/* Header */}
          <div className="animate-fade-up" style={{ textAlign: "center", marginBottom: 40 }}>
            <h1 style={{ fontSize: 42, fontWeight: 800, margin: "0 0 12px", lineHeight: 1.15 }}>
              <span className="gradient-text">CompetitorIQ</span>
            </h1>

            <p style={{
              fontSize: 15, color: "#64748b",
              maxWidth: 420, margin: "0 auto", lineHeight: 1.7,
            }}>
              Drop a competitor URL. Get a full intelligence report —
              features, weaknesses, battle card, and actions — in under 60 seconds.
            </p>

            <button
              onClick={() => setShowShortcuts(true)}
              style={{
                marginTop: 14, padding: "5px 12px", borderRadius: 8,
                background: "rgba(99,102,241,0.06)",
                border: "1px solid rgba(99,102,241,0.15)",
                color: "#475569", fontSize: 11, cursor: "pointer",
              }}
            >
              Press <kbd style={{ color: "#818cf8", fontFamily: "monospace" }}>?</kbd> for shortcuts
            </button>
          </div>

          {/* Monitor + Tracked */}
          <div className="animate-fade-up" style={{ animationDelay: "0.05s", opacity: 0 }}>
            <MonitorPanel />
          </div>
          <div className="animate-fade-up" style={{ animationDelay: "0.1s", opacity: 0 }}>
            <TrackedSidebar onSelect={(u) => {
              setUrl(u);
              urlInputRef.current?.focus();
              addToast("URL loaded — hit Analyze to re-scan", "info");
            }} />
          </div>

          {/* Compare view */}
          {compareList.length >= 2 && (
            <CompareView
              reports={compareList}
              onRemove={(i) => setCompareList(prev => prev.filter((_,idx) => idx !== i))}
            />
          )}

          {/* Input card */}
          <div
            className="animate-fade-up glass glow-indigo"
            style={{ borderRadius: 20, padding: 24, marginBottom: 20, animationDelay: "0.15s", opacity: 0 }}
          >
            <div style={{ marginBottom: 14 }}>
              <label style={{ display: "block", fontSize: 12,
                              color: "#64748b", marginBottom: 6, fontWeight: 500 }}>
                Competitor URL
              </label>
              <input
                ref={urlInputRef}
                type="url" value={url}
                onChange={e => setUrl(e.target.value)}
                onKeyDown={e => e.key === "Enter" && !loading && handleAnalyze()}
                placeholder="https://notion.so"
                className="input-glow"
                style={inputStyle}
              />
            </div>

            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr",
                          gap: 12, marginBottom: 14 }}>
              <div>
                <label style={{ display: "block", fontSize: 12,
                                color: "#64748b", marginBottom: 6, fontWeight: 500 }}>
                  Your company
                </label>
                <input
                  type="text" value={company}
                  onChange={e => setCompany(e.target.value)}
                  onKeyDown={e => e.key === "Enter" && !loading && handleAnalyze()}
                  placeholder="MyStartup"
                  className="input-glow"
                  style={inputStyle}
                />
              </div>
              <div>
                <label style={{ display: "block", fontSize: 12,
                                color: "#64748b", marginBottom: 6, fontWeight: 500 }}>
                  Your product
                </label>
                <input
                  type="text" value={product}
                  onChange={e => setProduct(e.target.value)}
                  onKeyDown={e => e.key === "Enter" && !loading && handleAnalyze()}
                  placeholder="Productivity tool for teams"
                  className="input-glow"
                  style={inputStyle}
                />
              </div>
            </div>

            {error && (
              <div style={{
                background: "rgba(239,68,68,0.06)",
                border: "1px solid rgba(239,68,68,0.15)",
                borderRadius: 10, padding: "10px 14px", marginBottom: 14,
              }}>
                <p style={{ fontSize: 13, color: "#f87171", margin: 0 }}>⚠ {error}</p>
              </div>
            )}

            <button
              onClick={handleAnalyze}
              disabled={loading}
              className="btn-lift"
              style={{
                width: "100%", padding: "13px 0", borderRadius: 14, border: "none",
                background: loading
                  ? "linear-gradient(135deg,#312e81,#1e1b4b)"
                  : "linear-gradient(135deg,#6366f1,#4f46e5)",
                color: "#fff", fontSize: 15, fontWeight: 600,
                cursor: loading ? "not-allowed" : "pointer",
                opacity: loading ? 0.75 : 1,
                boxShadow: loading ? "none" : "0 4px 24px rgba(99,102,241,0.25)",
              }}
            >
              {loading ? "⏳ Agent running — 30-60 seconds..." : "Run intelligence agent →"}
            </button>

            <p style={{ fontSize: 11, color: "#334155",
                        textAlign: "center", marginTop: 10 }}>
              Ctrl+K to focus · Enter to run · Ctrl+D to download PDF
            </p>
          </div>

          {/* Progress */}
          {loading && !showSkeleton && (
            <div className="animate-fade-up glass" style={{
              borderRadius: 16, padding: 20, marginBottom: 20,
            }}>
              <p style={{ fontSize: 11, fontWeight: 600, color: "#475569",
                          letterSpacing: "0.08em", textTransform: "uppercase",
                          marginBottom: 14 }}>
                Agent live feed
              </p>
              <ProgressFeed />
            </div>
          )}

          {showSkeleton && <SkeletonLoader />}

          {/* Report */}
          {report && !loading && (
            <div className="animate-fade-up" style={{ opacity: 0 }}>
              <div style={{ display: "flex", justifyContent: "flex-end",
                            gap: 8, marginBottom: 12, flexWrap: "wrap" }}>

                <button
                  onClick={handleAddToCompare}
                  className="btn-lift"
                  style={{
                    padding: "8px 14px", borderRadius: 10,
                    background: "rgba(34,197,94,0.08)",
                    border: "1px solid rgba(34,197,94,0.2)",
                    color: "#4ade80", fontSize: 12, fontWeight: 500, cursor: "pointer",
                  }}
                >
                  + Add to compare
                </button>

                <button
                  onClick={handleCopy}
                  className="btn-lift"
                  style={{
                    padding: "8px 14px", borderRadius: 10,
                    background: copied ? "rgba(34,197,94,0.08)" : "rgba(99,102,241,0.08)",
                    border: `1px solid ${copied ? "rgba(34,197,94,0.2)" : "rgba(99,102,241,0.2)"}`,
                    color: copied ? "#4ade80" : "#818cf8",
                    fontSize: 12, fontWeight: 500, cursor: "pointer", transition: "all 0.2s",
                  }}
                >
                  {copied ? "✓ Copied!" : "Copy report"}
                </button>

                <button
                  onClick={handleDownloadPDF}
                  disabled={pdfLoading}
                  className="btn-lift"
                  style={{
                    padding: "8px 14px", borderRadius: 10,
                    background: "rgba(245,158,11,0.08)",
                    border: "1px solid rgba(245,158,11,0.2)",
                    color: "#fbbf24", fontSize: 12, fontWeight: 500,
                    cursor: pdfLoading ? "not-allowed" : "pointer",
                    opacity: pdfLoading ? 0.7 : 1, transition: "all 0.2s",
                  }}
                >
                  {pdfLoading ? "⏳ Generating..." : "⬇ Download PDF"}
                </button>
              </div>

              <ReportCard report={report} />
            </div>
          )}

          {/* Empty state */}
          {!report && !loading && (
            <div className="animate-fade-in" style={{
              textAlign: "center", padding: "40px 20px", opacity: 0,
              animationDelay: "0.3s",
            }}>
              <div className="animate-float" style={{
                fontSize: 52, marginBottom: 16,
              }}>🔍</div>
              <p style={{ color: "#334155", fontSize: 14 }}>
                Enter a competitor URL above to generate your first report
              </p>
            </div>
          )}
        </div>

        {/* Shortcuts modal */}
        {showShortcuts && (
          <ShortcutsModal onClose={() => setShowShortcuts(false)} />
        )}

        {/* Toasts */}
        <div style={{
          position: "fixed", bottom: 24, right: 24,
          zIndex: 9999, display: "flex", flexDirection: "column", gap: 8,
        }}>
          {toasts.map(t => (
            <Toast key={t.id} message={t.message}
                   type={t.type} onClose={() => removeToast(t.id)} />
          ))}
        </div>
      </main>
    </>
  );
}