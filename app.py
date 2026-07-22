import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
import base64
import os
import hashlib
from datetime import datetime

# ==========================================
# 1. INITIALIZATION
# ==========================================
# ==========================================
# 2. DATABASE SETUP
# ==========================================
DB_PATH = "airports.db"

def get_conn():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def init_db():
    conn = get_conn()
    c = conn.cursor()

    # Airports table
    c.execute('''CREATE TABLE IF NOT EXISTS airports (
        code TEXT PRIMARY KEY, name TEXT, city TEXT,
        country TEXT, latitude REAL, longitude REAL
    )''')

    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT,
        password TEXT NOT NULL,
        registered_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

    # Seed airports if empty
    c.execute("SELECT COUNT(*) FROM airports")
    if c.fetchone()[0] == 0:
        data = [
            ('JFK','John F. Kennedy International Airport','New York','US',40.6413,-73.7781),
            ('LAX','Los Angeles International Airport','Los Angeles','US',33.9416,-118.4085),
            ('SFO','San Francisco International Airport','San Francisco','US',37.6213,-122.379),
            ('LHR','London Heathrow Airport','London','UK',51.47,-0.4543),
            ('CDG','Charles de Gaulle Airport','Paris','France',49.0097,2.5479),
            ('HND','Haneda Airport','Tokyo','Japan',35.5494,139.7798),
            ('NRT','Narita International Airport','Tokyo','Japan',35.7767,140.3929),
            ('FRA','Frankfurt Airport','Frankfurt','Germany',50.0379,8.5622),
            ('MUC','Munich Airport','Munich','Germany',48.3537,11.7861),
            ('DXB','Dubai International Airport','Dubai','UAE',25.2528,55.3644),
            ('SIN','Singapore Changi Airport','Singapore','Singapore',1.3644,103.9915),
            ('HKG','Hong Kong International Airport','Hong Kong','China',22.308,113.9185),
            ('SYD','Sydney Airport','Sydney','Australia',-33.9461,151.1772),
            ('YYZ','Toronto Pearson International Airport','Toronto','Canada',43.6777,-79.6248),
            ('ORD',"O'Hare International Airport",'Chicago','US',41.9742,-87.9073),
            ('ATL','Hartsfield-Jackson Atlanta International Airport','Atlanta','US',33.6407,-84.4277),
            ('PEK','Beijing Capital International Airport','Beijing','China',40.0799,116.6031),
            ('AMS','Amsterdam Airport Schiphol','Amsterdam','Netherlands',52.3105,4.7683),
            ('DEL','Indira Gandhi International Airport','Delhi','India',28.5562,77.1),
            ('BOM','Chhatrapati Shivaji Maharaj International Airport','Mumbai','India',19.0896,72.8656),
            ('BER','Berlin Brandenburg Airport','Berlin','Germany',52.3667,13.5033),
            ('KIX','Kansai International Airport','Osaka','Japan',34.4347,135.2328),
            ('MAD','Adolfo Suárez Madrid–Barajas Airport','Madrid','Spain',40.4719,-3.5626),
            ('FCO','Leonardo da Vinci–Fiumicino Airport','Rome','Italy',41.8003,12.2389),
            ('IST','Istanbul Airport','Istanbul','Turkey',41.2753,28.7519),
        ]
        c.executemany('INSERT OR IGNORE INTO airports VALUES (?,?,?,?,?,?)', data)

    # Seed a default admin user if it doesn't exist
    c.execute("SELECT COUNT(*) FROM users WHERE username='admin'")
    if c.fetchone()[0] == 0:
        c.execute(
            "INSERT INTO users (username, email, password, registered_at) VALUES (?,?,?,?)",
            ('admin', 'admin@airport.com', hash_pw('admin123'), datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )

    conn.commit()
    conn.close()

def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def register_user(username, email, password):
    try:
        conn = get_conn()
        conn.execute(
            "INSERT INTO users (username, email, password, registered_at) VALUES (?,?,?,?)",
            (username, email, hash_pw(password), datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit()
        conn.close()
        return True, "Registered successfully!"
    except sqlite3.IntegrityError:
        return False, "Username already exists."

def verify_user(username, password):
    conn = get_conn()
    row = conn.execute(
        "SELECT id FROM users WHERE username=? AND password=?",
        (username, hash_pw(password))
    ).fetchone()
    conn.close()
    return row is not None

def get_all_users():
    conn = get_conn()
    df = pd.read_sql("SELECT id, username, email, registered_at FROM users ORDER BY registered_at DESC", conn)
    conn.close()
    return df

def get_airports_df():
    conn = get_conn()
    df = pd.read_sql("SELECT * FROM airports", conn)
    conn.close()
    return df

init_db()

# ==========================================
# 4. IMAGE HELPER
# ==========================================
def img_to_base64(path):
    if os.path.exists(path):
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""

hero_b64   = img_to_base64("airport_hero.png")
pilot_b64  = img_to_base64("airport_pilot.png")

def main():
    # ==========================================
    # 1. CORE CONFIG (MUST BE FIRST)
    # ==========================================
    st.set_page_config(
        page_title="Airport Intelligence System",
        page_icon="✈️",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # ==========================================
    # 3. SESSION STATE
    # ==========================================
    for k, v in [('logged_in', False), ('page', 'login'), ('active_tab', 'Map')]:
        if k not in st.session_state:
            st.session_state[k] = v

    # ==========================================
    # 5. GLOBAL CSS
    # ==========================================
    st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');

*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}

.stApp {{
    background: #FDF2F8; /* Pure Baby Pink */
    font-family: 'Poppins', sans-serif;
    min-height: 100vh;
}}

/* ---- HIDE STREAMLIT DEFAULT CHROME ---- */
#MainMenu, footer, header {{ visibility: hidden; }}
.block-container {{ padding-top: 0 !important; padding-bottom: 0 !important; max-width: 100% !important; }}

/* ---- LOGIN PAGE ---- */
.login-outer {{
    display: flex; align-items: center; justify-content: center;
    min-height: 100vh; padding: 20px; position: relative; z-index: 10;
}}
.login-card {{
    background: white;
    border: 2px solid #FBCFE8;
    border-radius: 32px;
    padding: 50px 60px;
    width: 100%; max-width: 860px;
    box-shadow: 0 15px 45px rgba(244,114,182,0.15);
    display: flex; gap: 40px; align-items: center;
}}
.login-left {{
    flex: 1; text-align: center;
}}
.login-circle {{
    width: 260px; height: 260px;
    border-radius: 50%;
    margin: 0 auto 20px;
    border: 5px solid rgba(236,72,153,0.6);
    box-shadow: 0 0 40px rgba(236,72,153,0.4), 0 0 80px rgba(236,72,153,0.15);
    overflow: hidden;
    animation: pulseCircle 3s ease-in-out infinite;
    position: relative;
}}
@keyframes pulseCircle {{
    0%,100% {{ box-shadow: 0 0 40px rgba(236,72,153,0.4), 0 0 80px rgba(236,72,153,0.15); transform: scale(1); }}
    50%      {{ box-shadow: 0 0 65px rgba(236,72,153,0.7), 0 0 130px rgba(236,72,153,0.3); transform: scale(1.03); }}
}}
.login-circle img {{ width: 100%; height: 100%; object-fit: cover; }}
.circle-swap-btn {{
    background: rgba(255,255,255,0.1); border: 1px solid rgba(255,255,255,0.2);
    color: white; border-radius: 20px; padding: 6px 18px;
    cursor: pointer; font-size: 12px; margin-top: 10px;
    transition: all 0.3s; display: inline-block;
}}
.circle-swap-btn:hover {{ background: rgba(255,255,255,0.2); }}
.login-brand {{ color: #9D174D; font-size: 28px; font-weight: 800; margin: 10px 0 4px; }}
.login-brand span {{ color: #F472B6; }}
.login-sub {{ color: #F472B6; font-size: 13px; letter-spacing: 3px; font-weight: 600; }}
.login-right {{ flex: 1; }}
.tab-switcher {{
    display: flex; background: rgba(236,72,153,0.08);
    border-radius: 50px; padding: 5px; margin-bottom: 28px;
    border: 1px solid rgba(236,72,153,0.2);
}}
.tab-btn {{
    flex: 1; text-align: center; padding: 10px;
    border-radius: 50px; cursor: pointer;
    color: #F472B6; font-weight: 600;
    transition: all 0.3s; font-size: 14px;
}}
.tab-btn.active {{
    background: #F472B6;
    color: white;
    box-shadow: 0 5px 15px rgba(244,114,182,0.4);
}}
.form-label {{
    color: rgba(255,255,255,0.7); font-size: 12px;
    letter-spacing: 1px; margin-bottom: 6px; font-weight: 500;
}}
.stTextInput > div > div > input {{
    background: #FFF1F2 !important;
    border: 2px solid #FBCFE8 !important;
    border-radius: 14px !important;
    color: #9D174D !important;
    padding: 14px 18px !important;
    font-family: 'Poppins', sans-serif !important;
    font-size: 14px !important;
}}
.stTextInput > div > div > input:focus {{
    border-color: #F472B6 !important;
    box-shadow: 0 0 10px rgba(244,114,182,0.2) !important;
}}
.stTextInput > div > div > input::placeholder {{ color: #FDA4AF !important; }}
.stTextInput label {{ color: #BE185D !important; font-family: 'Poppins', sans-serif !important; font-weight: 700 !important; }}
.stButton > button {{
    background: #F472B6 !important;
    color: white !important; border: none !important;
    border-radius: 14px !important; padding: 14px 30px !important;
    font-weight: 700 !important; font-size: 15px !important;
    width: 100% !important; transition: all 0.3s !important;
    font-family: 'Poppins', sans-serif !important;
}}
.stButton > button:hover {{
    background: #DB2777 !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(219,39,119,0.3) !important;
}}

/* ---- SIDEBAR ---- */
.css-1d391kg, [data-testid="stSidebar"] {{
    background: #FDE8F0 !important;
    border-right: 2px solid #FBCFE8;
}}
[data-testid="stSidebar"] * {{ color: #9D174D !important; }}
[data-testid="stSidebar"] .stRadio label {{ color: #BE185D !important; font-weight: 600 !important; }}
[data-testid="stSidebar"] hr {{ border-color: #FBCFE8 !important; }}

/* ---- MAIN CONTENT AREA ---- */
.dash-header {{
    background: white;
    border-bottom: 2px solid #FBCFE8;
    padding: 18px 30px;
    display: flex; align-items: center; justify-content: space-between;
    position: sticky; top: 0; z-index: 100;
}}
.dash-title {{ color: #9D174D; font-size: 22px; font-weight: 700; }}
.dash-title span {{ color: #F472B6; }}
.user-badge {{
    background: #FDF2F8; border: 2px solid #FBCFE8;
    border-radius: 30px; padding: 8px 20px;
    color: #BE185D; font-size: 13px; font-weight: 600;
}}

/* ---- STAT CARDS ---- */
.stat-grid {{
    display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px;
    padding: 24px;
}}
.stat-card {{
    background: white;
    border: 2px solid #FBCFE8;
    border-radius: 20px; padding: 24px;
    text-align: center;
    transition: transform 0.3s, box-shadow 0.3s;
    position: relative; overflow: hidden;
}}
.stat-card:hover {{ transform: translateY(-5px); box-shadow: 0 10px 30px rgba(244,114,182,0.15); }}
.stat-icon {{ font-size: 36px; margin-bottom: 10px; }}
.stat-num {{ color: #DB2777; font-size: 36px; font-weight: 800; }}
.stat-label {{ color: #F472B6; font-size: 13px; margin-top: 4px; font-weight: 600; }}
.stat-blue .stat-num {{ color: #BE185D; }}
.stat-purple .stat-num {{ color: #DB2777; }}
.stat-green .stat-num {{ color: #E11D48; }}
.stat-pink .stat-num {{ color: #9D174D; }}

/* ---- SECTION CARD ---- */
.section-card {{
    background: white;
    border: 2px solid #FBCFE8;
    border-radius: 20px; margin: 0 24px 24px;
    overflow: hidden;
}}
.section-head {{
    padding: 18px 24px;
    border-bottom: 2px solid #FBCFE8;
    display: flex; align-items: center; gap: 10px;
    background: #FDF2F8;
}}
.section-head h3 {{ color: #9D174D; font-size: 16px; font-weight: 700; margin: 0; }}
.section-icon {{ font-size: 20px; }}
.section-body {{ padding: 20px; }}

/* ---- TABLE ---- */
.stDataFrame {{ background: white !important; border-radius: 12px; overflow: hidden; }}
.stDataFrame th {{
    background: #F472B6 !important;
    color: white !important; font-weight: 600 !important;
}}
.stDataFrame td {{ color: #9D174D !important; }}

/* ---- REGISTERED USERS TABLE ---- */
.users-table {{
    width: 100%; border-collapse: collapse;
    font-family: 'Poppins', sans-serif;
}}
.users-table th {{
    background: #F472B6;
    color: white; padding: 14px 18px;
    text-align: left; font-size: 13px;
    letter-spacing: 0.5px;
}}
.users-table td {{
    padding: 12px 18px; color: #9D174D;
    border-bottom: 1px solid #FBCFE8;
    font-size: 13px;
}}
.users-table tr:hover td {{ background: #FDF2F8; }}
.user-num {{
    display: inline-flex; width: 28px; height: 28px;
    background: #F472B6;
    border-radius: 50%; align-items: center; justify-content: center;
    color: white; font-weight: 700; font-size: 12px;
}}

/* ---- QA SECTION ---- */
.qa-bubble {{
    background: #FDF2F8;
    border: 2px solid #FBCFE8;
    border-radius: 16px; padding: 16px 20px;
    color: #9D174D; margin: 10px 0;
    animation: fadeUp 0.4s ease;
}}
@keyframes fadeUp {{ from {{ opacity:0; transform:translateY(10px); }} to {{ opacity:1; transform:translateY(0); }} }}
.qa-question {{ font-weight: 600; color: #BE185D; margin-bottom: 6px; }}
.qa-answer {{ color: #9D174D; font-size: 14px; line-height: 1.6; }}

/* ---- NOTIFICATION ---- */
.success-bar {{
    background: #F0FDF4;
    border: 2px solid #86EFAC;
    padding: 12px 20px; border-radius: 12px;
    color: #166534; font-weight: 600; margin: 10px 0;
}}
.error-bar {{
    background: #FFF1F2;
    border: 2px solid #FECDD3;
    padding: 12px 20px; border-radius: 12px;
    color: #BE123C; font-weight: 600; margin: 10px 0;
}}
</style>
""", unsafe_allow_html=True)

    if not st.session_state.logged_in:
        show_auth()
    else:
        show_dashboard()

# ==========================================
# 6. LOGIN / REGISTER PAGE
# ==========================================
def show_auth():
    if 'auth_tab' not in st.session_state:
        st.session_state.auth_tab = 'signin'

    tab = st.session_state.auth_tab
    img_src = f"data:image/png;base64,{pilot_b64}"
    si_active  = "active" if tab == "signin"   else ""
    reg_active = "active" if tab == "register" else ""

    st.markdown(f"""
    <div class="login-outer">
    <div class="login-card">
      <div class="login-left">
        <div class="login-circle">
          <img src="{img_src}" alt="Airport Crew"/>
        </div>
        <div style="margin-top:16px;">
          <div class="login-brand">&#9992;&#65039; Airport <span>Intelligence</span></div>
          <div class="login-sub">GLOBAL NAVIGATION SYSTEM</div>
        </div>
      </div>
      <div class="login-right">
        <div class="tab-switcher">
          <div class="tab-btn {si_active}">Sign In</div>
          <div class="tab-btn {reg_active}">Register</div>
        </div>
    """, unsafe_allow_html=True)

    # Tab toggle
    t1, t2 = st.columns(2)
    with t1:
        if st.button("Sign In", key="tab_signin", use_container_width=True):
            st.session_state.auth_tab = 'signin'
            st.rerun()
    with t2:
        if st.button("Register", key="tab_register", use_container_width=True):
            st.session_state.auth_tab = 'register'
            st.rerun()

    if tab == "signin":
        username = st.text_input("Username", placeholder="Enter your username", key="si_user")
        password = st.text_input("Password", placeholder="Enter your password", type="password", key="si_pass")
        if st.button("&#9992;&#65039; SIGN IN", key="signin_btn", use_container_width=True):
            if not username or not password:
                st.markdown('<div class="error-bar">&#9888;&#65039; Please enter username and password.</div>', unsafe_allow_html=True)
            elif verify_user(username, password):
                st.session_state.logged_in = True
                st.session_state.current_user = username
                st.rerun()
            else:
                st.markdown('<div class="error-bar">&#10060; Invalid credentials. Please try again.</div>', unsafe_allow_html=True)
                st.markdown('<div style="text-align:center; font-size:12px; color: #9d174d; margin-top:10px;">Haven\'t registered yet? Switch to the <b>Register</b> tab! <br> Or use <b>admin</b> / <b>admin123</b></div>', unsafe_allow_html=True)

    else:
        st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
        new_user = st.text_input("Username", placeholder="Choose a username", key="reg_user")
        new_email = st.text_input("Email", placeholder="your@email.com", key="reg_email")
        new_pass = st.text_input("Password", placeholder="Create a password", type="password", key="reg_pass")
        new_pass2 = st.text_input("Confirm Password", placeholder="Repeat password", type="password", key="reg_pass2")
        if st.button("&#128640; CREATE ACCOUNT", key="register_btn", use_container_width=True):
            if not new_user or not new_pass:
                st.markdown('<div class="error-bar">&#9888;&#65039; Username and password are required.</div>', unsafe_allow_html=True)
            elif new_pass != new_pass2:
                st.markdown('<div class="error-bar">&#10060; Passwords do not match.</div>', unsafe_allow_html=True)
            else:
                ok, msg = register_user(new_user, new_email, new_pass)
                if ok:
                    st.markdown(f'<div class="success-bar">&#9989; {msg} Please sign in.</div>', unsafe_allow_html=True)
                    st.session_state.auth_tab = 'signin'
                else:
                    st.markdown(f'<div class="error-bar">&#10060; {msg}</div>', unsafe_allow_html=True)

    st.markdown("</div></div></div>", unsafe_allow_html=True)

# ==========================================
# 7. NLP & Q&A ENGINE
# ==========================================
def run_sql(query, params=[]):
    try:
        conn = get_conn()
        df = pd.read_sql(query, conn, params=params)
        conn.close()
        return df
    except Exception as e:
        try:
            st.error(f"Database Error: {e}")
        except:
            print(f"Database Error: {e}")
        return None

def parse_query(question):
    """
    Enhanced Rule-based NLP Parser
    Returns: (sql_query, parameters, intent)
    """
    # Clean query: lower, strip, and remove basic punctuation
    q = question.lower().strip()
    for p in ['?', '!', '.', ',']:
        q = q.replace(p, '')
    q_padded = f" {q} "
    
    # 1. Detect Statistics / Top questions FIRST
    if any(x in q for x in ['most', 'top', 'highest', 'biggest']):
        return "SELECT country, COUNT(*) as count FROM airports GROUP BY country ORDER BY count DESC LIMIT 1", [], "top"

    # 2. Determine Intent (Count vs List)
    count_keywords = ['how many', 'number of', 'count', 'total', 'how much', 'quantity']
    list_keywords = ['show', 'list', 'display', 'what are', 'which', 'find', 'give me', 'where are']
    
    intent = "list" # Default
    if any(k in q for k in count_keywords):
        intent = "count"
    elif any(k in q for k in list_keywords):
        intent = "list"
    else:
        # If no keyword, check if a location is mentioned
        intent = "list"

    # 3. Get entities from DB for matching
    conn = get_conn()
    df_meta = pd.read_sql("SELECT DISTINCT city, country, code FROM airports", conn)
    conn.close()
    
    countries = df_meta['country'].unique().tolist()
    cities = df_meta['city'].unique().tolist()
    codes = df_meta['code'].unique().tolist()

    location = None
    loc_type = None

    # 4. Entity Matching (Priority: Country > City > Code)
    # Check for Country (exact word match)
    for country in countries:
        if f" {country.lower()} " in q_padded:
            location = country
            loc_type = "country"
            break
    
    # Check for City if no country found
    if not location:
        for city in cities:
            if f" {city.lower()} " in q_padded:
                location = city
                loc_type = "city"
                break
    
    # Check for Code (explicit check)
    target_code = None
    for code in codes:
        if f" {code.lower()} " in q_padded:
            target_code = code
            break

    # 5. Construct SQL
    if target_code and (len(q.split()) <= 4 or any(x in q for x in ['what is', 'tell me', 'about', 'code'])):
        return "SELECT * FROM airports WHERE code = ?", [target_code], "details"

    if intent == "count":
        if location:
            return f"SELECT COUNT(*) as total FROM airports WHERE {loc_type} = ?", [location], "count"
        else:
            return "SELECT COUNT(*) as total FROM airports", [], "count"
    
    if intent == "list":
        if location:
            return f"SELECT * FROM airports WHERE {loc_type} = ?", [location], "list"
        else:
            return "SELECT * FROM airports", [], "list"

    return None, [], "unknown"

def answer_question(question, df_full):
    query, params, intent = parse_query(question)
    
    if not query:
        return ("I'm not sure how to answer that. Try asking:\n"
                "- *How many airports in US?*\n"
                "- *Number of airports in Tokyo?*\n"
                "- *Show airports in France?*\n"
                "- *List airports in London?*\n"
                "- *What is the total number of airports?*\n"
                "- *Which country has the most airports?*\n"
                "- *What is JFK?*")

    res_df = run_sql(query, params)
    
    if res_df is None or res_df.empty:
        return "I couldn't find any information matching your query."

    if intent == "count":
        count = res_df.iloc[0]['total']
        loc_str = f" in **{params[0]}**" if params else " total"
        return f"There are **{count}** airport(s){loc_str}."

    if intent == "list":
        names = ", ".join(res_df['name'].tolist())
        loc_str = f" in **{params[0]}**" if params else ""
        return f"Found **{len(res_df)}** airport(s){loc_str}: {names}"

    if intent == "details":
        row = res_df.iloc[0]
        return (f"**{row['code']}** is **{row['name']}** located in **{row['city']}, {row['country']}**. "
                f"Coordinates: {row['latitude']:.4f}°N, {row['longitude']:.4f}°E")

    if intent == "top":
        row = res_df.iloc[0]
        return f"**{row['country']}** has the most airports with **{row['count']}** entries."

    return "I found the data but I'm not sure how to display it."

# ==========================================
# 8. DASHBOARD
# ==========================================
def show_dashboard():
    df = get_airports_df()
    users_df = get_all_users()
    user = st.session_state.get('current_user', 'User')

    # Header
    st.markdown(f"""
    <div class="dash-header">
      <div class="dash-title">✈️ Airport <span>Intelligence</span> System</div>
      <div class="user-badge">👤 {user} &nbsp;|&nbsp; 🌐 Global Naviation</div>
    </div>
    """, unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        st.markdown(f"""
        <div style="text-align:center;padding:20px 0;">
          <div style="font-size:48px;">✈️</div>
          <div style="font-weight:800;font-size:18px;margin:8px 0;color:#9D174D;">Airport Intelligence</div>
          <div style="color:#F472B6;font-size:11px;letter-spacing:3px;font-weight:600;">SYSTEM v2.0</div>
        </div>
        <hr style="border-color:#FBCFE8">
        """, unsafe_allow_html=True)

        nav = st.radio(
            "Navigation",
            ["🌍 World Map", "📊 Analytics", "🗂️ Airport Data", "👥 Registered Users", "💬 Q&A Assistant"],
            key="nav"
        )

        st.markdown("<hr style='border-color:#FBCFE8'>", unsafe_allow_html=True)
        st.markdown(f"<div style='text-align:center;font-size:12px;color:#F472B6;'>Logged in as<br><b style='color:#9D174D;'>{user}</b></div>", unsafe_allow_html=True)
        st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
        if st.button("🔓 Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.current_user = ''
            st.rerun()

    # ---- STAT CARDS ----
    country_count = df['country'].nunique()
    city_count = df['city'].nunique()
    reg_count = len(users_df)

    st.markdown(f"""
    <div class="stat-grid">
      <div class="stat-card stat-blue">
        <div class="stat-icon">✈️</div>
        <div class="stat-num">{len(df)}</div>
        <div class="stat-label">Total Airports</div>
      </div>
      <div class="stat-card stat-purple">
        <div class="stat-icon">🌍</div>
        <div class="stat-num">{country_count}</div>
        <div class="stat-label">Countries</div>
      </div>
      <div class="stat-card stat-green">
        <div class="stat-icon">🏙️</div>
        <div class="stat-num">{city_count}</div>
        <div class="stat-label">Cities</div>
      </div>
      <div class="stat-card stat-pink">
        <div class="stat-icon">👥</div>
        <div class="stat-num">{reg_count}</div>
        <div class="stat-label">Registered Users</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ---- NAVIGATION PAGES ----
    section = nav

    # ==== WORLD MAP ====
    if "World Map" in section:
        st.markdown('<div class="section-card"><div class="section-head"><span class="section-icon">🌍</span><h3>Interactive World Map — Airport Locations</h3></div><div class="section-body">', unsafe_allow_html=True)

        fig_map = px.scatter_geo(
            df, lat='latitude', lon='longitude',
            hover_name='name',
            hover_data={'city': True, 'country': True, 'code': True, 'latitude': False, 'longitude': False},
            color='country',
            size_max=15,
            projection='natural earth',
            title=""
        )
        fig_map.update_traces(marker=dict(size=12, line=dict(width=1, color='white')))
        fig_map.update_geos(
            showcoastlines=True, coastlinecolor="rgba(99,179,237,0.4)",
            showland=True, landcolor="rgba(20,30,60,0.8)",
            showocean=True, oceancolor="rgba(10,15,40,0.9)",
            showlakes=True, lakecolor="rgba(10,15,40,0.7)",
            showcountries=True, countrycolor="rgba(99,179,237,0.2)",
            showframe=False,
            bgcolor="rgba(0,0,0,0)"
        )
        fig_map.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            geo_bgcolor='rgba(0,0,0,0)',
            height=550,
            margin=dict(l=0, r=0, t=0, b=0),
            legend=dict(
                bgcolor='rgba(255,255,255,0.05)',
                bordercolor='rgba(255,255,255,0.1)',
                font=dict(color='white', size=11)
            ),
            font=dict(color='white')
        )
        st.plotly_chart(fig_map, use_container_width=True)
        st.markdown('</div></div>', unsafe_allow_html=True)

    # ==== ANALYTICS ====
    elif "Analytics" in section:
        col1, col2 = st.columns(2)

        with col1:
            st.markdown('<div class="section-card"><div class="section-head"><span class="section-icon">🥧</span><h3>Airports by Country (Pie)</h3></div><div class="section-body">', unsafe_allow_html=True)
            country_counts = df['country'].value_counts().reset_index()
            country_counts.columns = ['Country', 'Count']
            fig_pie = px.pie(
                country_counts, names='Country', values='Count',
                color_discrete_sequence=px.colors.qualitative.Bold,
                hole=0.4
            )
            fig_pie.update_traces(
                textposition='inside', textinfo='percent+label',
                marker=dict(line=dict(color='rgba(0,0,0,0.2)', width=2))
            )
            fig_pie.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white', family='Poppins'),
                legend=dict(bgcolor='rgba(0,0,0,0)', font=dict(color='white', size=10)),
                margin=dict(l=10, r=10, t=10, b=10), height=380
            )
            st.plotly_chart(fig_pie, use_container_width=True)
            st.markdown('</div></div>', unsafe_allow_html=True)

        with col2:
            st.markdown('<div class="section-card"><div class="section-head"><span class="section-icon">📊</span><h3>Top Cities by Airport Count</h3></div><div class="section-body">', unsafe_allow_html=True)
            city_counts = df['city'].value_counts().head(10).reset_index()
            city_counts.columns = ['City', 'Count']
            fig_bar = px.bar(
                city_counts, x='Count', y='City', orientation='h',
                color='Count',
                color_continuous_scale=['#4f46e5', '#7c3aed', '#a78bfa'],
                text='Count'
            )
            fig_bar.update_traces(textposition='outside', marker_line_width=0)
            fig_bar.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white', family='Poppins'),
                xaxis=dict(showgrid=False, color='rgba(255,255,255,0.3)'),
                yaxis=dict(showgrid=False, color='white'),
                coloraxis_showscale=False,
                margin=dict(l=10, r=40, t=10, b=10), height=380
            )
            st.plotly_chart(fig_bar, use_container_width=True)
            st.markdown('</div></div>', unsafe_allow_html=True)

        # Percentage comparison
        st.markdown('<div class="section-card"><div class="section-head"><span class="section-icon">📈</span><h3>Country Share — Percentage Comparison</h3></div><div class="section-body">', unsafe_allow_html=True)
        total = len(df)
        pct_df = df['country'].value_counts().reset_index()
        pct_df.columns = ['Country', 'Airports']
        pct_df['Percentage'] = (pct_df['Airports'] / total * 100).round(1)
        pct_df['Share'] = pct_df['Percentage'].astype(str) + '%'

        fig_pct = go.Figure()
        colors = px.colors.qualitative.Vivid * 3
        for i, row in pct_df.iterrows():
            fig_pct.add_trace(go.Bar(
                name=row['Country'],
                x=[row['Country']],
                y=[row['Percentage']],
                text=f"{row['Percentage']}%",
                textposition='outside',
                marker_color=colors[i % len(colors)],
                hovertemplate=f"<b>{row['Country']}</b><br>Airports: {row['Airports']}<br>Share: {row['Percentage']}%<extra></extra>"
            ))
        fig_pct.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white', family='Poppins'),
            xaxis=dict(showgrid=False, color='rgba(255,255,255,0.5)', tickangle=-30),
            yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)', color='rgba(255,255,255,0.5)', title='Percentage (%)'),
            showlegend=False, height=350, barmode='group',
            margin=dict(l=10, r=10, t=30, b=80)
        )
        st.plotly_chart(fig_pct, use_container_width=True)

        # Comparison table
        st.markdown("<br>", unsafe_allow_html=True)
        styled_rows = ""
        for _, row in pct_df.iterrows():
            bar_width = int(row['Percentage'] * 3)
            styled_rows += f"""
            <tr>
              <td><b>{row['Country']}</b></td>
              <td style="text-align:center;">{row['Airports']}</td>
              <td>
                <div style="background:rgba(255,255,255,0.05);border-radius:10px;overflow:hidden;height:16px;">
                  <div style="width:{bar_width}%;background:linear-gradient(90deg,#4f46e5,#a78bfa);height:100%;border-radius:10px;"></div>
                </div>
              </td>
              <td style="text-align:center;color:#a78bfa;font-weight:700;">{row['Percentage']}%</td>
            </tr>"""

        st.markdown(f"""
        <table class="users-table">
          <thead><tr>
            <th>Country</th><th>Airports</th><th>Share Bar</th><th>% Share</th>
          </tr></thead>
          <tbody>{styled_rows}</tbody>
        </table>
        """, unsafe_allow_html=True)
        st.markdown('</div></div>', unsafe_allow_html=True)

    # ==== AIRPORT DATA ====
    elif "Airport Data" in section:
        st.markdown('<div class="section-card"><div class="section-head"><span class="section-icon">🗂️</span><h3>All Airport Records</h3></div><div class="section-body">', unsafe_allow_html=True)

        search = st.text_input("🔍 Search airports...", placeholder="Type city, country, name or code...", key="search_airports")
        filtered = df
        if search:
            mask = (
                df['name'].str.contains(search, case=False, na=False) |
                df['city'].str.contains(search, case=False, na=False) |
                df['country'].str.contains(search, case=False, na=False) |
                df['code'].str.contains(search, case=False, na=False)
            )
            filtered = df[mask]

        st.markdown(f"<div style='color:rgba(255,255,255,0.5);font-size:13px;margin-bottom:10px;'>Showing {len(filtered)} airport(s)</div>", unsafe_allow_html=True)
        st.dataframe(
            filtered.rename(columns={'code': 'Code', 'name': 'Name', 'city': 'City', 'country': 'Country', 'latitude': 'Latitude', 'longitude': 'Longitude'}),
            use_container_width=True, height=420
        )
        st.markdown('</div></div>', unsafe_allow_html=True)

    # ==== REGISTERED USERS ====
    elif "Registered Users" in section:
        st.markdown(f'<div class="section-card"><div class="section-head"><span class="section-icon">👥</span><h3>Registered Users — {len(users_df)} Members</h3></div><div class="section-body">', unsafe_allow_html=True)

        if len(users_df) == 0:
            st.markdown('<div style="text-align:center;color:rgba(255,255,255,0.4);padding:40px;">No users registered yet.</div>', unsafe_allow_html=True)
        else:
            rows_html = ""
            for i, row in users_df.iterrows():
                email_display = row['email'] if row['email'] else "—"
                reg_date = str(row['registered_at'])[:16] if row['registered_at'] else "—"
                rows_html += f"""
                <tr>
                  <td><span class="user-num">{row['id']}</span></td>
                  <td><b>{row['username']}</b></td>
                  <td style="color:rgba(255,255,255,0.5);">{email_display}</td>
                  <td style="color:rgba(255,255,255,0.5);font-size:12px;">{reg_date}</td>
                </tr>"""

            st.markdown(f"""
            <table class="users-table">
              <thead><tr>
                <th>#</th><th>Username</th><th>Email</th><th>Registered At</th>
              </tr></thead>
              <tbody>{rows_html}</tbody>
            </table>
            """, unsafe_allow_html=True)

        st.markdown('</div></div>', unsafe_allow_html=True)

    # ==== Q&A ASSISTANT ====
    elif "Q&A" in section:
        st.markdown('<div class="section-card"><div class="section-head"><span class="section-icon">💬</span><h3>Airport Q&A Assistant</h3></div><div class="section-body">', unsafe_allow_html=True)

        st.markdown("""
        <div style="background:rgba(79,70,229,0.1);border:1px solid rgba(79,70,229,0.2);
                    border-radius:14px;padding:16px;margin-bottom:20px;color:rgba(255,255,255,0.7);font-size:13px;line-height:1.8;">
          💡 <b style="color:white;">Ask me anything about airports!</b><br>
          Try: <i>"How many airports are in Japan?"</i> &nbsp;|&nbsp;
          <i>"What is DXB?"</i> &nbsp;|&nbsp;
          <i>"Which country has the most airports?"</i>
        </div>
        """, unsafe_allow_html=True)

        if 'qa_history' not in st.session_state:
            st.session_state.qa_history = []

        question = st.text_input("Ask a question about airports...", placeholder="e.g. How many airports are in India?", key="qa_input")
        col1, col2 = st.columns([3, 1])
        with col1:
            ask_btn = st.button("🔍 Ask", key="ask_btn", use_container_width=True)
        with col2:
            if st.button("🗑️ Clear", key="clear_qa", use_container_width=True):
                st.session_state.qa_history = []
                st.rerun()

        if ask_btn and question:
            answer = answer_question(question, df)
            st.session_state.qa_history.insert(0, (question, answer))

        for q_text, a_text in st.session_state.qa_history[:10]:
            st.markdown(f"""
            <div class="qa-bubble">
              <div class="qa-question">❓ {q_text}</div>
              <div class="qa-answer">🤖 {a_text}</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown('</div></div>', unsafe_allow_html=True)

# ==========================================
# 9. MAIN ROUTER
# ==========================================
if __name__ == "__main__":
    main()
