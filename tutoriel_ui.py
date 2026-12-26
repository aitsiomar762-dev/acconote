import html
import streamlit as st

ETAPES_TUTORIEL = [
    {
        "badge": "Étape 1 / 5 • Accueil",
        "titre": "Ta moyenne et sa courbe de progression",
        "desc": "Tout en haut de l'Accueil, cette carte suit ta moyenne générale en direct et trace la flèche de progression vers ton objectif.",
        "visuel_html": (
            '<div style="background:#FFFFFF;color:#1E1B4B;border-radius:14px;padding:10px 12px;margin:8px 0;text-align:left;">'
            '<div style="font-size:11px;color:#64748B;font-weight:700;">MOYENNE GÉNÉRALE</div>'
            '<div style="font-size:20px;font-weight:900;color:#4F46E5;">16,55 / 20 <span style="font-size:11px;color:#059669;">↗ +0,3 pt</span></div>'
            '<div style="height:6px;background:#EEF2FF;border-radius:999px;margin-top:6px;"><div style="width:82%;height:100%;background:linear-gradient(90deg,#6366F1,#10B981);border-radius:999px;"></div></div>'
            '</div>'
        ),
        "onglet_cible": "Accueil",
    },
    {
        "badge": "Étape 2 / 5 • Cours & Vacances",
        "titre": "La carte Prochain cours & Emploi du temps",
        "desc": "Cette case t'indique automatiquement ton prochain cours et ta salle (et se met en mode 🏖️ Vacances scolaires dès qu'on est en congés).",
        "visuel_html": (
            '<div style="background:#FFFFFF;color:#1E1B4B;border-radius:14px;padding:10px 12px;margin:8px 0;display:flex;justify-content:space-between;align-items:center;">'
            '<div style="text-align:left;"><div style="font-size:10px;color:#64748B;font-weight:700;">Prochain cours</div>'
            '<div style="font-size:13.5px;font-weight:900;">📐 Mathématiques • Salle 204</div></div>'
            '<span style="background:#4F46E5;color:#FFFFFF;font-size:10px;font-weight:800;padding:4px 9px;border-radius:999px;">Dans 35 min</span>'
            '</div>'
        ),
        "onglet_cible": "EDT",
    },
    {
        "badge": "Étape 3 / 5 • Notes & Simulation",
        "titre": "Tes matières et l'onglet 📊 Notes",
        "desc": "Sur l'Accueil, les 3 cartes colorées (Maths, Physique, Français) résument tes moyennes. Dans l'onglet 📊 Notes en bas, ajoute tes devoirs et teste le Simulateur.",
        "visuel_html": (
            '<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin:8px 0;">'
            '<div style="background:#ECFDF5;color:#059669;border-radius:10px;padding:6px;font-weight:800;font-size:11px;">Maths<br><b>15,8/20</b></div>'
            '<div style="background:#EFF6FF;color:#2563EB;border-radius:10px;padding:6px;font-weight:800;font-size:11px;">Physique<br><b>13,2/20</b></div>'
            '<div style="background:#FFF7ED;color:#EA580C;border-radius:10px;padding:6px;font-weight:800;font-size:11px;">Français<br><b>12,6/20</b></div>'
            '</div>'
        ),
        "onglet_cible": "Notes",
    },
    {
        "badge": "Étape 4 / 5 • Entraînement 3D",
        "titre": "Le bouton violet « 🚀 Accéder à AccoEx »",
        "desc": "Clique sur le grand bouton violet de l'Accueil (ou l'onglet 🚀 AccoEx en bas) pour ouvrir la carte 3D d'exercices adaptés à ta classe.",
        "visuel_html": (
            '<div style="background:linear-gradient(135deg,#5B21B6,#3B82F6);color:#FFFFFF;border-radius:12px;padding:9px 14px;margin:8px 0;font-weight:800;font-size:13px;">'
            '🚀  Accéder à AccoEx  ›'
            '</div>'
        ),
        "onglet_cible": "AccoEx",
    },
    {
        "badge": "Étape 5 / 5 • Barre basse & Acconote+",
        "titre": "La barre de navigation basse & l'onglet 👑 Plus",
        "desc": "Tout en bas de ton écran, navigue en un geste entre Accueil, EDT, Notes, AccoEx, 👑 Plus (prévisualisation et essai gratuit 7j) et Profil.",
        "visuel_html": (
            '<div style="background:#FFFFFF;color:#4F46E5;border-radius:12px;padding:7px 6px;margin:8px 0;display:grid;grid-template-columns:repeat(6,1fr);font-size:10px;font-weight:800;">'
            '<div>🏠<br>Accueil</div><div>📅<br>EDT</div><div>📊<br>Notes</div><div>🚀<br>AccoEx</div><div style="background:#EEF2FF;border-radius:8px;">👑<br>Plus</div><div>👤<br>Profil</div>'
            '</div>'
        ),
        "onglet_cible": "Plus",
    },
]

def afficher_tutoriel_interactif(profil: dict):
    if not st.session_state.get("afficher_tutoriel"):
        return

    etape = int(st.session_state.get("tuto_etape", 0))
    etape = max(0, min(len(ETAPES_TUTORIEL) - 1, etape))
    cfg = ETAPES_TUTORIEL[etape]
    prenom = html.escape(profil.get("prenom", "Élève"))

    dots = "".join(
        f'<span style="display:inline-block;width:8px;height:8px;border-radius:50%;margin:0 3px;'
        f'background:{"#FDE047" if i == etape else "rgba(255,255,255,0.3)"};"></span>'
        for i in range(len(ETAPES_TUTORIEL))
    )

    st.markdown(
        f'<div style="background:linear-gradient(135deg,#311068 0%,#4F46E5 100%);border:2px solid #A5B4FC;'
        f'border-radius:20px;padding:14px 16px;color:#FFFFFF;margin-bottom:12px;box-shadow:0 10px 25px rgba(49,16,104,0.28);">'
        f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">'
        f'<span style="background:rgba(255,255,255,0.16);padding:2px 9px;border-radius:999px;font-size:10.5px;font-weight:800;">{cfg["badge"]}</span>'
        f'<div>{dots}</div>'
        f'</div>'
        f'<div style="font-size:15.5px;font-weight:900;margin-top:4px;">👋 {prenom}, voici : {cfg["titre"]}</div>'
        f'<div style="font-size:12px;color:#E0E7FF;line-height:1.4;margin-top:3px;">{cfg["desc"]}</div>'
        f'{cfg["visuel_html"]}'
        f'</div>',
        unsafe_allow_html=True,
    )

    ct1, ct2, ct3 = st.columns([1.2, 1.4, 1])
    with ct1:
        if st.button("👀 Voir cette case", key=f"tuto_voir_{etape}", use_container_width=True):
            st.session_state["onglet_mobile"] = cfg["onglet_cible"]
            st.rerun()
    with ct2:
        if etape < len(ETAPES_TUTORIEL) - 1:
            if st.button("Suivant  ›", key=f"tuto_next_{etape}", type="primary", use_container_width=True):
                st.session_state["tuto_etape"] = etape + 1
                st.rerun()
        else:
            if st.button("🎉 Terminer le guide", key="tuto_finish", type="primary", use_container_width=True):
                st.session_state["afficher_tutoriel"] = False
                st.rerun()
    with ct3:
        if st.button("Passer", key=f"tuto_skip_{etape}", use_container_width=True):
            st.session_state["afficher_tutoriel"] = False
            st.rerun()
