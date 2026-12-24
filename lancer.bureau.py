import os
import subprocess
import sys
import time
import urllib.request
import webview

def chemin_ressource(nom_fichier):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, nom_fichier)

def attendre_serveur(url, timeout=25):
    debut = time.time()
    while time.time() - debut < timeout:
        try:
            urllib.request.urlopen(url)
            return True
        except Exception:
            time.sleep(0.4)
    return False

if __name__ == "__main__":
    app_path = chemin_ressource("app.py")
    cmd = [
        sys.executable, "-m", "streamlit", "run", app_path,
        "--server.port=8501",
        "--server.headless=true",
        "--global.developmentMode=false"
    ]
    serveur = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    try:
        if attendre_serveur("http://localhost:8501"):
            webview.create_window("Acconote — Ton Coach Scolaire", "http://localhost:8501", width=1200, height=800)
            webview.start()
    finally:
        serveur.terminate()
