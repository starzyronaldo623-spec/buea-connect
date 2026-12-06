import streamlit as st
import pandas as pd
import os
from datetime import datetime

st.set_page_config(page_title="Buea Connect", page_icon="💜", layout="centered")

st.markdown("""
<style>
.stApp { background: #fdf2f8; }
div.stButton > button {
    background: linear-gradient(90deg, #ff4d8d, #a855f7) !important;
    color: white !important; border-radius: 25px !important; border: none !important;
    width: 100% !important; padding: 14px 5px !important; font-weight: bold !important;
}
[data-testid="stVerticalBlockBorderWrapper"] {
    background: white !important; border-radius: 20px !important; padding: 15px !important;
}
</style>
""", unsafe_allow_html=True)

FILE = "profiles.csv"
MSG_FILE = "messages.csv"
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

CATEGORIES = ["All", "Serious Relationship", "Ready For Marriage", "One Night Stand / Hookup", "Surrogate Mom", "Sugar Daddy", "Sugar Mummy", "Single Guys", "Bestie With Benefit", "Friendship", "Come We Stay"]
HOBBIES_LIST = ["Football ⚽", "Music 🎵", "Dancing 💃", "Reading 📚", "Cooking 🍲", "Travelling ✈️", "Gym 💪", "Movies 🎬", "Gaming 🎮", "Church ⛪", "Business 💼", "Fashion 👗", "Photography 📸", "Swimming 🏊", "Praying 🙏", "Party 🎉"]
COLS = ["name","age","gender","area","phone","pin","category","hobbies","bio","photo"]

if os.path.exists(FILE):
    try:
        df = pd.read_csv(FILE)
        for c in COLS:
            if c not in df.columns: df[c] = ""
        df = df[COLS].fillna("")
    except: df = pd.DataFrame(columns=COLS)
else: df = pd.DataFrame(columns=COLS)

if os.path.exists(MSG_FILE):
    try: msgs = pd.read_csv(MSG_FILE).fillna("")
    except: msgs = pd.DataFrame(columns=["from_phone","from_name","to_phone","to_name","text","time"])
else: msgs = pd.DataFrame(columns=["from_phone","from_name","to_phone","to_name","text","time"])

if "user_phone" not in st.session_state: st.session_state.user_phone = None
if "page" not in st.session_state: st.session_state.page = "Home"
if "filter_cat" not in st.session_state: st.session_state.filter_cat = "All"
if "chat_with" not in st.session_state: st.session_state.chat_with = None

def safe(r, col):
    try:
        v = r[col]
        return "" if str(v)=="nan" else v
    except: return ""

def show_photo(photo):
    if not photo or str(photo)=="":
        st.markdown("<div style='text-align:center; font-size:60px; background:#fce7f3; border-radius:15px; padding:20px;'>👤</div>", unsafe_allow_html=True)
        return
    if str(photo).startswith("http"): st.image(photo, use_container_width=True)
    elif os.path.exists(str(photo)): st.image(photo, use_container_width=True)
    elif os.path.exists(os.path.join(UPLOAD_DIR, str(photo))): st.image(os.path.join(UPLOAD_DIR, str(photo)), use_container_width=True)

def save_photo(uploaded, phone):
    if uploaded is None: return ""
    ext = uploaded.name.split(".")[-1]
    filename = f"{phone}_{datetime.now().strftime('%Y%m%d%H%M%S')}.{ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    with open(filepath, "wb") as f: f.write(uploaded.getbuffer())
    return filepath

def get_my_name():
    if not st.session_state.user_phone: return "Guest"
    m = df[df["phone"].astype(str)==str(st.session_state.user_phone)]
    return m.iloc[0]["name"] if len(m)>0 else "Me"

st.markdown("<h1 style='text-align:center; color:#d63384;'>💜 Buea Connect</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:#7c3aed; font-weight:bold;'>Find Real Love, Friendship & Fun ✨</p>", unsafe_allow_html=True)

if st.session_state.user_phone:
    st.success(f"Logged in as {get_my_name()} ✅")
else:
    st.info("👋 Not logged in - Login to chat")

n1, n2 = st.columns(2)
with n1:
    if st.button("🏠 Home"): st.session_state.page="Home"; st.rerun()
with n2:
    if st.button("📝 Register"): st.session_state.page="Register"; st.rerun()
n3, n4 = st.columns(2)
with n3:
    if st.button("🔑 Login"): st.session_state.page="Login"; st.rerun()
with n4:
    if st.button("👤 My Profile"): st.session_state.page="Profile"; st.rerun()
if st.button("💬 My Chats"): st.session_state.page="Chats"; st.rerun()

# ===== CATEGORIES - NOW RADIO = GUARANTEED UNDER UNDER =====
st.write("### 🔥 Choose Your Category")
st.session_state.filter_cat = st.radio("Tap one category:", CATEGORIES, index=CATEGORIES.index(st.session_state.filter_cat) if st.session_state.filter_cat in CATEGORIES else 0)

if st.session_state.page == "Home":
    st.write(f"**Showing: {st.session_state.filter_cat}**")
    show = df.copy()
    if st.session_state.filter_cat != "All":
        show = show[show["category"] == st.session_state.filter_cat]
    if len(show)==0:
        st.info("No one here yet. Be the FIRST to Register! 👑")
    for _, r in show.iterrows():
        with st.container(border=True):
            show_photo(safe(r,"photo"))
            st.markdown(f"### {safe(r,'name')} ⭐ {safe(r,'age')} yrs • {safe(r,'gender')}")
            st.markdown(f"📍 **{safe(r,'area')}** | 💜 **{safe(r,'category')}**")
            st.write(f"🎯 Hobbies: {safe(r,'hobbies')}")
            st.markdown(f"<div style='background:#fdf2f8; padding:10px; border-radius:10px;'>{safe(r,'bio')}</div>", unsafe_allow_html=True)
            st.write("")
            # PHONE DELETED - NO PHONE, NO WHATSAPP
            if st.button(f"💬 Chat with {safe(r,'name')}", key=f"chat_{safe(r,'phone')}", use_container_width=True):
                if not st.session_state.user_phone:
                    st.error("⚠️ You must LOGIN first to chat!")
                    st.session_state.page="Login"
                else:
                    st.session_state.chat_with = str(safe(r,'phone'))
                    st.session_state.page = "Chat"
                st.rerun()

elif st.session_state.page == "Register":
    st.header("💖 Create Account")
    with st.form("reg"):
        name = st.text_input("Full Name *")
        age = st.number_input("Age *", min_value=18, max_value=70, value=22)
        gender = st.selectbox("Boy or Girl? *", ["Girl", "Boy"])
        area = st.text_input("Location * e.g Buea, Douala")
        phone = st.text_input("Phone / WhatsApp * (HIDDEN - Nobody will see it)")
        pin = st.text_input("Create Password *", type="password")
        category = st.selectbox("Choose Your Category *", CATEGORIES[1:])
        hobbies_selected = st.multiselect("Select Your Hobbies - Tap to select ✅", HOBBIES_LIST)
        bio = st.text_area("About You - Your Biographic *", height=150, placeholder="Hi, my name is... I am from Buea. I love music and football...")
        uploaded = st.file_uploader("📸 Upload Your Photo", type=["jpg","jpeg","png"])
        photo_link = st.text_input("OR Photo Link (optional)")
        agree = st.checkbox("I am 18+")
        submit = st.form_submit_button("CREATE MY ACCOUNT ⭐")
        if submit:
            if not name or not phone or not pin or not agree:
                st.error("Fill Name, Phone, Password and tick 18+")
            elif phone in df["phone"].astype(str).values:
                st.error("Already registered. Go to Login.")
            else:
                hobbies = ", ".join(hobbies_selected)
                photo_path = ""
                if uploaded is not None: photo_path = save_photo(uploaded, phone)
                elif photo_link: photo_path = photo_link
                new = pd.DataFrame([{"name":name,"age":age,"gender":gender,"area":area,"phone":phone,"pin":pin,"category":category,"hobbies":hobbies,"bio":bio,"photo":photo_path}])
                df = pd.concat([df, new], ignore_index=True)
                df.to_csv(FILE, index=False)
                st.success(f"Welcome {name}! Now Login ⭐"); st.balloons()

elif st.session_state.page == "Login":
    st.header("🔑 Login")
    phone = st.text_input("Phone Number")
    pin = st.text_input("Password", type="password")
    if st.button("LOGIN 💜"):
        m = df[(df["phone"].astype(str)==str(phone)) & (df["pin"].astype(str)==str(pin))]
        if len(m)>0:
            st.session_state.user_phone=str(phone); st.session_state.page="Home"; st.success("Login success!"); st.rerun()
        else: st.error("Wrong phone or password")

elif st.session_state.page == "Profile":
    if not st.session_state.user_phone: st.warning("Login first")
    else:
        me = df[df["phone"].astype(str)==st.session_state.user_phone]
        if len(me)>0:
            r = me.iloc[0]
            st.header(f"👑 Welcome {safe(r,'name')} ⭐")
            show_photo(safe(r,"photo"))
            st.write(f"{safe(r,'age')} | {safe(r,'gender')} | {safe(r,'area')} | {safe(r,'category')}")
            st.write(f"🎯 Hobbies: {safe(r,'hobbies')}")
            st.write(f"📝 Bio: {safe(r,'bio')}")
            st.info("🔒 Your phone is HIDDEN. Only you can see it here.")
            st.write(f"Your phone (only you): {safe(r,'phone')}")
            st.write("### ✏️ Edit My Profile")
            new_bio = st.text_area("Edit Your Bio", value=safe(r,"bio"), height=150)
            new_hobbies = st.multiselect("Edit Hobbies", HOBBIES_LIST, default=[h for h in HOBBIES_LIST if h in str(safe(r,"hobbies"))])
            new_photo = st.file_uploader("📸 Change / Upload New Photo", type=["jpg","jpeg","png"], key="edit_photo")
            if st.button("Save My Changes 💜"):
                idx = df[df["phone"].astype(str)==st.session_state.user_phone].index[0]
                df.at[idx, "bio"] = new_bio
                df.at[idx, "hobbies"] = ", ".join(new_hobbies)
                if new_photo is not None: df.at[idx, "photo"] = save_photo(new_photo, st.session_state.user_phone)
                df.to_csv(FILE, index=False)
                st.success("Saved! ✅"); st.rerun()
            if st.button("Logout"):
                st.session_state.user_phone=None; st.session_state.page="Home"; st.rerun()

elif st.session_state.page == "Chats":
    st.header("💬 My Chats")
    if not st.session_state.user_phone: st.warning("Login first")
    else:
        my = msgs[(msgs["from_phone"].astype(str)==str(st.session_state.user_phone)) | (msgs["to_phone"].astype(str)==str(st.session_state.user_phone))]
        if len(my)==0: st.info("No chats yet. Go Home and tap Chat!")
        else:
            people = set(my["from_phone"].tolist() + my["to_phone"].tolist())
            people.discard(str(st.session_state.user_phone))
            for p in people:
                person = df[df["phone"].astype(str)==str(p)]
                pname = person.iloc[0]["name"] if len(person)>0 else p
                if st.button(f"💬 Open chat with {pname}", key=f"open_{p}"):
                    st.session_state.chat_with = str(p); st.session_state.page="Chat"; st.rerun()

elif st.session_state.page == "Chat":
    if not st.session_state.user_phone:
        st.warning("Login first")
        if st.button("Go to Login"): st.session_state.page="Login"; st.rerun()
    elif not st.session_state.chat_with:
        st.warning("Go Home and pick someone")
    else:
        other = df[df["phone"].astype(str)==str(st.session_state.chat_with)]
        other_name = other.iloc[0]["name"] if len(other)>0 else st.session_state.chat_with
        st.header(f"💬 Chat with {other_name}")
        if st.button("⬅ Back"): st.session_state.page="Home"; st.rerun()
        if os.path.exists(MSG_FILE): msgs = pd.read_csv(MSG_FILE).fillna("")
        conv = msgs[((msgs["from_phone"].astype(str)==str(st.session_state.user_phone)) & (msgs["to_phone"].astype(str)==str(st.session_state.chat_with))) | ((msgs["from_phone"].astype(str)==str(st.session_state.chat_with)) & (msgs["to_phone"].astype(str)==str(st.session_state.user_phone)))]
        if len(conv)==0: st.info("No messages yet. Say Hi! 👋")
        for _, m in conv.iterrows():
            is_me = str(m["from_phone"])==str(st.session_state.user_phone)
            who = "You" if is_me else m["from_name"]
            if is_me:
                st.markdown(f"<div style='background:#e9d5ff; border-radius:15px; padding:10px; margin:5px 0; text-align:right;'><b>{who}:</b><br>{m['text']}<br><small>{m['time']}</small></div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div style='background:white; border-radius:15px; padding:10px; margin:5px 0; border:1px solid #fbcfe8;'><b>{who}:</b><br>{m['text']}<br><small>{m['time']}</small></div>", unsafe_allow_html=True)
        with st.form("send_msg", clear_on_submit=True):
            txt = st.text_input("Type your message...")
            send = st.form_submit_button("Send 💜")
            if send and txt:
                new_msg = pd.DataFrame([{"from_phone":str(st.session_state.user_phone),"from_name":get_my_name(),"to_phone":str(st.session_state.chat_with),"to_name":str(other_name),"text":txt,"time":datetime.now().strftime("%Y-%m-%d %H:%M")}])
                if os.path.exists(MSG_FILE):
                    old = pd.read_csv(MSG_FILE).fillna("")
                    msgs = pd.concat([old, new_msg], ignore_index=True)
                else: msgs = new_msg
                msgs.to_csv(MSG_FILE, index=False)
                st.rerun()
