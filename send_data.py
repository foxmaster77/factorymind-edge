import requests
import time
import random
import sys

mode = sys.argv[1] if len(sys.argv) > 1 else "normal"

profiles = {
    "normal":  {"vib": 0.20, "temp": 45.0, "curr": 5.0},
    "warning": {"vib": 0.60, "temp": 62.0, "curr": 7.0},
    "fault":   {"vib": 1.40, "temp": 78.0, "curr": 11.0},
}

if mode not in profiles:
    print("Usage: python send_data.py [normal|warning|fault]")
    sys.exit(1)

p = profiles[mode]
print(f"🚀 Sending {mode.upper()} data to API... (Ctrl+C to stop)\n")

while True:
    payload = {
        "vibration":   round(p["vib"]  + random.gauss(0, 0.03), 4),
        "temperature": round(p["temp"] + random.gauss(0, 1.0),  2),
        "current":     round(p["curr"] + random.gauss(0, 0.2),  3),
    }
    try:
        r    = requests.post("http://localhost:8000/sensor", json=payload, timeout=2)
        data = r.json()
        state = data.get("state", "?")
        score = data.get("score", 0)
        lat   = data.get("latency_ms", 0)

        emoji = "✅" if state == "NORMAL" else "⚠️" if state == "WARNING" else "🚨" if state == "FAULT" else "⏳"
        print(f"{emoji} {state:12} | Score: {score:.6f} | Latency: {lat}ms | Vib: {payload['vibration']} Temp: {payload['temperature']}°C")
    except Exception as e:
        print(f"❌ API not reachable: {e}")
    time.sleep(0.3)
