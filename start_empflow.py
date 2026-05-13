import os, subprocess, sys

backend = os.path.join(os.path.dirname(__file__), "empflow", "backend")
os.chdir(backend)
subprocess.run([
    sys.executable, "-m", "uvicorn",
    "app.main:app",
    "--host", "0.0.0.0",
    "--port", "8000",
    "--reload"
])
