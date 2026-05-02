export default function SkeletonLoader() {
  const bar = (w: string, h = "14px", mb = "10px") => (
    <div style={{
      width: w, height: h, borderRadius: 6, marginBottom: mb,
      background: "linear-gradient(90deg, #1e293b 25%, #2d3f55 50%, #1e293b 75%)",
      backgroundSize: "200% 100%",
      animation: "shimmer 1.5s infinite",
    }} />
  );

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      <style>{`@keyframes shimmer { 0%{background-position:-200% 0} 100%{background-position:200% 0} }`}</style>

      {/* Header skeleton */}
      <div style={{ background: "#1e293b", borderRadius: 16, border: "1px solid #334155", padding: 24 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
          <div style={{ flex: 1 }}>
            {bar("200px", "24px", "12px")}
            {bar("140px", "14px", "16px")}
            {bar("100%", "14px", "8px")}
            {bar("100%", "14px", "8px")}
            {bar("70%", "14px", "16px")}
            <div style={{ display: "flex", gap: 8 }}>
              {bar("80px", "28px", "0")}
              {bar("100px", "28px", "0")}
              {bar("90px", "28px", "0")}
            </div>
          </div>
          <div style={{
            width: 140, height: 140, borderRadius: "50%", flexShrink: 0, marginLeft: 24,
            background: "linear-gradient(90deg, #1e293b 25%, #2d3f55 50%, #1e293b 75%)",
            backgroundSize: "200% 100%",
            animation: "shimmer 1.5s infinite",
          }} />
        </div>
      </div>

      {/* Metric cards skeleton */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(4,1fr)", gap: 12 }}>
        {[0,1,2,3].map(i => (
          <div key={i} style={{ background: "#0f172a", borderRadius: 14, border: "1px solid #1e293b", padding: 16 }}>
            {bar("60%", "11px", "8px")}
            {bar("50%", "22px", "6px")}
            {bar("70%", "11px", "0")}
          </div>
        ))}
      </div>

      {/* Tab skeleton */}
      <div style={{ background: "#0f172a", borderRadius: 14, border: "1px solid #1e293b", padding: 4, display: "flex", gap: 4 }}>
        {[0,1,2].map(i => (
          <div key={i} style={{ flex: 1, height: 36, borderRadius: 10,
            background: "linear-gradient(90deg, #1e293b 25%, #2d3f55 50%, #1e293b 75%)",
            backgroundSize: "200% 100%",
            animation: "shimmer 1.5s infinite",
          }} />
        ))}
      </div>

      {/* Content skeleton */}
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14 }}>
        {[0,1,2,3].map(i => (
          <div key={i} style={{ background: "#1e293b", borderRadius: 16, border: "1px solid #334155", padding: 20 }}>
            {bar("40%", "11px", "14px")}
            {bar("100%", "13px", "8px")}
            {bar("100%", "13px", "8px")}
            {bar("80%", "13px", "0")}
          </div>
        ))}
      </div>
    </div>
  );
}