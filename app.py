import streamlit as st
import pandas as pd
import numpy as np
import folium
import math
import os
import base64
import matplotlib.pyplot as plt
from streamlit_folium import st_folium
from datetime import date, timedelta

st.set_page_config(page_title="Parking Naan", page_icon="P", layout="wide")

# ── Design tokens — palette logo (navy + orange + crème) ─────────────────────
C_BG       = "#faf7f2"
C_SURFACE  = "#ffffff"
C_SURFACE2 = "#f5f0e8"
C_BORDER   = "#e5ddd0"
C_NAVY     = "#1a2744"
C_ORANGE   = "#f47c20"
C_ORANGE_L = "#fda45c"
C_FAIBLE   = "#16a34a"
C_MOYEN    = "#d97706"
C_ELEVE    = "#ea580c"
C_CRIT     = "#dc2626"
C_TEXT     = "#1a2744"
C_MUTED    = "#64748b"
C_MUTED2   = "#94a3b8"

# Logo base64 (si présent dans le dossier)
def _logo_b64():
    for fname in ('logo.png', 'logo.jpg', 'logo.jpeg', 'logo.webp'):
        if os.path.exists(fname):
            with open(fname, 'rb') as f:
                ext = fname.rsplit('.', 1)[-1].replace('jpeg', 'jpg')
                return f"data:image/{ext};base64,{base64.b64encode(f.read()).decode()}"
    return None

LOGO_B64 = _logo_b64()

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800;900&display=swap');

html, body, [class*="css"] {{
    font-family: 'Nunito', sans-serif;
    background-color: {C_BG} !important;
    color: {C_TEXT};
}}

.block-container {{ padding: 0 2rem 2rem 2rem !important; max-width: 100% !important; }}
#MainMenu, footer, header {{ visibility: hidden; }}
h1,h2,h3,h4 {{ color: {C_TEXT}; }}

::-webkit-scrollbar {{ width: 6px; background: {C_BG}; }}
::-webkit-scrollbar-thumb {{ background: {C_BORDER}; border-radius: 3px; }}

/* ── Header ─────────────────────────────────────────────── */
.nn-header {{
    background: {C_NAVY};
    padding: 0 28px;
    display: flex; align-items: center; justify-content: space-between;
    margin: 0 -2rem 1.5rem -2rem;
    min-height: 64px;
}}
.nn-logo-wrap {{
    display: flex; align-items: center; gap: 12px;
}}
.nn-logo-text {{
    font-size: 22px; font-weight: 900; color: white; letter-spacing: -0.3px;
}}
.nn-logo-text span {{ color: {C_ORANGE}; }}
.nn-tagline {{
    font-size: 11px; color: rgba(255,255,255,0.5); margin-top: 2px; font-weight: 600;
}}
.nn-header-right {{
    display: flex; align-items: center; gap: 16px;
}}
.nn-date-block {{ text-align: right; }}
.nn-date-label {{
    font-size: 10px; color: rgba(255,255,255,0.5); text-transform: uppercase;
    letter-spacing: 1px; font-weight: 700;
}}
.nn-date-val {{
    font-size: 14px; font-weight: 800; color: white; margin-top: 2px;
}}
.nn-date-sub {{
    font-size: 10px; font-weight: 700; margin-top: 2px;
}}
.nn-city-pill {{
    background: rgba(255,255,255,0.1);
    border: 1px solid rgba(255,255,255,0.2);
    border-radius: 20px; padding: 6px 14px;
    font-size: 11px; font-weight: 700; color: rgba(255,255,255,0.8);
    text-transform: uppercase; letter-spacing: 1.5px;
}}

/* ── Cards ─────────────────────────────────────────────── */
.card {{
    background: {C_SURFACE}; border: 1px solid {C_BORDER};
    border-radius: 12px; padding: 18px 20px; margin-bottom: 12px;
    box-shadow: 0 1px 4px rgba(26,39,68,0.06);
}}
.card-kpi {{
    background: {C_SURFACE}; border: 1px solid {C_BORDER};
    border-radius: 12px; padding: 16px 18px; margin-bottom: 8px;
    position: relative; overflow: hidden;
    box-shadow: 0 1px 4px rgba(26,39,68,0.06);
}}
.card-kpi::before {{
    content: '';
    position: absolute; top: 0; left: 0; right: 0; height: 4px;
    background: var(--accent-color);
    border-radius: 12px 12px 0 0;
}}
.card-label {{
    font-size: 10px; font-weight: 700; color: {C_MUTED};
    text-transform: uppercase; letter-spacing: 1px; margin-bottom: 8px;
}}
.card-value {{
    font-size: 30px; font-weight: 900; color: {C_TEXT}; line-height: 1;
}}
.card-sub {{ font-size: 11px; color: {C_MUTED2}; margin-top: 6px; }}

/* ── Section heading ────────────────────────────────────── */
.sec-label {{
    font-size: 10px; font-weight: 800; color: {C_ORANGE};
    text-transform: uppercase; letter-spacing: 1.5px;
    margin: 0 0 4px 0; display: flex; align-items: center; gap: 6px;
}}
.sec-label::before {{
    content: ''; display: inline-block;
    width: 8px; height: 8px; border-radius: 2px;
    background: {C_ORANGE};
}}
.sec-title {{
    font-size: 16px; font-weight: 800; color: {C_TEXT};
    margin: 0 0 14px 0;
}}

/* ── Recommendation banner ──────────────────────────────── */
.rec-banner {{
    background: {C_NAVY};
    border-radius: 14px; padding: 20px 24px; margin-bottom: 16px;
    display: flex; align-items: center; justify-content: space-between;
    box-shadow: 0 4px 20px rgba(26,39,68,0.15);
}}
.rec-label {{
    font-size: 10px; font-weight: 800; color: {C_ORANGE};
    text-transform: uppercase; letter-spacing: 1.5px;
}}
.rec-name {{ font-size: 22px; font-weight: 900; color: white; margin: 6px 0 4px; }}
.rec-meta {{ font-size: 12px; color: rgba(255,255,255,0.6); }}
.rec-circle {{
    width: 72px; height: 72px; border-radius: 50%;
    background: {C_ORANGE}; flex-shrink: 0;
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    box-shadow: 0 4px 16px rgba(244,124,32,0.4);
}}
.rec-circle-num {{ font-size:24px; font-weight:900; color:white; line-height:1; }}
.rec-circle-lbl {{ font-size:8px; font-weight:800; color:rgba(255,255,255,0.8); }}

/* ── Pills ──────────────────────────────────────────────── */
.pill {{
    display: inline-block; padding: 3px 10px; border-radius: 20px;
    font-size: 10px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.5px;
}}
.pill-faible {{ background: #dcfce7; color: #15803d; border: 1px solid #bbf7d0; }}
.pill-moyen  {{ background: #fef3c7; color: #b45309; border: 1px solid #fde68a; }}
.pill-eleve  {{ background: #ffedd5; color: #c2410c; border: 1px solid #fed7aa; }}
.pill-crit   {{ background: #fee2e2; color: #b91c1c; border: 1px solid #fecaca; }}

/* ── Badges circulaires ─────────────────────────────────── */
.badge {{
    display: inline-flex; align-items: center; justify-content: center;
    width: 42px; height: 42px; border-radius: 50%;
    font-size: 13px; font-weight: 900; flex-shrink: 0; border: 2px solid;
}}
.badge-faible {{ color:#16a34a; border-color:#16a34a; background:#dcfce7; }}
.badge-moyen  {{ color:#d97706; border-color:#d97706; background:#fef3c7; }}
.badge-eleve  {{ color:#ea580c; border-color:#ea580c; background:#ffedd5; }}
.badge-crit   {{ color:#dc2626; border-color:#dc2626; background:#fee2e2; }}

/* ── Parking list rows ──────────────────────────────────── */
.park-row {{
    background: {C_SURFACE}; border: 1px solid {C_BORDER};
    border-radius: 10px; padding: 11px 14px;
    display: flex; align-items: center; justify-content: space-between;
    margin-bottom: 6px;
    box-shadow: 0 1px 3px rgba(26,39,68,0.05);
}}
.park-row.active {{
    border-color: {C_ORANGE}; border-width: 2px;
    background: #fff8f3;
}}
.park-row-name {{ font-size: 13px; font-weight: 700; color: {C_TEXT}; }}
.park-row-sub  {{ font-size: 11px; color: {C_MUTED2}; margin-top: 2px; }}

/* ── Decomposition bars ─────────────────────────────────── */
.decomp-row {{ margin-bottom: 12px; }}
.decomp-label {{
    display: flex; justify-content: space-between;
    font-size: 11px; color: {C_MUTED}; margin-bottom: 5px;
}}
.decomp-label b {{ color: {C_TEXT}; font-weight: 700; }}
.decomp-track {{
    background: {C_BORDER}; border-radius: 4px;
    height: 7px; width: 100%; overflow: hidden;
}}
.decomp-fill {{ height: 100%; border-radius: 4px; }}

/* ── Alert rows ─────────────────────────────────────────── */
.alert-row {{
    background: {C_SURFACE}; border-left: 4px solid;
    border-radius: 0 10px 10px 0; padding: 11px 14px; margin-bottom: 7px;
    box-shadow: 0 1px 3px rgba(26,39,68,0.05);
}}
.alert-title {{ font-size: 13px; font-weight: 700; color: {C_TEXT}; }}
.alert-sub   {{ font-size: 11px; color: {C_MUTED}; margin-top: 3px; }}

/* ── Mini stat ──────────────────────────────────────────── */
.mini-stat {{
    background: {C_SURFACE2}; border: 1px solid {C_BORDER};
    border-radius: 10px; padding: 12px 14px;
    text-align: center; margin-bottom: 6px;
}}
.mini-stat-val {{
    font-size: 22px; font-weight: 900; line-height: 1;
}}
.mini-stat-lbl {{ font-size: 10px; color: {C_MUTED}; margin-top: 5px; text-transform: uppercase; letter-spacing: 0.5px; font-weight: 700; }}

/* ── Sidebar ────────────────────────────────────────────── */
section[data-testid="stSidebar"] > div:first-child {{
    background: {C_NAVY} !important;
    border-right: none !important;
}}
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span {{
    color: rgba(255,255,255,0.75) !important;
    font-size: 12px !important;
}}
section[data-testid="stSidebar"] .stSlider > div {{ background: transparent; }}
section[data-testid="stSidebar"] hr {{
    border-color: rgba(255,255,255,0.1) !important;
}}

/* ── Sidebar toggle ─────────────────────────────────────── */
[data-testid="stSidebarCollapsedControl"] {{
    background: {C_NAVY} !important;
    border: none !important;
    border-radius: 0 8px 8px 0 !important;
}}
[data-testid="stSidebarCollapsedControl"] svg {{
    fill: {C_ORANGE} !important;
}}
button[data-testid="baseButton-header"] {{
    color: rgba(255,255,255,0.6) !important;
    background: transparent !important;
}}

/* ── Tabs ───────────────────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {{
    background: {C_SURFACE2}; border-radius: 10px;
    padding: 4px; gap: 2px; border: 1px solid {C_BORDER};
    margin-bottom: 16px;
}}
.stTabs [data-baseweb="tab"] {{
    background: transparent; border-radius: 7px;
    color: {C_MUTED}; font-size: 13px; font-weight: 700;
    padding: 8px 22px; border: none;
}}
.stTabs [data-baseweb="tab"][aria-selected="true"] {{
    background: {C_NAVY} !important; color: white !important;
}}
.stTabs [data-baseweb="tab-border"] {{ display: none; }}

/* ── Buttons ────────────────────────────────────────────── */
.stButton > button {{
    background: {C_ORANGE} !important; color: white !important; border: none !important;
    border-radius: 8px !important; font-weight: 700 !important; font-size: 13px !important;
}}
.stButton > button:hover {{
    background: #e06010 !important;
}}

/* ── Selectbox ──────────────────────────────────────────── */
.stSelectbox > div > div {{
    background: {C_SURFACE} !important;
    border-color: {C_BORDER} !important;
    color: {C_TEXT} !important;
}}
</style>
""", unsafe_allow_html=True)

# ── Constantes & helpers ──────────────────────────────────────────────────────
PARKING_COORDS = {
    'Broad Street'     : (52.4773, -1.9085),
    'BHMEURBRD01'      : (52.4780, -1.9072),
    'BHMBCCMKT01'      : (52.4768, -1.8929),
    'BHMBCCTHL01'      : (52.4797, -1.9026),
    'BHMMBMMBX01'      : (52.4756, -1.9019),
    'BHMNCPHST01'      : (52.4812, -1.8964),
    'BHMNCPNST01'      : (52.4821, -1.8952),
    'Shopping'         : (52.4750, -1.9005),
    'Others-CCCPS105a' : (52.4795, -1.8978),
    'Others-CCCPS119a' : (52.4788, -1.8960),
    'Others-CCCPS135a' : (52.4802, -1.8945),
    'Others-CCCPS202'  : (52.4760, -1.8990),
    'Others-CCCPS8'    : (52.4774, -1.9010),
    'Others-CCCPS98'   : (52.4783, -1.8998),
}

def level_info(score):
    if score >= 70: return 'Faible',  C_FAIBLE, 'pill-faible', 'badge-faible'
    if score >= 50: return 'Moyen',   C_MOYEN,  'pill-moyen',  'badge-moyen'
    if score >= 30: return 'Eleve',   C_ELEVE,  'pill-eleve',  'badge-eleve'
    return              'Critique', C_CRIT,   'pill-crit',   'badge-crit'

def naan_score_100(occ, p30):
    return round((1 - occ) * 60 + (1 - p30) * 40) * 1.0

def occ_color(occ):
    if occ > 0.85: return C_CRIT
    if occ > 0.60: return C_ELEVE
    if occ > 0.40: return C_MOYEN
    return C_FAIBLE

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1); dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat/2)**2
         + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2)
    return R * 2 * math.asin(math.sqrt(a))

def proximity_score(occ, p_sat, dist_km):
    avail = max(0.0, 1 - max(0.0, occ - 0.60) * 5)
    prox  = math.exp(-dist_km / 0.5)
    return 0.35 * avail + 0.30 * (1 - p_sat) + 0.35 * prox

# ── Chargement ────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv('parkingStream.csv')
    df['Timestamp']   = pd.to_datetime(df['Timestamp'])
    df['OccRate']     = (df['Occupancy'] / df['Capacity']).clip(0, 1)
    df['Hour']        = df['Timestamp'].dt.hour
    df['DayOfWeek']   = df['Timestamp'].dt.dayofweek
    df['WeekType']    = df['DayOfWeek'].apply(lambda x: 'Weekend' if x >= 5 else 'Semaine')
    df['State']       = (df['OccRate'] * 10).astype(int)
    df['IsSaturated'] = (df['OccRate'] > 0.85).astype(int)
    return df

@st.cache_data
def build_matrices(df):
    def _build(s, n=11):
        M = np.zeros((n, n)); sv = s.values
        for i in range(len(sv)-1): M[sv[i], sv[i+1]] += 1
        r = M.sum(axis=1, keepdims=True); r[r==0] = 1
        return M / r
    return {p: _build(df[df['SystemCodeNumber']==p].sort_values('Timestamp')['State'])
            for p in df['SystemCodeNumber'].unique()}

def sat_prob(T, state, n):
    return float(np.linalg.matrix_power(T, n)[min(state,10), 9:].sum())

def expected_occ(T, state, n):
    """Occupation moyenne attendue après n pas de Markov (retourne [0,1])."""
    dist = np.linalg.matrix_power(T, n)[min(state, 10), :]
    return float(np.dot(np.arange(11), dist)) / 10.0

df       = load_data()
matrices = build_matrices(df)

# ── Gauge claire ──────────────────────────────────────────────────────────────
def draw_gauge(score):
    score = max(0, min(100, score))
    color = (C_FAIBLE if score >= 70 else C_MOYEN if score >= 50
             else C_ELEVE if score >= 30 else C_CRIT)
    fig, ax = plt.subplots(figsize=(2.6, 1.7))
    fig.patch.set_facecolor(C_SURFACE)
    ax.set_facecolor(C_SURFACE)
    ax.set_xlim(-1.2, 1.2); ax.set_ylim(-0.25, 1.25)
    th_bg = np.linspace(np.pi, 0, 200)
    ax.plot(np.cos(th_bg), np.sin(th_bg), color=C_BORDER, lw=14,
            solid_capstyle='round', zorder=1)
    th_fill = np.linspace(np.pi, np.pi*(1 - score/100), 200)
    ax.plot(np.cos(th_fill), np.sin(th_fill), color=color, lw=14,
            solid_capstyle='round', zorder=2)
    ax.text(0, 0.20, str(int(score)), ha='center', va='center',
            fontsize=22, fontweight='900', color=C_TEXT)
    ax.text(0, -0.10, '/100', ha='center', va='center',
            fontsize=9, color=C_MUTED2)
    ax.axis('off')
    plt.tight_layout(pad=0)
    return fig

# ── Position utilisateur (session state) ─────────────────────────────────────
if 'user_lat' not in st.session_state:
    st.session_state['user_lat'] = 52.4797
    st.session_state['user_lon'] = -1.9026

# ── Sidebar ───────────────────────────────────────────────────────────────────
JOURS_FR = {0:'Lundi',1:'Mardi',2:'Mercredi',3:'Jeudi',4:'Vendredi',5:'Samedi',6:'Dimanche'}
MOIS_FR  = {1:'jan',2:'fev',3:'mar',4:'avr',5:'mai',6:'juin',
            7:'juil',8:'aout',9:'sep',10:'oct',11:'nov',12:'dec'}

with st.sidebar:
    # Logo ou texte
    if LOGO_B64:
        st.markdown(f"""
        <div style='padding:12px 0 4px;text-align:center'>
          <img src="{LOGO_B64}" style='max-height:90px;max-width:100%;object-fit:contain'>
        </div>""", unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style='padding:8px 0 12px'>
          <div style='font-size:20px;font-weight:900;color:white;letter-spacing:-0.3px'>
            Parking <span style='color:{C_ORANGE}'>Naan</span>
          </div>
          <div style='font-size:10px;color:rgba(255,255,255,0.45);margin-top:3px;font-style:italic'>
            Naan occupate, naan expensive
          </div>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    target_date = st.date_input("Date cible", value=date.today(), format="DD/MM/YYYY")
    heure = st.slider("Heure", 7, 16, 13, format="%dh")

    weektype   = "Weekend" if target_date.weekday() >= 5 else "Semaine"
    delta_days = (target_date - date.today()).days
    label_date = (f"{JOURS_FR[target_date.weekday()]} "
                  f"{target_date.day} {MOIS_FR[target_date.month]} {target_date.year}")

    if delta_days == 0:
        delta_label, delta_color = "Aujourd'hui", C_FAIBLE
    elif delta_days == 1:
        delta_label, delta_color = "Demain", C_ORANGE
    elif delta_days > 1:
        delta_label, delta_color = f"Dans {delta_days} jours", C_ORANGE_L
    elif delta_days == -1:
        delta_label, delta_color = "Hier", C_MUTED2
    else:
        delta_label, delta_color = f"Il y a {abs(delta_days)} jours", C_MUTED2

    st.markdown(f"""
    <div style='background:rgba(255,255,255,0.08);border:1px solid rgba(255,255,255,0.12);
                border-radius:8px;padding:10px 12px;margin-top:4px'>
      <div style='font-size:10px;color:{C_ORANGE};text-transform:uppercase;
                  letter-spacing:1px;margin-bottom:6px;font-weight:800'>Creneau cible</div>
      <div style='font-size:13px;font-weight:800;color:white'>{label_date}</div>
      <div style='font-size:12px;color:rgba(255,255,255,0.55);margin-top:2px'>{heure:02d}h00 &nbsp;·&nbsp; {weektype}</div>
      <div style='font-size:11px;font-weight:800;color:{delta_color};margin-top:6px'>{delta_label}</div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()
    user_lat = st.session_state['user_lat']
    user_lon = st.session_state['user_lon']
    pos_is_default = (abs(user_lat - 52.4797) < 0.0001 and abs(user_lon - (-1.9026)) < 0.0001)

    st.markdown(f"""
    <div style='background:rgba(255,255,255,0.08);border:1px solid rgba(255,255,255,0.12);
                border-radius:8px;padding:10px 12px'>
      <div style='font-size:10px;color:{C_ORANGE};text-transform:uppercase;
                  letter-spacing:1px;margin-bottom:4px;font-weight:800'>Votre position</div>
      <div style='font-family:monospace;font-size:11px;color:rgba(255,255,255,0.7)'>
        {user_lat:.4f}, {user_lon:.4f}
      </div>
      <div style='font-size:10px;color:{"#fda45c" if pos_is_default else "#4ade80"};margin-top:5px;font-weight:700'>
        {"Cliquez sur la carte pour vous placer" if pos_is_default else "Position definie par clic"}
      </div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("Reinitialiser la position", use_container_width=True):
        st.session_state['user_lat'] = 52.4797
        st.session_state['user_lon'] = -1.9026
        st.rerun()

# ── Snapshot & scores ─────────────────────────────────────────────────────────
snapshot = (df[(df['Hour']==heure)&(df['WeekType']==weektype)]
            .groupby('SystemCodeNumber')['OccRate'].mean())

results = []
for p, (plat, plon) in PARKING_COORDS.items():
    if p not in snapshot.index or p not in matrices: continue
    occ   = snapshot[p]
    state = min(int(occ*10), 10)
    p30   = sat_prob(matrices[p], state, 1)
    p60   = sat_prob(matrices[p], state, 2)
    p90   = sat_prob(matrices[p], state, 3)
    p120  = sat_prob(matrices[p], state, 4)
    occ30  = expected_occ(matrices[p], state, 1)
    occ60  = expected_occ(matrices[p], state, 2)
    occ90  = expected_occ(matrices[p], state, 3)
    occ120 = expected_occ(matrices[p], state, 4)
    dist  = haversine_km(user_lat, user_lon, plat, plon)
    sc100 = naan_score_100(occ, p30)
    sc_prox = proximity_score(occ, p30, dist)
    results.append({'parking':p,'lat':plat,'lon':plon,'occ':occ,'state':state,
                    'p30':p30,'p60':p60,'p90':p90,'p120':p120,
                    'occ30':occ30,'occ60':occ60,'occ90':occ90,'occ120':occ120,
                    'dist':dist,'score100':sc100,'score_prox':sc_prox})

results.sort(key=lambda x: x['score_prox'], reverse=True)
best = results[0]
results_by_score = sorted(results, key=lambda x: x['score100'], reverse=True)

# ── Header ────────────────────────────────────────────────────────────────────
if LOGO_B64:
    logo_content = f'<img src="{LOGO_B64}" style="height:50px;object-fit:contain">'
else:
    logo_content = (f'<div class="nn-logo-text">Parking <span>Naan</span></div>'
                    f'<div class="nn-tagline">Naan occupate, naan expensive</div>')

st.markdown(f"""
<div class="nn-header">
  <div class="nn-logo-wrap">{logo_content}</div>
  <div class="nn-header-right">
    <div class="nn-date-block">
      <div class="nn-date-label">Prediction pour</div>
      <div class="nn-date-val">{label_date} &nbsp;—&nbsp; {heure:02d}h00</div>
      <div class="nn-date-sub" style="color:{delta_color}">{delta_label} &nbsp;·&nbsp; {weektype}</div>
    </div>
    <div class="nn-city-pill">Birmingham, UK</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab_user, tab_board = st.tabs(["  Vue Conducteur  ", "  Tableau de bord  "])


# ════════════════════════════════════════════════════════════════════════════
# TAB 1 — VUE CONDUCTEUR
# ════════════════════════════════════════════════════════════════════════════
with tab_user:

    s100 = int(best['score100'])
    lvl, clr, pill_cls, _ = level_info(s100)
    st.markdown(f"""
    <div class="rec-banner">
      <div>
        <div class="rec-label">Meilleure option disponible</div>
        <div class="rec-name">{best['parking']}</div>
        <div class="rec-meta">
          {best['occ']*100:.0f}% occupe
          &nbsp;&nbsp;/&nbsp;&nbsp;
          Risque saturation 30 min : {best['p30']*100:.0f}%
          &nbsp;&nbsp;/&nbsp;&nbsp;
          {best['dist']*1000:.0f} m
        </div>
      </div>
      <div style='display:flex;align-items:center;gap:12px'>
        <span class="pill {pill_cls}">{lvl}</span>
        <div class="rec-circle">
          <div class="rec-circle-num">{s100}</div>
          <div class="rec-circle-lbl">NAAN</div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    col_map, col_detail = st.columns([3, 2], gap="large")

    with col_map:
        st.markdown('<div class="sec-label">Carte interactive</div>', unsafe_allow_html=True)
        parking_choisi = st.selectbox(
            "Parking a inspecter",
            [r['parking'] for r in results],
            index=0, label_visibility="collapsed"
        )
        inspect = next(r for r in results if r['parking'] == parking_choisi)

        if pos_is_default:
            st.markdown(f"""
            <div style='background:#fff8f0;border:1px solid #fed7aa;
                        border-radius:8px;padding:8px 12px;margin-bottom:8px;
                        font-size:12px;color:{C_ELEVE};font-weight:700'>
              Cliquez sur la carte pour placer votre position
            </div>""", unsafe_allow_html=True)

        m = folium.Map(location=[user_lat, user_lon], zoom_start=15,
                       tiles='CartoDB positron')

        # Pin utilisateur — style orange brand
        folium.Marker(
            [user_lat, user_lon],
            tooltip="Votre position — cliquez sur la carte pour deplacer",
            icon=folium.DivIcon(
                html=f"""<div style="
                  width:22px;height:22px;
                  background:{C_ORANGE};border:3px solid white;
                  border-radius:50% 50% 50% 0;
                  transform:rotate(-45deg);
                  box-shadow:0 3px 10px rgba(244,124,32,0.5);
                "></div>""",
                icon_size=(22, 22), icon_anchor=(11, 22)
            )
        ).add_to(m)
        folium.Circle([user_lat, user_lon], radius=800,
                      color=C_ORANGE, fill=True, fill_opacity=0.04).add_to(m)

        for r in results:
            is_best  = r == best
            is_focus = r['parking'] == parking_choisi
            col_m = occ_color(r['occ'])
            sc  = int(r['score100'])
            popup_html = f"""
            <div style='font-family:sans-serif;min-width:200px;
                        background:white;color:{C_TEXT};
                        border-radius:8px;padding:4px'>
              <b style='font-size:13px;color:{C_TEXT}'>{r['parking']}</b>
              {'<br><span style="background:'+C_NAVY+';color:white;font-size:10px;font-weight:800;padding:2px 8px;border-radius:10px;margin-top:4px;display:inline-block">RECOMMANDE</span>' if is_best else ''}
              <hr style='margin:8px 0;border:none;border-top:1px solid {C_BORDER}'>
              <table style='font-size:12px;color:{C_MUTED};width:100%'>
                <tr><td>Occupation</td>
                    <td style='font-weight:800;color:{col_m};text-align:right'>{r['occ']*100:.0f}%</td></tr>
                <tr><td>Risque 30 min</td>
                    <td style='text-align:right'>{r['p30']*100:.0f}%</td></tr>
                <tr><td>Distance</td>
                    <td style='text-align:right'>{r['dist']*1000:.0f} m</td></tr>
                <tr><td>Score Naan</td>
                    <td style='font-weight:800;color:{C_ORANGE};text-align:right'>{sc}</td></tr>
              </table>
            </div>"""
            folium.CircleMarker(
                [r['lat'], r['lon']],
                radius=20 if is_best else 15 if is_focus else 12,
                color=C_NAVY if is_best else (C_ORANGE if is_focus else '#cbd5e1'),
                weight=3 if is_best else 2, fill=True,
                fill_color=col_m, fill_opacity=0.85,
                tooltip=f"{r['parking']} — {r['occ']*100:.0f}%",
                popup=folium.Popup(popup_html, max_width=220)
            ).add_to(m)
            folium.Marker(
                [r['lat']+0.00016, r['lon']],
                icon=folium.DivIcon(
                    html=f'<div style="font-size:9px;font-weight:700;color:{C_TEXT};'
                         f'text-shadow:0 0 4px white,0 0 4px white;white-space:nowrap">'
                         f'{r["parking"][:16]}</div>',
                    icon_size=(130,16), icon_anchor=(65,0)
                )
            ).add_to(m)

        folium.PolyLine(
            [[user_lat, user_lon], [best['lat'], best['lon']]],
            color=C_NAVY, weight=2.5, dash_array='6'
        ).add_to(m)

        map_data = st_folium(m, height=460, use_container_width=True, key="main_map",
                             returned_objects=["last_clicked"])

        if map_data and map_data.get("last_clicked"):
            new_lat = map_data["last_clicked"]["lat"]
            new_lon = map_data["last_clicked"]["lng"]
            prev = (st.session_state.get("_prev_click_lat"),
                    st.session_state.get("_prev_click_lon"))
            if (new_lat, new_lon) != prev:
                st.session_state["user_lat"] = new_lat
                st.session_state["user_lon"] = new_lon
                st.session_state["_prev_click_lat"] = new_lat
                st.session_state["_prev_click_lon"] = new_lon
                st.rerun()

    with col_detail:
        sc_i = int(inspect['score100'])
        lvl_i, clr_i, pill_i, badge_i = level_info(sc_i)
        walk = max(1, int(inspect['dist']*1000/80))

        st.markdown(f"""
        <div style='display:flex;align-items:center;justify-content:space-between;margin-bottom:14px'>
          <div>
            <div class="sec-label">Analyse du parking</div>
            <div style='font-size:16px;font-weight:800;color:{C_TEXT};margin-top:2px'>{inspect["parking"]}</div>
          </div>
          <span class="pill {pill_i}">{lvl_i}</span>
        </div>
        """, unsafe_allow_html=True)

        g_col, m_col = st.columns([1, 1])
        with g_col:
            st.pyplot(draw_gauge(sc_i), use_container_width=True); plt.close()
        with m_col:
            for v, lbl, sub_c in [
                (f"{inspect['occ']*100:.0f}%",   "Occupation",     occ_color(inspect['occ'])),
                (f"{inspect['occ30']*100:.0f}%", "Prevision 30min", occ_color(inspect['occ30'])),
                (f"{inspect['dist']*1000:.0f} m", "Distance",      C_TEXT),
            ]:
                st.markdown(f"""
                <div class="mini-stat">
                  <div class="mini-stat-val" style="color:{sub_c}">{v}</div>
                  <div class="mini-stat-lbl">{lbl}</div>
                </div>""", unsafe_allow_html=True)
            st.markdown(f"<div style='font-size:11px;color:{C_MUTED2};text-align:center;margin-top:2px'>~{walk} min a pied</div>",
                        unsafe_allow_html=True)

        # Score decomposition
        st.markdown(f'<div class="sec-label" style="margin-top:14px">Decomposition du score</div>',
                    unsafe_allow_html=True)
        dispo_pct = int((1 - inspect['occ']) * 100)
        securite  = int((1 - inspect['occ30']) * 100)
        proximite = int(math.exp(-inspect['dist']/0.5) * 100)

        def decomp_bar(label, val, color):
            return f"""
            <div class="decomp-row">
              <div class="decomp-label"><b>{label}</b><span>{val}%</span></div>
              <div class="decomp-track">
                <div class="decomp-fill" style="width:{val}%;background:{color}"></div>
              </div>
            </div>"""

        st.markdown(
            decomp_bar("Disponibilite", dispo_pct, occ_color(inspect['occ'])) +
            decomp_bar("Securite Markov", securite,
                       C_FAIBLE if securite>70 else C_MOYEN if securite>50 else C_ELEVE) +
            decomp_bar("Proximite", proximite,
                       C_FAIBLE if proximite>60 else C_MOYEN if proximite>30 else C_ELEVE),
            unsafe_allow_html=True
        )

        # Prediction Markov — occupation attendue
        st.markdown(f'<div class="sec-label" style="margin-top:16px">Evolution prevue du taux d\'occupation</div>',
                    unsafe_allow_html=True)
        probs  = [inspect['occ']*100,
                  inspect['occ30']*100,
                  inspect['occ60']*100,
                  inspect['occ90']*100,
                  inspect['occ120']*100]
        labels = ['Maintenant','+30min','+60min','+90min','+2h']
        lc     = occ_color(inspect['occ'])

        fig, ax = plt.subplots(figsize=(4.8, 2.8))
        fig.patch.set_facecolor(C_SURFACE); ax.set_facecolor('#faf7f2')

        ax.axhspan(0,   40, alpha=0.10, color=C_FAIBLE)
        ax.axhspan(40,  60, alpha=0.10, color=C_MOYEN)
        ax.axhspan(60,  85, alpha=0.10, color=C_ELEVE)
        ax.axhspan(85, 108, alpha=0.10, color=C_CRIT)
        for y, lbl_z, c in [(40,'Moyen',C_MOYEN),(60,'Eleve',C_ELEVE),(85,'Critique',C_CRIT)]:
            ax.axhline(y, color=c, lw=0.6, ls='--', alpha=0.5)
            ax.text(4.55, y+1, lbl_z, fontsize=7, color=c, fontweight='800', va='bottom')

        ax.fill_between(range(5), probs, alpha=0.15, color=lc)
        ax.plot(range(5), probs, color=lc, lw=2.5, marker='o', markersize=7,
                markerfacecolor='white', markeredgewidth=2.5, markeredgecolor=lc, zorder=5)
        for i, (x, y) in enumerate(zip(range(5), probs)):
            ax.annotate(f'{y:.0f}%', (x, y), textcoords='offset points',
                        xytext=(0, 9 if y < 88 else -14),
                        ha='center', fontsize=9, fontweight='800', color=C_TEXT)

        ax.set_xticks(range(5)); ax.set_xticklabels(labels, fontsize=8, color=C_MUTED)
        ax.set_yticks([0,25,50,75,100])
        ax.set_yticklabels(['0%','25%','50%','75%','100%'], fontsize=8, color=C_MUTED2)
        ax.set_ylim(0, 108); ax.set_xlim(-0.4, 5.2)
        ax.tick_params(length=0)
        for s in ax.spines.values(): s.set_visible(False)
        ax.grid(axis='y', color=C_BORDER, lw=0.6)
        plt.tight_layout(pad=0.8)
        st.pyplot(fig, use_container_width=True); plt.close()
        st.caption(f"Occupation attendue calculee par chaine de Markov — risque saturation 30 min : {inspect['p30']*100:.0f}%")


# ════════════════════════════════════════════════════════════════════════════
# TAB 2 — TABLEAU DE BORD
# ════════════════════════════════════════════════════════════════════════════
with tab_board:

    scores_all = [r['score100'] for r in results]
    score_mean = np.mean(scores_all)
    n_faible   = sum(1 for s in scores_all if s >= 70)
    n_moyen    = sum(1 for s in scores_all if 50 <= s < 70)
    n_eleve    = sum(1 for s in scores_all if 30 <= s < 50)
    n_crit     = sum(1 for s in scores_all if s < 30)
    n_total    = len(scores_all)
    lvl_mean, clr_mean, pill_mean, _ = level_info(score_mean)

    # ── KPIs ─────────────────────────────────────────────────────────────────
    k1, k2, k3, k4 = st.columns(4)
    for col_k, val, lbl, sub, accent in [
        (k1, f"{score_mean:.0f}", "Score moyen",
             f'<span class="pill {pill_mean}">{lvl_mean}</span>', clr_mean),
        (k2, str(n_total), "Sites surveilles", "parkings actifs", C_NAVY),
        (k3, f"{(n_eleve+n_crit)/n_total*100:.1f}%", "Creneaux a risque",
             "eleve + critique", C_ELEVE),
        (k4, str(n_crit), "Critiques", "occupation > 85%", C_CRIT),
    ]:
        with col_k:
            st.markdown(f"""
            <div class="card-kpi" style="--accent-color:{accent}">
              <div class="card-label">{lbl}</div>
              <div class="card-value">{val}</div>
              <div class="card-sub">{sub}</div>
            </div>""", unsafe_allow_html=True)

    # ── Donut de repartition ──────────────────────────────────────────────────
    pf = n_faible/n_total*100; pm = n_moyen/n_total*100
    pe = n_eleve/n_total*100;  pc = n_crit/n_total*100
    d_col, b_col = st.columns([1, 2], gap="large")

    with d_col:
        fig_d, ax_d = plt.subplots(figsize=(3.2, 3.2))
        fig_d.patch.set_facecolor(C_SURFACE); ax_d.set_facecolor(C_SURFACE)
        sizes  = [pf, pm, pe, pc]
        colors = [C_FAIBLE, C_MOYEN, C_ELEVE, C_CRIT]
        ax_d.pie(sizes, colors=colors, startangle=90,
                 wedgeprops=dict(width=0.52, edgecolor=C_SURFACE, linewidth=3),
                 counterclock=False)
        ax_d.text(0, 0.10, f"{score_mean:.0f}", ha='center', va='center',
                  fontsize=26, fontweight='900', color=C_TEXT)
        ax_d.text(0, -0.22, "score moyen", ha='center', va='center',
                  fontsize=8, color=C_MUTED2)
        ax_d.axis('equal')
        plt.tight_layout(pad=0)
        st.pyplot(fig_d, use_container_width=True); plt.close()

    with b_col:
        for lbl, count, pct, clr in [
            ("Faible",   n_faible, pf, C_FAIBLE),
            ("Moyen",    n_moyen,  pm, C_MOYEN),
            ("Eleve",    n_eleve,  pe, C_ELEVE),
            ("Critique", n_crit,   pc, C_CRIT),
        ]:
            st.markdown(f"""
            <div style='margin-bottom:12px'>
              <div style='display:flex;justify-content:space-between;align-items:baseline;margin-bottom:5px'>
                <span style='display:flex;align-items:center;gap:8px'>
                  <span style='width:10px;height:10px;border-radius:50%;background:{clr};flex-shrink:0'></span>
                  <span style='font-size:13px;font-weight:700;color:{C_TEXT}'>{lbl}</span>
                </span>
                <span style='font-size:13px;font-weight:800;color:{clr}'>{pct:.0f}%</span>
              </div>
              <div style='background:{C_BORDER};border-radius:4px;height:6px;overflow:hidden'>
                <div style='height:100%;width:{pct:.1f}%;background:{clr};border-radius:4px'></div>
              </div>
              <div style='font-size:10px;color:{C_MUTED};margin-top:3px'>{count} parking{"s" if count>1 else ""}</div>
            </div>
            """, unsafe_allow_html=True)

    # ── Liste + Diagnostic ────────────────────────────────────────────────────
    col_list, col_diag = st.columns([2, 3], gap="large")

    with col_list:
        st.markdown('<div class="sec-label">Classement</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="sec-title">Tous les parkings</div>', unsafe_allow_html=True)
        sel  = st.selectbox("Parking", [r['parking'] for r in results_by_score],
                            label_visibility="collapsed", key="board_sel")
        diag = next(r for r in results if r['parking'] == sel)
        sat_rates = (df[df['WeekType']==weektype]
                     .groupby('SystemCodeNumber')['IsSaturated'].mean() * 100)
        for r in results_by_score:
            sc = int(r['score100'])
            _, _, _, badge_cls = level_info(sc)
            sat_r = sat_rates.get(r['parking'], 0)
            active = "active" if r['parking'] == sel else ""
            st.markdown(f"""
            <div class="park-row {active}">
              <div>
                <div class="park-row-name">{r['parking']}</div>
                <div class="park-row-sub">{r['occ']*100:.0f}% occ &nbsp;·&nbsp; {sat_r:.1f}% hist. critique</div>
              </div>
              <div class="badge {badge_cls}">{sc}</div>
            </div>""", unsafe_allow_html=True)

    with col_diag:
        sc_d = int(diag['score100'])
        lvl_d, clr_d, pill_d, _ = level_info(sc_d)
        st.markdown(f"""
        <div style='display:flex;align-items:center;justify-content:space-between;margin-bottom:14px'>
          <div>
            <div class="sec-label">Analyse detaillee</div>
            <div style='font-size:18px;font-weight:800;color:{C_TEXT};margin-top:2px'>{diag['parking']}</div>
          </div>
          <span class="pill {pill_d}">{lvl_d}</span>
        </div>
        """, unsafe_allow_html=True)

        gx, mx1, mx2, mx3 = st.columns([1.2,1,1,1])
        with gx:
            st.pyplot(draw_gauge(sc_d), use_container_width=True); plt.close()
        for col_k, v, lbl, v_col in [
            (mx1, f"{diag['occ']*100:.0f}%",  "Occupation",  occ_color(diag['occ'])),
            (mx2, f"{diag['p30']*100:.0f}%",  "Risque 30min", C_TEXT),
            (mx3, f"{diag['p60']*100:.0f}%",  "Risque 60min", C_TEXT),
        ]:
            with col_k:
                st.markdown(f"""
                <div class="mini-stat">
                  <div class="mini-stat-val" style="color:{v_col}">{v}</div>
                  <div class="mini-stat-lbl">{lbl}</div>
                </div>""", unsafe_allow_html=True)

        # Courbe de charge journalière
        st.markdown(f'<div class="sec-label" style="margin-top:14px">Charge journaliere</div>',
                    unsafe_allow_html=True)
        pdata = df[df['SystemCodeNumber'] == diag['parking']]
        curve_sem = pdata[pdata['WeekType']=='Semaine'].groupby('Hour')['OccRate'].mean() * 100
        curve_we  = pdata[pdata['WeekType']=='Weekend'].groupby('Hour')['OccRate'].mean() * 100
        all_hours = sorted(set(curve_sem.index) | set(curve_we.index))

        fig_c, ax_c = plt.subplots(figsize=(5.5, 2.8))
        fig_c.patch.set_facecolor(C_SURFACE); ax_c.set_facecolor('#faf7f2')

        ax_c.axhspan(0,   40, alpha=0.10, color=C_FAIBLE)
        ax_c.axhspan(40,  60, alpha=0.10, color=C_MOYEN)
        ax_c.axhspan(60,  85, alpha=0.10, color=C_ELEVE)
        ax_c.axhspan(85, 108, alpha=0.10, color=C_CRIT)
        for y, lbl_z, c in [(40,'Moyen',C_MOYEN),(60,'Eleve',C_ELEVE),(85,'Crit.',C_CRIT)]:
            ax_c.axhline(y, color=c, lw=0.5, ls='--', alpha=0.4)

        if heure in all_hours:
            ax_c.axvline(heure, color=C_ORANGE, lw=1.2, ls=':', alpha=0.8, zorder=4)
            ax_c.text(heure+0.1, 104, f'{heure}h', fontsize=7,
                      color=C_ORANGE, fontweight='800', va='top')

        if len(curve_sem) > 1:
            xs = sorted(curve_sem.index); ys = [curve_sem[h] for h in xs]
            ax_c.fill_between(xs, ys, alpha=0.12, color=C_NAVY)
            ax_c.plot(xs, ys, color=C_NAVY, lw=2.2, marker='o', markersize=5,
                      markerfacecolor='white', markeredgewidth=2, markeredgecolor=C_NAVY,
                      zorder=5, label='Semaine')

        if len(curve_we) > 1:
            xs2 = sorted(curve_we.index); ys2 = [curve_we[h] for h in xs2]
            ax_c.fill_between(xs2, ys2, alpha=0.10, color=C_ORANGE)
            ax_c.plot(xs2, ys2, color=C_ORANGE, lw=2.2, marker='s', markersize=5,
                      markerfacecolor='white', markeredgewidth=2, markeredgecolor=C_ORANGE,
                      zorder=5, label='Weekend', ls='--')

        ax_c.set_xlim(min(all_hours)-0.3, max(all_hours)+0.3)
        ax_c.set_ylim(0, 108)
        ax_c.set_xticks(all_hours)
        ax_c.set_xticklabels([f'{h}h' for h in all_hours], fontsize=8, color=C_MUTED)
        ax_c.set_yticks([0,25,50,75,100])
        ax_c.set_yticklabels(['0%','25%','50%','75%','100%'], fontsize=8, color=C_MUTED2)
        ax_c.tick_params(length=0)
        for s in ax_c.spines.values(): s.set_visible(False)
        ax_c.grid(axis='y', color=C_BORDER, lw=0.5)
        leg = ax_c.legend(fontsize=8, loc='upper left',
                          facecolor=C_SURFACE, edgecolor=C_BORDER,
                          labelcolor=C_TEXT, framealpha=1)
        plt.tight_layout(pad=0.8)
        st.pyplot(fig_c, use_container_width=True); plt.close()
        st.caption("Taux d'occupation moyen par heure — Semaine (bleu) vs Weekend (orange).")

    # ── Alertes & Redirections ────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    col_al, col_rd = st.columns(2, gap="large")

    with col_al:
        st.markdown('<div class="sec-label">Alertes en cours</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="sec-title">Sites a surveiller</div>', unsafe_allow_html=True)
        alerts = [(r['parking'], r['occ'], r['p30']) for r in results if r['occ'] > 0.60]
        alerts.sort(key=lambda x: x[1], reverse=True)
        if alerts:
            for p, occ, p30 in alerts:
                border_c = C_CRIT if occ > 0.85 else C_ELEVE
                lbl_a    = "CRITIQUE" if occ > 0.85 else "ELEVE"
                st.markdown(f"""
                <div class="alert-row" style="border-left-color:{border_c}">
                  <div class="alert-title">{p}
                    <span style="font-size:10px;font-weight:800;color:{border_c};margin-left:8px">{lbl_a}</span>
                  </div>
                  <div class="alert-sub">
                    Occupation {occ*100:.0f}% &nbsp;·&nbsp; Risque saturation 30 min : {p30*100:.0f}%
                  </div>
                </div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style="background:#f0fdf4;border:1px solid #bbf7d0;border-radius:8px;
                        padding:14px;color:{C_FAIBLE};font-size:13px;font-weight:700">
              Reseau stable — aucun parking sature
            </div>""", unsafe_allow_html=True)

    with col_rd:
        st.markdown('<div class="sec-label">Redirections</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="sec-title">Action recommandee</div>', unsafe_allow_html=True)
        saturated = [(r['parking'], r['occ']) for r in results if r['occ'] > 0.85]
        free      = [(r['parking'], r['occ']) for r in results if r['occ'] < 0.60]

        if saturated and free:
            worst_p = max(saturated, key=lambda x: x[1])
            best_p  = min(free,      key=lambda x: x[1])
            gain    = worst_p[1] - best_p[1]
            st.markdown(f"""
            <div class="card" style="border-top:4px solid {C_ORANGE}">
              <div class="card-label">Depuis</div>
              <div style="font-size:16px;font-weight:800;color:{C_CRIT}">{worst_p[0]}</div>
              <div style="font-size:12px;color:{C_MUTED};margin-bottom:14px">
                Sature a {worst_p[1]*100:.0f}%
              </div>
              <div class="card-label">Vers</div>
              <div style="font-size:16px;font-weight:800;color:{C_FAIBLE}">{best_p[0]}</div>
              <div style="font-size:12px;color:{C_MUTED}">
                Disponible a {best_p[1]*100:.0f}% — gain {gain*100:.0f} pts
              </div>
            </div>""", unsafe_allow_html=True)
        elif not saturated:
            st.markdown(f"""
            <div style="background:{C_SURFACE2};border:1px solid {C_BORDER};
                        border-radius:8px;padding:14px;color:{C_MUTED};font-size:13px">
              Aucune redirection necessaire
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style="background:#fff7ed;border:1px solid #fed7aa;
                        border-radius:8px;padding:14px;color:{C_ELEVE};font-size:13px;font-weight:700">
              Tous les parkings sont charges
            </div>""", unsafe_allow_html=True)
