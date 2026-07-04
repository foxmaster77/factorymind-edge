import tensorflow as tf
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, LSTM, RepeatVector, TimeDistributed, Dense
import numpy as np

print("🔧 Loading and rebuilding model with static batch size...")
SEQ_LEN = 10

# Rebuild the model with a static batch_shape of 1
inp = Input(batch_shape=(1, SEQ_LEN, 3))
enc = LSTM(64, activation='relu', return_sequences=False)(inp)
rep = RepeatVector(SEQ_LEN)(enc)
dec = LSTM(64, activation='relu', return_sequences=True)(rep)
out = TimeDistributed(Dense(3))(dec)

static_model = Model(inp, out)

# Load weights from the trained dynamic-batch model
static_model.load_weights('lstm_model.keras')

print("🔧 Converting to TFLite (without Select TF ops)...")
converter = tf.lite.TFLiteConverter.from_keras_model(static_model)
converter.optimizations = [tf.lite.Optimize.DEFAULT]
# Using native TFLite ops since shapes are now static!
tflite_model = converter.convert()

with open('model.tflite', 'wb') as f:
    f.write(tflite_model)

size_kb = len(tflite_model) / 1024
print(f"✅ model.tflite saved — Size: {size_kb:.1f} KB")
print("✅ Conversion complete! Ready for edge deployment.")
