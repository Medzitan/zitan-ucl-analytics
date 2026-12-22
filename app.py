import streamlit as st
import pandas as pd
import math
import io
import requests
import time
from datetime import datetime

# ================= 1) إعدادات الصفحة =================
st.set_page_config(
    page_title="⚽ UCL PRO - Zitanov Analytics",
    page_icon="⭐",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# قراءة المفتاح من إعدادات الموقع
FOOTBALL_DATA_TOKEN = st.secrets["FOOTBALL_DATA_TOKEN"]

# كلمة سر الإحصائيات الخاصة
ADMIN_PASSWORD = "ZITAN2026"

# ================= 2) الشريط الجانبي (Login) =================
with st.sidebar:
    st.markdown("---")
    st.markdown("📱 **واتساب:** [0619892740](https://wa.me/212619892740)")
    st.markdown("### 🔐 دخول الإحصائيات الخاصة")
    with st.form("login_form"):
        admin_pass = st.text_input("كلمة السر:", type="password", key="admin_pass_input")
        submitted = st.form_submit_button("🔓 دخول للإحصائيات", use_container_width=True)
    if "is_admin" not in st.session_state:
        st.session_state["is_admin"] = False
    if submitted:
        if admin_pass.strip() == ADMIN_PASSWORD:
            st.session_state["is_admin"] = True
        else:
            st.session_state["is_admin"] = False
    is_admin = st.session_state["is_admin"]
    if is_admin:
        st.success("✅ مرحبا أيها المدير! الإحصائيات مفتوحة")
    else:
        st.info("ℹ️ الإحصائيات المتقدمة محمية بكلمة سر.")

# ================= 3) تصميم CSS =================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800;900&display=swap');

html, body {
    font-family: 'Cairo', sans-serif !important;
}

.stApp {
    overflow-x: hidden;
    background:
        radial-gradient(circle at 15% 10%, rgba(0, 210, 255, 0.16), transparent 35%),
        radial-gradient(circle at 85% 15%, rgba(124, 58, 237, 0.18), transparent 35%),
        radial-gradient(circle at 50% 95%, rgba(251, 191, 36, 0.10), transparent 40%),
        linear-gradient(145deg, #020614 0%, #040b1c 45%, #07142e 100%);
    color: #f1f5f9;
}

.stApp p, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp span, .stApp label {
    direction: rtl;
    text-align: right;
}

::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-track { background: #040b1c; }
::-webkit-scrollbar-thumb { background: #00d2ff; border-radius: 4px; }

#MainMenu, footer {visibility: hidden;}
header, [data-testid="stHeader"] {background: transparent !important;}

.ucl-banner {
    background: linear-gradient(135deg, rgba(0,210,255,0.18) 0%, rgba(10,26,56,0.95) 45%, rgba(124,58,237,0.22) 100%);
    border: 1px solid rgba(0, 210, 255, 0.35);
    padding: 24px 22px;
    border-radius: 22px;
    text-align: center;
    box-shadow: 0 16px 40px rgba(0,0,0,0.6), inset 0 1px 0 rgba(255,255,255,0.15);
    margin-bottom: 18px;
}
.ucl-badge {
    display: inline-block;
    background: linear-gradient(90deg, #00d2ff, #7c3aed);
    color: #ffffff;
    font-weight: 900;
    font-size: 0.8rem;
    padding: 5px 16px;
    border-radius: 999px;
    letter-spacing: 1.5px;
    margin-bottom: 8px;
    box-shadow: 0 4px 14px rgba(0,210,255,0.4);
}
.ucl-banner h1 {
    color: #ffffff;
    font-size: 2rem;
    font-weight: 900;
    margin: 0;
    background: linear-gradient(90deg, #ffffff 0%, #7dd3fc 50%, #c4b5fd 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.ucl-banner p {
    color: #cbd5e1;
    font-size: 0.96rem;
    margin-top: 8px;
    font-weight: 600;
}

.section-header {
    background: linear-gradient(90deg, rgba(10,26,56,0.95), rgba(4,11,28,0.5));
    border-right: 5px solid #00d2ff;
    border-left: 1px solid rgba(255,255,255,0.08);
    padding: 12px 20px;
    border-radius: 12px;
    font-size: 1.12rem;
    font-weight: 800;
    color: #ffffff;
    margin: 18px 0 12px 0;
    box-shadow: 0 6px 18px rgba(0,0,0,0.3);
}

.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
    margin-bottom: 18px;
}
@media (max-width: 900px) {
    .kpi-grid { grid-template-columns: repeat(2, 1fr); }
}
.kpi-card {
    background: linear-gradient(145deg, rgba(10,26,56,0.95), rgba(4,11,28,0.92));
    border: 1px solid rgba(0,210,255,0.18);
    border-radius: 18px;
    padding: 16px 14px;
    text-align: center;
    position: relative;
    overflow: hidden;
    box-shadow: 0 10px 25px rgba(0,0,0,0.4);
}
.kpi-card::before {
    content: "";
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
}
.kpi-cyan::before { background: linear-gradient(90deg, #00d2ff, #38bdf8); }
.kpi-violet::before { background: linear-gradient(90deg, #7c3aed, #a78bfa); }
.kpi-gold::before { background: linear-gradient(90deg, #fbbf24, #f59e0b); }
.kpi-silver::before { background: linear-gradient(90deg, #cbd5e1, #94a3b8); }

.kpi-label { color: #94a3b8; font-size: 0.88rem; font-weight: 600; }
.kpi-value { font-size: 1.75rem; font-weight: 900; margin-top: 4px; }
.kpi-cyan .kpi-value { color: #38bdf8; }
.kpi-violet .kpi-value { color: #c4b5fd; }
.kpi-gold .kpi-value { color: #fbbf24; }
.kpi-silver .kpi-value { color: #e2e8f0; }

.stButton > button {
    background: linear-gradient(135deg, #0284c7 0%, #00d2ff 50%, #7c3aed 100%) !important;
    color: #ffffff !important;
    font-weight: 800 !important;
    border-radius: 14px !important;
    border: none !important;
    padding: 12px 22px !important;
    font-size: 1rem !important;
    box-shadow: 0 8px 22px rgba(0, 210, 255, 0.35) !important;
}
.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 28px rgba(0, 210, 255, 0.55) !important;
}

[data-testid="stDownloadButton"] button {
    background: linear-gradient(135deg, #d97706 0%, #fbbf24 50%, #fde68a 100%) !important;
    color: #040b1c !important;
    font-weight: 900 !important;
    border-radius: 14px !important;
    border: 1px solid #fde68a !important;
    padding: 12px 22px !important;
    font-size: 1rem !important;
    box-shadow: 0 8px 22px rgba(251, 191, 36, 0.45) !important;
}
[data-testid="stDownloadButton"] button p {
    color: #040b1c !important;
    font-weight: 900 !important;
}

[data-testid="stDataFrame"], [data-testid="stDataEditor"] {
    border-radius: 16px !important;
    overflow: hidden !important;
    border: 1px solid rgba(0, 210, 255, 0.35) !important;
    box-shadow: 0 10px 28px rgba(0,0,0,0.45) !important;
}

.ucl-table-wrap {
    overflow-x: auto;
    border-radius: 16px;
    border: 1px solid rgba(0,210,255,0.28);
    box-shadow: 0 12px 30px rgba(0,0,0,0.5);
    background: #07142e;
    margin-bottom: 18px;
}
.ucl-table {
    width: 100%;
    border-collapse: collapse;
    font-family: 'Cairo', sans-serif;
    direction: rtl;
    font-size: 0.86rem;
}
.ucl-table thead th {
    background: linear-gradient(90deg, #0a1a38, #102a56);
    color: #38bdf8;
    font-weight: 800;
    padding: 12px 9px;
    border-bottom: 2px solid rgba(0,210,255,0.35);
    white-space: nowrap;
    text-align: center;
}
.ucl-table tbody td {
    padding: 10px 9px;
    color: #f1f5f9;
    border-bottom: 1px solid rgba(255,255,255,0.07);
    text-align: center;
    white-space: nowrap;
    font-weight: 600;
}
.ucl-table tbody tr:nth-child(even) {
    background: rgba(16, 42, 86, 0.45);
}
.ucl-table tbody tr:hover {
    background: rgba(0, 210, 255, 0.12);
}
.badge-win { color: #34d399; font-weight: 900; }
.badge-draw { color: #fbbf24; font-weight: 900; }
.badge-score { color: #7dd3fc; font-weight: 900; }

.footer-pro {
    text-align: center;
    color: #64748b;
    font-size: 0.86rem;
    margin-top: 26px;
    padding: 14px;
    border-top: 1px solid rgba(255,255,255,0.07);
}
</style>
""", unsafe_allow_html=True)

# ================= 4) رأس الصفحة =================
st.markdown("""
<div class="ucl-banner">
    <div class="ucl-badge">⭐ ZIZO • UEFA CHAMPIONS LEAGUE ANALYTICS</div>
    <h1>                                    ⚽ منصة لتوقعات كرة القدم</h1>
    <p>تحليل إحصائي متقدم • جلب تلقائي للإحصائيات • النتائج الدقيقة • الركنيات • الكروت</p>
</div>
""", unsafe_allow_html=True)


HEADERS = {"X-Auth-Token": FOOTBALL_DATA_TOKEN}
BASE_URL = "https://api.football-data.org/v4"

COMPETITIONS = {
    "CL": "دوري أبطال أوروبا ⭐",
    "PL": "إنجليزي PL",
    "PD": "إسباني LL",
    "SA": "إيطالي SA",
    "BL1": "ألماني BL",
    "FL1": "فرنسي L1",
    "DED": "هولندي ED",
    "PPL": "برتغالي PL"
}

BASE_CSV = "https://www.football-data.co.uk/mmz4281"
SEASONS = ["2627", "2526", "2425"]
CSV_LEAGUES = {
    "E0": "إنجليزي PL", "E1": "إنجليزي CH",
    "SP1": "إسباني LL", "I1": "إيطالي SA",
    "D1": "ألماني BL", "F1": "فرنسي L1",
    "N1": "هولندي ED", "P1": "برتغالي PL",
    "B1": "بلجيكي", "T1": "تركي"
}

ALIASES = {
    "man city": "Man City", "manchester city": "Man City",
    "man united": "Man United", "man utd": "Man United", "manchester united": "Man United",
    "nott'm forest": "Nott'm Forest", "nottingham forest": "Nott'm Forest", "forest": "Nott'm Forest",
    "tottenham": "Tottenham", "spurs": "Tottenham",
    "newcastle": "Newcastle", "newcastle united": "Newcastle",
    "wolves": "Wolves", "wolverhampton": "Wolves",
    "brighton": "Brighton", "west ham": "West Ham",
    "crystal palace": "Crystal Palace", "leeds": "Leeds", "leeds united": "Leeds",
    "psg": "Paris SG", "paris sg": "Paris SG", "paris saint-germain": "Paris SG",
    "bayern": "Bayern Munich", "bayern munich": "Bayern Munich", "bayern münchen": "Bayern Munich",
    "dortmund": "Dortmund", "borussia dortmund": "Dortmund",
    "leverkusen": "Leverkusen", "bayer leverkusen": "Leverkusen",
    "m'gladbach": "M'gladbach", "borussia m'gladbach": "M'Gladbach",
    "atleti": "Ath Madrid", "atletico": "Ath Madrid", "atletico madrid": "Ath Madrid", "ath madrid": "Ath Madrid", "atlético madrid": "Ath Madrid",
    "athletic": "Ath Bilbao", "athletic bilbao": "Ath Bilbao", "ath bilbao": "Ath Bilbao",
    "sociedad": "Sociedad", "real sociedad": "Sociedad",
    "betis": "Betis", "real betis": "Betis",
    "celta": "Celta", "celta vigo": "Celta",
    "vallecano": "Vallecano", "rayo vallecano": "Vallecano",
    "inter": "Inter", "internazionale": "Inter",
    "ac milan": "Milan", "milan": "Milan",
    "juventus": "Juventus", "juve": "Juventus",
    "roma": "Roma", "as roma": "Roma",
    "lazio": "Lazio", "napoli": "Napoli",
    "galatasaray": "Galatasaray", "fenerbahce": "Fenerbahce",
    "club brugge": "Club Brugge", "bruges": "Club Brugge",
    "stuttgart": "Stuttgart", "vfb stuttgart": "Stuttgart",
    "aston villa": "Aston Villa", "villa": "Aston Villa"
}

def clean_team(name):
    n = str(name).lower().strip()
    for w in [" fc", " afc", " cf", " sc", " ac", " as", " ssc", " ss", " cd", " ud", " rc", " club", " united", " utd"]:
        n = n.replace(w, "")
    return " ".join(n.split())

@st.cache_data(ttl=86400)
def fetch_csv_team_stats():
    stats = {}
    for season in SEASONS:
        loaded_any = False
        for code, league_label in CSV_LEAGUES.items():
            url = f"{BASE_CSV}/{season}/{code}.csv"
            try:
                df = pd.read_csv(url, encoding="latin1")
                if "HomeTeam" not in df.columns or len(df) < 10:
                    continue
                loaded_any = True
                for c in ["FTHG","FTAG","HST","AST","HC","AC","HY","AY"]:
                    if c not in df.columns:
                        df[c] = 0
                df = df.dropna(subset=["HomeTeam","AwayTeam","FTHG","FTAG"])
                teams = set(df["HomeTeam"]).union(set(df["AwayTeam"]))
                for team in teams:
                    h = df[df["HomeTeam"] == team]
                    a = df[df["AwayTeam"] == team]
                    n = len(h) + len(a)
                    if n < 3:
                        continue
                    stats[clean_team(team)] = {
                        "league": league_label,
                        "gf": float((h["FTHG"].sum() + a["FTAG"].sum()) / n),
                        "ga": float((h["FTAG"].sum() + a["FTHG"].sum()) / n),
                        "shots": float((h["HST"].sum() + a["AST"].sum()) / n),
                        "corners": float((h["HC"].sum() + a["AC"].sum()) / n),
                        "cards": float((h["HY"].sum() + a["AY"].sum()) / n),
                    }
            except Exception:
                continue
        if loaded_any and stats:
            break
    return stats

def lookup_team_stats(team_name, stats):
    raw = str(team_name).lower().strip()
    if raw in ALIASES:
        k = clean_team(ALIASES[raw])
        if k in stats:
            return stats[k]
    k = clean_team(team_name)
    if k in stats:
        return stats[k]
    for sk, sv in stats.items():
        if k and (k == sk or k in sk or sk in k):
            return sv
    for word in k.split():
        if len(word) > 3:
            for sk, sv in stats.items():
                if word in sk:
                    return sv
    return None

@st.cache_data(ttl=1800)
def fetch_upcoming_matches():
    rows = []
    csv_stats = fetch_csv_team_stats()

    for code, league_name in COMPETITIONS.items():
        url = f"{BASE_URL}/competitions/{code}/matches?status=SCHEDULED"
        try:
            r = requests.get(url, headers=HEADERS, timeout=15)
            if r.status_code == 429:
                time.sleep(2)
                r = requests.get(url, headers=HEADERS, timeout=15)
            if r.status_code != 200:
                continue
            matches = r.json().get("matches", [])[:8]
            for m in matches:
                home = m.get("homeTeam", {}).get("shortName") or m.get("homeTeam", {}).get("name") or "فريق 1"
                away = m.get("awayTeam", {}).get("shortName") or m.get("awayTeam", {}).get("name") or "فريق 2"
                date_str = m.get("utcDate", "")[:16].replace("T", " ")

                h_stats = lookup_team_stats(home, csv_stats)
                a_stats = lookup_team_stats(away, csv_stats)

                is_cl = (code == "CL")
                def_g = 1.65 if is_cl else 1.35
                def_c = 5.3 if is_cl else 4.8
                def_k = 2.1
                def_s = 5.0 if is_cl else 4.5

                h_gf = h_stats["gf"] if h_stats else def_g
                h_ga = h_stats["ga"] if h_stats else def_g
                a_gf = a_stats["gf"] if a_stats else def_g
                a_ga = a_stats["ga"] if a_stats else def_g

                g1 = round((h_gf + a_ga) / 2, 2)
                g2 = round((a_gf + h_ga) / 2, 2)
                s1 = round(h_stats["shots"], 2) if h_stats else def_s
                s2 = round(a_stats["shots"], 2) if a_stats else def_s
                c1 = round(h_stats["corners"], 2) if h_stats else def_c
                c2 = round(a_stats["corners"], 2) if a_stats else def_c
                k1 = round(h_stats["cards"], 2) if h_stats else def_k
                k2 = round(a_stats["cards"], 2) if a_stats else def_k

                rows.append({
                    "التاريخ": date_str,
                    "الدوري": league_name,
                    "الفريق_1": home,
                    "الفريق_2": away,
                    "أهداف_1": max(0.4, min(3.5, g1)),
                    "أهداف_2": max(0.4, min(3.5, g2)),
                    "تسديدات_1": max(2.0, min(9.0, s1)),
                    "تسديدات_2": max(2.0, min(9.0, s2)),
                    "ركنيات_1": max(2.0, min(9.0, c1)),
                    "ركنيات_2": max(2.0, min(9.0, c2)),
                    "كروت_1": max(1.0, min(4.5, k1)),
                    "كروت_2": max(1.0, min(4.5, k2))
                })
            time.sleep(1.2)
        except Exception:
            continue
    return pd.DataFrame(rows)


_, col_btn, _ = st.columns([1, 2, 1])
with col_btn:
    if st.button("🔄 جلب المباريات + الإحصائيات الحقيقية أوتوماتيكياً", use_container_width=True):
        with st.spinner("⏳ جاري جلب المباريات وحساب معدلات الفرق..."):
            api_df = fetch_upcoming_matches()
            if not api_df.empty:
                st.session_state["matches_df"] = api_df
                st.success(f"✅ تم جلب {len(api_df)} مباراة مع الإحصائيات الحقيقية!")
            else:
                st.warning("⚠️ ما جبناش مباريات حالياً، تأكد من المفتاح أو جرب من بعد.")

if "matches_df" not in st.session_state:
    st.session_state["matches_df"] = pd.DataFrame({
        "التاريخ": ["2026-12-20 21:00", "2026-12-20 21:00", "2026-12-21 21:00"],
        "الدوري": ["دوري أبطال أوروبا ⭐", "دوري أبطال أوروبا ⭐", "إنجليزي PL"],
        "الفريق_1": ["Real Madrid", "Bayern Munich", "Arsenal"],
        "الفريق_2": ["Man City", "PSG", "Liverpool"],
        "أهداف_1": [2.1, 2.4, 2.0],
        "أهداف_2": [2.0, 1.8, 1.9],
        "تسديدات_1": [5.8, 6.4, 5.5],
        "تسديدات_2": [5.6, 5.2, 5.4],
        "ركنيات_1": [6.5, 7.0, 6.2],
        "ركنيات_2": [6.1, 5.8, 5.9],
        "كروت_1": [2.1, 1.8, 2.0],
        "كروت_2": [2.2, 1.9, 2.1]
    })

# ================= 7) الفلاتر =================
st.markdown('<div class="section-header">🔎 1. فلترة المباريات واختيار الدوريات</div>', unsafe_allow_html=True)

full_df = st.session_state["matches_df"]
all_leagues = sorted(full_df["الدوري"].dropna().unique().tolist())

f_col1, f_col2, f_col3 = st.columns([2, 2, 1])
with f_col1:
    selected_leagues = st.multiselect("🏆 اختر الدوري / الدوريات:", options=all_leagues, default=all_leagues, key="league_filter")
with f_col2:
    search_team = st.text_input("🔍 بحث عن فريق (اختياري):", value="", key="search_team_input")
with f_col3:
    date_filter = st.date_input("📅 التاريخ:", value=None, key="date_filter")

filtered_df = full_df[full_df["الدوري"].isin(selected_leagues)] if selected_leagues else full_df.iloc[0:0]
if search_team.strip():
    q = search_team.strip().lower()
    filtered_df = filtered_df[
        filtered_df["الفريق_1"].str.lower().str.contains(q, na=False) |
        filtered_df["الفريق_2"].str.lower().str.contains(q, na=False)
    ]
if date_filter is not None:
    date_str_filter = date_filter.strftime("%Y-%m-%d")
    filtered_df = filtered_df[filtered_df["التاريخ"].str.startswith(date_str_filter, na=False)]

# ================= 8) جدول الإدخال =================
st.markdown('<div class="section-header">📝 2. إدخال وتعديل بيانات المباريات</div>', unsafe_allow_html=True)

edited_df = st.data_editor(
    filtered_df,
    num_rows="dynamic",
    use_container_width=True,
    height=280,
    column_config={
        "التاريخ": st.column_config.TextColumn("📅 التاريخ"),
        "الدوري": st.column_config.TextColumn("🏆 الدوري"),
        "الفريق_1": st.column_config.TextColumn("⚽ الفريق 1"),
        "الفريق_2": st.column_config.TextColumn("🛡️ الفريق 2"),
        "أهداف_1": st.column_config.NumberColumn("🥅 أهداف 1", min_value=0.0, max_value=6.0, step=0.1),
        "أهداف_2": st.column_config.NumberColumn("🥅 أهداف 2", min_value=0.0, max_value=6.0, step=0.1),
        "تسديدات_1": st.column_config.NumberColumn("🎯 تسديدات 1", min_value=0.0, max_value=15.0, step=0.1),
        "تسديدات_2": st.column_config.NumberColumn("🎯 تسديدات 2", min_value=0.0, max_value=15.0, step=0.1),
        "ركنيات_1": st.column_config.NumberColumn("🚩 ركنيات 1", min_value=0.0, max_value=15.0, step=0.1),
        "ركنيات_2": st.column_config.NumberColumn("🚩 ركنيات 2", min_value=0.0, max_value=15.0, step=0.1),
        "كروت_1": st.column_config.NumberColumn("🟨 كروت 1", min_value=0.0, max_value=10.0, step=0.1),
        "كروت_2": st.column_config.NumberColumn("🟨 كروت 2", min_value=0.0, max_value=10.0, step=0.1),
    },
    key="matches_editor"
)

if not edited_df.empty and len(edited_df) == len(filtered_df):
    st.session_state["matches_df"].loc[edited_df.index, edited_df.columns] = edited_df

# ================= 9) الحسابات =================
def poisson(k, lam):
    return (lam**k) * math.exp(-lam) / math.factorial(k)

def probs(l1, l2, maxg=8):
    p1 = [poisson(i, l1) for i in range(maxg)]
    p2 = [poisson(j, l2) for j in range(maxg)]
    w1 = d = w2 = o15 = o25 = btts = 0
    scores = []
    for i in range(maxg):
        for j in range(maxg):
            p = p1[i] * p2[j]
            scores.append((p, i, j))
            if i > j: w1 += p
            elif i == j: d += p
            else: w2 += p
            if i + j > 1.5: o15 += p
            if i + j > 2.5: o25 += p
            if i > 0 and j > 0: btts += p
    scores.sort(reverse=True)
    return w1, d, w2, o15, o25, btts, scores

def over_total(lam, th):
    return 1 - sum(poisson(k, lam) for k in range(int(th) + 1))

def analyze(row):
    t1, t2 = str(row["الفريق_1"]), str(row["الفريق_2"])
    g1 = float(row["أهداف_1"]) if pd.notna(row["أهداف_1"]) else 1.3
    g2 = float(row["أهداف_2"]) if pd.notna(row["أهداف_2"]) else 1.2
    s1 = float(row["تسديدات_1"]) if pd.notna(row["تسديدات_1"]) else 4.5
    s2 = float(row["تسديدات_2"]) if pd.notna(row["تسديدات_2"]) else 4.5
    c1 = float(row["ركنيات_1"]) if pd.notna(row["ركنيات_1"]) else 5.0
    c2 = float(row["ركنيات_2"]) if pd.notna(row["ركنيات_2"]) else 5.0
    k1 = float(row["كروت_1"]) if pd.notna(row["كروت_1"]) else 2.0
    k2 = float(row["كروت_2"]) if pd.notna(row["كروت_2"]) else 2.0

    w1, d, w2, o15, o25, btts, scores = probs(g1, g2)

    if w1 >= d and w1 >= w2: pick = f"فوز {t1} ({w1*100:.0f}%)"
    elif w2 >= w1 and w2 >= d: pick = f"فوز {t2} ({w2*100:.0f}%)"
    else: pick = f"تعادل ({d*100:.0f}%)"

    best = scores[0]
    score1 = f"{best[1]}-{best[2]} ({best[0]*100:.0f}%)"
    top3 = " | ".join([f"{i}-{j}" for _, i, j in scores[:3]])

    ctot, ktot, stot = c1 + c2, k1 + k2, s1 + s2

    return pd.Series({
        "التوقع": pick,
        "1X": f"{(w1+d)*100:.0f}%",
        "X2": f"{(w2+d)*100:.0f}%",
        "النتيجة الدقيقة": score1,
        "أفضل 3 نتائج": top3,
        "+1.5 هدف": f"{o15*100:.0f}%",
        "+2.5 هدف": f"{o25*100:.0f}%",
        "يسجلان": f"{btts*100:.0f}%",
        "ركنيات": f"{ctot:.1f}",
        "ركنيات +9.5": f"{over_total(ctot, 9.5)*100:.0f}%",
        "كروت": f"{ktot:.1f}",
        "كروت +3.5": f"{over_total(ktot, 3.5)*100:.0f}%",
        "تسديدات": f"{stot:.1f}",
        "تسديدات +9.5": f"{over_total(stot, 9.5)*100:.0f}%"
    })

if edited_df.empty:
    st.info("ℹ️ ما كاينش مباريات مطابقة للفلاتر الحالية. بدّل الدوري ولا التاريخ ولا مسح البحث.")
    res = pd.DataFrame()
else:
    res = pd.concat([edited_df, edited_df.apply(analyze, axis=1)], axis=1)

# ================= 10) ملخص KPI =================
total_matches = len(edited_df)
total_leagues = edited_df["الدوري"].nunique() if total_matches > 0 else 0
total_goals = (edited_df["أهداف_1"].fillna(0) + edited_df["أهداف_2"].fillna(0)).sum() if total_matches > 0 else 0
avg_goals = total_goals / total_matches if total_matches > 0 else 0

st.markdown(f"""
<div class="section-header">📊 3. ملخص الأداء والإحصائيات السريعة</div>
<div class="kpi-grid">
    <div class="kpi-card kpi-cyan">
        <div class="kpi-label">⚽ عدد المباريات المعروضة</div>
        <div class="kpi-value">{total_matches}</div>
    </div>
    <div class="kpi-card kpi-violet">
        <div class="kpi-label">🏆 عدد الدوريات</div>
        <div class="kpi-value">{total_leagues}</div>
    </div>
    <div class="kpi-card kpi-gold">
        <div class="kpi-label">🥅 مجموع الأهداف المتوقعة</div>
        <div class="kpi-value">{total_goals:.1f}</div>
    </div>
    <div class="kpi-card kpi-silver">
        <div class="kpi-label">📈 متوسط الأهداف / مباراة</div>
        <div class="kpi-value">{avg_goals:.2f}</div>
    </div>
</div>
""", unsafe_allow_html=True)

    # ================= 11) جدول التوقعات (محمي بكلمة السر) =================
st.markdown('<div class="section-header">🎯 4. التوقعات الاحترافية الكاملة</div>', unsafe_allow_html=True)

if not res.empty and is_admin:
    cols_to_show = [
        "الدوري", "الفريق_1", "الفريق_2", "التوقع", "النتيجة الدقيقة",
        "أفضل 3 نتائج", "+1.5 هدف", "+2.5 هدف", "يسجلان",
        "ركنيات", "ركنيات +9.5", "كروت", "كروت +3.5", "تسديدات", "تسديدات +9.5"
    ]

    html = '<div class="ucl-table-wrap"><table class="ucl-table"><thead><tr>'
    for c in cols_to_show:
        if c in res.columns:
            html += f"<th>{c}</th>"
    html += "</tr></thead><tbody>"

    for _, r in res.iterrows():
        html += "<tr>"
        for c in cols_to_show:
            if c in res.columns:
                val = r[c]
                cls = ""
                if c == "التوقع":
                    cls = "badge-win" if "فوز" in str(val) else "badge-draw"
                elif c == "النتيجة الدقيقة":
                    cls = "badge-score"
                html += f'<td class="{cls}">{val}</td>'
        html += "</tr>"
    html += "</tbody></table></div>"
    st.markdown(html, unsafe_allow_html=True)

    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        res.to_excel(writer, index=False, sheet_name="التوقعات")

    st.download_button(
        label="⬇️ تحميل جميع النتائج (Excel)",
        data=buffer.getvalue(),
        file_name="توقعات_ZiZO_UCL.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )

elif not res.empty and not is_admin:
    st.warning("🔒 الإحصائيات الكاملة متاحة فقط للمدير. أدخل كلمة السر من الشريط الجانبي.")

st.markdown("<div class='footer-pro'>ZITAN UCL ANALYTICS | محرك التحليل الإحصائي Poisson Distribution<br>📱 واتساب: <a href='https://wa.me/212619892740' target='_blank' style='color:#25D366; font-weight:bold;'>0619892740</a></div>", unsafe_allow_html=True)
