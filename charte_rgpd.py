import streamlit as st

TEXTE_POLITIQUE_CONFIDENTIALITE = """
### POLITIQUE DE CONFIDENTIALITÉ — Acconote & AccoEx
**Dernière mise à jour :** 25 décembre 2026

#### 1. Présentation
**Acconote** accompagne les élèves dans leur parcours scolaire (suivi des notes, calcul des moyennes, compétences, emploi du temps et progression) et intègre **AccoEx**, un module d'exercices interactifs et gamifiés (6ème à Terminale). La protection de la vie privée des élèves mineurs constitue une priorité absolue.

#### 2. Données collectées & Liaison ENT / Pronote (Minimisation RGPD)
* **Données du compte :** Prénom/pseudonyme, adresse e-mail, classe, établissement visé et objectif de moyenne.
* **Données scolaires & Pronote :** Notes, coefficients, compétences et emploi du temps saisis par l'élève ou importés via son ENT / Pronote à sa demande explicite. **Les identifiants et mots de passe ENT/Pronote ne sont jamais enregistrés ni stockés par Acconote.**
* **Données AccoEx :** Exercices réalisés, compétences validées, vies et points d'expérience (XP).

#### 3. Utilisation & Engagement bienveillant
Les données servent uniquement au suivi pédagogique personnalisé. **Les résultats scolaires ne sont jamais rendus publics, jamais vendus, et ne servent jamais à cibler des publicités** (conformité mineurs / CNIL).

#### 4. Durées de conservation & Vos droits (RGPD)
* Vos données scolaires sont conservées tant que votre espace est actif et supprimables **en un clic** à tout moment depuis l'onglet **Profil** (droit à l'effacement).
* Réclamation possible auprès de la **CNIL** : [www.cnil.fr/fr/plaintes](https://cnil.fr).
"""

def afficher_ecran_acceptation_charte():
    """Écran d'accueil vitrine pertinent + validation RGPD rapide avant l'espace élève."""
    st.markdown(
        """
        <style>
        html, body, [data-testid="stAppViewContainer"] {
            background: linear-gradient(155deg, #0F172A 0%, #1E1B4B 48%, #311068 100%) !important;
            color: #FFFFFF !important;
        }
        [data-testid="stHeader"] { background: transparent !important; }
        .block-container { max-width: 510px !important; padding-top: 1.1rem !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    hero_html = (
        '<div style="background:linear-gradient(135deg,#4C1D95 0%,#6D28D9 52%,#2563EB 100%);'
        'border:2px solid #38BDF8;border-radius:26px;padding:22px 18px;color:#FFFFFF;text-align:center;'
        'box-shadow:0 16px 36px rgba(15,23,42,0.45);margin-bottom:14px;">'
        '<div style="display:inline-block;background:rgba(255,255,255,0.18);border:1px solid rgba(255,255,255,0.35);'
        'padding:4px 12px;border-radius:999px;font-size:11px;font-weight:800;letter-spacing:0.5px;margin-bottom:8px;">'
        '🎓 COLLÈGE & LYCÉE • 6ÈME À TERMINALE'
        '</div>'
        '<div style="font-size:27px;font-weight:900;line-height:1.15;margin-bottom:6px;">Acconote & AccoEx</div>'
        '<div style="font-size:13.5px;color:#E0E7FF;line-height:1.45;">'
        'Ton coach scolaire tout-en-un : relie ton <b>ENT / Pronote</b>, visualise ta moyenne en direct et progresse sur <b>220+ exercices interactifs</b>.'
        '</div>'
        '</div>'
    )
    st.markdown(hero_html, unsafe_allow_html=True)

    features_html = (
        '<div style="display:grid;grid-template-columns:1fr;gap:9px;margin-bottom:14px;">'
        '<div style="background:rgba(255,255,255,0.09);border:1px solid rgba(255,255,255,0.18);border-radius:18px;padding:12px 14px;display:flex;align-items:center;gap:12px;">'
        '<div style="font-size:24px;">🦋</div>'
        '<div><div style="font-weight:800;font-size:13.5px;color:#FDE047;">Suivi Pronote & ENT en 1 clic</div>'
        '<div style="font-size:12px;color:#E2E8F0;">Moyennes pondérées, pastilles de compétences et emploi du temps synchronisés.</div></div>'
        '</div>'
        '<div style="background:rgba(255,255,255,0.09);border:1px solid rgba(255,255,255,0.18);border-radius:18px;padding:12px 14px;display:flex;align-items:center;gap:12px;">'
        '<div style="font-size:24px;">🚀</div>'
        '<div><div style="font-weight:800;font-size:13.5px;color:#6EE7B7;">Parcours 3D AccoEx (6ème ➔ Terminale)</div>'
        '<div style="font-size:12px;color:#E2E8F0;">Étapes progressives, schémas SVG, fiches méthodes 👑 et trophées par chapitre.</div></div>'
        '</div>'
        '<div style="background:rgba(255,255,255,0.09);border:1px solid rgba(255,255,255,0.18);border-radius:18px;padding:12px 14px;display:flex;align-items:center;gap:12px;">'
        '<div style="font-size:24px;">🔮</div>'
        '<div><div style="font-weight:800;font-size:13.5px;color:#BAE6FD;">Coach IA & Simulation rapide</div>'
        '<div style="font-size:12px;color:#E2E8F0;">Teste une note fictive sur ta courbe avant ton contrôle, sans toucher à ton vrai bulletin.</div></div>'
        '</div>'
        '</div>'
    )
    st.markdown(features_html, unsafe_allow_html=True)

    with st.expander("📜 Lire la Politique de Confidentialité complète (RGPD & Mineurs)"):
        st.markdown(TEXTE_POLITIQUE_CONFIDENTIALITE)

    with st.form("form_validation_charte"):
        st.caption("🛡️ **Protection RGPD :** Tes notes et identifiants ENT ne sont jamais vendus ni stockés en clair.")
        ok_rgpd = st.checkbox("✅ J'accepte la Politique de Confidentialité d'Acconote & AccoEx (RGPD).")
        ok_age = st.checkbox("👨‍👩‍👧 J'ai 15 ans ou plus, ou j'ai l'accord d'un parent / responsable légal.")

        if st.form_submit_button("🚀 Entrer dans mon espace Acconote ➔", type="primary", use_container_width=True):
            if ok_rgpd and ok_age:
                st.session_state["charte_acceptee"] = True
                st.rerun()
            else:
                st.error("⚠️ Coche les deux cases ci-dessus pour accéder à ton espace.")
