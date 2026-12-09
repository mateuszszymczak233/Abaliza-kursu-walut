import subprocess
import sys
import time

import webview

proc = subprocess.Popen([
    sys.executable, "-m", "streamlit", "run", "app.py",
    "--server.port", "8501",
    "--server.headless", "true",
])
time.sleep(4)

webview.create_window("Kurs waluty", "http://localhost:8501",
                      width=1280, height=800)
webview.start()
proc.terminate()