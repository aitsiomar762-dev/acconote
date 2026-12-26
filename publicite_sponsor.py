import os
import streamlit as st
import streamlit.components.v1 as components


def _get_adsense_config() -> tuple[str, str]:
    client_id = os.environ.get("ADSENSE_CLIENT_ID", "").strip()
    slot_id = os.environ.get("ADSENSE_SLOT_ID", "").strip()
    if not client_id or not slot_id:
        try:
            client_id = str(st.secrets.get("ADSENSE_CLIENT_ID", "")).strip()
            slot_id = str(st.secrets.get("ADSENSE_SLOT_ID", "")).strip()
        except Exception:
            client_id, slot_id = "", ""
    return client_id, slot_id


def afficher_banniere_pub_non_ciblee(is_plus: bool, emplacement: str = "accueil"):
    if is_plus:
        return

    client_id, slot_id = _get_adsense_config()

    st.markdown(
        '<div style="font-size:10px;color:#64748B;text-transform:uppercase;letter-spacing:0.6px;'
        'margin:6px 0 3px 4px;font-weight:700;">'
        '📢 Espace partenaire non ciblé (0 pub avec 👑 Acconote+)'
        '</div>',
        unsafe_allow_html=True,
    )

    if client_id and slot_id:
        adsense_html = f"""
        <div style="background:#FFFFFF;border-radius:14px;padding:6px;border:1px solid #E2E8F0;text-align:center;">
            <script async src="https://googlesyndication.com{client_id}" crossorigin="anonymous"></script>
            <ins class="adsbygoogle"
                 style="display:block"
                 data-ad-client="{client_id}"
                 data-ad-slot="{slot_id}"
                 data-ad-format="auto"
                 data-npa="1"
                 data-full-width-responsive="true"></ins>
            <script>(adsbygoogle = window.adsbygoogle || []).push({{}});</script>
        </div>
        """
        components.html(adsense_html, height=110)
    else:
        sponsors = {
            "accueil": (
                "📚 Fournitures & Manuels Scolaires",
                "Prépare ta rentrée et tes révisions avec des fiches cartonnées, surligneurs et calculatrices scientifiques.",
                "Partenaire Éducation",
            ),
            "accoex": (
                "🧠 Méthode & Concentration",
                "Astuce révision : alterne 20 minutes d'exercices AccoEx et 5 minutes de pause sans écran.",
                "Sponsor Pédagogique",
            ),
        }
        titre, desc, badge = sponsors.get(emplacement, sponsors["accueil"])
        st.markdown(
            f'<div style="background:linear-gradient(135deg,#F8FAFC 0%,#EEF2FF 100%);'
            f'border:1.5px dashed #A5B4FC;border-radius:16px;padding:11px 14px;margin-bottom:10px;'
            f'display:flex;align-items:center;justify-content:space-between;gap:10px;">'
            f'<div><div style="font-size:12.5px;font-weight:800;color:#1E1B4B;">{titre}</div>'
            f'<div style="font-size:11.5px;color:#475569;margin-top:2px;">{desc}</div></div>'
            f'<span style="background:#E0E7FF;color:#3730A3;font-size:10px;font-weight:800;'
            f'padding:3px 8px;border-radius:999px;white-space:nowrap;">{badge}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )


def afficher_recharge_vies_sponsorisee(is_plus: bool):
    if is_plus:
        return

    st.markdown(
        '<div style="background:linear-gradient(135deg,#1E1B4B 0%,#311068 100%);'
        'border:2px solid #F59E0B;border-radius:20px;padding:14px 16px;margin:10px 0;color:#FFFFFF;">'
        '<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">'
        '<span style="font-weight:900;font-size:15px;color:#FDE047;">💔 Plus de vies sur AccoEx !</span>'
        '<span style="background:rgba(255,255,255,0.14);padding:2px 9px;border-radius:999px;font-size:10.5px;">Pub non ciblée • 5s</span>'
        '</div>'
        '<div style="font-size:12.5px;color:#E0E7FF;">'
        'Regarde ce court message partenaire de 5 secondes pour récupérer gratuitement tes <b>5 vies</b>, '
        'ou passe à <b>👑 Acconote+</b> pour avoir des vies illimitées (∞) sans aucune publicité.'
        '</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    components.html(
        """
        <div style="background:#0F172A;color:#FFFFFF;padding:14px;border-radius:16px;text-align:center;
                    font-family:sans-serif;border:1.5px solid #38BDF8;">
            <div style="font-size:11px;color:#94A3B8;text-transform:uppercase;letter-spacing:0.8px;margin-bottom:4px;">
                Sponsor Éducation • Sans pistage (CNIL)
            </div>
            <div style="font-size:14.5px;font-weight:800;color:#F8FAFC;margin-bottom:8px;">
                🎓 AccoEx : 10 minutes par jour suffisent pour progresser dans toutes les matières !
            </div>
            <div style="background:#1E293B;border-radius:999px;height:10px;overflow:hidden;margin:6px auto;max-width:300px;">
                <div id="barPub" style="height:100%;width:0%;background:linear-gradient(90deg,#38BDF8,#FBBF24);transition:width 0.9s linear;"></div>
            </div>
            <div style="font-size:13px;font-weight:700;margin-top:6px;">
                ⏳ Recharge des 5 vies dans : <span id="t5" style="color:#FBBF24;font-size:16px;">5s</span>
            </div>
        </div>
        <script>
            let s = 5;
            const el = document.getElementById("t5");
            const bar = document.getElementById("barPub");
            bar.style.width = "20%";
            const iv = setInterval(() => {
                s--;
                if (s <= 0) {
                    clearInterval(iv);
                    bar.style.width = "100%";
                    el.innerText = "✅ Prêt ! Clique sur Recharger ci-dessous";
                    el.style.color = "#4ADE80";
                } else {
                    bar.style.width = ((5 - s) * 20 + 20) + "%";
                    el.innerText = s + "s";
                }
            }, 1000);
        </script>
        """,
        height=135,
    )

    cp1, cp2 = st.columns(2)
    with cp1:
        if st.button("💖 Récupérer mes 5 vies", key="btn_recharger_vies_pub", use_container_width=True):
            st.session_state["accoex_vies"] = 5
            st.session_state["show_pub_modal"] = False
            st.rerun()
    with cp2:
        if st.button("👑 Vies ∞ + 0 Pub (7j gratuits)", key="btn_upsell_vies_pub", type="primary", use_container_width=True):
            st.session_state["onglet_mobile"] = "Profil"
            st.rerun()
