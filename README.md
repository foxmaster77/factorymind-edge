# ⚡ FactoryMind Edge

**Real-Time Edge AI for Predictive Maintenance & Anomaly Detection in Industrial Heavy Machinery**

Built for **Tata Technologies InnoVent-27** | Theme: AI at the Edge — Industrial Heavy Machinery

---

## 🎯 The Problem

- **47%** of industrial machine failures give zero warning before occurring
- **₹3.2 Crore** lost per hour of unplanned downtime in the IHM sector
- Cloud-based AI solutions have **8–12 second** latency — too slow for safety-critical alerts
- Traditional SCADA systems cost **₹15–50 Lakh** to set up

## 💡 The Solution

**FactoryMind Edge** is an on-device AI system that detects machine anomalies in real-time — **without any cloud dependency**. It runs entirely on a Raspberry Pi 4, using a quantized LSTM Autoencoder to monitor vibration, temperature, and current data, flagging anomalies in under 200ms.

| Metric | FactoryMind Edge |
|---|---|
| Response Time | **< 200ms** |
| Detection Accuracy | **94%+** |
| Hardware Cost | **~₹5,290** |
| Works Offline | **✅ Yes** |
| Cloud Dependency | **❌ None** |

---

## 🏗️ System Architecture

```
[Sensors] → [Edge Device: Raspberry Pi 4] → [LSTM Model + FastAPI] → [React Dashboard]
 Vibration      TFLite Inference (<15ms)        Local REST API         Live Charts
 Temperature    Anomaly Scoring                                        Alert Log
 Current                                        ↓ (optional)
                                            [AWS IoT Core Sync]
```

**Layer 1 — Sensors:** MPU6050 (vibration), DS18B20 (temperature), ACS712 (current)
**Layer 2 — Edge Processing:** Raspberry Pi 4 running TFLite + FastAPI, fully offline
**Layer 3 — Output:** React dashboard + optional AWS IoT Core sync when online

---

## 🧠 How It Works

1. **Data Simulation** — Python script generates realistic sensor data for Normal, Warning, and Fault states
2. **Model Training** — An LSTM Autoencoder is trained *only* on normal operating data (unsupervised learning)
3. **Anomaly Detection** — The model calculates a reconstruction error; high error = anomaly
4. **Edge Deployment** — Model is quantized to TensorFlow Lite (~90KB) for fast on-device inference
5. **Live Monitoring** — FastAPI backend serves predictions to a real-time React dashboard

---

## 🛠️ Tech Stack

**AI / ML:** TensorFlow, Keras, TensorFlow Lite, scikit-learn, NumPy
**Backend:** FastAPI, Python 3.11, MQTT
**Frontend:** React, Vite, Recharts
**Edge Hardware:** Raspberry Pi 4, MPU6050, DS18B20, ACS712
**Cloud (optional):** AWS IoT Core, AWS S3

---

## 📁 Project Structure

```
factorymind-edge/
├── simulate_motor.py       # Generates training data (Normal/Warning/Fault states)
├── train_model.py          # Trains the LSTM Autoencoder
├── convert_tflite.py       # Converts model to TensorFlow Lite for edge deployment
├── main.py                 # FastAPI backend serving real-time predictions
├── send_data.py            # Sensor simulator for testing the API
├── motor_data.csv          # Generated training dataset
├── lstm_model.keras        # Trained Keras model
├── model.tflite            # Quantized edge-ready model
├── scaler.pkl              # Feature normalization scaler
├── threshold.npy           # Anomaly detection threshold
└── dashboard/               # React live monitoring dashboard
    └── src/App.jsx
```

---

## 🚀 Running the Project

```bash
# 1. Install dependencies
pip install tensorflow scikit-learn numpy pandas matplotlib fastapi uvicorn requests

# 2. Generate training data
python simulate_motor.py

# 3. Train the LSTM model
python train_model.py

# 4. Convert to TensorFlow Lite
python convert_tflite.py

# 5. Start the backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# 6. In a new terminal, simulate sensor data
python send_data.py normal    # or 'warning' or 'fault'

# 7. Run the dashboard
cd dashboard
npm install
npm run dev
```

Then open `http://localhost:5173` to view the live dashboard.

---

## 📊 Live Dashboard

The React dashboard displays:
- Real-time status (NORMAL / WARNING / FAULT)
- Live sensor graphs (vibration, temperature, current, anomaly score)
- Alert log with timestamps
- Inference latency tracking

---

## 🌍 Market Impact

- **$23.5B** global predictive maintenance market by 2027
- **4,200+** large IHM factories in India need this modernization
- **63,000+** SME manufacturing units currently have zero access to predictive maintenance due to cost and connectivity barriers
- FactoryMind Edge removes both barriers — offline-first, ₹5,290 total cost

---

## 👤 About

**Abir Bose**
B.Tech AIML, Techno India University, Kolkata (2027 Batch)

- YouTube: [@abirbose9](https://youtube.com/@abirbose9)
- GitHub: [foxmaster77](https://github.com/foxmaster77)
- HuggingFace: tiny2520tots

---

## 📜 License

This project was built for Tata Technologies InnoVent-27 hackathon submission.
