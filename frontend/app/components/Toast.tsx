"use client";
import { useEffect, useState } from "react";

interface ToastProps {
  message: string;
  type: "success" | "error" | "info";
  onClose: () => void;
}

export default function Toast({ message, type, onClose }: ToastProps) {
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    setTimeout(() => setVisible(true), 10);
    const timer = setTimeout(() => {
      setVisible(false);
      setTimeout(onClose, 300);
    }, 4000);
    return () => clearTimeout(timer);
  }, [onClose]);

  const colors = {
    success: { bg: "#052e16", border: "rgba(34,197,94,0.3)", icon: "✓", iconColor: "#4ade80", text: "#86efac" },
    error:   { bg: "#2d0a0a", border: "rgba(239,68,68,0.3)",  icon: "✕", iconColor: "#f87171", text: "#fca5a5" },
    info:    { bg: "#0c1a3d", border: "rgba(99,102,241,0.3)", icon: "i", iconColor: "#818cf8", text: "#a5b4fc" },
  };
  const c = colors[type];

  return (
    <div style={{
      position: "fixed", bottom: 24, right: 24, zIndex: 9999,
      display: "flex", alignItems: "center", gap: 12,
      background: c.bg, border: `1px solid ${c.border}`,
      borderRadius: 14, padding: "12px 16px", minWidth: 280, maxWidth: 400,
      transition: "all 0.3s ease",
      opacity: visible ? 1 : 0,
      transform: visible ? "translateY(0)" : "translateY(20px)",
    }}>
      <div style={{
        width: 28, height: 28, borderRadius: "50%", flexShrink: 0,
        background: `${c.iconColor}20`,
        display: "flex", alignItems: "center", justifyContent: "center",
        fontSize: 14, fontWeight: 700, color: c.iconColor,
      }}>
        {c.icon}
      </div>
      <p style={{ fontSize: 13, color: c.text, flex: 1, lineHeight: 1.5 }}>
        {message}
      </p>
      <button
        onClick={() => { setVisible(false); setTimeout(onClose, 300); }}
        style={{ background: "none", border: "none", color: c.iconColor, cursor: "pointer", fontSize: 16, padding: 0, opacity: 0.7 }}
      >
        ✕
      </button>
    </div>
  );
}