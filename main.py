from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import numpy as np
import tensorflow as tf
import pickle
import time

app = FastAPI(title="FactoryMind Edge API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

# Load everything at startup
print("🔧 Loading TFLite model...")
interpreter = tf.lite.Interpreter(model_path="model.tflite")
interpreter.allocate_tensors()
input_details  = interpreter.get_input_details()
output_details = interpreter.get_output_details()

scaler    = pickle.load(open('scaler.pkl', 'rb'))
threshold = float(np.load('threshold.npy'))

SEQ_LEN = 10
buffer  = []

print(f"✅ Ready! Threshold: {threshold:.6f}")

class SensorReading(BaseModel):
    vibration:   float
    temperature: float
    current:     float

def run_inference(sequence):
    scaled = scaler.transform(sequence)
    inp    = scaled.reshape(1, SEQ_LEN, 3).astype(np.float32)
    interpreter.set_tensor(input_details[0]['index'], inp)
    interpreter.invoke()
    out   = interpreter.get_tensor(output_details[0]['index'])
    error = float(np.mean(np.abs(out - inp)))
    return error

@app.get("/")
def root():
    return {"project": "FactoryMind Edge", "status": "running"}

@app.get("/health")
def health():
    return {"status": "ok", "threshold": threshold}

@app.post("/sensor")
def receive_sensor(data: SensorReading):
    start   = time.time()
    reading = [data.vibration, data.temperature, data.current]
    buffer.append(reading)

    if len(buffer) > SEQ_LEN:
        buffer.pop(0)

    if len(buffer) < SEQ_LEN:
        return {
            "state":      "WARMING_UP",
            "score":      0,
            "threshold":  threshold,
            "latency_ms": 0,
            "message":    f"Collecting data... {len(buffer)}/{SEQ_LEN}"
        }

    error   = run_inference(np.array(buffer))
    latency = round((time.time() - start) * 1000, 2)

    if error < threshold:
        state = "NORMAL"
    elif error < threshold * 1.8:
        state = "WARNING"
    else:
        state = "FAULT"

    return {
        "state":      state,
        "score":      round(error, 6),
        "threshold":  round(threshold, 6),
        "latency_ms": latency,
        "readings":   {
            "vibration":   data.vibration,
            "temperature": data.temperature,
            "current":     data.current
        }
    }

@app.get("/reset")
def reset_buffer():
    buffer.clear()
    return {"message": "Buffer cleared"}
