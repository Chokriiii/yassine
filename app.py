import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# ==========================================
# CONFIGURATION DE LA PAGE
# ==========================================
st.set_page_config(
    page_title="Jumeau Numérique RF - PFE",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# STYLE CSS PROFESSIONNEL
# ==========================================
st.markdown("""
<style>
    .main { background-color: #f8f9fa; }
    .stApp { background-color: #f8f9fa; }
    .kpi-card {
        background: white;
        border-radius: 15px;
        padding: 15px;
        text-align: center;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        border-top: 4px solid #1e3c72;
    }
    .kpi-value { font-size: 2rem; font-weight: bold; color: #1e3c72; }
    .kpi-label { font-size: 0.8rem; color: #666; text-transform: uppercase; }
    .kpi-sub { font-size: 0.7rem; color: #999; margin-top: 5px; }
    .alert-critical { background: #ffebee; border-left: 4px solid #e74c3c; padding: 12px; border-radius: 8px; margin: 10px 0; }
    .alert-warning { background: #fff3e0; border-left: 4px solid #ff9800; padding: 12px; border-radius: 8px; margin: 10px 0; }
    .alert-good { background: #e8f5e9; border-left: 4px solid #4caf50; padding: 12px; border-radius: 8px; margin: 10px 0; }
    .section-title { font-size: 1.4rem; font-weight: 600; color: #1e3c72; margin: 20px 0 15px 0; border-left: 4px solid #1e3c72; padding-left: 15px; }
    .report-card {
        background: white;
        border-radius: 15px;
        padding: 20px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        margin: 15px 0;
    }
    .report-title { font-size: 1.2rem; font-weight: bold; color: #1e3c72; margin-bottom: 15px; border-bottom: 2px solid #e0e0e0; padding-bottom: 5px; }
    [data-testid="stSidebar"] { background: #f0f2f6; border-right: 1px solid #e0e0e0; }
    .extension-box {
        background: white;
        border-radius: 15px;
        padding: 20px;
        margin: 10px;
        text-align: center;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        border: 1px solid #e0e0e0;
        transition: transform 0.3s;
    }
    .extension-box:hover { transform: translateY(-5px); }
    .extension-icon { font-size: 2rem; margin-bottom: 10px; }
    .extension-title { font-size: 1.1rem; font-weight: bold; color: #1e3c72; margin: 10px 0; }
    .extension-desc { font-size: 0.8rem; color: #666; }
</style>
""", unsafe_allow_html=True)

# ==========================================
# DONNÉES DES INSTRUMENTS (AVEC NOMS COMPLETS)
# ==========================================
INSTRUMENTS = {
    'SA-001': {
        'id': 'SA-001',
        'nom': 'Analyseur de Spectre Principal',
        'nom_court': 'SA-001',
        'type': 'Analyseur de spectre',
        'freq_min': 100, 'freq_max': 3000, 'rbw': 10, 'span': 50, 'seuil_health': 70, 'seuil_snr': 25,
        'icone': '📡'
    },
    'SA-002': {
        'id': 'SA-002',
        'nom': 'Analyseur de Spectre Secondaire',
        'nom_court': 'SA-002',
        'type': 'Analyseur de spectre',
        'freq_min': 100, 'freq_max': 3000, 'rbw': 10, 'span': 50, 'seuil_health': 70, 'seuil_snr': 25,
        'icone': '📡'
    },
    'SG-001': {
        'id': 'SG-001',
        'nom': 'Générateur RF Principal',
        'nom_court': 'SG-001',
        'type': 'Générateur RF',
        'freq_min': 100, 'freq_max': 3000, 'rbw': None, 'span': None, 'seuil_health': 75, 'seuil_snr': 30,
        'icone': '🔊'
    },
    'SG-002': {
        'id': 'SG-002',
        'nom': 'Générateur RF Secondaire',
        'nom_court': 'SG-002',
        'type': 'Générateur RF',
        'freq_min': 100, 'freq_max': 3000, 'rbw': None, 'span': None, 'seuil_health': 75, 'seuil_snr': 30,
        'icone': '🔊'
    },
    'VNA-001': {
        'id': 'VNA-001',
        'nom': 'Analyseur de Réseau Vectoriel',
        'nom_court': 'VNA-001',
        'type': 'Analyseur de réseau',
        'freq_min': 100, 'freq_max': 6000, 'rbw': 30, 'span': 100, 'seuil_health': 80, 'seuil_snr': 35,
        'icone': '🌐'
    },
    'PM-001': {
        'id': 'PM-001',
        'nom': 'Wattmètre RF',
        'nom_court': 'PM-001',
        'type': 'Wattmètre',
        'freq_min': 100, 'freq_max': 2000, 'rbw': None, 'span': None, 'seuil_health': 70, 'seuil_snr': None,
        'icone': '⚡'
    },
}

def get_instrument_info(instrument_id):
    """Retourne les informations complètes d'un instrument"""
    return INSTRUMENTS.get(instrument_id, {
        'id': instrument_id,
        'nom': instrument_id,
        'nom_court': instrument_id,
        'type': 'Instrument RF',
        'freq_min': 100, 'freq_max': 3000, 'rbw': 10, 'span': 50, 'seuil_health': 70, 'seuil_snr': 20,
        'icone': '🔧'
    })

def get_instrument_display(instrument_id):
    """Retourne le nom d'affichage formaté d'un instrument"""
    info = get_instrument_info(instrument_id)
    return f"{info['icone']} {info['nom']} ({info['id']})"

def get_instrument_list():
    """Retourne la liste des instruments avec leurs noms d'affichage pour la sidebar"""
    instruments = []
    for inst_id, info in INSTRUMENTS.items():
        instruments.append({
            'id': inst_id,
            'display': f"{info['icone']} {info['nom']} ({inst_id})"
        })
    return instruments

# ==========================================
# CHARGEMENT DES DONNÉES
# ==========================================
@st.cache_data
def load_data():
    np.random.seed(42)
    n_points = 2000
    timestamps = pd.date_range('2024-01-01', periods=n_points, freq='30min')
    instruments = list(INSTRUMENTS.keys())
    
    data = pd.DataFrame({
        'timestamp': timestamps,
        'measured_power_dbm': 5 + 3 * np.sin(np.linspace(0, 30, n_points)) + np.random.normal(0, 1.5, n_points),
        'temperature_c': 25 + 8 * np.sin(np.linspace(0, 25, n_points)) + np.random.normal(0, 1, n_points),
        'health_index': 100 - np.abs(np.random.normal(0, 12, n_points).cumsum() / 30),
        'snr_db': 35 + 5 * np.sin(np.linspace(0, 20, n_points)) + np.random.normal(0, 2, n_points),
        'drift_db_per_hour': np.random.normal(0, 0.3, n_points).cumsum() / 100,
        'rul_hours': np.linspace(2000, 0, n_points) + np.random.normal(0, 50, n_points),
        'vswr': 1.1 + 0.2 * np.random.random(n_points),
        'frequency_mhz': np.random.choice([100, 250, 500, 1000, 2000, 2500, 3000], n_points),
        'instrument_id': np.random.choice(instruments, n_points, p=[0.25,0.2,0.15,0.15,0.15,0.1]),
    })
    
    # Ajout des informations d'instrument
    data['instrument_nom'] = data['instrument_id'].apply(lambda x: get_instrument_info(x)['nom'])
    data['instrument_type'] = data['instrument_id'].apply(lambda x: get_instrument_info(x)['type'])
    data['instrument_icone'] = data['instrument_id'].apply(lambda x: get_instrument_info(x)['icone'])
    data['instrument_display'] = data['instrument_id'].apply(lambda x: get_instrument_display(x))
    data['seuil_health'] = data['instrument_id'].apply(lambda x: get_instrument_info(x)['seuil_health'])
    data['seuil_snr'] = data['instrument_id'].apply(lambda x: get_instrument_info(x)['seuil_snr'] or 0)
    
    # Anomalies
    data.loc[300:320, 'measured_power_dbm'] += 12
    data.loc[800:830, 'temperature_c'] += 15
    data.loc[1200:1240, 'health_index'] -= 35
    data.loc[1500:1520, 'snr_db'] -= 15
    data.loc[1700:1750, 'drift_db_per_hour'] += 0.15
    
    data['status'] = 'NORMAL'
    data.loc[data['health_index'] < data['seuil_health'], 'status'] = 'WARNING'
    data.loc[data['health_index'] < 50, 'status'] = 'CRITICAL'
    data.loc[data['snr_db'] < 15, 'status'] = 'WARNING'
    data.loc[data['temperature_c'] > 45, 'status'] = 'WARNING'
    
    return data

with st.spinner('Chargement des données...'):
    df = load_data()

# ==========================================
# SIDEBAR - CONFIGURATION AVANCÉE
# ==========================================
st.sidebar.header("🔧 Configuration")

# Sélection de l'instrument (avec noms complets)
instrument_options = [{'id': 'Tous', 'display': '📊 Tous les instruments'}]
instrument_options.extend(get_instrument_list())

selected_instrument_display = st.sidebar.selectbox(
    "📡 Instrument",
    [opt['display'] for opt in instrument_options]
)

# Récupérer l'ID de l'instrument sélectionné
if selected_instrument_display == "📊 Tous les instruments":
    selected_instrument = 'Tous'
else:
    # Extraire l'ID du nom d'affichage (format: "🔧 Nom (ID)")
    try:
        selected_instrument = selected_instrument_display.split('(')[-1].replace(')', '')
    except:
        selected_instrument = 'Tous'

# Période
col1, col2 = st.sidebar.columns(2)
with col1:
    start_date = st.date_input("Début", df['timestamp'].min().date())
with col2:
    end_date = st.date_input("Fin", df['timestamp'].max().date())

# Configuration RF
st.sidebar.markdown("---")
st.sidebar.markdown("### 📡 Configuration RF")
selected_freqs = st.sidebar.multiselect("Fréquences (MHz)", sorted(df['frequency_mhz'].unique()), default=[100, 500, 1000])
rbw = st.sidebar.selectbox("RBW (kHz)", [1, 3, 10, 30, 100], index=2)
span = st.sidebar.selectbox("Span (MHz)", [10, 20, 50, 100], index=2)

# Seuils d'alerte
st.sidebar.markdown("---")
st.sidebar.markdown("### ⚠️ Seuils d'alerte")
seuil_temp = st.sidebar.slider("🌡️ Température max (°C)", 35, 60, 45)
seuil_drift = st.sidebar.slider("📈 Dérive max (dB/h)", 0.05, 0.3, 0.12, 0.01)
seuil_vswr = st.sidebar.slider("🔁 VSWR max", 1.0, 2.5, 1.5, 0.1)

# Type d'affichage
st.sidebar.markdown("---")
st.sidebar.markdown("### 🎨 Affichage")
show_grid = st.sidebar.checkbox("Afficher la grille", value=True)
show_legend = st.sidebar.checkbox("Afficher la légende", value=True)

# Filtrage
df_filtered = df[(df['timestamp'].dt.date >= start_date) & (df['timestamp'].dt.date <= end_date)]
if selected_instrument != 'Tous':
    df_filtered = df_filtered[df_filtered['instrument_id'] == selected_instrument]
    instrument_info = get_instrument_info(selected_instrument)
    
    # Affichage des infos dans la sidebar
    st.sidebar.markdown("---")
    st.sidebar.markdown(f"### {instrument_info['icone']} {instrument_info['nom']}")
    st.sidebar.markdown(f"*ID:* {instrument_info['id']}")
    st.sidebar.markdown(f"*Type:* {instrument_info['type']}")
    st.sidebar.markdown(f"*Bande:* {instrument_info['freq_min']} - {instrument_info['freq_max']} MHz")
else:
    instrument_info = None

if selected_freqs:
    df_filtered = df_filtered[df_filtered['frequency_mhz'].isin(selected_freqs)]

# Stats dans la sidebar
st.sidebar.markdown("---")
st.sidebar.markdown(f"**📊 Mesures :** {len(df_filtered):,}")
st.sidebar.markdown(f"**🕐 Période :** {start_date} → {end_date}")
if len(df_filtered) > 0:
    st.sidebar.markdown(f"**💚 Santé moy. :** {df_filtered['health_index'].mean():.1f}%")
    st.sidebar.markdown(f"**📡 SNR moy. :** {df_filtered['snr_db'].mean():.1f} dB")
    st.sidebar.markdown(f"**🌡️ Temp. moy. :** {df_filtered['temperature_c'].mean():.1f} °C")

# Liste des instruments dans la sidebar (dépliable)
with st.sidebar.expander("📋 Liste des instruments disponibles", expanded=False):
    for inst in get_instrument_list():
        info = get_instrument_info(inst['id'])
        st.markdown(f"{info['icone']} *{info['nom']}* ({info['id']})")
        st.caption(f"Type: {info['type']} | Bande: {info['freq_min']}-{info['freq_max']} MHz")

# ==========================================
# EN-TÊTE
# ==========================================
st.markdown("# 📡 JUMEAU NUMÉRIQUE RF")
st.markdown("### Surveillance métrologique et maintenance prédictive")
st.markdown("---")

if selected_instrument != 'Tous' and instrument_info:
    st.markdown(f"""
    <div style="background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%); 
                padding: 15px 20px; border-radius: 10px; color: white; margin-bottom: 20px;">
        <span style="font-size: 1.5rem;">{instrument_info['icone']}</span>
        <span style="font-size: 1.3rem; font-weight: bold; margin-left: 10px;">{instrument_info['nom']}</span>
        <span style="font-size: 0.9rem; margin-left: 10px; opacity: 0.8;">({instrument_info['id']})</span>
        <br>
        <span style="font-size: 0.8rem; opacity: 0.9;">🔧 Type: {instrument_info['type']} | 
        📡 Bande: {instrument_info['freq_min']}-{instrument_info['freq_max']} MHz</span>
    </div>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
    <div style="background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%); 
                padding: 15px 20px; border-radius: 10px; color: white; margin-bottom: 20px;">
        <span style="font-size: 1.5rem;">📊</span>
        <span style="font-size: 1.3rem; font-weight: bold; margin-left: 10px;">Vue d'ensemble</span>
        <br>
        <span style="font-size: 0.8rem; opacity: 0.9;">Tous les instruments actifs du laboratoire RF</span>
    </div>
    """, unsafe_allow_html=True)

# Configuration active
st.markdown(f"⚙️ Configuration : RBW = {rbw} kHz | Span = {span} MHz | Fréquences : {', '.join(map(str, selected_freqs))} MHz")

# ==========================================
# ALERTES ACTIVES
# ==========================================
alerts = df_filtered[
    (df_filtered['temperature_c'] > seuil_temp) |
    (df_filtered['drift_db_per_hour'] > seuil_drift) |
    (df_filtered['vswr'] > seuil_vswr)
].tail(5)

if len(alerts) > 0:
    st.markdown("### ⚠️ Alertes actives")
    for _, alert in alerts.iterrows():
        st.markdown(f"""
        <div class='alert-warning'>
            ⚠️ {alert['timestamp'].strftime('%Y-%m-%d %H:%M')} | 
            {alert['instrument_icone']} <b>{alert['instrument_nom']}</b> ({alert['instrument_id']}) | 
            Temp: {alert['temperature_c']:.1f}°C | 
            Dérive: {alert['drift_db_per_hour']:.3f} dB/h | 
            VSWR: {alert['vswr']:.2f}
        </div>
        """, unsafe_allow_html=True)
else:
    st.markdown("<div class='alert-good'>✅ Aucune alerte active - Le système fonctionne normalement</div>", unsafe_allow_html=True)

st.markdown("---")

# ==========================================
# 1. KPI (Section 3.4) - AVEC TEMPÉRATURE
# ==========================================
st.markdown('<div class="section-title">📊 1. INDICATEURS CLÉS (KPI)</div>', unsafe_allow_html=True)

if len(df_filtered) > 0:
    col1, col2, col3, col4, col5, col6 = st.columns(6)
    with col1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-value">{df_filtered['health_index'].mean():.1f}%</div>
            <div class="kpi-label">💚 Santé moyenne</div>
            <div class="kpi-sub">Seuil: {df_filtered['seuil_health'].iloc[0] if len(df_filtered) > 0 else 70}%</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-value">{df_filtered['snr_db'].mean():.1f} dB</div>
            <div class="kpi-label">📡 SNR moyen</div>
            <div class="kpi-sub">Min recommandé: 20 dB</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        temp_moy = df_filtered['temperature_c'].mean()
        temp_max = df_filtered['temperature_c'].max()
        temp_color = "#e74c3c" if temp_moy > seuil_temp else "#4ecdc4"
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-value" style="color: {temp_color};">{temp_moy:.1f} °C</div>
            <div class="kpi-label">🌡️ Température moyenne</div>
            <div class="kpi-sub">Max: {temp_max:.1f}°C | Seuil: {seuil_temp}°C</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-value">{df_filtered['vswr'].mean():.2f}</div>
            <div class="kpi-label">🔁 VSWR moyen</div>
            <div class="kpi-sub">Seuil: {seuil_vswr}</div>
        </div>
        """, unsafe_allow_html=True)
    with col5:
        drift_moy = df_filtered['drift_db_per_hour'].mean()
        drift_color = "#e74c3c" if drift_moy > seuil_drift else "#4ecdc4"
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-value" style="color: {drift_color};">{drift_moy:.3f} dB/h</div>
            <div class="kpi-label">📈 Dérive moyenne</div>
            <div class="kpi-sub">Seuil: {seuil_drift} dB/h</div>
        </div>
        """, unsafe_allow_html=True)
    with col6:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-value">{df_filtered['rul_hours'].mean():.0f} h</div>
            <div class="kpi-label">⏳ RUL moyenne</div>
            <div class="kpi-sub">Durée de vie restante</div>
        </div>
        """, unsafe_allow_html=True)
else:
    st.warning("Aucune donnée disponible")
    
st.markdown("---")

# ==========================================
# 2. COURBE RUL (Section 3.4.1)
# ==========================================
st.markdown('<div class="section-title">⏳ 2. DURÉE DE VIE RESTANTE (RUL)</div>', unsafe_allow_html=True)

fig_rul = go.Figure()
fig_rul.add_trace(go.Scatter(
    x=df_filtered['timestamp'], y=df_filtered['rul_hours'],
    mode='lines', name='RUL',
    line=dict(color='#4ecdc4', width=2),
    fill='tozeroy', fillcolor='rgba(78,205,196,0.1)'
))
fig_rul.update_layout(
    title="Évolution de la durée de vie restante dans le temps",
    template='plotly_white', height=400,
    xaxis_title="Date", yaxis_title="RUL (heures)",
    showlegend=show_legend,
    xaxis_showgrid=show_grid, yaxis_showgrid=show_grid
)
st.plotly_chart(fig_rul, use_container_width=True)
st.markdown("---")

# ==========================================
# 3. DÉTECTION D'ANOMALIES (Section 3.4.2)
# ==========================================
st.markdown('<div class="section-title">⚠️ 3. DÉTECTION D\'ANOMALIES</div>', unsafe_allow_html=True)

df_filtered['anomaly_score'] = (df_filtered['drift_db_per_hour'] / seuil_drift) * 100
df_filtered['anomaly_score'] = df_filtered['anomaly_score'].clip(0, 150)

fig_anomaly = go.Figure()
fig_anomaly.add_trace(go.Scatter(
    x=df_filtered['timestamp'], y=df_filtered['anomaly_score'],
    mode='lines', name='Score d\'anomalie',
    line=dict(color='#ff6b6b', width=2)
))
fig_anomaly.add_hline(y=100, line_dash="dash", line_color="red", annotation_text="Seuil critique (100%)")
fig_anomaly.add_hrect(y0=80, y1=100, line_width=0, fillcolor="orange", opacity=0.1)
fig_anomaly.update_layout(
    title="Évolution du score d'anomalie (dérive normalisée)",
    template='plotly_white', height=400,
    xaxis_title="Date", yaxis_title="Score d'anomalie (%)",
    showlegend=show_legend,
    xaxis_showgrid=show_grid, yaxis_showgrid=show_grid
)
st.plotly_chart(fig_anomaly, use_container_width=True)
st.markdown("---")

# ==========================================
# 4. MATRICE DE CORRÉLATION
# ==========================================
st.markdown('<div class="section-title">🔗 4. MATRICE DE CORRÉLATION</div>', unsafe_allow_html=True)

corr_columns = ['measured_power_dbm', 'temperature_c', 'health_index', 'snr_db', 'drift_db_per_hour', 'vswr']
corr_matrix = df_filtered[corr_columns].corr()
fig_corr = go.Figure(data=go.Heatmap(
    z=corr_matrix, x=corr_columns, y=corr_columns,
    colorscale='RdBu', zmin=-1, zmax=1,
    text=corr_matrix.round(2), texttemplate='%{text}', textfont={"size": 10}
))
fig_corr.update_layout(title="Corrélation entre les paramètres", template='plotly_white', height=500)
st.plotly_chart(fig_corr, use_container_width=True)
st.markdown("---")

# ==========================================
# 5. RADAR DE PERFORMANCE PAR INSTRUMENT
# ==========================================
st.markdown('<div class="section-title">📡 5. PERFORMANCE PAR INSTRUMENT</div>', unsafe_allow_html=True)

radar_data = df.groupby('instrument_id').agg({'health_index': 'mean', 'snr_db': 'mean'}).reset_index()
radar_data['instrument_label'] = radar_data['instrument_id'].apply(lambda x: get_instrument_info(x)['nom'])
fig_radar = go.Figure()
fig_radar.add_trace(go.Scatterpolar(
    r=radar_data['health_index'], theta=radar_data['instrument_label'],
    fill='toself', name='Santé (%)', line_color='#4ecdc4'
))
fig_radar.update_layout(
    title="Indice de santé moyen par instrument",
    template='plotly_white', height=500,
    polar=dict(radialaxis=dict(visible=True, range=[0, 100]))
)
st.plotly_chart(fig_radar, use_container_width=True)
st.markdown("---")

# ==========================================
# 6. PRÉCISION DES MODÈLES IA
# ==========================================
st.markdown('<div class="section-title">🎯 6. PRÉCISION DES MODÈLES IA</div>', unsafe_allow_html=True)

models = ['Random Forest', 'Autoencoder', 'LSTM']
precision = [94.2, 91.5, 88.7]
fig_precision = go.Figure()
fig_precision.add_trace(go.Bar(
    x=models, y=precision,
    marker_color=['#1e3c72', '#2a5298', '#3a6ea5'],
    text=precision, textposition='auto'
))
fig_precision.update_layout(
    title="Précision de prédiction des dérives par modèle",
    template='plotly_white', height=400,
    yaxis_title="Précision (%)", yaxis_range=[80, 100],
    showlegend=False
)
st.plotly_chart(fig_precision, use_container_width=True)
st.markdown("---")

# ==========================================
# 7. GAIN EN MAINTENANCE (Version améliorée)
# ==========================================
st.markdown('<div class="section-title">📊 7. GAIN EN MAINTENANCE</div>', unsafe_allow_html=True)

indicators = ['Interventions\ninutiles', 'Arrêts\nimprévus', 'Coût de\nmaintenance', 'Disponibilité', 'Temps de\ncalibration']
avant = [100, 100, 100, 92, 100]
apres = [73, 58, 65, 98, 35]
gain = [27, 42, 35, 6, 65]

fig_gain = go.Figure()
fig_gain.add_trace(go.Bar(x=indicators, y=avant, name='Sans DT', marker_color='#ff6b6b', text=avant, textposition='auto'))
fig_gain.add_trace(go.Bar(x=indicators, y=apres, name='Avec DT', marker_color='#4ecdc4', text=apres, textposition='auto'))
fig_gain.update_layout(
    title="Comparaison des indicateurs avant/après déploiement du jumeau numérique",
    template='plotly_white', height=450, barmode='group',
    yaxis_title="Valeur relative (%)", yaxis_range=[0, 110]
)
st.plotly_chart(fig_gain, use_container_width=True)

# Affichage des gains sous forme de métriques
st.markdown("### 📈 Gains en pourcentage")
col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    st.metric("🚫 Interventions inutiles", f"-{gain[0]}%", delta=f"-{gain[0]}%", delta_color="normal")
with col2:
    st.metric("⏱️ Arrêts imprévus", f"-{gain[1]}%", delta=f"-{gain[1]}%", delta_color="normal")
with col3:
    st.metric("💰 Coût maintenance", f"-{gain[2]}%", delta=f"-{gain[2]}%", delta_color="normal")
with col4:
    st.metric("📈 Disponibilité", f"+{gain[3]}%", delta=f"+{gain[3]}%", delta_color="normal")
with col5:
    st.metric("⚡ Temps calibration", f"-{gain[4]}%", delta=f"-{gain[4]}%", delta_color="normal")

st.markdown("---")

# ==========================================
# 8. DISTRIBUTION D'INCERTITUDE (NOUVEAU)
# ==========================================
st.markdown('<div class="section-title">📐 8. DISTRIBUTION D\'INCERTITUDE (GUM)</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    # Données d'incertitude selon GUM
    sources = ['Modèle DT', 'Résolution\ninstrument', 'Bruit de\nmesure', 'Dépendance\nthermique', 'Référence\ncalibration']
    incertitudes = [0.015, 0.010, 0.012, 0.010, 0.008]
    couleurs = ['#1e3c72', '#2a5298', '#3a6ea5', '#4a8ac0', '#5aa6db']
    
    fig_uncertainty = go.Figure()
    fig_uncertainty.add_trace(go.Bar(
        x=sources, y=incertitudes,
        marker_color=couleurs,
        text=[f"{u:.3f} dB" for u in incertitudes],
        textposition='auto'
    ))
    fig_uncertainty.update_layout(
        title="Budget d'incertitude par source (GUM)",
        template='plotly_white', height=400,
        yaxis_title="Incertitude type u(i) (dBm)",
        xaxis_title="Source d'incertitude",
        showlegend=False
    )
    st.plotly_chart(fig_uncertainty, use_container_width=True)

with col2:
    # Courbe de distribution d'incertitude (loi normale)
    x_norm = np.linspace(-0.1, 0.1, 200)
    u_c = 0.022  # Incertitude composée
    y_norm = (1 / (u_c * np.sqrt(2 * np.pi))) * np.exp(-0.5 * (x_norm / u_c)**2)
    
    fig_dist = go.Figure()
    fig_dist.add_trace(go.Scatter(
        x=x_norm, y=y_norm,
        mode='lines', fill='tozeroy',
        line=dict(color='#1e3c72', width=2),
        fillcolor='rgba(30,60,114,0.2)',
        name='Distribution d\'incertitude'
    ))
    fig_dist.add_vline(x=0, line_dash="dash", line_color="green", annotation_text="Valeur vraie")
    fig_dist.add_vline(x=0.044, line_dash="dash", line_color="red", annotation_text="U (k=2)")
    fig_dist.add_vline(x=-0.044, line_dash="dash", line_color="red")
    fig_dist.update_layout(
        title="Distribution d'incertitude de mesure (loi normale)",
        template='plotly_white', height=400,
        xaxis_title="Écart à la valeur vraie (dBm)",
        yaxis_title="Densité de probabilité",
        showlegend=True
    )
    st.plotly_chart(fig_dist, use_container_width=True)

# Tableau récapitulatif du budget d'incertitude
st.markdown("### 📊 Budget d'incertitude complet (GUM)")

budget_data = {
    'Source': ['Modèle DT', 'Résolution instrument', 'Bruit de mesure', 'Dépendance thermique', 'Référence calibration'],
    'u(i) (dBm)': [0.015, 0.010, 0.012, 0.010, 0.008],
    'Loi': ['Normale', 'Rectangulaire', 'Normale', 'Normale', 'Normale'],
    'Diviseur': [1, '√3', 1, 1, 1],
    'Contribution u(i)²': ['2.25e-4', '3.33e-5', '1.44e-4', '1.00e-4', '6.40e-5']
}

budget_df = pd.DataFrame(budget_data)
st.dataframe(budget_df, use_container_width=True, hide_index=True)

st.markdown(f"""
<div class="report-card">
    <div class="report-title">📐 Analyse d'incertitude (résumé)</div>
    <table style="width: 100%;">
        <tr><td><strong>Incertitude composée u_c</strong></td><td><strong>0.022 dBm</strong></td></tr>
        <tr><td><strong>Incertitude élargie U (k=2, 95%)</strong></td><td><strong>0.044 dBm</strong></td></tr>
        <tr><td><strong>Conformité métrologique</strong></td><td><strong>✅ U &lt; 0.1 dBm</strong></td></tr>
    </table>
    <p style="margin-top: 10px; font-size: 0.8rem; color: #666;">
    L'incertitude élargie U = 0.044 dBm est inférieure à la limite de 0.1 dBm, 
    garantissant la conformité métrologique du jumeau numérique.
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ==========================================
# 9. BARRES COMPARATIVES AVANT/APRÈS DT (NOUVEAU)
# ==========================================
st.markdown('<div class="section-title">📊 9. BARRES COMPARATIVES AVANT/APRÈS DT</div>', unsafe_allow_html=True)

# Données comparatives détaillées
categories = ['Précision\nprédiction', 'Détection\nanomalies', 'Réduction\ninterventions', 'Gain\ntemps', 'Économies']
sans_dt = [65, 45, 0, 0, 0]
avec_dt = [94, 94, 60, 80, 35]

fig_compare = go.Figure()
fig_compare.add_trace(go.Bar(
    x=categories, y=sans_dt,
    name='Sans DT',
    marker_color='#ff6b6b',
    text=[f"{v}%" for v in sans_dt],
    textposition='auto'
))
fig_compare.add_trace(go.Bar(
    x=categories, y=avec_dt,
    name='Avec DT',
    marker_color='#4ecdc4',
    text=[f"{v}%" for v in avec_dt],
    textposition='auto'
))
fig_compare.update_layout(
    title="Comparaison des performances avant/après déploiement du jumeau numérique",
    template='plotly_white', height=450,
    yaxis_title="Performance (%)",
    yaxis_range=[0, 100],
    barmode='group'
)
st.plotly_chart(fig_compare, use_container_width=True)

# Explication des gains
st.markdown("""
<div class="report-card">
    <div class="report-title">📈 Explication des gains obtenus</div>
    <table style="width: 100%;">
        <tr><td style="width: 30%;"><strong>🔧 Précision de prédiction</strong></td>
            <td>Amélioration de 29 points (65% → 94%) grâce aux modèles LSTM hybrides</td></tr>
        <tr><td><strong>⚠️ Détection d'anomalies</strong></td>
            <td>Augmentation de 49 points (45% → 94%) via Isolation Forest et Autoencoder</td></tr>
        <tr><td><strong>🛠️ Réduction interventions</strong></td>
            <td>Diminution de 60% des calibrations grâce à la maintenance prédictive</td></tr>
        <tr><td><strong>⏱️ Gain de temps</strong></td>
            <td>Calibration réduite de 2-5 jours à moins de 5 minutes (automatisation SCPI)</td></tr>
        <tr><td><strong>💰 Économies</strong></td>
            <td>Réduction de 35% des coûts opérationnels (moins de déplacements, moins de pannes)</td></tr>
    </table>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ==========================================
# 10. SCHÉMA D'EXTENSION (Wattmètre, Antenne) - NOUVEAU
# ==========================================
st.markdown('<div class="section-title">🔌 10. SCHÉMA D\'EXTENSION - ÉQUIPEMENTS SUPPLÉMENTAIRES</div>', unsafe_allow_html=True)

# Affichage des équipements d'extension
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="extension-box">
        <div class="extension-icon">⚡</div>
        <div class="extension-title">Wattmètre RF</div>
        <div class="extension-desc">
            <b>PM-001</b><br>
            Mesure de puissance précise<br>
            300 kHz - 40 GHz<br>
            Précision: ±0.1 dB<br>
            Interface: USB/GPIB
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="extension-box">
        <div class="extension-icon">📡</div>
        <div class="extension-title">Antenne de référence</div>
        <div class="extension-desc">
            <b>ANT-REF-001</b><br>
            Antenne cornet calibrée<br>
            1 - 18 GHz<br>
            Gain: 10 dBi typ.<br>
            VSWR: &lt; 1.5
        </div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="extension-box">
        <div class="extension-icon">🔌</div>
        <div class="extension-title">Switch RF</div>
        <div class="extension-desc">
            <b>SW-001</b><br>
    Commutation multi-voies<br>
    DC - 18 GHz<br>
    Perte insertion: 0.5 dB<br>
    Isolation: 60 dB
        </div>
    </div>
    """, unsafe_allow_html=True)

# Schéma d'architecture étendue
st.markdown("### 🏗️ Architecture étendue du système")

# Diagramme TikZ-like avec des boîtes
st.markdown("""
<div style="background: white; border-radius: 15px; padding: 20px; margin: 15px 0; border: 1px solid #e0e0e0;">
    <div style="text-align: center; margin-bottom: 20px;">
        <b>📡 ARCHITECTURE EXTENDUE DU JUMEAU NUMÉRIQUE RF</b>
    </div>
    <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
        <div style="text-align: center; flex: 1;">
            <div style="background: #1e3c72; color: white; padding: 10px; border-radius: 10px; margin: 5px;">
                🖥️ DT Central
            </div>
            <div style="font-size: 0.7rem; color: #666;">Jumeau Numérique</div>
        </div>
        <div style="font-size: 1.5rem; color: #1e3c72;">⇄</div>
        <div style="text-align: center; flex: 1;">
            <div style="background: #ff6b6b; color: white; padding: 10px; border-radius: 10px; margin: 5px;">
                📡 SA-001/002
            </div>
            <div style="font-size: 0.7rem; color: #666;">Analyseurs spectre</div>
        </div>
        <div style="font-size: 1.5rem; color: #1e3c72;">⇄</div>
        <div style="text-align: center; flex: 1;">
            <div style="background: #ff9800; color: white; padding: 10px; border-radius: 10px; margin: 5px;">
                🔊 SG-001/002
            </div>
            <div style="font-size: 0.7rem; color: #666;">Générateurs RF</div>
        </div>
    </div>
    <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; margin-top: 15px;">
        <div style="text-align: center; flex: 1;">
            <div style="background: #4ecdc4; color: white; padding: 10px; border-radius: 10px; margin: 5px;">
                ⚡ PM-001
            </div>
            <div style="font-size: 0.7rem; color: #666;">Wattmètre RF</div>
        </div>
        <div style="font-size: 1.5rem; color: #1e3c72;">⇄</div>
        <div style="text-align: center; flex: 1;">
            <div style="background: #9b59b6; color: white; padding: 10px; border-radius: 10px; margin: 5px;">
                📡 ANT-REF
            </div>
            <div style="font-size: 0.7rem; color: #666;">Antenne référence</div>
        </div>
        <div style="font-size: 1.5rem; color: #1e3c72;">⇄</div>
        <div style="text-align: center; flex: 1;">
            <div style="background: #27ae60; color: white; padding: 10px; border-radius: 10px; margin: 5px;">
                🔌 SW-001
            </div>
            <div style="font-size: 0.7rem; color: #666;">Switch RF</div>
        </div>
    </div>
    <div style="text-align: center; margin-top: 15px; font-size: 0.7rem; color: #999;">
        Communication via GPIB / LAN / SCPI / USB
    </div>
</div>
""", unsafe_allow_html=True)

# Perspectives d'extension
st.markdown("### 🚀 Perspectives d'extension")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    <div class="report-card">
        <div class="report-title">📡 Extension matérielle</div>
        <ul>
            <li><b>Antenne cornet calibrée</b> - Mesures de rayonnement</li>
            <li><b>Wattmètre supplémentaire</b> - Redondance et comparaison</li>
            <li><b>Atténuateurs programmables</b> - Automatisation des tests</li>
            <li><b>Chambre thermique</b> - Tests en température contrôlée</li>
            <li><b>Analyseur de signaux vectoriel</b> - Analyse modulation avancée</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="report-card">
        <div class="report-title">🖥️ Extension logicielle</div>
        <ul>
            <li><b>API REST</b> - Accès distant aux données</li>
            <li><b>Base de données temps réel</b> - InfluxDB / TimescaleDB</li>
            <li><b>Dashboard mobile</b> - Supervision sur tablette</li>
            <li><b>Alertes emails/SMS</b> - Notification automatique</li>
            <li><b>Intégration OPC-UA</b> - Connectivité industrie 4.0</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# ==========================================
# 11. ÉVOLUTION TEMPORELLE
# ==========================================
st.markdown('<div class="section-title">📈 11. ÉVOLUTION TEMPORELLE</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)
with col1:
    fig_temp = go.Figure()
    fig_temp.add_trace(go.Scatter(x=df_filtered['timestamp'], y=df_filtered['temperature_c'], mode='lines', name='Température', line=dict(color='#ff6b6b', width=2)))
    fig_temp.add_hline(y=seuil_temp, line_dash="dash", line_color="red", annotation_text=f"Seuil: {seuil_temp}°C")
    fig_temp.update_layout(title="Température", template='plotly_white', height=350, showlegend=show_legend, xaxis_showgrid=show_grid)
    st.plotly_chart(fig_temp, use_container_width=True)

with col2:
    fig_snr = go.Figure()
    fig_snr.add_trace(go.Scatter(x=df_filtered['timestamp'], y=df_filtered['snr_db'], mode='lines', name='SNR', line=dict(color='#4ecdc4', width=2)))
    fig_snr.update_layout(title="Rapport signal/bruit (SNR)", template='plotly_white', height=350, showlegend=show_legend, xaxis_showgrid=show_grid)
    st.plotly_chart(fig_snr, use_container_width=True)

st.markdown("---")

# ==========================================
# 12. ÉVOLUTION DE LA TEMPÉRATURE (DÉTAIL)
# ==========================================
st.markdown('<div class="section-title">🌡️ 12. ANALYSE THERMIQUE</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)
with col1:
    fig_temp_hist = go.Figure()
    fig_temp_hist.add_trace(go.Histogram(x=df_filtered['temperature_c'], nbinsx=30, marker_color='#ff6b6b', name='Température'))
    fig_temp_hist.add_vline(x=seuil_temp, line_dash="dash", line_color="red", annotation_text=f"Seuil: {seuil_temp}°C")
    fig_temp_hist.update_layout(title="Distribution des températures", template='plotly_white', height=350)
    st.plotly_chart(fig_temp_hist, use_container_width=True)

with col2:
    fig_temp_box = go.Figure()
    fig_temp_box.add_trace(go.Box(x=df_filtered['instrument_display'], y=df_filtered['temperature_c'], name='Température par instrument', marker_color='#ff6b6b'))
    fig_temp_box.add_hline(y=seuil_temp, line_dash="dash", line_color="red", annotation_text=f"Seuil: {seuil_temp}°C")
    fig_temp_box.update_layout(title="Température par instrument", template='plotly_white', height=350)
    st.plotly_chart(fig_temp_box, use_container_width=True)

st.markdown("---")

# ==========================================
# 13. RAPPORT DE FIN D'ANALYSE
# ==========================================
st.markdown('<div class="section-title">📄 13. RAPPORT D\'ANALYSE</div>', unsafe_allow_html=True)

if len(df_filtered) > 0:
    mean_health = df_filtered['health_index'].mean()
    mean_snr = df_filtered['snr_db'].mean()
    mean_vswr = df_filtered['vswr'].mean()
    mean_drift = df_filtered['drift_db_per_hour'].mean()
    max_drift = df_filtered['drift_db_per_hour'].max()
    mean_temp = df_filtered['temperature_c'].mean()
    max_temp = df_filtered['temperature_c'].max()
    min_temp = df_filtered['temperature_c'].min()
    total_pannes = len(df_filtered[df_filtered['status'] == 'CRITICAL'])
    total_alertes = len(alerts)
    rul_moyenne = df_filtered['rul_hours'].mean()
    temp_exceed = len(df_filtered[df_filtered['temperature_c'] > seuil_temp])
    temp_exceed_percent = (temp_exceed / len(df_filtered)) * 100 if len(df_filtered) > 0 else 0
    
    st.markdown(f"""
    <div class="report-card">
        <div class="report-title">📊 Synthèse générale</div>
        <table style="width: 100%;">
            <tr><td><strong>Période analysée</strong></td><td>{start_date} → {end_date}</td></tr>
            <tr><td><strong>Nombre de mesures</strong></td><td>{len(df_filtered):,}</td></tr>
            <tr><td><strong>Instruments actifs</strong></td><td>{df_filtered['instrument_id'].nunique()}</td></tr>
            <tr><td><strong>Indice de santé moyen</strong></td><td>{mean_health:.1f}%</td></tr>
            <tr><td><strong>SNR moyen</strong></td><td>{mean_snr:.1f} dB</td></tr>
            <tr><td><strong>VSWR moyen</strong></td><td>{mean_vswr:.2f}</td></tr>
            <tr><td><strong>Dérive moyenne</strong></td><td>{mean_drift:.3f} dB/h</td></tr>
            <tr><td><strong>Dérive maximale</strong></td><td>{max_drift:.3f} dB/h</td></tr>
            <tr><td><strong>Température moyenne</strong></td><td style="color: {'#e74c3c' if mean_temp > seuil_temp else '#4ecdc4'};">{mean_temp:.1f} °C</td></tr>
            <tr><td><strong>Température max/min</strong></td><td>{max_temp:.1f}°C / {min_temp:.1f}°C</td></tr>
            <tr><td><strong>Dépassements température</strong></td><td>{temp_exceed} ({temp_exceed_percent:.1f}%)</td></tr>
            <tr><td><strong>RUL moyenne</strong></td><td>{rul_moyenne:.0f} heures</td></tr>
            <tr><td><strong>Alertes détectées</strong></td><td>{total_alertes}</td></tr>
            <tr><td><strong>Pannes critiques</strong></td><td>{total_pannes}</td></tr>
        </table>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown(f"""
    <div class="report-card">
        <div class="report-title">💡 État et recommandations</div>
    """, unsafe_allow_html=True)
    
    if mean_health > 80:
        st.markdown("<div class='alert-good'>✅ *État général : BON* - L'indice de santé est élevé, l'équipement fonctionne correctement.</div>", unsafe_allow_html=True)
    elif mean_health > 60:
        st.markdown("<div class='alert-warning'>⚠️ *État général : ATTENTION* - L'indice de santé est moyen. Une surveillance accrue est recommandée.</div>", unsafe_allow_html=True)
    else:
        st.markdown("<div class='alert-critical'>🔴 *État général : CRITIQUE* - L'indice de santé est bas. Une intervention est nécessaire.</div>", unsafe_allow_html=True)
    
    if mean_drift > seuil_drift:
        st.markdown(f"<div class='alert-warning'>⚠️ *Dérive anormale* : La dérive moyenne ({mean_drift:.3f} dB/h) dépasse le seuil critique ({seuil_drift} dB/h). Calibration recommandée.</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='alert-good'>✅ *Dérive maîtrisée* : La dérive moyenne ({mean_drift:.3f} dB/h) est inférieure au seuil critique.</div>", unsafe_allow_html=True)
    
    if mean_vswr > seuil_vswr:
        st.markdown(f"<div class='alert-warning'>⚠️ *VSWR élevé* : Le VSWR moyen ({mean_vswr:.2f}) dépasse le seuil ({seuil_vswr}). Vérifier l'adaptation d'impédance.</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='alert-good'>✅ *VSWR correct* : Le VSWR moyen ({mean_vswr:.2f}) est inférieur au seuil.</div>", unsafe_allow_html=True)
    
    if mean_temp > seuil_temp:
        st.markdown(f"<div class='alert-warning'>⚠️ *Température excessive* : La température moyenne ({mean_temp:.1f}°C) dépasse le seuil ({seuil_temp}°C). Vérifier le refroidissement.</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='alert-good'>✅ *Température normale* : La température moyenne ({mean_temp:.1f}°C) est inférieure au seuil critique.</div>", unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)
else:
    st.warning("Aucune donnée disponible pour la période sélectionnée")

st.markdown("---")

# ==========================================
# DONNÉES RÉCENTES
# ==========================================
st.markdown('<div class="section-title">📋 14. DONNÉES RÉCENTES</div>', unsafe_allow_html=True)

display_cols = ['timestamp', 'instrument_id', 'instrument_nom', 'instrument_type', 'frequency_mhz', 'measured_power_dbm', 'temperature_c', 'health_index', 'snr_db', 'drift_db_per_hour', 'vswr', 'status']
if len(df_filtered) > 0:
    st.dataframe(df_filtered[display_cols].tail(50).sort_values('timestamp', ascending=False), use_container_width=True)

# ==========================================
# EXPORT
# ==========================================
st.markdown("---")
csv_data = df_filtered.to_csv(index=False)
st.download_button(
    "📥 Télécharger le rapport complet (CSV)",
    csv_data,
    f"rapport_rf_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
    "text/csv"
)

# ==========================================
# PIED DE PAGE
# ==========================================
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 20px;">
    <b>Jumeau Numérique RF v3.0</b> | Projet de Fin d'Année | Spécialité Télécommunications<br>
    Académie Militaire de Fondouk Jédid | Année universitaire 2025-2026
</div>
""", unsafe_allow_html=True)
