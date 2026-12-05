"""
Quick smoke test: launches the compiled EXE, waits 6 seconds, verifies it is still running.
"""
import subprocess
import sys
import time
import os

EXE = r"C:\Users\tharu\.gemini\antigravity-ide\scratch\NewPremierCNC_StudentManagement\dist\NewPremierCNC_StudentManagement\NewPremierCNC_StudentManagement.exe"

if not os.path.exists(EXE):
    print(f"[FAIL] EXE not found at: {EXE}")
    sys.exit(1)

print(f"[INFO] Launching EXE: {EXE}")
p = subprocess.Popen([EXE])
print(f"[INFO] EXE started with PID: {p.pid}")

# Wait for the app to initialise
time.sleep(6)

rc = p.poll()
if rc is None:
    print(f"[PASS] EXE is still running after 6 seconds (PID {p.pid}) — no crash detected.")
    p.terminate()
    print("[INFO] EXE process terminated after test.")
    sys.exit(0)
else:
    print(f"[FAIL] EXE exited prematurely with return code: {rc}")
    sys.exit(1)
