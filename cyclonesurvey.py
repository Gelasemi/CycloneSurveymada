import streamlit as st
import folium
import requests
import pandas as pd
from datetime import datetime

# ==========================================
# 1. CONFIGURATION ET DONNÉES (DATA_HUB)
# ==========================================

# Palette de couleurs CSS inspirée de votre App
CUSTOM_CSS = """
<style>
    .main { background-color: #1b1b1b; }
    .stTextInput { color: #ffffff; }
    .stAlert { background-color: #2c3e50; color: white; border-left: 4px solid #00a8e8; }
    .report-card { background-color: #222; border-left: 4px solid #777; padding: 15px; border-radius: 4px; margin-bottom: 10px; }
    .live-badge { background-color: #2ecc71; color: black; padding: 2px 6px; border-radius: 4px; font-size: 0.8rem; font-weight: bold; }
    .data-val { color: #ffffff; font-weight: bold; }
    .sidebar .sidebar-content { background-color: #1b1b1b; }
</style>
"""

DATA_HUB = {
    "madagascar": {
        "name": {"fr": "Madagascar", "en": "Madagascar"},
        "coords": [-18.7, 46.8],
        "regions": [
            {"name": {"fr": "Analamanga", "en": "Analamanga"}, "coords": [-18.8, 47.5], "pop": 4000000, "density": "240 hab/km²", "hdi": "Élevé (Relatif)", "econ": "Tertiaire, Riz, Industrie", "rivers": "Ikopa, Sisaony", "flood_risk": "Élevé (Plaine de Tana)", "rice_prod": "~380 000 t", "risk_level": "High"},
            {"name": {"fr": "Vakinankaratra", "en": "Vakinankaratra"}, "coords": [-19.8, 47.0], "pop": 2200000, "density": "132 hab/km²", "hdi": "Moyen", "econ": "Élevage laitier, Légumes, Industrie", "rivers": "Mania", "flood_risk": "Moyen (Crues locales)", "rice_prod": "~450 000 t", "risk_level": "Medium"},
            {"name": {"fr": "Atsimo Andrefana", "en": "Atsimo Andrefana"}, "coords": [-22.0, 43.5], "pop": 1500000, "density": "23 hab/km²", "hdi": "Faible", "econ": "Maïs, Mines (Charbon), Tourisme", "rivers": "Onilahy, Mangoky", "flood_risk": "Critique (Zones côtières)", "rice_prod": "Faible", "risk_level": "High"},
            {"name": {"fr": "Sofia", "en": "Sofia"}, "coords": [-15.0, 48.0], "pop": 1500000, "density": "30 hab/km²", "hdi": "Faible", "econ": "Riz (2ème grenier), Tabac", "rivers": "Sofia", "flood_risk": "Moyen", "rice_prod": "~550 000 t", "risk_level": "Medium"},
            {"name": {"fr": "Haute Matsiatra", "en": "Haute Matsiatra"}, "coords": [-21.4, 47.0], "pop": 1400000, "density": "66 hab/km²", "hdi": "Moyen", "econ": "Vin, Riz, Thé", "rivers": "Matsiatra", "flood_risk": "Faible (Montagneux)", "rice_prod": "Moyen", "risk_level": "Low"},
            {"name": {"fr": "Atsinanana", "en": "Atsinanana"}, "coords": [-17.8, 49.2], "pop": 1500000, "density": "68 hab/km²", "hdi": "Moyen", "econ": "Port (Commerce), Litchi, Graphite", "rivers": "Pangalanes, Ivoloina", "flood_risk": "Maximal (Cyclones/Mer)", "rice_prod": "~280 000 t", "risk_level": "High"},
            {"name": {"fr": "Vatovavy", "en": "Vatovavy"}, "coords": [-21.2, 48.5], "pop": 1000000, "density": "142 hab/km²", "hdi": "Moyen", "econ": "Épices, Café", "rivers": "Mananjary", "flood_risk": "Élevé (Submersion)", "rice_prod": "Local", "risk_level": "High"},
            {"name": {"fr": "Fitovinany", "en": "Fitovinany"}, "coords": [-22.0, 48.0], "pop": 900000, "density": "71 hab/km²", "hdi": "Moyen", "econ": "Clous de girofle, Pêche", "rivers": "Manampatrana", "flood_risk": "Élevé (Érosion côtière)", "rice_prod": "Local", "risk_level": "High"},
            {"name": {"fr": "Alaotra-Mangoro", "en": "Alaotra-Mangoro"}, "coords": [-17.8, 48.5], "pop": 1200000, "density": "38 hab/km²", "hdi": "Moyen", "econ": "Riz (1er grenier), Chrome", "rivers": "Mangoro", "flood_risk": "Critique (Cuvette Lac)", "rice_prod": "~700 000 t", "risk_level": "Critical"},
            {"name": {"fr": "Anosy", "en": "Anosy"}, "coords": [-25.0, 46.0], "pop": 850000, "density": "33 hab/km²", "hdi": "Moyen", "econ": "Mines (Ilménite), Élevage", "rivers": "Mandrare", "flood_risk": "Moyen (Érosion)", "rice_prod": "Local", "risk_level": "Medium"},
            {"name": {"fr": "Androy", "en": "Androy"}, "coords": [-25.0, 45.0], "pop": 900000, "density": "46 hab/km²", "hdi": "Faible", "econ": "Élevage bovin, Sisal", "rivers": "Manambovo", "flood_risk": "Faible (Sécheresse)", "rice_prod": "Très faible", "risk_level": "Low"},
            {"name": {"fr": "Sava", "en": "Sava"}, "coords": [-14.0, 50.0], "pop": 1100000, "density": "43 hab/km²", "hdi": "Moyen+", "econ": "Vanille (Or vert), Bois de rose", "rivers": "Lokoho", "flood_risk": "Moyen", "rice_prod": "~200 000 t", "risk_level": "Medium"},
            {"name": {"fr": "Diana", "en": "Diana"}, "coords": [-12.5, 49.0], "pop": 850000, "density": "44 hab/km²", "hdi": "Moyen+", "econ": "Tourisme, Sucre, Cacao", "rivers": "Mahavavy, Sambirano", "flood_risk": "Moyen (Zones basses)", "rice_prod": "Local", "risk_level": "Medium"},
            {"name": {"fr": "Boeny", "en": "Boeny"}, "coords": [-16.0, 46.0], "pop": 900000, "density": "29 hab/km²", "hdi": "Moyen", "econ": "Riz, Crevettes, Port", "rivers": "Betsiboka", "flood_risk": "Élevé (Embouchure)", "rice_prod": "~320 000 t", "risk_level": "High"},
            {"name": {"fr": "Analanjirofo", "en": "Analanjirofo"}, "coords": [-16.5, 49.5], "pop": 1100000, "density": "50 hab/km²", "hdi": "Moyen", "econ": "Girofle, Vanille, Pêche", "rivers": "Maningory", "flood_risk": "Élevé (Cyclones)", "rice_prod": "Local", "risk_level": "High"},
            {"name": {"fr": "Amoron'i Mania", "en": "Amoron'i Mania"}, "coords": [-20.0, 46.5], "pop": 850000, "density": "53 hab/km²", "hdi": "Moyen", "econ": "Artisanat, Riz, Élevage", "rivers": "Mania", "flood_risk": "Faible", "rice_prod": "Local", "risk_level": "Low"},
            {"name": {"fr": "Itasy", "en": "Itasy"}, "coords": [-19.0, 47.0], "pop": 850000, "density": "121 hab/km²", "hdi": "Moyen", "econ": "Poissons, Fruits, Agriculture", "rivers": "Lily", "flood_risk": "Moyen", "rice_prod": "Local", "risk_level": "Medium"},
            {"name": {"fr": "Bongolava", "en": "Bongolava"}, "coords": [-18.0, 46.5], "pop": 650000, "density": "39 hab/km²", "hdi": "Faible", "econ": "Élevage bovin, Maïs", "rivers": "Mahajilo", "flood_risk": "Faible", "rice_prod": "~190 000 t", "risk_level": "Low"},
            {"name": {"fr": "Atsimo Atsinanana", "en": "Atsimo Atsinanana"}, "coords": [-23.0, 48.0], "pop": 1000000, "density": "53 hab/km²", "hdi": "Faible", "econ": "Café, Poivre, Manioc", "rivers": "Itomampy", "flood_risk": "Élevé (Enclavement)", "rice_prod": "Local", "risk_level": "High"},
            {"name": {"fr": "Menabe", "en": "Menabe"}, "coords": [-20.0, 44.0], "pop": 700000, "density": "15 hab/km²", "hdi": "Faible", "econ": "Tourisme (Baobabs), Sucre", "rivers": "Tsiribihina", "flood_risk": "Élevé (Crues fluviales)", "rice_prod": "~220 000 t", "risk_level": "High"},
            {"name": {"fr": "Betsiboka", "en": "Betsiboka"}, "coords": [-16.0, 47.0], "pop": 350000, "density": "12 hab/km²", "hdi": "Faible", "econ": "Mines d'Or, Élevage", "rivers": "Betsiboka", "flood_risk": "Moyen", "rice_prod": "Faible", "risk_level": "Medium"},
            {"name": {"fr": "Melaky", "en": "Melaky"}, "coords": [-18.0, 44.0], "pop": 330000, "density": "8 hab/km²", "hdi": "Très Faible", "econ": "Pêche, Mines, Élevage", "rivers": "Manambolo", "flood_risk": "Moyen (Zones isolées)", "rice_prod": "Très faible", "risk_level": "Medium"},
            {"name": {"fr": "Ihorombe", "en": "Ihorombe"}, "coords": [-22.0, 46.0], "pop": 400000, "density": "15 hab/km²", "hdi": "Très Faible", "econ": "Élevage extensif, Tourisme", "rivers": "Menarandra", "flood_risk": "Faible", "rice_prod": "Très faible", "risk_level": "Low"}
        ]
    },
    "mozambique": {
        "name": {"fr": "Mozambique", "en": "Mozambique"},
        "coords": [-18.6, 35.5],
        "regions": [{"name": {"fr": "Cabo Delgado", "en": "Cabo Delgado"}, "coords": [-12.0, 39.0], "pop": 450000, "density": "10 hab/km²", "hdi": "Faible", "econ": "Gaz Naturel", "rivers": "Rovuma", "flood_risk": "Élevé", "rice_prod": "Local", "risk_level": "High"}]
    },
    "safrica": {
        "name": {"fr": "Afrique du Sud", "en": "South Africa"},
        "coords": [-30.5, 25.0],
        "regions": [{"name": {"fr": "KwaZulu-Natal", "en": "KwaZulu-Natal"}, "coords": [-28.5, 30.5], "pop": 120000, "density": "100 hab/km²", "hdi": "Élevé", "econ": "Industrie, Port", "rivers": "Tugela", "flood_risk": "Sévère", "rice_prod": "Néant", "risk_level": "Medium"}]
    }
}

TRANSLATIONS = {
    "fr": {
        "title": "🌪️ SADC WeatherGuard Pro",
        "greeting": "Bonjour. Système connecté à l'API Live. Tapez une commande (ex: 'Scan Toamasina') ou sélectionnez sur la carte.",
        "scraping": "⏳ Connexion API Open-Meteo...",
        "scan_risks": "SCANNER LES RISKS",
        "wind_brought": "Vent Max (6h)",
        "rain_brought": "Pluie Totale (6h)",
        "flood_severity": "Gravité Inondation",
        "submerged_area": "Surface Submergée (Est.)",
        "human_impact": "⚠️ IMPACT HUMAIN",
        "economic_data": "🏭 DONNÉES ÉCONOMIQUES",
        "affected": "Pop. Touchée",
        "displacement": "Risque Déplacement",
        "density": "Densité",
        "hdi": "IDH",
        "econ_pot": "Potentiel Éco.",
        "rice_prod": "Prod. Riz",
        "simul": "SIMULATION",
        "live": "LIVE",
        "report_title": "📊 RAPPORT LIVE - ",
        "found_region": "Région trouvée : ",
        "found_country": "Pays trouvé : ",
        "select_country": "Sélectionnez ou tapez une région...",
        "command_hint": "Mode Commande actif.",
        "credits_title": "SADC WeatherGuard Pro",
        "credits_text": "Application développée par M&G Consulting / Madagascar"
    },
    "en": {
        "title": "🌪️ SADC WeatherGuard Pro",
        "greeting": "Hello. System connected to Live API. Type a command (ex: 'Scan Toamasina') or select on map.",
        "scraping": "⏳ Connecting to Open-Meteo API...",
        "scan_risks": "SCAN RISKS",
        "wind_brought": "Max Wind (6h)",
        "rain_brought": "Total Rain (6h)",
        "flood_severity": "Flood Severity",
        "submerged_area": "Submerged Area (Est.)",
        "human_impact": "⚠️ HUMAN IMPACT",
        "economic_data": "🏭 ECONOMIC DATA",
        "affected": "Pop. Affected",
        "displacement": "Displacement Risk",
        "density": "Density",
        "hdi": "HDI",
        "econ_pot": "Eco. Potential",
        "rice_prod": "Rice Prod.",
        "simul": "SIMULATION",
        "live": "LIVE",
        "report_title": "📊 LIVE REPORT - ",
        "found_region": "Region found: ",
        "found_country": "Country found: ",
        "select_country": "Select or type a region...",
        "command_hint": "Command Mode active.",
        "credits_title": "SADC WeatherGuard Pro",
        "credits_text": "Application developed by M&G Consulting / Madagascar"
    }
}

# ==========================================
# 2. LOGIQUE BACKEND (API & ANALYSE)
# ==========================================

def fetch_live_weather(lat, lon):
    """Récupère les données météo réelles via Open-Meteo API"""
    try:
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&hourly=rain,wind_speed_10m&forecast_hours=6&timezone=auto"
        response = requests.get(url)
        data = response.json()
        hourly = data.get('hourly', {})
        
        max_wind = 0
        total_rain = 0
        
        # Calculs sur 6h
        for i in range(len(hourly.get('rain', []))):
            rain = hourly['rain'][i] if i < len(hourly.get('rain', [])) else 0
            wind = hourly['wind_speed_10m'][i] if i < len(hourly.get('wind_speed_10m', [])) else 0
            
            total_rain += rain
            if wind > max_wind: max_wind = wind

        total_rain = round(total_rain, 1)
        max_wind = int(max_wind)

        # Déduction Gravité/Intensité
        intensity = "Faible"
        severity = "Faible"
        submerged = "0 km²"

        if max_wind > 118:
            intensity = "Catégorie 4+"; severity = "Catastrophique"; submerged = ">100 km²"
        elif max_wind > 89:
            intensity = "Catégorie 3"; severity = "Très Sévère"; submerged = "50-100 km²"
        elif max_wind > 60:
            intensity = "Tempête"; severity = "Sévère"; submerged = "10-50 km²"
        elif total_rain > 20:
            severity = "Modérée"; submerged = "<10 km²"
        elif total_rain > 5:
            severity = "Faible"

        return {"rain": total_rain, "wind": max_wind, "intensity": intensity, "severity": severity, "submerged": submerged, "live": True}

    except Exception as e:
        print(f"API Error: {e}")
        return {"rain": 50, "wind": 40, "intensity": "Simulé", "severity": "Modérée", "submerged": "N/A", "live": False}

def find_entity(text, lang):
    """Recherche un pays ou une région dans la base de données"""
    search = text.lower().strip()
    
    # 1. Pays
    for key, country in DATA_HUB.items():
        name = country['name'][lang].lower()
        if name in search or search in name:
            return {'type': 'country', 'key': key}

    # 2. Régions
    for key, country in DATA_HUB.items():
        for region in country['regions']:
            r_name = region['name'][lang].lower()
            if r_name in search or search in r_name:
                return {'type': 'region', 'key': key, 'region': region}
    return None

# ==========================================
# 3. LOGIQUE DE L'INTERFACE
# ==========================================

# Initialisation de la session
if 'lang' not in st.session_state:
    st.session_state.lang = 'fr'
    st.session_state.history = []
    st.session_state.selected_key = None
    st.session_state.selected_region = None

# Changement de langue
if st.button("FR" if st.session_state.lang == 'fr' else "EN", key="lang_btn"):
    st.session_state.lang = 'en' if st.session_state.lang == 'fr' else 'fr'
    st.rerun()

t = TRANSLATIONS[st.session_state.lang]

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# --- HEADER & SIDEBAR ---
with st.sidebar:
    st.markdown(f"<h2>{t['title']} <span style='color:#2ecc71'>LIVE</span></h2>")
    st.caption(f"📍 Centre INSTAT / BNGRC")
    
    st.markdown("---")
    
    # Informations M&G Consulting
    with st.expander("ℹ️ À propos / Crédits"):
        st.markdown(f"""
        <h3>{t['credits_title']}</h3>
        <p>{t['credits_text']}</p>
        <p>📧 <b>gelasemi@gmail.com</b></p>
        <p>📞 <b>+261 38 58 586 96</b></p>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown(f"**{t['command_hint']}**")
    st.info(t['greeting'])

# --- MAIN CONTENT (MAP & CHAT) ---
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown(f"### {t['select_country']}")
    
    # Map Container
    if st.session_state.selected_key:
        target_data = DATA_HUB[st.session_state.selected_key]
        coords = target_data['coords']
    else:
        # Par défaut Madagascar
        coords = [-18.7, 46.8]
        target_data = DATA_HUB['madagascar']

    # Création de la carte Folium
    m = folium.Map(location=coords, zoom_start=6, tiles="CartoDB dark_matter")
    
    # Ajout des marqueurs (régions)
    for key, country in DATA_HUB.items():
        for region in country['regions']:
            r_name = region['name'][st.session_state.lang]
            folium.Marker(
                location=region['coords'],
                popup=f"<b>{r_name}</b>",
                icon=folium.Icon(color='lightblue', icon='cloud'),
                tooltip=r_name
            ).add_to(m)
    
    # Rendu de la carte
    st.components.html(m._repr_html_(), height=600)

with col2:
    # ZONE DE CHAT / COMMANDE
    st.subheader(f"🤖 {t['title']} AI Assistant")
    
    # Saisie utilisateur
    user_input = st.text_input(
        f"command_{st.session_state.lang}", 
        label="Commande", 
        placeholder="Ex: Scan Toamasina",
        label_visibility="collapsed"
    )

    # Traitement de la commande (Submit via streamlit rerun pattern simulation)
    # Dans Streamlit classique, on ne peut pas trigger un event "Enter" facilement sans un bouton formel, 
    # mais pour l'effet "Chat", on traite l'input comme une requête.
    
    if user_input:
        entity = find_entity(user_input, st.session_state.lang)
        
        if entity:
            st.session_state.selected_key = entity['key']
            if entity['type'] == 'region':
                st.session_state.selected_region = entity['region']
            else:
                st.session_state.selected_region = None
            
            # Ajouter à l'historique (Simulation visuelle)
            timestamp = datetime.now().strftime("%H:%M")
            st.session_state.history.append(f"**User [{timestamp}]:** {user_input}")
            
            # Récupérer météo
            weather = fetch_live_weather(
                st.session_state.selected_region['coords'][0] if st.session_state.selected_region else st.session_state.selected_key,
                st.session_state.selected_region['coords'][1] if st.session_state.selected_region else None
            )
            
            if weather['live']:
                badge = f"<span class='live-badge'>{t['live']}</span>"
            else:
                badge = f"<span class='live-badge' style='background:#555; color:#aaa;'>{t['simul']}</span>"

            # Générer le message Bot
            region_data = st.session_state.selected_region if st.session_state.selected_region else None
            
            if region_data:
                # Carte rapport (HTML)
                report_html = f"""
                <div class='report-card'>
                    <h4 style='color:var(--accent-blue)'>{t['found_region']} {region_data['name'][st.session_state.lang]} {badge}</h4>
                    <div class='data-grid'>
                        <div>{t['wind_brought']}: <span class='data-val'>{weather['wind']} km/h</span></div>
                        <div>{t['rain_brought']}: <span class='data-val'>{weather['rain']} mm</span></div>
                        <div>{t['submerged_area']}: <span class='data-val' style='color:var(--accent-blue)'>{weather['submerged']}</span></div>
                        <div>{t['flood_severity']}: <span class='data-val'>{weather['severity']}</span></div>
                    </div>
                    <hr style='border:1px solid #333; margin: 10px 0;'>
                    <div class='data-grid'>
                        <div>{t['affected']}: <span class='data-val'>{region_data['pop']:,}</span></div>
                        <div>{t['density']}: <span class='data-val'>{region_data['density']}</span></div>
                        <div>{t['hdi']}: <span class='data-val'>{region_data['hdi']}</span></div>
                        <div>{t['displacement']}: <span class='data-val'>{region_data['flood_risk']}</span></div>
                    </div>
                    <hr style='border:1px solid #333; margin: 10px 0;'>
                    <div style='font-size:0.8rem; color:#bbb;'>
                        <div>{t['econ_pot']}: {region_data['econ']}</div>
                        <div>{t['rice_prod']}: {region_data['rice_prod']}</div>
                    </div>
                </div>
                """
                
                bot_msg = f"**Bot [{timestamp}]:**\n{t['scraping']}\n{report_html}"
                st.session_state.history.append(bot_msg)
            else:
                # Cas Pays (Résumé global)
                st.session_state.history.append(f"**Bot [{timestamp}]:** 🌍 Rapport global pour {DATA_HUB[st.session_state.selected_key]['name'][st.session_state.lang]}. Veuillez sélectionner une région précise pour les détails.")

        else:
            # Pas d'entité trouvée -> Réponse par défaut
            if user_input.lower() in ['bonjour', 'hello']:
                reply = "Bonjour. Comment puis-je vous aider ?"
            elif user_input.lower() in ['merci', 'thanks']:
                reply = "De rien."
            else:
                reply = f"{t['command_hint']}. Essayez 'Scan Toamasina'."
            
            timestamp = datetime.now().strftime("%H:%M")
            st.session_state.history.append(f"**Bot [{timestamp}]:** {reply}")

    # Affichage de l'historique du chat (Style Streamlit)
    if st.button("Nouvelle Analyse", key="new_scan"):
        st.session_state.history = []
        st.session_state.selected_key = None
        st.session_state.selected_region = None
        st.rerun()

    st.markdown("---")
    for msg in reversed(st.session_state.history):
        # Conversion simple Markdown vers HTML pour le style
        st.markdown(msg, unsafe_allow_html=True)

# Script JS pour la voix (Speech Synthesis) - Expérimental
st.components.v1.html(
    """
    <script>
        const synth = window.speechSynthesis;
        function speakText(text) {
            if (synth.speaking) return;
            const utter = new SpeechSynthesisUtterance(text.replace(/<[^>]*>/g, ''));
            utter.lang = 'fr-FR'; 
            utter.rate = 1;
            synth.speak(utter);
        }
    </script>
    """
)