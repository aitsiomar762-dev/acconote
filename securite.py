import re
import html
from datetime import datetime, timedelta
import streamlit as st

MAX_TENTATIVES_LOGIN = 5
DUREE_BLOCAGE_MINUTES = 5

def nettoyer_texte(valeur: str, longueur_max: int = 120) -> str:
    """Nettoie et échappe toute entrée utilisateur contre les injections HTML/XSS."""
    if not valeur:
        return ""
    propre = str(valeur).strip()[:longueur_max]
    return html.escape(propre, quote=True)

def valider_email_strict(email: str) -> bool:
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, (email or "").strip()))

def valider_robustesse_mdp(mdp: str) -> tuple[bool, str]:
    """Vérifie que le mot de passe comporte au moins 6 caractères, 1 lettre et 1 chiffre."""
    if not mdp or len(mdp) < 6:
        return False, "Le mot de passe doit contenir au moins 6 caractères."
    if not re.search(r"[A-Za-z]", mdp) or not re.search(r"[0-9]", mdp):
        return False, "Le mot de passe doit contenir au moins une lettre et un chiffre."
    return True, "Mot de passe valide."

def verifier_blocage_bruteforce(identifiant: str) -> tuple[bool, str]:
    """Vérifie si un compte est temporairement verrouillé suite à trop d'essais."""
    cle = f"sec_tentatives_{identifiant.strip().lower()}"
    etat = st.session_state.get(cle, {"nb": 0, "bloque_jusqua": None})
    if etat.get("bloque_jusqua"):
        limite = datetime.fromisoformat(etat["bloque_jusqua"])
        if datetime.now() < limite:
            restant = int((limite - datetime.now()).total_seconds() // 60) + 1
            return True, f"🛡️ Sécurité : trop de tentatives. Réessaie dans {restant} minute(s)."
        st.session_state[cle] = {"nb": 0, "bloque_jusqua": None}
    return False, ""

def enregistrer_echec_login(identifiant: str):
    cle = f"sec_tentatives_{identifiant.strip().lower()}"
    etat = st.session_state.get(cle, {"nb": 0, "bloque_jusqua": None})
    etat["nb"] = etat.get("nb", 0) + 1
    if etat["nb"] >= MAX_TENTATIVES_LOGIN:
        etat["bloque_jusqua"] = (datetime.now() + timedelta(minutes=DUREE_BLOCAGE_MINUTES)).isoformat()
    st.session_state[cle] = etat

def reinitialiser_tentatives_login(identifiant: str):
    cle = f"sec_tentatives_{identifiant.strip().lower()}"
    st.session_state[cle] = {"nb": 0, "bloque_jusqua": None}
