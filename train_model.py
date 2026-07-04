import numpy as np
import pandas as pd
import pickle
from sklearn.preprocessing import MinMaxScaler
import tensorflow as tf
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, LSTM, RepeatVector, TimeDistributed, Dense
from tensorflow.keras.callbacks import EarlyStopping

print("🔧 Loading data...")
df = pd.read_csv('motor_data.csv')
features = ['vibration', 'temperature', 'current']

# Normalize
scaler = MinMaxScaler()
df[features] = scaler.fit_transform(df[features])
pickle.dump(scaler, open('scaler.pkl', 'wb'))
print("✅ Scaler saved")

# Use ONLY normal data for training (unsupervised)
normal_data = df[df['label'] == 0][features].values
SEQ_LEN = 10

def make_sequences(data, seq_len):
    return np.array([data[i:i+seq_len] for i in range(len(data) - seq_len)])

X_train = make_sequences(normal_data, SEQ_LEN)
print(f"✅ Training sequences shape: {X_train.shape}")

# Build LSTM Autoencoder
inp = Input(shape=(SEQ_LEN, 3))
enc = LSTM(64, activation='relu', return_sequences=False)(inp)
rep = RepeatVector(SEQ_LEN)(enc)
dec = LSTM(64, activation='relu', return_sequences=True)(rep)
out = TimeDistributed(Dense(3))(dec)

model = Model(inp, out)
model.compile(optimizer='adam', loss='mse')
model.summary()

# Train
early_stop = EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True)
history = model.fit(
    X_train, X_train,
    epochs=50,
    batch_size=64,
    validation_split=0.1,
    callbacks=[early_stop],
    verbose=1
)

model.save('lstm_model.keras')
print("✅ Model saved as lstm_model.keras")

# Calculate threshold on normal data
X_pred = model.predict(X_train)
errors = np.mean(np.abs(X_pred - X_train), axis=(1, 2))
threshold = float(np.percentile(errors, 95))
np.save('threshold.npy', threshold)
print(f"✅ Threshold saved: {threshold:.6f}")

# Quick validation
all_data = df[features].values
X_all = make_sequences(all_data, SEQ_LEN)
labels = df['label'].values[SEQ_LEN:]
X_all_pred = model.predict(X_all)
all_errors = np.mean(np.abs(X_all_pred - X_all), axis=(1, 2))
predicted_fault = (all_errors > threshold).astype(int)
actual_fault = (labels > 0).astype(int)
accuracy = np.mean(predicted_fault == actual_fault)
print(f"\n🎯 Detection Accuracy: {accuracy*100:.2f}%")
print("✅ Training complete!")
