import streamlit as st

TEXTE_POLITIQUE_CONFIDENTIALITE = """
### POLITIQUE DE CONFIDENTIALITÉ — Acconote & AccoEx
**Dernière mise à jour :** 23 décembre 2026

#### 1. Présentation
**Acconote** accompagne les élèves dans leur parcours scolaire (suivi des notes, calcul des moyennes, compétences, emploi du temps et progression) et intègre **AccoEx**, un module d'exercices interactifs et gamifiés. La protection de la vie privée des élèves mineurs constitue une priorité absolue.

#### 2. Données collectées & Liaison ENT / Pronote (Minimisation RGPD)
* **Données du compte :** Prénom/pseudonyme, adresse e-mail (pour l'envoi du bilan hebdomadaire et des nouveautés), classe, établissement visé et objectif de moyenne.
* **Données scolaires & Pronote :** Notes, coefficients, compétences et emploi du temps saisis par l'élève ou importés via son ENT / Pronote à sa demande explicite. **Les identifiants et mots de passe ENT/Pronote ne sont jamais enregistrés ni stockés par Acconote.**
* **Données AccoEx :** Exercices réalisés, compétences validées, vies et points d'expérience (XP).

#### 3. Utilisation & Engagement bienveillant
Les données servent uniquement au suivi pédagogique personnalisé. **Les résultats scolaires ne sont jamais rendus publics, jamais vendus, et ne servent jamais à cibler des publicités** (conformité mineurs / CNIL).

#### 4. Durées de conservation & Vos droits (RGPD)
* Vos données scolaires sont conservées tant que votre espace est actif et supprimables **en un clic** à tout moment depuis l'onglet **Profil** (droit à l'effacement).
* Réclamation possible auprès de la **CNIL** : [www.cnil.fr/fr/plaintes](https://cnil.fr).
"""

def afficher_ecran_acceptation_charte():
    """Oblige l'acceptation de la charte RGPD et de l'accord parental (-15 ans) avant d'entrer."""
    st.markdown(
        '<div style="background:linear-gradient(135deg,#1E1B4B 0%,#4C1D95 60%,#2563EB 100%);'
        'border:2px solid #38BDF8;border-radius:24px;padding:20px;color:#FFFFFF;text-align:center;margin-bottom:14px;'
        'box-shadow:0 12px 28px rgba(30,27,75,0.35);">'
        '<div style="font-size:36px;">🛡️</div>'
        '<div style="font-size:21px;font-weight:900;margin-top:4px;">Charte de Confidentialité & Protection des Élèves</div>'
        '<div style="font-size:12.5px;color:#BAE6FD;margin-top:4px;">Étape obligatoire avant la connexion ENT / Pronote, Acconote & AccoEx</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        st.markdown(TEXTE_POLITIQUE_CONFIDENTIALITE)

    with st.form("form_validation_charte"):
        ok_rgpd = st.checkbox("✅ J'ai lu et j'accepte la Politique de Confidentialité d'Acconote & Acconote+ (RGPD).")
        ok_age = st.checkbox("👨‍👩‍👧 Je confirme avoir 15 ans ou plus, ou avoir obtenu l'accord d'un parent / responsable légal.")

        if st.form_submit_button("🔒 Valider la charte et continuer ➔", type="primary", use_container_width=True):
            if ok_rgpd and ok_age:
                st.session_state["charte_acceptee"] = True
                st.rerun()
            else:
                st.error("⚠️ Tu dois cocher les deux cases obligatoires pour continuer.")
