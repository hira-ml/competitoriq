"use client";
import { useEffect, useState } from "react";

interface Props {
  score: number;
  level: string;
}

export default function ThreatMeter({ score, level }: Props) {
  const [current, setCurrent] = useState(0);

  useEffect(() => {
    const timer = setTimeout(() => {
      let start = 0;
      const step = setInterval(() => {
        start += 2;
        if (start >= score) {
          setCurrent(score);
          clearInterval(step);
        } else {
          setCurrent(start);
        }
      }, 16);
    }, 300);
    return () => clearTimeout(timer);
  }, [score]);

  const getColor = (s: number) => {
    if (s >= 80) return { bar: "#ef4444", text: "#ef4444", bg: "rgba(239,68,68,0.1)" };
    if (s >= 60) return { bar: "#f97316", text: "#f97316", bg: "rgba(249,115,22,0.1)" };
    if (s >= 40) return { bar: "#eab308", text: "#eab308", bg: "rgba(234,179,8,0.1)" };
    return { bar: "#22c55e", text: "#22c55e", bg: "rgba(34,197,94,0.1)" };
  };

  const colors = getColor(score);
  const circumference = 2 * Math.PI * 54;
  const offset = circumference - (current / 100) * circumference;

  return (
    <div className="flex flex-col items-center gap-3">
      <div className="relative w-36 h-36">
        <svg viewBox="0 0 120 120" className="w-full h-full -rotate-90">
          <circle
            cx="60" cy="60" r="54"
            fill="none"
            stroke="#1e293b"
            strokeWidth="10"
          />
          <circle
            cx="60" cy="60" r="54"
            fill="none"
            stroke={colors.bar}
            strokeWidth="10"
            strokeLinecap="round"
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            style={{ transition: "stroke-dashoffset 0.05s linear" }}
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span
            className="text-3xl font-bold tabular-nums"
            style={{ color: colors.text }}
          >
            {current}
          </span>
          <span className="text-xs text-slate-400 mt-0.5">/ 100</span>
        </div>
      </div>
      <span
        className="px-4 py-1.5 rounded-full text-sm font-semibold tracking-wide"
        style={{ background: colors.bg, color: colors.text }}
      >
        {level} Threat
      </span>
    </div>
  );
}