import os
import json
import hmac
import hashlib
import secrets
from datetime import datetime, timedelta, timezone
import streamlit as st

FICHIER_LOCAL_COMPTES = "comptes_acconote.json"

def _get_supabase_client():
    url = os.environ.get("SUPABASE_URL", "").strip()
    key = os.environ.get("SUPABASE_KEY", "").strip()
    if not url or not key:
        try:
            url = st.secrets.get("SUPABASE_URL", "").strip()
            key = st.secrets.get("SUPABASE_KEY", "").strip()
        except Exception:
            url, key = "", ""
    if not url or not key or "hapfkcusbbgenidzfpsx" not in url:
        return None
    try:
        from supabase import create_client
        return create_client(url, key)
    except Exception:
        return None

def _hash_password(password: str, salt: str) -> str:
    return hashlib.sha256(f"{salt}:{password}".encode("utf-8")).hexdigest()

def _charger_comptes_locaux() -> dict:
    if not os.path.exists(FICHIER_LOCAL_COMPTES):
        return {}
    try:
        with open(FICHIER_LOCAL_COMPTES, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def _sauvegarder_comptes_locaux(data: dict):
    try:
        with open(FICHIER_LOCAL_COMPTES, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

def enregistrer_compte_email(email: str, mot_de_passe: str, profil: dict, notes: dict) -> tuple[bool, str]:
    email_norm = email.strip().lower()
    salt = secrets.token_hex(16)
    pwd_hash = _hash_password(mot_de_passe, salt)

    sb = _get_supabase_client()
    if sb is not None:
        try:
            existant = sb.table("comptes_acconote").select("email").eq("email", email_norm).execute()
            if existant.data:
                return False, "Un compte existe déjà avec cette adresse e-mail."
            sb.table("comptes_acconote").insert({
                "email": email_norm,
                "password_hash": pwd_hash,
                "salt": salt,
                "profil": profil,
                "notes": notes,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }).execute()
            return True, "Compte créé avec succès !"
        except Exception:
            return False, "Impossible de joindre la base cloud. Vérifie SUPABASE_URL et SUPABASE_KEY."

    comptes = _charger_comptes_locaux()
    if email_norm in comptes:
        return False, "Un compte existe déjà avec cette adresse e-mail."
    comptes[email_norm] = {
        "email": email_norm,
        "password_hash": pwd_hash,
        "salt": salt,
        "profil": profil,
        "notes": notes,
        "reset_code": None,
        "reset_expires": None,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    _sauvegarder_comptes_locaux(comptes)
    return True, "Compte créé avec succès !"

    def verifier_connexion_email(email: str, mot_de_passe: str) -> tuple[
        bool,
        str,
        dict | None
    ]:
        email_norm = email.strip().lower()
        if not email_norm or not mot_de_passe:
            return False, "Merci de renseigner ton e-mail et ton mot de passe.", None

        sb = _get_supabase_client()
        if sb is not None:
            try:
                res = sb.table("comptes_acconote").select("*").eq(
                    "email",
                    email_norm
                ).execute()
                if not res.data:
                    return False, "Aucun compte trouvé avec cette adresse e-mail.", None
                row = res.data[0]
                sel_db = row.get("salt") or ""
                hash_db = row.get("password_hash") or ""
                if not sel_db or not hash_db:
                    return False, "Compte incomplet : utilise « Mot de passe oublié » (via ENT) ou recrée ton compte.", None
                attendu = _hash_password(mot_de_passe, sel_db)
                if not hmac.compare_digest(attendu, hash_db):
                    return False, "Mot de passe incorrect.", None
                return True, "Connexion réussie !", {
                    "profil": row.get("profil") or {},
                    "notes": row.get("notes") or {},
                }
            except Exception:
                return False, "Impossible de joindre la base cloud. Vérifie SUPABASE_URL et SUPABASE_KEY.", None

        comptes = _charger_comptes_locaux()
        row = comptes.get(email_norm)
        if not row:
            return False, "Aucun compte trouvé avec cette adresse e-mail.", None
        sel_db = row.get("salt") or ""
        hash_db = row.get("password_hash") or ""
        if not sel_db or not hash_db:
            return False, "Compte incomplet : utilise « Mot de passe oublié ».", None
        attendu = _hash_password(mot_de_passe, sel_db)
        if not hmac.compare_digest(attendu, hash_db):
            return False, "Mot de passe incorrect.", None
        return True, "Connexion réussie !", {
            "profil": row.get("profil") or {},
            "notes": row.get("notes") or {},
        }
    if not email:
        return
    email_norm = email.strip().lower()
    payload = {
        "profil": profil,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    if notes is not None:
        payload["notes"] = notes

    sb = _get_supabase_client()
    if sb is not None:
        try:
            sb.table("comptes_acconote").update(payload).eq("email", email_norm).execute()
            return
        except Exception:
            pass

    comptes = _charger_comptes_locaux()
    if email_norm in comptes:
        comptes[email_norm]["profil"] = profil
        if notes is not None:
            comptes[email_norm]["notes"] = notes
        comptes[email_norm]["updated_at"] = payload["updated_at"]
        _sauvegarder_comptes_locaux(comptes)

def reinitialiser_mdp_via_ent(email: str, ent_nom: str, id_ent: str, mdp_ent: str, nouveau_mdp: str) -> tuple[bool, str]:
    from pronote_sync import connecter_ent_direct_papillon

    email_norm = email.strip().lower()
    if not email_norm or not id_ent.strip() or not mdp_ent.strip() or not nouveau_mdp:
        return False, "Tous les champs sont obligatoires."

    ok_ent, msg_ent, _, _, _ = connecter_ent_direct_papillon(ent_nom, id_ent, mdp_ent)
    if not ok_ent:
        return False, f"Vérification ENT refusée : {msg_ent[:180]}"

    nouveau_sel = secrets.token_hex(16)
    nouveau_hash = _hash_password(nouveau_mdp, nouveau_sel)

    sb = _get_supabase_client()
    if sb is not None:
        try:
            res = sb.table("comptes_acconote").select("email").eq("email", email_norm).execute()
            if not res.data:
                return False, "Aucun compte Acconote trouvé avec cette adresse e-mail."
            sb.table("comptes_acconote").update({
                "password_hash": nouveau_hash,
                "salt": nouveau_sel,
                "reset_code": None,
                "reset_expires": None,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }).eq("email", email_norm).execute()
            return True, "✅ Identité confirmée via ton ENT ! Ton nouveau mot de passe Acconote est enregistré."
        except Exception:
            return False, "Erreur lors de la mise à jour du mot de passe dans Supabase."

    comptes = _charger_comptes_locaux()
    row = comptes.get(email_norm)
    if not row:
        return False, "Aucun compte Acconote trouvé avec cette adresse e-mail."
    row["password_hash"] = nouveau_hash
    row["salt"] = nouveau_sel
    row["reset_code"] = None
    row["reset_expires"] = None
    row["updated_at"] = datetime.now(timezone.utc).isoformat()
    _sauvegarder_comptes_locaux(comptes)
    return True, "✅ Identité confirmée via ton ENT ! Ton nouveau mot de passe Acconote est enregistré."

def demander_code_recuperation(email: str) -> tuple[bool, str, str | None]:
    email_norm = email.strip().lower()
    if not email_norm:
        return False, "Merci d'indiquer ton adresse e-mail.", None

    code = f"{secrets.randbelow(1000000):06d}"
    expiration = (datetime.now(timezone.utc) + timedelta(minutes=15)).isoformat()

    sb = _get_supabase_client()
    if sb is not None:
        try:
            res = sb.table("comptes_acconote").select("email").eq("email", email_norm).execute()
            if not res.data:
                return False, "Aucun compte enregistré avec cet e-mail.", None
            sb.table("comptes_acconote").update({
                "reset_code": code,
                "reset_expires": expiration,
            }).eq("email", email_norm).execute()
            return True, "Code généré (valable 15 min).", code
        except Exception:
            return False, "Impossible de joindre Supabase.", None

    comptes = _charger_comptes_locaux()
    if email_norm not in comptes:
        return False, "Aucun compte enregistré avec cet e-mail.", None
    comptes[email_norm]["reset_code"] = code
    comptes[email_norm]["reset_expires"] = expiration
    _sauvegarder_comptes_locaux(comptes)
    return True, "Code généré (valable 15 min).", code

def reinitialiser_mot_de_passe(email: str, code: str, nouveau_mdp: str) -> tuple[bool, str]:
    email_norm = email.strip().lower()
    code_clean = code.strip()
    if not email_norm or not code_clean or not nouveau_mdp:
        return False, "Tous les champs sont obligatoires."

    nouveau_sel = secrets.token_hex(16)
    nouveau_hash = _hash_password(nouveau_mdp, nouveau_sel)

    sb = _get_supabase_client()
    if sb is not None:
        try:
            res = sb.table("comptes_acconote").select("reset_code, reset_expires").eq("email", email_norm).execute()
            if not res.data:
                return False, "Compte introuvable."
            row = res.data[0]
            if not row.get("reset_code") or row["reset_code"] != code_clean:
                return False, "Code de vérification invalide."
            if row.get("reset_expires") and datetime.now(timezone.utc) > datetime.fromisoformat(row["reset_expires"]):
                return False, "Ce code a expiré. Demande un nouveau code."
            sb.table("comptes_acconote").update({
                "password_hash": nouveau_hash,
                "salt": nouveau_sel,
                "reset_code": None,
                "reset_expires": None,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }).eq("email", email_norm).execute()
            return True, "Mot de passe mis à jour ! Tu peux maintenant te connecter."
        except Exception:
            return False, "Impossible de joindre Supabase."

    comptes = _charger_comptes_locaux()
    row = comptes.get(email_norm)
    if not row:
        return False, "Compte introuvable."
    if not row.get("reset_code") or row["reset_code"] != code_clean:
        return False, "Code de vérification invalide."
    if row.get("reset_expires") and datetime.now(timezone.utc) > datetime.fromisoformat(row["reset_expires"]):
        return False, "Ce code a expiré. Demande un nouveau code."
    row["password_hash"] = nouveau_hash
    row["salt"] = nouveau_sel
    row["reset_code"] = None
    row["reset_expires"] = None
    row["updated_at"] = datetime.now(timezone.utc).isoformat()
    _sauvegarder_comptes_locaux(comptes)
    return True, "Mot de passe mis à jour ! Tu peux maintenant te connecter."


