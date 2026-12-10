import os
import re
import uuid
import html
import hashlib
import secrets
import hmac
from datetime import datetime

import pandas as pd
import streamlit as st

# =========================================================
# BUEA CONNECT — CSV DEVELOPMENT VERSION
# =========================================================
st.set_page_config(page_title="Buea Connect", page_icon="💜", layout="centered")

st.markdown("""
<style>
.stApp {background:linear-gradient(180deg,#fff7fb 0%,#fbf8ff 55%,#fff 100%);font-family:Segoe UI,sans-serif}
.block-container {max-width:900px;padding-top:1.1rem;padding-bottom:2rem}
.bc-hero {background:linear-gradient(120deg,#d93678,#8952c7);padding:20px 18px;border-radius:22px;color:white;text-align:center;margin-bottom:14px;box-shadow:0 8px 24px #b54b8b22}
.bc-hero h1 {color:white!important;font-size:2rem!important;margin:3px 0!important}
.bc-hero p {margin:0;color:#fff2f8;font-size:.88rem}
.bc-kicker {letter-spacing:2px;font-size:.65rem;font-weight:700;opacity:.9}
div[data-testid="stRadio"] > div {gap:7px}
div[data-testid="stRadio"] label {background:white;border:1px solid #f0d7e5;border-radius:13px;padding:8px 11px}
div.stButton>button,div.stFormSubmitButton>button {border-radius:13px;border:1px solid #edcddd;background:white;color:#713456;font-weight:650;min-height:42px}
div.stButton>button:hover,div.stFormSubmitButton>button:hover {border-color:#d93678;color:#b52f6c}
[data-testid="stVerticalBlockBorderWrapper"] {background:white;border:1px solid #f1dce8;border-radius:18px;padding:12px}
h1,h2,h3 {color:#542b49}
small,.stCaption {color:#846b7b}
</style>
<div class="bc-hero">
 <div class="bc-kicker">BUEA • CAMEROON</div>
 <h1>Buea Connect 💜</h1>
 <p>Meet people. Explore connections. Find your kind of love.</p>
</div>
""", unsafe_allow_html=True)

PROFILE_FILE = "profiles.csv"
MESSAGE_FILE = "messages.csv"
QUEUE_FILE = "blind_date_queue.csv"
DATE_FILE = "blind_dates.csv"
DATE_MESSAGE_FILE = "blind_date_messages.csv"
REQUEST_FILE = "connection_requests.csv"
BLOCK_FILE = "blocks.csv"
REPORT_FILE = "reports.csv"
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

INTENTIONS = ["Serious Relationship","Marriage","Sugar Daddy","Sugar Mommy","Friendship","Friends with Benefits","Companionship"]
HOBBIES = ["Football ⚽","Music 🎵","Dancing 💃","Reading 📚","Cooking 🍲","Travelling ✈️","Gym 💪","Movies 🎬","Gaming 🎮","Church ⛪","Business 💼","Fashion 👗","Photography 📸","Swimming 🏊","Praying 🙏","Party 🎉"]

PROFILE_COLUMNS = ["name","age","gender","area","phone","pin","category","intentions","password_salt","password_hash","hobbies","bio","photo"]
MESSAGE_COLUMNS = ["from_phone","from_name","to_phone","to_name","text","time"]
QUEUE_COLUMNS = ["phone","gender","preferred_gender","min_age","max_age","mode","created"]
DATE_COLUMNS = ["date_id","phone1","phone2","reveal1","reveal2","decision1","decision2","status","created"]
DATE_MESSAGE_COLUMNS = ["date_id","sender","text","time"]
REQUEST_COLUMNS = ["request_id","from_phone","to_phone","intro","status","created","updated"]
BLOCK_COLUMNS = ["blocker","blocked","created"]
REPORT_COLUMNS = ["report_id","reporter","reported","reason","details","created","status"]

def load_csv(filename, columns):
    if os.path.exists(filename):
        try:
            df = pd.read_csv(filename, dtype=str).fillna("")
        except Exception:
            st.error(f"Could not read {filename}. Please keep a backup before changing files.")
            df = pd.DataFrame(columns=columns)
    else:
        df = pd.DataFrame(columns=columns)
    for c in columns:
        if c not in df.columns:
            df[c] = ""
    return df[columns + [c for c in df.columns if c not in columns]]

def save_csv(df, filename):
    # CSV is suitable for development only; simultaneous writes are not transactional.
    temp = filename + ".tmp"
    df.to_csv(temp, index=False)
    os.replace(temp, filename)

profiles = load_csv(PROFILE_FILE, PROFILE_COLUMNS)
messages = load_csv(MESSAGE_FILE, MESSAGE_COLUMNS)
queue = load_csv(QUEUE_FILE, QUEUE_COLUMNS)
dates = load_csv(DATE_FILE, DATE_COLUMNS)
date_messages = load_csv(DATE_MESSAGE_FILE, DATE_MESSAGE_COLUMNS)
requests = load_csv(REQUEST_FILE, REQUEST_COLUMNS)
blocks = load_csv(BLOCK_FILE, BLOCK_COLUMNS)
reports = load_csv(REPORT_FILE, REPORT_COLUMNS)

OLD_MAP = {"Ready For Marriage":"Marriage","Sugar Mummy":"Sugar Mommy","Bestie With Benefit":"Friends with Benefits","Come We Stay":"Companionship"}
for idx, row in profiles.iterrows():
    if not str(row.get("intentions","")).strip():
        old = str(row.get("category","")).strip()
