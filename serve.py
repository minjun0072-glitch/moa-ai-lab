"""Run both services together. Only publish the API to a trusted network."""
import os,sys,time,subprocess
from pathlib import Path

if __name__ == '__main__':
    os.chdir(Path(__file__).resolve().parent)
    os.environ['MOA_API_URL']='http://127.0.0.1:8000'
    api=subprocess.Popen([sys.executable,'-m','uvicorn','backend.main:app','--host','0.0.0.0','--port','8000','--no-access-log'])
    ui=None
    try:
        ui=subprocess.Popen([sys.executable,'-m','streamlit','run','app.py','--server.headless=true',
                            '--server.port','8501','--server.address','0.0.0.0'])
        while api.poll() is None and ui.poll() is None:time.sleep(.5)
    except KeyboardInterrupt:pass
    finally:
        for p in (ui,api):
            if p and p.poll() is None:p.terminate()
