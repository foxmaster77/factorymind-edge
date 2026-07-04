import numpy as np
import pandas as pd

np.random.seed(42)

def generate(state, n):
    if state == 0:  # Normal
        vib  = np.random.normal(0.20, 0.05, n)
        temp = np.random.normal(45.0, 2.0,  n)
        curr = np.random.normal(5.00, 0.30, n)
    elif state == 1:  # Warning
        vib  = np.random.normal(0.60, 0.10, n)
        temp = np.random.normal(62.0, 3.0,  n)
        curr = np.random.normal(7.00, 0.50, n)
    else:  # Fault
        vib  = np.random.normal(1.40, 0.20, n)
        temp = np.random.normal(78.0, 4.0,  n)
        curr = np.random.normal(11.0, 0.80, n)
    return pd.DataFrame({
        'vibration':   vib,
        'temperature': temp,
        'current':     curr,
        'label':       state
    })

normal  = generate(0, 10000)
warning = generate(1, 2500)
fault   = generate(2, 1250)

df = pd.concat([normal, warning, fault], ignore_index=True)
df = df.sample(frac=1, random_state=42).reset_index(drop=True)
df.to_csv('motor_data.csv', index=False)

print(f"✅ Done! Total rows: {len(df)}")
print(df['label'].value_counts())
print(df.describe())
