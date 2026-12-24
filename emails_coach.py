import os
import smtplib
from email.message import EmailMessage

def generer_email_bilan_coach(profil: dict, moy_generale: float, matiere_prioritaire: str, xp_total: int) -> tuple[str, str]:
    prenom = profil.get("prenom", "Élève")
    classe = profil.get("classe", "4ème")
    objectif = str(profil.get("objectif", 16.5)).replace(".", ",")
    moy_str = str(round(moy_generale, 2)).replace(".", ",")

    sujet = f"🎓 {prenom}, ton bilan de la semaine & le conseil de ton Coach Acconote"
    corps = (
        f"Bonjour {prenom},\n\n"
        f"Voici ton point hebdomadaire sur Acconote ({classe}) :\n"
        f"• Moyenne générale actuelle : {moy_str}/20 (Cap visé : {objectif}/20)\n"
        f"• Points d'expérience cumulés : {xp_total} XP\n\n"
        f"💡 LE CONSEIL DE TON COACH (SANS PRESSION) :\n"
        f"Pour garder un bel élan cette semaine, ton coach te suggère de consacrer 10 minutes "
        f"sur {matiere_prioritaire} dans AccoEx. C'est la matière qui peut te faire progresser le plus sereinement.\n\n"
        f"📚 NOUVEAUTÉS ACCOEX :\n"
        f"De nouveaux exercices d'entraînement aux connaissances sont ajoutés régulièrement pour enrichir tes révisions.\n\n"
        f"À très vite sur Acconote !\n"
        f"L'équipe Acconote (Tu peux désactiver ces e-mails à tout moment dans ton Profil)."
    )
    return sujet, corps

def generer_email_incitation_retour(profil: dict, matiere_prioritaire: str) -> tuple[str, str]:
    prenom = profil.get("prenom", "Élève")
    sujet = f"🚀 {prenom}, ton mentor t'attend pour un défi express de 5 min !"
    corps = (
        f"Bonjour {prenom},\n\n"
        f"Cela fait quelques jours que tu n'as pas avancé sur ton parcours AccoEx.\n"
        f"Pas besoin d'une longue séance : une seule étape de 5 minutes sur {matiere_prioritaire} "
        f"suffit pour entretenir tes connaissances de base et gagner +50 XP !\n\n"
        f"Rappel : nous enrichissons régulièrement les chapitres pour t'aider à consolider tes acquis.\n\n"
        f"Bon courage et à tout de suite sur Acconote !"
    )
    return sujet, corps

def generer_email_mise_a_jour(profil: dict, titre_nouveaute: str, detail_nouveaute: str) -> tuple[str, str]:
    prenom = profil.get("prenom", "Élève")
    sujet = f"✨ Nouveauté Acconote & AccoEx : {titre_nouveaute}"
    corps = (
        f"Bonjour {prenom},\n\n"
        f"Bonne nouvelle ! Acconote & AccoEx viennent d'être mis à jour :\n"
        f"🆕 {titre_nouveaute}\n"
        f"{detail_nouveaute}\n\n"
        f"Connecte-toi dès maintenant pour découvrir ces améliorations.\n"
        f"L'équipe Acconote"
    )
    return sujet, corps

def envoyer_email_smtp(destinataire: str, sujet: str, corps: str) -> tuple[bool, str]:
    smtp_host = os.environ.get("SMTP_HOST", "").strip()
    smtp_user = os.environ.get("SMTP_USER", "").strip()
    smtp_pass = os.environ.get("SMTP_PASS", "").strip()

    if not (smtp_host and smtp_user and smtp_pass):
        return False, "Mode Aperçu (configure SMTP_HOST, SMTP_USER et SMTP_PASS pour l'envoi automatique réel)."

    try:
        msg = EmailMessage()
        msg["Subject"] = sujet
        msg["From"] = smtp_user
        msg["To"] = destinataire.strip()
        msg.set_content(corps)
        with smtplib.SMTP_SSL(smtp_host, 465) as server:
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)
        return True, f"✅ E-mail envoyé avec succès à {destinataire} !"
    except Exception as exc:
        return False, f"Erreur d'envoi SMTP : {exc}"
