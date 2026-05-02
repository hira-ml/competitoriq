import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "CompetitorIQ",
  description: "AI-powered competitive intelligence in seconds",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body style={{ background: "#0a0a0f", margin: 0, padding: 0 }}>
        {children}
      </body>
    </html>
  );
}