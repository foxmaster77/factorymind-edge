import subprocess
import time
import os
import sys

env = os.environ.copy()
env['PYTHONIOENCODING'] = 'utf-8'

print("Starting Uvicorn...")
server = subprocess.Popen(["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"], env=env)
time.sleep(6) # Wait for server to start

for mode in ["normal", "warning", "fault"]:
    print(f"\n--- Testing {mode.upper()} ---")
    client = subprocess.Popen(["python", "send_data.py", mode], env=env)
    time.sleep(5) # Let it send data for 5 seconds
    client.terminate()
    client.wait()

print("\nStopping Uvicorn...")
server.terminate()
server.wait()
print("Tests completed.")
