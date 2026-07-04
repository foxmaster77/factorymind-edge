import { useState, useEffect, useRef } from "react";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";

const API = "http://localhost:8000";
const MAX_POINTS = 60;

const STATES: Record<string, any> = {
  NORMAL:     { bg: "#0a1f12", border: "#00D4AA", color: "#00D4AA", emoji: "✅", label: "NORMAL"     },
  WARNING:    { bg: "#1f1a0a", border: "#FFD166", color: "#FFD166", emoji: "⚠️", label: "WARNING"    },
  FAULT:      { bg: "#1f0a0a", border: "#FF4444", color: "#FF4444", emoji: "🚨", label: "FAULT"      },
  WARMING_UP: { bg: "#0a0e1a", border: "#555",    color: "#888",    emoji: "⏳", label: "WARMING UP" },
};

export default function App() {
  const [history, setHistory]   = useState<any[]>([]);
  const [current, setCurrent]   = useState<any>({ state: "WARMING_UP", score: 0, latency_ms: 0 });
  const [alerts, setAlerts]     = useState<string[]>([]);
  const [simMode, setSimMode]   = useState<string>("normal");
  const [connected, setConnected] = useState(false);
  const tick = useRef(0);

  const profiles: Record<string, any> = {
    normal:  { vib: 0.20, temp: 45, curr: 5.0 },
    warning: { vib: 0.60, temp: 62, curr: 7.0 },
    fault:   { vib: 1.40, temp: 78, curr: 11.0 },
  };

  useEffect(() => {
    const interval = setInterval(async () => {
      const p = profiles[simMode];
      const payload = {
        vibration:   +(p.vib  + (Math.random() - 0.5) * 0.06).toFixed(4),
        temperature: +(p.temp + (Math.random() - 0.5) * 2.0).toFixed(2),
        current:     +(p.curr + (Math.random() - 0.5) * 0.4).toFixed(3),
      };
      try {
        const res  = await fetch(`${API}/sensor`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const data = await res.json();
        setConnected(true);
        setCurrent(data);
        tick.current += 1;
        setHistory(h => [...h.slice(-MAX_POINTS), {
          t:     tick.current,
          vib:   payload.vibration,
          temp:  payload.temperature,
          curr:  payload.current,
          score: data.score || 0,
        }]);
        if (data.state === "FAULT") {
          const time = new Date().toLocaleTimeString();
          setAlerts(a => [
            `🚨 [${time}] FAULT — Score: ${data.score} | Latency: ${data.latency_ms}ms`,
            ...a.slice(0, 14)
          ]);
        }
        if (data.state === "WARNING") {
          const time = new Date().toLocaleTimeString();
          setAlerts(a => [
            `⚠️ [${time}] WARNING — Score: ${data.score}`,
            ...a.slice(0, 14)
          ]);
        }
      } catch {
        setConnected(false);
      }
    }, 300);
    return () => clearInterval(interval);
  }, [simMode]);

  const st = STATES[current.state] || STATES.WARMING_UP;

  return (
    <div style={{
      background: "#080C18", minHeight: "100vh",
      color: "#fff", fontFamily: "'Courier New', monospace", padding: "20px 24px"
    }}>

      {/* Header */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 4 }}>
        <div>
          <h1 style={{ margin: 0, fontSize: 22, color: "#00D4AA", letterSpacing: 1 }}>
            ⚡ FactoryMind Edge
          </h1>
          <p style={{ margin: 0, fontSize: 11, color: "#444", marginTop: 2 }}>
            Real-Time Anomaly Detection Dashboard
          </p>
        </div>
        <div style={{
          fontSize: 11, padding: "4px 12px", borderRadius: 20,
          background: connected ? "#0a1f12" : "#1f0a0a",
          border: `1px solid ${connected ? "#00D4AA" : "#FF4444"}`,
          color: connected ? "#00D4AA" : "#FF4444"
        }}>
          {connected ? "● CONNECTED" : "● OFFLINE"}
        </div>
      </div>

      {/* Big Status Card */}
      <div style={{
        background: st.bg, border: `2px solid ${st.border}`,
        borderRadius: 12, padding: "16px 20px", margin: "16px 0",
        display: "flex", justifyContent: "space-between", alignItems: "center"
      }}>
        <div>
          <div style={{ fontSize: 32, fontWeight: "bold", color: st.color }}>
            {st.emoji} {st.label}
          </div>
          <div style={{ fontSize: 12, color: "#888", marginTop: 4 }}>
            Anomaly Score: <span style={{ color: "#fff", fontWeight: "bold" }}>{current.score?.toFixed(6) || "0.000000"}</span>
            &nbsp;&nbsp;|&nbsp;&nbsp;
            Latency: <span style={{ color: "#fff", fontWeight: "bold" }}>{current.latency_ms}ms</span>
          </div>
        </div>
        <div style={{ fontSize: 11, color: "#444", textAlign: "right" }}>
          <div>Threshold: {current.threshold?.toFixed(6)}</div>
          <div style={{ marginTop: 4 }}>100% Offline Capable</div>
        </div>
      </div>

      {/* Sim Mode Buttons */}
      <div style={{ display: "flex", gap: 10, marginBottom: 16 }}>
        <span style={{ fontSize: 11, color: "#555", alignSelf: "center" }}>SIMULATE:</span>
        {["normal", "warning", "fault"].map(m => {
          const colors: Record<string, string> = { normal: "#00D4AA", warning: "#FFD166", fault: "#FF4444" };
          const active = simMode === m;
          return (
            <button key={m} onClick={() => setSimMode(m)} style={{
              padding: "6px 18px", borderRadius: 8, border: `1px solid ${colors[m]}`,
              cursor: "pointer", fontWeight: "bold", fontSize: 12,
              fontFamily: "monospace",
              background: active ? colors[m] : "transparent",
              color: active ? "#000" : colors[m],
              transition: "all 0.2s"
            }}>
              {m.toUpperCase()}
            </button>
          );
        })}
      </div>

      {/* Charts Grid */}
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12, marginBottom: 16 }}>
        {[
          { key: "vib",   label: "Vibration (g)",    color: "#00D4AA", unit: "g" },
          { key: "score", label: "Anomaly Score",     color: "#FF4444", unit: ""  },
          { key: "temp",  label: "Temperature (°C)",  color: "#FFD166", unit: "°C"},
          { key: "curr",  label: "Current (A)",       color: "#A78BFA", unit: "A" },
        ].map(({ key, label, color }) => (
          <div key={key} style={{ background: "#0D1B2E", borderRadius: 10, padding: "12px 14px" }}>
            <div style={{ color, fontSize: 11, fontWeight: "bold", marginBottom: 6 }}>{label}</div>
            <ResponsiveContainer width="100%" height={100}>
              <LineChart data={history}>
                <XAxis dataKey="t" hide />
                <YAxis width={38} tick={{ fill: "#444", fontSize: 9 }} />
                <Tooltip
                  contentStyle={{ background: "#111", border: `1px solid ${color}`, fontSize: 11 }}
                  labelStyle={{ color: "#888" }}
                />
                <Line type="monotone" dataKey={key} stroke={color} dot={false} strokeWidth={1.5} isAnimationActive={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        ))}
      </div>

      {/* Alert Log */}
      <div style={{ background: "#0D1B2E", borderRadius: 10, padding: "12px 14px" }}>
        <div style={{ fontSize: 11, fontWeight: "bold", color: "#FF4444", marginBottom: 8 }}>
          🚨 ALERT LOG ({alerts.length})
        </div>
        <div style={{ maxHeight: 140, overflowY: "auto" }}>
          {alerts.length === 0
            ? <div style={{ color: "#333", fontSize: 11 }}>No alerts detected yet — system nominal.</div>
            : alerts.map((a, i) => (
              <div key={i} style={{
                fontSize: 11, padding: "3px 0",
                color: a.includes("FAULT") ? "#FF8888" : "#FFD166",
                borderBottom: "1px solid #111"
              }}>{a}</div>
            ))
          }
        </div>
      </div>

      {/* Footer */}
      <div style={{ marginTop: 12, fontSize: 10, color: "#2a3a4a", textAlign: "center" }}>
        FactoryMind Edge — Tata Technologies InnoVent-27 | Abir Bose | Techno India University
      </div>
    </div>
  );
}
