import os
import streamlit as st
from auth_acconote import synchroniser_compte_cloud

PRIX_MENSUEL_EUR = "3,99 €/mois"
PRIX_ANNUEL_EUR = "34,99 €/an"

AVANTAGES_ACCONOTE_PLUS = [
    ("👑", "Parcours complet 6/6 & Trophées 🏆", "Débloque les étapes 3 à 6 (Application, Problème, Défi et Trophée) sur tous les chapitres de la 6ème à la Terminale."),
    ("👑", "Vies illimitées (∞) & Zéro publicité", "Entraîne-toi sans limite de 5 vies et supprime 100 % des encarts publicitaires."),
    ("👑", "Fiches méthodes complètes + indices + corrigés", "Accès intégral aux leçons détaillées, aux indices pas-à-pas et aux explications en cas d'erreur."),
    ("👑", "Notes & compétences illimitées", "Ajoute autant de notes et de compétences que tu veux dans chaque matière (contre 3 en gratuit)."),
    ("👑", "Emploi du temps complet de la semaine", "Visualise tous tes cours du lundi au vendredi (contre uniquement les cours du jour en gratuit)."),
    ("👑", "Simulateur de moyenne avancé & objectifs", "Simule tes futures notes directement sur ton bulletin officiel et calcule la note exacte à viser."),
    ("👑", "Toutes les ambiances visuelles & bannières", "Personnalise ton espace avec tous les thèmes exclusifs Acconote+."),
]


def est_abonne_acconote_plus(profil: dict | None) -> bool:
    if not isinstance(profil, dict):
        return False
    return bool(profil.get("acconote_plus", False))


def est_utilisateur_premium(profil: dict | None) -> bool:
    return est_abonne_acconote_plus(profil)


def verifier_retour_paiement_stripe(profil: dict | None = None):
    params = st.query_params
    statut = params.get("stripe_status", "")
    session_id = params.get("session_id", "")
    cible_profil = profil if isinstance(profil, dict) else st.session_state.get("profil")

    if statut == "success" and isinstance(cible_profil, dict):
        cible_profil["acconote_plus"] = True
        if session_id:
            cible_profil["stripe_session_id"] = str(session_id)
        st.session_state["acconote_plus"] = True
        st.session_state["afficher_ecran_bienvenue_plus"] = False
        email = cible_profil.get("email", "")
        if email:
            synchroniser_compte_cloud(email, cible_profil)
        st.query_params.clear()
        st.toast("👑 Paiement Stripe confirmé ! Acconote+ est actif.", icon="🎉")
    elif statut == "cancel":
        st.query_params.clear()
        st.warning("Paiement annulé. Ton compte reste en version gratuite.")


def _creer_session_checkout_stripe(formule: str, email_client: str, url_retour: str) -> tuple[bool, str]:
    cle_stripe = os.environ.get("STRIPE_SECRET_KEY", "").strip()
    if not cle_stripe:
        try:
            cle_stripe = str(st.secrets.get("STRIPE_SECRET_KEY", "")).strip()
        except Exception:
            cle_stripe = ""
    if not cle_stripe:
        return False, "Mode aperçu : ajoute STRIPE_SECRET_KEY dans les Secrets Streamlit pour activer le paiement réel."

    try:
        import stripe
        stripe.api_key = cle_stripe
        montant = 399 if formule == "mensuel" else 3499
        intervalle = "month" if formule == "mensuel" else "year"
        nom_offre = "Acconote+ Mensuel 👑" if formule == "mensuel" else "Acconote+ Annuel 👑"

        session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            mode="subscription",
            customer_email=email_client or None,
            subscription_data={"trial_period_days": 7},
            line_items=[{
                "price_data": {
                    "currency": "eur",
                    "product_data": {"name": nom_offre},
                    "unit_amount": montant,
                    "recurring": {"interval": intervalle},
                },
                "quantity": 1,
            }],
            success_url=f"{url_retour}?stripe_status=success&session_id={{CHECKOUT_SESSION_ID}}",
            cancel_url=f"{url_retour}?stripe_status=cancel",
        )
        return True, session.url
    except Exception as exc:
        return False, f"Erreur Stripe : {exc}"


def afficher_tableau_comparatif_gratuit_vs_plus():
    st.markdown(
        """
        <div style="border-radius:18px;overflow:hidden;border:1px solid #C4B5FD;margin:10px 0 14px 0;background:#FFFFFF;">
            <div style="display:grid;grid-template-columns:1.5fr 1fr 1fr;background:linear-gradient(135deg,#311068,#4C1D95);color:#FFFFFF;font-weight:800;font-size:12.5px;padding:10px 12px;">
                <div>Fonctionnalité</div>
                <div style="text-align:center;">Gratuit</div>
                <div style="text-align:center;color:#FDE047;">👑 Acconote+</div>
            </div>
            <div style="display:grid;grid-template-columns:1.5fr 1fr 1fr;font-size:12px;padding:9px 12px;border-bottom:1px solid #EDE9FE;color:#1E293B;">
                <div><b>Parcours AccoEx (6ème ➔ Term)</b></div>
                <div style="text-align:center;">Étapes 1 & 2</div>
                <div style="text-align:center;font-weight:800;color:#6D28D9;">👑 6/6 + Trophées 🏆</div>
            </div>
            <div style="display:grid;grid-template-columns:1.5fr 1fr 1fr;font-size:12px;padding:9px 12px;border-bottom:1px solid #EDE9FE;color:#1E293B;background:#FAF5FF;">
                <div><b>Vies & Publicité</b></div>
                <div style="text-align:center;">5 vies + Pub</div>
                <div style="text-align:center;font-weight:800;color:#6D28D9;">👑 Vies ∞ • 0 Pub</div>
            </div>
            <div style="display:grid;grid-template-columns:1.5fr 1fr 1fr;font-size:12px;padding:9px 12px;border-bottom:1px solid #EDE9FE;color:#1E293B;">
                <div><b>Fiches méthodes & corrigés</b></div>
                <div style="text-align:center;">Rappel express</div>
                <div style="text-align:center;font-weight:800;color:#6D28D9;">👑 Complets + Indices</div>
            </div>
            <div style="display:grid;grid-template-columns:1.5fr 1fr 1fr;font-size:12px;padding:9px 12px;border-bottom:1px solid #EDE9FE;color:#1E293B;background:#FAF5FF;">
                <div><b>Notes & compétences</b></div>
                <div style="text-align:center;">3 par matière</div>
                <div style="text-align:center;font-weight:800;color:#6D28D9;">👑 Illimitées</div>
            </div>
            <div style="display:grid;grid-template-columns:1.5fr 1fr 1fr;font-size:12px;padding:9px 12px;border-bottom:1px solid #EDE9FE;color:#1E293B;">
                <div><b>Emploi du temps</b></div>
                <div style="text-align:center;">Jour même</div>
                <div style="text-align:center;font-weight:800;color:#6D28D9;">👑 Semaine complète</div>
            </div>
            <div style="display:grid;grid-template-columns:1.5fr 1fr 1fr;font-size:12px;padding:9px 12px;color:#1E293B;background:#FAF5FF;">
                <div><b>Simulateur de moyenne</b></div>
                <div style="text-align:center;">Rapide isolé</div>
                <div style="text-align:center;font-weight:800;color:#6D28D9;">👑 Bulletin & Objectif</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def afficher_encart_upsell_compact(raison: str):
    st.info(f"👑 **Fonctionnalité Acconote+ :** {raison} — *7 jours d'essai gratuit puis {PRIX_MENSUEL_EUR} dans l'onglet Profil.*")


def afficher_bandeau_conversion_doux(message: str = "", cle_unique: str = ""):
    txt = message or "Débloque le parcours 6/6, les vies illimitées, zéro pub et les fiches méthodes complètes"
    afficher_encart_upsell_compact(txt)


def afficher_boutique_acconote_plus(profil: dict, mode_ecran_connexion: bool = False):
    est_plus = est_abonne_acconote_plus(profil)

    st.markdown(
        '<div style="background:linear-gradient(135deg,#311068 0%,#6D28D9 60%,#2563EB 100%);'
        'border:2px solid #FDE047;border-radius:22px;padding:18px;color:#FFFFFF;margin-bottom:12px;">'
        '<div style="font-size:20px;font-weight:900;">👑 Espace Acconote+</div>'
        '<div style="font-size:12.5px;color:#E0E7FF;margin-top:4px;">'
        'Paiement 100 % sécurisé par Stripe • 7 jours d\'essai gratuit, résiliable à tout moment.'
        '</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    afficher_tableau_comparatif_gratuit_vs_plus()

    for badge, titre, desc in AVANTAGES_ACCONOTE_PLUS:
        st.markdown(f"- {badge} **{titre}** : {desc}")

    if est_plus:
        st.success("👑 **Ton abonnement Acconote+ est ACTIF !** Toutes les fonctionnalités sont débloquées et les publicités sont supprimées.")
        if st.button("Repasser en mode Gratuit (test)", use_container_width=True):
            profil["acconote_plus"] = False
            st.session_state["acconote_plus"] = False
            synchroniser_compte_cloud(profil.get("email", ""), profil)
            st.rerun()
        return

    st.caption("🔒 **Paiement sécurisé Stripe :** Si tu es mineur, demande l'accord et la carte bancaire d'un parent / responsable légal.")
    c1, c2 = st.columns(2)
    with c1:
        if st.button(f"👑 Essai 7j puis {PRIX_MENSUEL_EUR}", type="primary", use_container_width=True):
            ok, res = _creer_session_checkout_stripe("mensuel", profil.get("email", ""), "https://streamlit.app")
            if ok:
                st.link_button("💳 Payer en sécurité sur Stripe ➔", res, type="primary", use_container_width=True)
            else:
                st.info(res)
                profil["acconote_plus"] = True
                st.session_state["acconote_plus"] = True
                st.session_state["afficher_ecran_bienvenue_plus"] = False
                synchroniser_compte_cloud(profil.get("email", ""), profil)
                st.rerun()
    with c2:
        if st.button(f"👑 Essai 7j puis {PRIX_ANNUEL_EUR}", use_container_width=True):
            ok, res = _creer_session_checkout_stripe("annuel", profil.get("email", ""), "https://streamlit.app")
            if ok:
                st.link_button("💳 Payer en sécurité sur Stripe ➔", res, type="primary", use_container_width=True)
            else:
                st.info(res)
                profil["acconote_plus"] = True
                st.session_state["acconote_plus"] = True
                st.session_state["afficher_ecran_bienvenue_plus"] = False
                synchroniser_compte_cloud(profil.get("email", ""), profil)
                st.rerun()

    if mode_ecran_connexion:
        st.markdown("---")
        if st.button("🆓 Continuer avec l'avant-goût gratuit ➔", use_container_width=True):
            st.session_state["afficher_ecran_bienvenue_plus"] = False
            st.rerun()
