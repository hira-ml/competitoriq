"use client";

interface Props { onClose: () => void; }

const shortcuts = [
  { keys: ["Enter"],       desc: "Run analysis" },
  { keys: ["Ctrl", "K"],   desc: "Focus URL input" },
  { keys: ["Ctrl", "D"],   desc: "Download PDF" },
  { keys: ["Ctrl", "C"],   desc: "Copy report" },
  { keys: ["Escape"],      desc: "Close modals" },
  { keys: ["?"],           desc: "Show shortcuts" },
];

export default function ShortcutsModal({ onClose }: Props) {
  return (
    <div
      onClick={onClose}
      style={{
        position: "fixed", inset: 0, zIndex: 1000,
        background: "rgba(0,0,0,0.7)", backdropFilter: "blur(4px)",
        display: "flex", alignItems: "center", justifyContent: "center",
      }}
    >
      <div
        onClick={e => e.stopPropagation()}
        className="animate-scale-in"
        style={{
          background: "#1e293b", borderRadius: 20,
          border: "1px solid #334155", padding: 28,
          width: 380, maxWidth: "90vw",
        }}
      >
        <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 20 }}>
          <h3 style={{ color: "#fff", fontSize: 16, fontWeight: 600, margin: 0 }}>
            Keyboard shortcuts
          </h3>
          <button
            onClick={onClose}
            style={{ background: "none", border: "none", color: "#64748b",
                     cursor: "pointer", fontSize: 18 }}
          >✕</button>
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
          {shortcuts.map((s, i) => (
            <div key={i} style={{
              display: "flex", justifyContent: "space-between", alignItems: "center",
              padding: "8px 12px", background: "#0f172a", borderRadius: 8,
            }}>
              <span style={{ fontSize: 13, color: "#94a3b8" }}>{s.desc}</span>
              <div style={{ display: "flex", gap: 4 }}>
                {s.keys.map((k, j) => (
                  <kbd key={j} style={{
                    padding: "2px 8px", borderRadius: 6,
                    background: "#1e293b", border: "1px solid #334155",
                    color: "#818cf8", fontSize: 12, fontFamily: "monospace",
                  }}>{k}</kbd>
                ))}
              </div>
            </div>
          ))}
        </div>

        <p style={{ fontSize: 12, color: "#475569", textAlign: "center", marginTop: 16 }}>
          Press <kbd style={{ padding: "1px 6px", borderRadius: 4, background: "#0f172a",
            border: "1px solid #334155", color: "#818cf8", fontSize: 11 }}>Esc</kbd> to close
        </p>
      </div>
    </div>
  );
}