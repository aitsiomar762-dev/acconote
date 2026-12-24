import streamlit as st

MATIERES_COLLEGE = [
    "📐 Mathématiques",
    "📚 Français",
    "🌍 Histoire-Géographie",
    "⚗️ Physique-Chimie",
    "🧬 SVT",
    "🇬🇧 Anglais (LV1)",
    "🇪🇸 Espagnol (LV2)",
    "💻 Technologie",
    "🏃 EPS",
    "🎨 Arts Plastiques",
]

FACTIONS_PAR_MATIERE = {
    "📐 Mathématiques": {
        "π Pythagore": {"couleur": "#3B82F6", "rgb": [59, 130, 246], "icone": "π", "devise": "Tout est nombre et géométrie !"},
        "e Euler": {"couleur": "#8B5CF6", "rgb": [139, 92, 246], "icone": "e", "devise": "La logique pure triomphe toujours !"},
        "▲ Gauss": {"couleur": "#10B981", "rgb": [16, 185, 129], "icone": "▲", "devise": "La rigueur mathématique avant tout !"},
        "⚖️ Neutre": {"couleur": "#64748B", "rgb": [100, 116, 139], "icone": "⚖️", "devise": "Observation et équilibre."},
    },
    "📚 Français": {
        "✒️ Victor Hugo": {"couleur": "#EF4444", "rgb": [239, 68, 68], "icone": "✒️", "devise": "La plume est plus forte que l'épée !"},
        "🎭 Molière": {"couleur": "#F59E0B", "rgb": [245, 158, 11], "icone": "🎭", "devise": "L'esprit et l'éloquence !"},
        "🚀 Jules Verne": {"couleur": "#0EA5E9", "rgb": [14, 165, 233], "icone": "🚀", "devise": "L'imagination ouvre tous les mondes !"},
        "⚖️ Neutre": {"couleur": "#64748B", "rgb": [100, 116, 139], "icone": "⚖️", "devise": "Lecture et maîtrise."},
    },
    "🌍 Histoire-Géographie": {
        "🦅 Napoléon": {"couleur": "#2563EB", "rgb": [37, 99, 235], "icone": "🦅", "devise": "Audace et stratégie !"},
        "🏛️ César": {"couleur": "#DC2626", "rgb": [220, 38, 38], "icone": "🦁", "devise": "Veni, vidi, vici !"},
        "👑 Alexandre": {"couleur": "#D97706", "rgb": [217, 119, 6], "icone": "👑", "devise": "Rien n'est impossible à qui ose !"},
        "⚖️ Neutre": {"couleur": "#64748B", "rgb": [100, 116, 139], "icone": "⚖️", "devise": "Mémoire et neutralité."},
    },
    "⚗️ Physique-Chimie": {
        "⚛️ Einstein": {"couleur": "#6366F1", "rgb": [99, 102, 241], "icone": "⚛️", "devise": "L'imagination dépasse le savoir !"},
        "🍎 Newton": {"couleur": "#EF4444", "rgb": [239, 68, 68], "icone": "🍎", "devise": "Chaque action a sa réaction !"},
        "☢️ Marie Curie": {"couleur": "#10B981", "rgb": [16, 185, 129], "icone": "☢️", "devise": "Comprendre plutôt que craindre !"},
        "⚖️ Neutre": {"couleur": "#64748B", "rgb": [100, 116, 139], "icone": "⚖️", "devise": "Expérience et méthode."},
    },
}

for m in MATIERES_COLLEGE:
    if m not in FACTIONS_PAR_MATIERE:
        FACTIONS_PAR_MATIERE[m] = FACTIONS_PAR_MATIERE["📐 Mathématiques"]

AVATARS_DISPO = ["🧑‍🎓", "🧑‍🚀", "🦁", "🤖", "🦊", "🐉", "⚡", "🎓", "🦅"]

BANNIERES_DISPO = {
    "Bleu Marine Sérieux": "linear-gradient(135deg, #1E3A8A 0%, #2563EB 100%)",
    "Violet Royal": "linear-gradient(135deg, #5B21B6 0%, #7C3AED 100%)",
    "Émeraude": "linear-gradient(135deg, #047857 0%, #10B981 100%)",
    "Nuit Galactique": "linear-gradient(135deg, #0F172A 0%, #1E293B 100%)",
}

def appliquer_style_acconote():
    st.markdown("""
        <style>
        .stApp {
            background-color: #F4F6FB !important;
            color: #1E293B !important;
        }
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #FFFFFF !important;
            border-radius: 20px !important;
            border: 1px solid #E2E8F0 !important;
            box-shadow: 0 4px 16px rgba(30, 58, 138, 0.05) !important;
            padding: 12px !important;
        }
        .stButton > button, div[data-testid="stFormSubmitButton"] > button {
            background: linear-gradient(135deg, #1E3A8A 0%, #2563EB 100%) !important;
            color: #FFFFFF !important;
            font-weight: 700 !important;
            border: none !important;
            border-radius: 999px !important;
            padding: 8px 20px !important;
            box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25) !important;
            transition: all 0.18s ease !important;
        }
        .stButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover {
            transform: translateY(-2px) scale(1.02) !important;
        }
        </style>
    """, unsafe_allow_html=True)

def charger_profil():
    """Charge le profil isolé de l'utilisateur connecté."""
    return st.session_state.get("profil_utilisateur", None)

def sauvegarder_profil(donnees):
    """Sauvegarde le profil en session et synchronise automatiquement vers Supabase / JSON."""
    st.session_state["profil_utilisateur"] = donnees
    if isinstance(donnees, dict) and donnees.get("email"):
        try:
            from auth_acconote import synchroniser_compte_cloud
            notes_courantes = st.session_state.get("notes_utilisateur")
            synchroniser_compte_cloud(donnees["email"], donnees, notes_courantes)
        except Exception:
            pass

def calculer_rang_avatar(xp):
    niveau = 1 + (xp // 100)
    if niveau < 5:
        return niveau, "Apprenti", "🛡️"
    elif niveau < 15:
        return niveau, "Stratège", "⚔️"
    elif niveau < 30:
        return niveau, "Commandant", "🔥"
    else:
        return niveau, "Légende", "👑"
