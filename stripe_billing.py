import os
import html
from datetime import datetime, timedelta
import streamlit as st
from acconote_bridge import charger_donnees_acconote, sauvegarder_donnees_acconote
from mentor import sauvegarder_profil

OFFRES_ACCONOTE_PLUS = {
    "annuel": {
        "nom": "Acconote+ Annuel (7 jours gratuits)",
        "prix_affiche": "34,99 €",
        "periode": "/ an après 7j gratuits",
        "montant_centimes": 3499,
        "intervalle": "year",
        "badge": "🎁 7 JOURS GRATUITS • -26,9 %",
        "detail": "0 € aujourd'hui, puis 34,99 €/an (soit 2,92 €/mois). Annulable en 1 clic.",
    },
    "mensuel": {
        "nom": "Acconote+ Mensuel (7 jours gratuits)",
        "prix_affiche": "3,99 €",
        "periode": "/ mois après 7j gratuits",
        "montant_centimes": 399,
        "intervalle": "month",
        "badge": "🎁 7 JOURS GRATUITS • Sans engagement",
        "detail": "0 € aujourd'hui, puis 3,99 €/mois. Résiliable à tout moment.",
    },
}

COMPARATIF_GRATUIT_VS_PLUS = [
    ("🚀 Parcours 3D AccoEx (6ème ➔ Terminale)", "Étapes 1 & 2 (Bases & Méthode)", "Parcours complet 6/6 + Trophées 🏆"),
    ("💖 Vies & Entraînement", "5 vies (recharge 5s)", "Vies illimitées (∞) sans interruption"),
    ("📘 Cours & Corrections", "Rappel express (aperçu)", "Fiches méthodes complètes + indices + corrigés détaillés"),
    ("📊 Suivi Pronote / ENT", "EDT du jour + 3 notes/matière", "Semaine EDT complète + toutes notes & compétences"),
    ("🎯 Coach & Orientation", "Moyenne actuelle + objectif", "Simulateur de note DS + adéquation Orientation + bilan PDF"),
    ("🎨 Thèmes & Outils", "2 ambiances visuelles", "Tous les thèmes exclusifs + calculatrice scientifique"),
]

def _get_stripe_client():
    cle = os.environ.get("STRIPE_SECRET_KEY", "").strip()
    if not cle:
        try:
            cle = st.secrets.get("STRIPE_SECRET_KEY", "").strip()
        except Exception:
            cle = ""
    if not cle:
        return None
    try:
        import stripe
        stripe.api_key = cle
        return stripe
    except ImportError:
        return None

def est_utilisateur_premium(profil: dict) -> bool:
    if st.session_state.get("acconote_plus"):
        return True
    if not profil:
        return False
    if profil.get("acconote_plus"):
        fin_essai = profil.get("fin_essai_gratuit")
        if fin_essai:
            try:
                if datetime.now() > datetime.fromisoformat(fin_essai):
                    profil["acconote_plus"] = False
                    sauvegarder_profil(profil)
                    return False
            except Exception:
                pass
        return True
    return False

def jours_restants_essai(profil: dict) -> int | None:
    if not profil or not profil.get("fin_essai_gratuit"):
        return None
    try:
        delta = datetime.fromisoformat(profil["fin_essai_gratuit"]) - datetime.now()
        return max(0, delta.days + 1)
    except Exception:
        return None

def activer_statut_premium(profil: dict, formule: str = "annuel", session_id: str = "essai_7j", est_essai: bool = True):
    """Active Acconote+ (avec période d'essai gratuit de 7 jours par défaut)."""
    st.session_state["acconote_plus"] = True
    st.session_state["accoex_vies"] = 5
    st.session_state["show_pub_modal"] = False
    st.session_state["afficher_ecran_bienvenue_plus"] = False

    fin_essai_iso = (datetime.now() + timedelta(days=7)).isoformat() if est_essai else None

    if profil is not None:
        profil["acconote_plus"] = True
        profil["formule_premium"] = formule
        profil["stripe_session_id"] = session_id
        profil["essai_utilise"] = True
        if fin_essai_iso:
            profil["fin_essai_gratuit"] = fin_essai_iso
        else:
            profil.pop("fin_essai_gratuit", None)
        sauvegarder_profil(profil)

    bridge = charger_donnees_acconote()
    bridge["acconote_plus"] = True
    bridge["formule_premium"] = formule
    sauvegarder_donnees_acconote(bridge)

def verifier_retour_paiement_stripe(profil: dict):
    params = st.query_params
    session_id = params.get("session_id")
    canceled = params.get("canceled")

    if canceled:
        st.info("Essai non activé. Tu peux continuer gratuitement ou lancer tes 7 jours offerts quand tu veux.")
        st.query_params.clear()
        return

    if not session_id or est_utilisateur_premium(profil):
        return

    stripe = _get_stripe_client()
    if stripe is None:
        return

    try:
        session = stripe.checkout.Session.retrieve(session_id)
        if session.payment_status in ("paid", "no_payment_required"):
            formule = session.metadata.get("formule", "annuel") if session.metadata else "annuel"
            activer_statut_premium(profil, formule=formule, session_id=session_id, est_essai=True)
            st.query_params.clear()
            st.balloons()
            st.success("🎁 Tes 7 jours d'essai gratuit Acconote+ sont activés !")
    except Exception as exc:
        st.error(f"Erreur de vérification Stripe : {exc}")

def creer_session_checkout_stripe(formule_cle: str, profil: dict, url_retour: str = "http://localhost:8501") -> str | None:
    stripe = _get_stripe_client()
    if stripe is None:
        return None

    offre = OFFRES_ACCONOTE_PLUS[formule_cle]
    prenom = profil.get("prenom", "Élève") if profil else "Élève"

    session = stripe.checkout.Session.create(
        mode="subscription",
        payment_method_types=["card"],
        subscription_data={"trial_period_days": 7},
        line_items=[
            {
                "price_data": {
                    "currency": "eur",
                    "product_data": {
                        "name": offre["nom"],
                        "description": f"7 jours gratuits puis abonnement Acconote+ pour {prenom}",
                    },
                    "unit_amount": offre["montant_centimes"],
                    "recurring": {"interval": offre["intervalle"]},
                },
                "quantity": 1,
            }
        ],
        metadata={"eleve": prenom, "formule": formule_cle},
        success_url=f"{url_retour}/?session_id={{CHECKOUT_SESSION_ID}}",
        cancel_url=f"{url_retour}/?canceled=1",
    )
    return session.url

def afficher_boutique_acconote_plus(profil: dict, mode_ecran_connexion: bool = False):
    est_premium = est_utilisateur_premium(profil)
    stripe_actif = _get_stripe_client() is not None
    prenom = html.escape(profil.get("prenom", "Élève")) if profil else "Élève"
    jours_essai = jours_restants_essai(profil)

    if mode_ecran_connexion:
        st.markdown(
            '<style>html, body, [data-testid="stAppViewContainer"] { background: linear-gradient(155deg, #1E1B4B 0%, #311068 50%, #4C1D95 100%) !important; color: #FFFFFF; }'
            '.block-container { max-width: 495px !important; padding-top: 1rem !important; }</style>',
            unsafe_allow_html=True,
        )

    lignes_comp_html = ""
    for critere, val_free, val_plus in COMPARATIF_GRATUIT_VS_PLUS:
        lignes_comp_html += (
            '<div style="display:grid;grid-template-columns:1.25fr 1fr 1.15fr;gap:6px;padding:7px 0;border-bottom:1px solid rgba(255,255,255,0.1);font-size:11.5px;align-items:center;">'
            f'<div style="font-weight:700;color:#F8FAFC;">{html.escape(critere)}</div>'
            f'<div style="color:#CBD5E1;">{html.escape(val_free)}</div>'
            f'<div style="color:#6EE7B7;font-weight:800;">{html.escape(val_plus)}</div>'
            '</div>'
        )

    hero_html = (
        '<div style="background:linear-gradient(145deg,#1E1B4B 0%,#4C1D95 58%,#7C3AED 100%);'
        'border:2px solid #FBBF24;border-radius:26px;padding:20px 18px;color:#FFFFFF;margin-bottom:14px;'
        'box-shadow:0 16px 36px rgba(15,23,42,0.42);">'
        '<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;">'
        '<span style="background:linear-gradient(135deg,#10B981,#059669);color:#FFFFFF;font-weight:900;font-size:11.5px;'
        'padding:4px 12px;border-radius:999px;letter-spacing:0.4px;">🎁 7 JOURS D\'ESSAI GRATUIT</span>'
        f'<span style="font-size:12px;color:#FDE047;font-weight:800;">{"✅ ACTIF" if est_premium else f"👋 {prenom}"}</span>'
        '</div>'
        '<div style="font-size:22px;font-weight:900;line-height:1.18;margin-bottom:6px;">Débloque tout Acconote & AccoEx !</div>'
        '<div style="font-size:12.8px;color:#E0E7FF;margin-bottom:12px;">0 € pendant 7 jours, sans engagement. Compare le mode Gratuit et Acconote+ :</div>'
        '<div style="background:rgba(15,23,42,0.68);border:1px solid rgba(255,255,255,0.18);border-radius:16px;padding:10px 12px;">'
        '<div style="display:grid;grid-template-columns:1.25fr 1fr 1.15fr;gap:6px;padding-bottom:6px;border-bottom:1.5px solid rgba(251,191,36,0.45);font-size:11px;font-weight:900;text-transform:uppercase;">'
        '<div style="color:#E9D5FF;">Fonctionnalité</div>'
        '<div style="color:#94A3B8;">🆓 Gratuit</div>'
        '<div style="color:#FBBF24;">👑 Acconote+</div>'
        '</div>'
        f'{lignes_comp_html}'
        '</div></div>'
    )
    st.markdown(hero_html, unsafe_allow_html=True)

    if est_premium:
        if jours_essai is not None:
            st.success(f"🎁 **Essai gratuit Acconote+ actif** — Il te reste **{jours_essai} jour(s)** offerts ! Tous les programmes (6ème ➔ Terminale) et outils sont débloqués.")
        else:
            st.success("👑 Ton abonnement **Acconote+** est actif ! Profite de tous les outils illimités.")
        if st.button("🔄 Revenir en mode Gratuit (Tester les limites)", key="btn_disable_plus", use_container_width=True):
            st.session_state["acconote_plus"] = False
            if profil is not None:
                profil["acconote_plus"] = False
                profil.pop("fin_essai_gratuit", None)
                sauvegarder_profil(profil)
            bridge = charger_donnees_acconote()
            bridge["acconote_plus"] = False
            sauvegarder_donnees_acconote(bridge)
            st.rerun()
        return

    c1, c2 = st.columns(2)
    for idx_col, (cle_f, info_f) in enumerate(OFFRES_ACCONOTE_PLUS.items()):
        with (c1 if idx_col == 0 else c2):
            is_best = (cle_f == "annuel")
            border_c = "#FBBF24" if is_best else "#A78BFA"
            bg_c = "linear-gradient(160deg,#311068,#1E1B4B)" if is_best else "linear-gradient(160deg,#1E293B,#0F172A)"
            card_offre = (
                f'<div style="background:{bg_c};border:2px solid {border_c};border-radius:20px;padding:14px;color:#FFFFFF;min-height:195px;">'
                f'<div style="font-size:10.5px;font-weight:800;color:#6EE7B7;margin-bottom:6px;">{html.escape(info_f["badge"])}</div>'
                f'<div style="font-size:15px;font-weight:800;">{html.escape(info_f["nom"])}</div>'
                f'<div style="margin:8px 0;"><span style="font-size:25px;font-weight:900;color:#FFFFFF;">0,00 €</span>'
                f'<span style="font-size:11.5px;color:#FDE047;display:block;">puis {info_f["prix_affiche"]} {info_f["periode"]}</span></div>'
                f'<div style="font-size:11px;color:#E2E8F0;line-height:1.35;">{html.escape(info_f["detail"])}</div>'
                '</div>'
            )
            st.markdown(card_offre, unsafe_allow_html=True)

            if stripe_actif:
                if st.button(f"🎁 Essayer 7j ({info_f['prix_affiche']})", key=f"pay_stripe_{cle_f}_{mode_ecran_connexion}", type="primary" if is_best else "secondary", use_container_width=True):
                    try:
                        url_checkout = creer_session_checkout_stripe(cle_f, profil)
                        if url_checkout:
                            st.link_button("👉 Démarrer mes 7 jours gratuits sur Stripe", url_checkout, use_container_width=True)
                    except Exception as err:
                        st.error(f"Erreur Stripe : {err}")
            else:
                if st.button("🎁 Démarrer 7j gratuits", key=f"sim_stripe_{cle_f}_{mode_ecran_connexion}", type="primary" if is_best else "secondary", use_container_width=True):
                    activer_statut_premium(profil, formule=cle_f, session_id=f"essai_7j_{cle_f}", est_essai=True)
                    st.balloons()
                    st.rerun()

    with st.expander("🛡️ Engagement transparence & Garantie Parents"):
        st.markdown(
            "**1. Zéro surprise :** Vous testez toutes les fonctionnalités Acconote+ pendant **7 jours complets à 0 €**.\n\n"
            "**2. Annulation en 1 clic :** Si l'application ne vous convient pas, vous annulez avant la fin des 7 jours sans rien payer.\n\n"
            "**3. Un vrai accompagnement scolaire :** Programmes complets de la **6ème à la Terminale** (6 étapes progressives par chapitre), fiches méthodes complètes, corrigés détaillés, simulateur de moyenne et suivi ENT illimité."
        )

    if mode_ecran_connexion:
        st.markdown("<div style='height:6px;'></div>", unsafe_allow_html=True)
        if st.button("Ou continuer avec la version gratuite ➔", key="btn_continue_free_startup", use_container_width=True):
            st.session_state["afficher_ecran_bienvenue_plus"] = False
            st.rerun()

def afficher_bandeau_conversion_doux(message: str, cle_unique: str):
    if st.session_state.get("acconote_plus"):
        return
    encart = (
        '<div style="background:linear-gradient(135deg,#1E1B4B,#4C1D95);border:1.5px solid #10B981;'
        'border-radius:18px;padding:12px 15px;color:#FFFFFF;margin:8px 0;">'
        '<div style="font-size:11px;font-weight:900;color:#6EE7B7;margin-bottom:3px;">🎁 ESSAI GRATUIT 7 JOURS • ACCONOTE+</div>'
        f'<div style="font-size:12.5px;color:#F8FAFC;line-height:1.4;">{html.escape(message)}</div></div>'
    )
    st.markdown(encart, unsafe_allow_html=True)
    if st.button("Tester gratuitement pendant 7 jours ➔", key=f"cta_doux_{cle_unique}", use_container_width=True):
        st.session_state["afficher_ecran_bienvenue_plus"] = True
        st.rerun()
