"use client";
import { useState } from "react";
import { API_BASE } from "../lib/api";

export default function MonitorPanel() {
  const [status, setStatus]   = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [running, setRunning] = useState(false);
  const [msg, setMsg]         = useState("");

  const fetchStatus = async () => {
    setLoading(true);
    try {
      const r = await fetch(`${API_BASE}/monitor/status`);
      setStatus(await r.json());
    } catch { setMsg("Could not reach backend"); }
    finally { setLoading(false); }
  };

  const triggerNow = async () => {
    setRunning(true);
    setMsg("Monitor triggered! Check your terminal — takes 1-2 min per competitor.");
    try {
      await fetch(`${API_BASE}/monitor/run-now`, { method: "POST" });
    } catch { setMsg("Failed to trigger monitor"); }
    finally { setRunning(false); }
  };

  return (
    <div style={{
      background: "#1e293b", borderRadius: 16,
      border: "1px solid #334155", padding: 20, marginBottom: 20,
    }}>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 14 }}>
        <div>
          <p style={{ fontSize: 13, fontWeight: 600, color: "#fff", margin: 0 }}>
            Weekly Monitor
          </p>
          <p style={{ fontSize: 12, color: "#64748b", margin: "3px 0 0" }}>
            Auto-scans all competitors every 7 days
          </p>
        </div>
        <div style={{ display: "flex", gap: 8 }}>
          <button onClick={fetchStatus} disabled={loading} style={{
            padding: "7px 14px", borderRadius: 8, border: "1px solid #334155",
            background: "#0f172a", color: "#94a3b8",
            fontSize: 12, cursor: "pointer",
          }}>
            {loading ? "..." : "Check status"}
          </button>
          <button onClick={triggerNow} disabled={running} style={{
            padding: "7px 14px", borderRadius: 8, border: "1px solid rgba(99,102,241,0.3)",
            background: "rgba(99,102,241,0.1)", color: "#818cf8",
            fontSize: 12, fontWeight: 600, cursor: running ? "not-allowed" : "pointer",
          }}>
            {running ? "Running..." : "▶ Run now"}
          </button>
        </div>
      </div>

      {msg && (
        <div style={{
          background: "rgba(99,102,241,0.08)", border: "1px solid rgba(99,102,241,0.2)",
          borderRadius: 8, padding: "10px 14px", marginBottom: 12,
        }}>
          <p style={{ fontSize: 12, color: "#a5b4fc", margin: 0 }}>{msg}</p>
        </div>
      )}

      {status && (
        <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <div style={{
              width: 8, height: 8, borderRadius: "50%",
              background: status.scheduler?.running ? "#4ade80" : "#ef4444",
            }} />
            <span style={{ fontSize: 12, color: "#94a3b8" }}>
              Scheduler {status.scheduler?.running ? "running" : "stopped"}
            </span>
          </div>

          {status.scheduler?.jobs?.[0]?.next_run && (
            <p style={{ fontSize: 12, color: "#64748b", margin: 0 }}>
              Next run: {new Date(status.scheduler.jobs[0].next_run).toLocaleString()}
            </p>
          )}

          {status.last_run?.ran_at && (
            <div style={{
              background: "#0f172a", borderRadius: 8,
              padding: "10px 14px", marginTop: 4,
            }}>
              <p style={{ fontSize: 11, color: "#64748b", margin: "0 0 6px", fontWeight: 600, textTransform: "uppercase", letterSpacing: "0.06em" }}>
                Last run
              </p>
              <p style={{ fontSize: 12, color: "#94a3b8", margin: "0 0 4px" }}>
                {new Date(status.last_run.ran_at).toLocaleString()}
              </p>
              {status.last_run.analyzed !== undefined && (
                <p style={{ fontSize: 12, color: "#4ade80", margin: 0 }}>
                  ✓ {status.last_run.analyzed} analyzed · {status.last_run.changed} changed ·{" "}
                  {status.last_run.email_sent ? "Email sent" : "No email (not configured)"}
                </p>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}