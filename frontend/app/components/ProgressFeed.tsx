"use client";
import { useEffect, useState } from "react";

interface Step {
  id: number;
  text: string;
  done: boolean;
}

const STEPS = [
  "Connecting to competitor website...",
  "Scraping homepage content...",
  "Discovering high-value sub-pages...",
  "Deep crawling pricing & features pages...",
  "Building AI context from all pages...",
  "Running Groq llama-3.3-70b analysis...",
  "Scoring confidence level...",
  "Checking agent memory for changes...",
  "Generating intelligence report...",
  "Report ready.",
];

export default function ProgressFeed() {
  const [steps, setSteps] = useState<Step[]>([]);
  const [currentIdx, setCurrentIdx] = useState(0);

  useEffect(() => {
    const intervals = STEPS.map((text, i) => {
      return setTimeout(() => {
        setSteps((prev) => {
          const updated = prev.map((s) =>
            s.id === i - 1 ? { ...s, done: true } : s
          );
          return [...updated, { id: i, text, done: false }];
        });
        setCurrentIdx(i);
      }, i * 2800);
    });

    return () => intervals.forEach(clearTimeout);
  }, []);

  return (
    <div className="space-y-2.5 py-2">
      {steps.map((step) => (
        <div
          key={step.id}
          className="flex items-center gap-3 animate-fade-in"
          style={{ animation: "count-up 0.3s ease forwards" }}
        >
          <div className="relative shrink-0">
            {step.done ? (
              <div className="w-5 h-5 rounded-full bg-emerald-500 flex items-center justify-center">
                <svg className="w-3 h-3 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
                </svg>
              </div>
            ) : (
              <div className="w-5 h-5 rounded-full border-2 border-indigo-400 border-t-transparent animate-spin" />
            )}
          </div>
          <span
            className={`text-sm ${
              step.done ? "text-slate-400 line-through" : "text-slate-200"
            }`}
          >
            {step.text}
          </span>
        </div>
      ))}
    </div>
  );
}