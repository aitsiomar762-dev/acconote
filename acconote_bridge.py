import os
import json

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BRIDGE_FILE = os.path.join(BASE_DIR, "acconote_bridge.json")

DEFAULT_DATA = {
    "eleve": "Élève Acconote",
    "niveau": "4ème",
    "note_visee": 17.5,
    "moyenne_generale": 14.2,
    "matiere_prioritaire": "📐 Mathématiques",
    "notes_par_matiere": {
        "📐 Mathématiques": [13.5, 15.0],
        "⚛️ Physique-Chimie": [14.0, 16.0],
        "🪶 Français & Philosophie": [15.5],
        "🏛️ Histoire-Géographie & EMC": [14.5],
        "🧬 SVT": [15.0],
        "💻 Technologie, SNT & NSI": [16.5],
        "🇬🇧 Anglais & LLCER": [13.0],
    },
    "xp_accoex": 750,
    "chapitres_valides": [],
}

def charger_donnees_acconote() -> dict:
    if not os.path.exists(BRIDGE_FILE):
        sauvegarder_donnees_acconote(DEFAULT_DATA)
        return DEFAULT_DATA.copy()
    try:
        with open(BRIDGE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        for k, v in DEFAULT_DATA.items():
            if k not in data:
                data[k] = v
        return data
    except Exception:
        return DEFAULT_DATA.copy()

def sauvegarder_donnees_acconote(data: dict) -> None:
    with open(BRIDGE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def formater_note_fr(note: float) -> str:
    return f"{note:.1f}".replace(".", ",") + "/20"

def synchroniser_progres_accoex(xp_total: int, chapitre_valide: str = None) -> None:
    data = charger_donnees_acconote()
    data["xp_accoex"] = xp_total
    if chapitre_valide and chapitre_valide not in data["chapitres_valides"]:
        data["chapitres_valides"].append(chapitre_valide)
    sauvegarder_donnees_acconote(data)
