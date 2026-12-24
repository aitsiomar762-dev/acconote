import os
import sys
import threading
import time
import urllib.request
import webview
from streamlit.web import cli as stcli

def chemin_ressource(nom_fichier):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, nom_fichier)

def demarrer_streamlit():
    sys.argv = [
        "streamlit", "run", chemin_ressource("app.py"),
        "--server.port=8501",
        "--server.headless=true",
        "--global.developmentMode=false"
    ]
    stcli.main()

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
    t = threading.Thread(target=demarrer_streamlit, daemon=True)
    t.start()

    if attendre_serveur("http://localhost:8501"):
        webview.create_window("Acconote — Ton Coach Scolaire", "http://localhost:8501", width=1200, height=800)
        webview.start()
