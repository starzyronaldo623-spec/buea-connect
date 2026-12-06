import streamlit as st
import pandas as pd
import os
from datetime import datetime

st.set_page_config(page_title="Buea Connect", page_icon="💜", layout="centered")

# ===== FRESH MODERN BEAUTIFUL DESIGN - NOT OLD =====
st.markdown("""
<style>
.stApp { background: #FFF7FB; font-family: 'Segoe UI', sans-serif; }
div.stButton > button {
    background: white !important; color: #111827 !important;
    border: none !important; border-radius: 22px !important;
    width: 100% !important; padding: 18px 8px !important;
    font-weight: 700 !important; font-size: 15px !important;
    box-shadow: 0 6px 20px rgba(0,0,0,0.07) !important;
}
div.stButton > button:hover { transform: scale(1.02); }
[data-testid="stVerticalBlockBorderWrapper"] {
    background: white !important; border-radius: 24px !important; padding: 18px !important;
    box-shadow: 0 6px 20px rgba(0,0,0,0.06) !important; border: none !important;
}
</style>
""", unsafe_allow_html=True)

FILE="profiles.csv"; MSG_FILE="messages.csv"
JOBS_FILE="jobs.csv"; HOUSING_FILE="housing.csv"
PARTY_GROUPS_FILE="party_groups.csv"; PARTY_MSG_FILE="party_messages.csv"
SPORTS_FILE="sports_groups.csv"; SPORTS_MSG_FILE="sports_messages.csv"
STUDY_FILE="study_groups.csv"; STUDY_MSG_FILE="study_messages.csv"
UPLOAD_DIR="uploads"; os.makedirs(UPLOAD_DIR, exist_ok=True)

CATEGORIES=["All","Serious Relationship","Ready For Marriage","One Night Stand / Hookup","Surrogate Mom","Sugar Daddy","Sugar Mummy","Single Guys","Bestie With Benefit","Friendship","Come We Stay"]
CAT_ICONS={"All":"🌍 All","Serious Relationship":"❤️ Serious","Ready For Marriage":"💍 Marriage","One Night Stand / Hookup":"🔥 Hookup","Surrogate Mom":"🤰 Surrogate","Sugar Daddy":"🍬 Sugar Daddy","Sugar Mummy":"🍭 Sugar Mummy","Single Guys":"😎 Single Guys","Bestie With Benefit":"😘 Bestie Benefit","Friendship":"🤝 Friendship","Come We Stay":"🏠 Come We Stay"}
HOBBIES_LIST=["Football ⚽","Music 🎵","Dancing 💃","Reading 📚","Cooking 🍲","Travelling ✈️","Gym 💪","Movies 🎬","Gaming 🎮","Church ⛪","Business 💼","Fashion 👗","Photography 📸","Swimming 🏊","Praying 🙏","Party 🎉"]
COLS=["name","age","gender","area","phone","pin","category","hobbies","bio","photo"]

DEFAULT_PARTIES=[{"name":"🎉 Molyko Night Party","location":"Molyko, Buea","date":"Every Friday - 9PM","organiser":"Buea Connect","desc":"Biggest Friday night turn up! Music, drinks, dancing!"},
{"name":"🏔️ Mountain Party - Fako","location":"Buea Town","date":"Saturday - 7PM","organiser":"Buea Connect","desc":"Party with mountain view! Meet new friends!"},
{"name":"🎂 Birthday & Celebration Group","location":"Great Soppo","date":"Weekends","organiser":"Buea Connect","desc":"Celebrating birthday? Let's celebrate together!"},
{"name":"🕺 Bonduma Turn Up","location":"Bonduma, Buea","date":"Every Saturday - 10PM","organiser":"Buea Connect","desc":"Bonduma boys and girls, let's turn up!"}]
DEFAULT_SPORTS=[{"name":"⚽ Molyko Sunday Football","location":"Molyko Stadium","date":"Every Sunday - 4PM","organiser":"Buea Connect","desc":"Join Sunday football! All levels welcome. Come mingle & play!"},
{"name":"💪 Buea Gym & Fitness Group","location":"Buea Town","date":"Mon / Wed / Fri - 6AM","organiser":"Buea Connect","desc":"Gym partners, running, fitness. Let's stay fit together!"},
{"name":"🏀 Basketball - UB Court","location":"University of Buea","date":"Saturday - 5PM","organiser":"Buea Connect","desc":"Basketball lovers, come ball!"},
{"name":"🏊 Swimming & Chill Group","location":"Limbe / Buea","date":"Weekends","organiser":"Buea Connect","desc":"Swimming, chill, mingle!"}]
DEFAULT_STUDY=[{"name":"📚 UB Law Study Group","location":"University of Buea","date":"Tue / Thu - 3PM","organiser":"Buea Connect","desc":"Law students, study together, share notes & ideas!"},
{"name":"🧬 Science & Biology Group","location":"Buea Town","date":"Mon / Wed - 4PM","organiser":"Buea Connect","desc":"Biology, Chemistry, share ideas, help each other pass!"},
{"name":"💻 Tech & Coding Group","location":"Molyko","date":"Saturday - 2PM","organiser":"Buea Connect","desc":"Learn coding, tech, graphic design together!"},
{"name":"📖 English & Exam Prep","location":"Great Soppo","date":"Everyday - 5PM","organiser":"Buea Connect","desc":"GCE, JAMB, exam prep. Study together, pass together!"}]

def load_csv(path, cols, default_df=None):
    if os.path.exists(path):
        try: return pd.read_csv(path).fillna("")
        except: pass
    if default_df is not None:
        default_df.to_csv(path, index=False); return default_df
    return pd.DataFrame(columns=cols)

df=load_csv(FILE, COLS)
msgs=load_csv(MSG_FILE, ["from_phone","from_name","to_phone","to_name","text","time"])
jobs=load_csv(JOBS_FILE, ["title","type","location","salary","desc","contact_name","time"])
housing=load_csv(HOUSING_FILE, ["title","type","location","price","desc","contact_name","time"])
party_groups=load_csv(PARTY_GROUPS_FILE, ["name","location","date","organiser","desc"], pd.DataFrame(DEFAULT_PARTIES))
party_msgs=load_csv(PARTY_MSG_FILE, ["group","sender","text","time"])
sports_groups=load_csv(SPORTS_FILE, ["name","location","date","organiser","desc"], pd.DataFrame(DEFAULT_SPORTS))
sports_msgs=load_csv(SPORTS_MSG_FILE, ["group","sender","text","time"])
study_groups=load_csv(STUDY_FILE, ["name","location","date","organiser","desc"], pd.DataFrame(DEFAULT_STUDY))
study_msgs=load_csv(STUDY_MSG_FILE, ["group","sender","text","time"])

for k,v in [("user_phone",None),("page","Home"),("filter_cat","All"),("chat_with",None),("party_group",None),("party_name",""),("sports_group",None),("sports_name",""),("study_group",None),("study_name","")]:
    if k not in st.session_state: st.session_state[k]=v

def safe(r,col):
    try:
        v=r[col]; return "" if str(v)=="nan" else v
    except: return ""
def show_photo(photo):
    if not photo or str(photo)=="":
        st.markdown("<div style='text-align:center; font-size:55px; background:linear-gradient(135deg,#FCE7F3,#EDE9FE); border-radius:20px; padding:18px;'>👤</div>", unsafe_allow_html=True); return
    if str(photo).startswith("http"): st.image(photo, use_container_width=True)
    elif os.path.exists(str(photo)): st.image(photo, use_container_width=True)
    elif os.path.exists(os.path.join(UPLOAD_DIR,str(photo))): st.image(os.path.join(UPLOAD_DIR,str(photo)), use_container_width=True)
def save_photo(uploaded, phone):
    if uploaded is None: return ""
    ext=uploaded.name.split(".")[-1]; filename=f"{phone}_{datetime.now().strftime('%Y%m%d%H%M%S')}.{ext}"; filepath=os.path.join(UPLOAD_DIR,filename)
    with open(filepath,"wb") as f: f.write(uploaded.getbuffer())
    return filepath
def get_my_name():
    if not st.session_state.user_phone: return "Guest"
    m=df[df["phone"].astype(str)==str(st.session_state.user_phone)]
    return m.iloc[0]["name"] if len(m)>0 else "Me"

# ===== TOP BAR - FRESH & YOUNG =====
st.markdown("""
<div style='background:linear-gradient(135deg,#FF2E63 0%,#A855F7 50%,#FF9A00 100%); padding:26px 18px 20px 18px; border-radius:26px; text-align:center; margin-bottom:8px; box-shadow:0 10px 30px rgba(255,46,99,0.25);'>
<p style='color:white; margin:0; font-size:13px; letter-spacing:2px; font-weight:700;'>📍 BUEA • CAMEROON</p>
<h1 style='color:white; margin:6px 0 0 0; font-size:36px !important; font-weight:900 !important; line-height:1;'>Buea Connect 💜</h1>
<p style='color:#FFE4E6; margin:8px 0 0 0; font-size:15px;'>Your whole social life in one place ✨</p>
</div>
""", unsafe_allow_html=True)

if st.session_state.user_phone:
    st.success(f"👋 Welcome back, {get_my_name()}")

# ===== SMALL TOP MENU - NOT BIG, JUST ICONS IN 2 ROWS =====
# Row 1
c1,c2,c3,c4 = st.columns(4)
with c1:
    if st.button("🏠", key="nav_home_icon"): st.session_state.page="Home"; st.rerun()
with c2:
    if st.button("👤", key="nav_prof_icon"): st.session_state.page="Profile"; st.rerun()
with c3:
    if st.button("💬", key="nav_chat_icon"): st.session_state.page="Chats"; st.rerun()
with c4:
    if st.button("🔑", key="nav_login_icon"): st.session_state.page="Login"; st.rerun()
st.caption("Home  •  Profile  •  Chats  •  Login")

# ===== HOME = DASHBOARD, NOT RELATIONSHIP =====
if st.session_state.page=="Home":
    st.markdown("### 👋 What do you want today?")
    st.caption("Tap any card - all in 2 columns, under each other")
    # 2 COLUMNS GRID - BEAUTIFUL CARDS
    # Row 1: Fine Love + Party
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("<div style='background:linear-gradient(135deg,#FF2E63,#FF6B9D); border-radius:22px; padding:18px; text-align:center; color:white;'><div style='font-size:42px;'>💖</div><b style='font-size:17px;'>Fine Love</b><br><span style='font-size:12px; opacity:0.9;'>Find love, friends</span></div>", unsafe_allow_html=True)
        if st.button("Open Fine Love →", key="home_love", use_container_width=True): st.session_state.page="FineLove"; st.rerun()
    with col2:
        st.markdown("<div style='background:linear-gradient(135deg,#A855F7,#7C3AED); border-radius:22px; padding:18px; text-align:center; color:white;'><div style='font-size:42px;'>🎉</div><b style='font-size:17px;'>Party & Events</b><br><span style='font-size:12px; opacity:0.9;'>Join party groups</span></div>", unsafe_allow_html=True)
        if st.button("Open Party →", key="home_party", use_container_width=True): st.session_state.page="Party"; st.rerun()
    st.write("")
    # Row 2: Jobs + Housing
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("<div style='background:linear-gradient(135deg,#F59E0B,#F97316); border-radius:22px; padding:18px; text-align:center; color:white;'><div style='font-size:42px;'>💼</div><b style='font-size:17px;'>Jobs & Hustle</b><br><span style='font-size:12px; opacity:0.9;'>Find work / post job</span></div>", unsafe_allow_html=True)
        if st.button("Open Jobs →", key="home_jobs", use_container_width=True): st.session_state.page="Jobs"; st.rerun()
    with col2:
        st.markdown("<div style='background:linear-gradient(135deg,#10B981,#059669); border-radius:22px; padding:18px; text-align:center; color:white;'><div style='font-size:42px;'>🏠</div><b style='font-size:17px;'>Housing</b><br><span style='font-size:12px; opacity:0.9;'>Rooms & houses</span></div>", unsafe_allow_html=True)
        if st.button("Open Housing →", key="home_housing", use_container_width=True): st.session_state.page="Housing"; st.rerun()
    st.write("")
    # Row 3: Sports + Study
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("<div style='background:linear-gradient(135deg,#06B6D4,#3B82F6); border-radius:22px; padding:18px; text-align:center; color:white;'><div style='font-size:42px;'>⚽</div><b style='font-size:17px;'>Sports Groups</b><br><span style='font-size:12px; opacity:0.9;'>Play & mingle</span></div>", unsafe_allow_html=True)
        if st.button("Open Sports →", key="home_sports", use_container_width=True): st.session_state.page="Sports"; st.rerun()
    with col2:
        st.markdown("<div style='background:linear-gradient(135deg,#EC4899,#8B5CF6); border-radius:22px; padding:18px; text-align:center; color:white;'><div style='font-size:42px;'>📚</div><b style='font-size:17px;'>Study Groups</b><br><span style='font-size:12px; opacity:0.9;'>Study together</span></div>", unsafe_allow_html=True)
        if st.button("Open Study →", key="home_study", use_container_width=True): st.session_state.page="Study"; st.rerun()
    st.write("")
    # Register banner
    if not st.session_state.user_phone:
        st.markdown("<div style='background:white; border-radius:22px; padding:16px; text-align:center; box-shadow:0 6px 20px rgba(0,0,0,0.06);'><b>New here? Join Buea Connect 👑</b><br><span style='color:#6B7280; font-size:13px;'>Create account in 1 minute</span></div>", unsafe_allow_html=True)
        if st.button("📝 Create Free Account", key="home_reg", use_container_width=True): st.session_state.page="Register"; st.rerun()
    st.write("---")
    st.caption("💜 Buea Connect - Made for Buea, by Buea")

elif st.session_state.page=="FineLove":
    st.markdown("### 💖 Fine Love")
    st.caption("Find love, friends, bestie - choose category")
    if st.button("⬅ Back to Home", use_container_width=True): st.session_state.page="Home"; st.rerun()
    st.write("### 🔥 Choose Category - 2 in each row")
    for i in range(0, len(CATEGORIES), 2):
        c1, c2 = st.columns(2)
        pair = CATEGORIES[i:i+2]
        for col, cat in zip([c1,c2], pair):
            with col:
                label = ("✓ " if st.session_state.filter_cat==cat else "") + CAT_ICONS.get(cat,cat)
                if st.button(label, key=f"cat_{cat}", use_container_width=True):
                    st.session_state.filter_cat=cat; st.session_state.page="FineLove"; st.rerun()
        st.write("")
    st.write(f"**Showing: {st.session_state.filter_cat}**")
    show=df.copy()
    if st.session_state.filter_cat!="All": show=show[show["category"]==st.session_state.filter_cat]
    if len(show)==0: st.info("No one here yet. Be the FIRST to Register! 👑")
    for _,r in show.iterrows():
        with st.container(border=True):
            show_photo(safe(r,"photo"))
            st.markdown(f"### {safe(r,'name')}  •  {safe(r,'age')} yrs  •  {safe(r,'gender')}")
            st.caption(f"📍 {safe(r,'area')}  •  {safe(r,'category')}")
            st.write(f"🎯 {safe(r,'hobbies')}")
            st.markdown(f"<div style='background:#FFF7FB; padding:12px; border-radius:14px;'>{safe(r,'bio')}</div>", unsafe_allow_html=True)
            st.write("")
            if not st.session_state.user_phone:
                if st.button(f"Login to Chat {safe(r,'name')}", key=f"login_chat_{safe(r,'phone')}", use_container_width=True):
                    st.session_state.page="Login"; st.rerun()
            else:
                if st.button(f"💬 Chat with {safe(r,'name')}", key=f"chat_{safe(r,'phone')}", use_container_width=True):
                    st.session_state.chat_with=str(safe(r,'phone')); st.session_state.page="Chat"; st.rerun()
    if st.button("⬅ Back to Home", key="loveback2", use_container_width=True): st.session_state.page="Home"; st.rerun()

elif st.session_state.page in ["Party","Sports","Study"]:
    # GROUP PAGES
    if st.session_state.page=="Party": groups_df, file_groups, group_key, name_key, chat_page, title, subtitle, create_label = party_groups, PARTY_GROUPS_FILE, "party_group","party_name","PartyChat","🎉 Party & Events","No account needed. Join with nickname.","Create Party Group"
    elif st.session_state.page=="Sports": groups_df, file_groups, group_key, name_key, chat_page, title, subtitle, create_label = sports_groups, SPORTS_FILE, "sports_group","sports_name","SportsChat","⚽ Sports Groups","Mingle & Play. Join football, gym.","Create Sports Group"
    else: groups_df, file_groups, group_key, name_key, chat_page, title, subtitle, create_label = study_groups, STUDY_FILE, "study_group","study_name","StudyChat","📚 Study Groups","Study together, share ideas.","Create Study Group"
    st.header(title); st.write(subtitle)
    if st.button("⬅ Back to Home", use_container_width=True): st.session_state.page="Home"; st.rerun()
    with st.expander(f"➕ {create_label}"):
        g_name=st.text_input("Group Name", key=f"{st.session_state.page}_name"); g_loc=st.text_input("Location", key=f"{st.session_state.page}_loc"); g_date=st.text_input("Date & Time", key=f"{st.session_state.page}_date"); g_desc=st.text_area("About", key=f"{st.session_state.page}_desc")
        if st.button("Create Group", key=f"{st.session_state.page}_create", use_container_width=True):
            if g_name:
                new_g=pd.DataFrame([{"name":g_name,"location":g_loc,"date":g_date,"organiser":get_my_name(),"desc":g_desc}])
                groups_df=pd.concat([groups_df,new_g], ignore_index=True); groups_df.to_csv(file_groups,index=False); st.success("Group Created!"); st.rerun()
            else: st.error("Give group a name")
    for idx,r in groups_df.iterrows():
        with st.container(border=True):
            st.markdown(f"### {safe(r,'name')}"); st.write(f"📍 {safe(r,'location')}  •  🗓️ {safe(r,'date')}"); st.caption(f"Organiser: {safe(r,'organiser')}"); st.write(safe(r,'desc'))
            if st.button(f"Join → {safe(r,'name')}", key=f"join_{st.session_state.page}_{idx}", use_container_width=True):
                st.session_state[group_key]=safe(r,'name'); st.session_state.page=chat_page; st.rerun()

elif st.session_state.page in ["PartyChat","SportsChat","StudyChat"]:
    if st.session_state.page=="PartyChat": group_key,name_key,file_msgs,back_page="party_group","party_name",PARTY_MSG_FILE,"Party"
    elif st.session_state.page=="SportsChat": group_key,name_key,file_msgs,back_page="sports_group","sports_name",SPORTS_MSG_FILE,"Sports"
    else: group_key,name_key,file_msgs,back_page="study_group","study_name",STUDY_MSG_FILE,"Study"
    if not st.session_state[group_key]:
        st.warning("Pick a group first")
        if st.button("Go to Groups", use_container_width=True): st.session_state.page=back_page; st.rerun()
    else:
        st.header(f"{st.session_state[group_key]}")
        if st.button("⬅ Back", use_container_width=True): st.session_state.page=back_page; st.rerun()
        if not st.session_state[name_key]:
            st.write("### 👋 Join - No account needed")
            nick=st.text_input("Your Nickname", key=f"nick_{group_key}")
            if st.button("Join Group Chat", key=f"joinchat_{group_key}", use_container_width=True):
                if nick: st.session_state[name_key]=nick; st.rerun()
                else: st.error("Type nickname")
        else:
            st.success(f"Joined as {st.session_state[name_key]}  •  Number hidden")
            cur=load_csv(file_msgs, ["group","sender","text","time"]); conv=cur[cur["group"]==st.session_state[group_key]]
            if len(conv)==0: st.info("No messages yet. Be first! 👋")
            for _,m in conv.iterrows():
                is_me=str(m["sender"])==st.session_state[name_key]; bg="#FCE7F3" if is_me else "white"; align="right" if is_me else "left"
                st.markdown(f"<div style='background:{bg}; border-radius:16px; padding:10px; margin:6px 0; text-align:{align}; border:1px solid #FCE7F3;'><b>{m['sender']}</b><br>{m['text']}<br><small>{m['time']}</small></div>", unsafe_allow_html=True)
            with st.form(f"send_{group_key}", clear_on_submit=True):
                txt=st.text_input("Message to group..."); send=st.form_submit_button("Send 💜")
                if send and txt:
                    new_msg=pd.DataFrame([{"group":st.session_state[group_key],"sender":st.session_state[name_key],"text":txt,"time":datetime.now().strftime("%Y-%m-%d %H:%M")}])
                    old=load_csv(file_msgs, ["group","sender","text","time"]); cur=pd.concat([old,new_msg], ignore_index=True); cur.to_csv(file_msgs,index=False); st.rerun()

elif st.session_state.page=="Jobs":
    st.header("💼 Jobs & Hustle")
    if st.button("⬅ Back to Home", use_container_width=True): st.session_state.page="Home"; st.rerun()
    with st.expander("➕ Post a Job / Hustle"):
        jt=st.text_input("Job Title"); jtype=st.selectbox("Type", ["I am hiring - I need worker","I am looking for work"]); jloc=st.text_input("Location"); jsal=st.text_input("Salary / Pay"); jdesc=st.text_area("Describe"); jname=st.text_input("Your Name")
        if st.button("Post Job", use_container_width=True):
            if jt and jname:
                new=pd.DataFrame([{"title":jt,"type":jtype,"location":jloc,"salary":jsal,"desc":jdesc,"contact_name":jname,"time":datetime.now().strftime("%Y-%m-%d %H:%M")}])
                jobs=pd.concat([jobs,new], ignore_index=True); jobs.to_csv(JOBS_FILE,index=False); st.success("Job Posted!"); st.rerun()
            else: st.error("Fill Title and Name")
    if len(jobs)==0: st.info("No jobs yet. Be first!")
    for _,r in jobs.iloc[::-1].iterrows():
        with st.container(border=True):
            st.markdown(f"### {safe(r,'title')}"); st.write(f"{safe(r,'type')}  •  📍 {safe(r,'location')}  •  💰 {safe(r,'salary')}"); st.write(safe(r,'desc')); st.caption(f"{safe(r,'contact_name')}  •  {safe(r,'time')}")

elif st.session_state.page=="Housing":
    st.header("🏠 Housing & Rooms")
    if st.button("⬅ Back to Home", use_container_width=True): st.session_state.page="Home"; st.rerun()
    with st.expander("➕ Post Room"):
        ht=st.text_input("Title"); htype=st.selectbox("Type", ["I have a room - For rent","I need a room"]); hloc=st.text_input("Location"); hprice=st.text_input("Price"); hdesc=st.text_area("Describe"); hname=st.text_input("Your Name")
        if st.button("Post Housing", use_container_width=True):
            if ht and hname:
                new=pd.DataFrame([{"title":ht,"type":htype,"location":hloc,"price":hprice,"desc":hdesc,"contact_name":hname,"time":datetime.now().strftime("%Y-%m-%d %H:%M")}])
                housing=pd.concat([housing,new], ignore_index=True); housing.to_csv(HOUSING_FILE,index=False); st.success("Posted!"); st.rerun()
            else: st.error("Fill Title and Name")
    if len(housing)==0: st.info("No housing yet.")
    for _,r in housing.iloc[::-1].iterrows():
        with st.container(border=True):
            st.markdown(f"### {safe(r,'title')}"); st.write(f"{safe(r,'type')}  •  📍 {safe(r,'location')}  •  💰 {safe(r,'price')}"); st.write(safe(r,'desc')); st.caption(f"{safe(r,'contact_name')}  •  {safe(r,'time')}")

elif st.session_state.page=="Register":
    st.header("💖 Create Account")
    if st.button("⬅ Back to Home", use_container_width=True): st.session_state.page="Home"; st.rerun()
    with st.form("reg"):
        name=st.text_input("Full Name *"); age=st.number_input("Age *", min_value=18, max_value=70, value=22); gender=st.selectbox("Boy or Girl? *", ["Girl","Boy"]); area=st.text_input("Location *"); phone=st.text_input("Phone / WhatsApp * (HIDDEN)"); pin=st.text_input("Create Password *", type="password"); category=st.selectbox("Choose Category *", CATEGORIES[1:]); hobbies_selected=st.multiselect("Hobbies", HOBBIES_LIST); bio=st.text_area("About You *", height=120); uploaded=st.file_uploader("📸 Upload Photo", type=["jpg","jpeg","png"]); photo_link=st.text_input("OR Photo Link"); agree=st.checkbox("I am 18+"); submit=st.form_submit_button("CREATE MY ACCOUNT ⭐")
        if submit:
            if not name or not phone or not pin or not agree: st.error("Fill Name, Phone, Password and tick 18+")
            elif phone in df["phone"].astype(str).values: st.error("Already registered. Go to Login.")
            else:
                photo_path=""
                if uploaded is not None: photo_path=save_photo(uploaded, phone)
                elif photo_link: photo_path=photo_link
                new=pd.DataFrame([{"name":name,"age":age,"gender":gender,"area":area,"phone":phone,"pin":pin,"category":category,"hobbies":", ".join(hobbies_selected),"bio":bio,"photo":photo_path}])
                df=pd.concat([df,new], ignore_index=True); df.to_csv(FILE,index=False); st.success(f"Welcome {name}! Now Login"); st.balloons()
elif st.session_state.page=="Login":
    st.header("🔑 Login")
    if st.button("⬅ Back to Home", use_container_width=True): st.session_state.page="Home"; st.rerun()
    phone=st.text_input("Phone Number"); pin=st.text_input("Password", type="password")
    if st.button("LOGIN 💜", use_container_width=True):
        m=df[(df["phone"].astype(str)==str(phone)) & (df["pin"].astype(str)==str(pin))]
        if len(m)>0: st.session_state.user_phone=str(phone); st.session_state.page="Home"; st.success("Login success!"); st.rerun()
        else: st.error("Wrong phone or password")
elif st.session_state.page=="Profile":
    if st.button("⬅ Back to Home", use_container_width=True): st.session_state.page="Home"; st.rerun()
    if not st.session_state.user_phone: st.warning("Login first")
    else:
        me=df[df["phone"].astype(str)==st.session_state.user_phone]
        if len(me)>0:
            r=me.iloc[0]; st.header(f"👑 {safe(r,'name')}"); show_photo(safe(r,"photo")); st.write(f"{safe(r,'age')}  •  {safe(r,'gender')}  •  {safe(r,'area')}  •  {safe(r,'category')}"); st.write(f"🎯 {safe(r,'hobbies')}"); st.write(f"📝 {safe(r,'bio')}"); st.info("🔒 Phone HIDDEN."); st.write(f"Your phone: {safe(r,'phone')}")
            new_bio=st.text_area("Edit Bio", value=safe(r,"bio"), height=120); new_hobbies=st.multiselect("Edit Hobbies", HOBBIES_LIST, default=[h for h in HOBBIES_LIST if h in str(safe(r,"hobbies"))]); new_photo=st.file_uploader("Change Photo", type=["jpg","jpeg","png"], key="edit_photo")
            if st.button("Save Changes", use_container_width=True):
                idx=df[df["phone"].astype(str)==st.session_state.user_phone].index[0]; df.at[idx,"bio"]=new_bio; df.at[idx,"hobbies"]=", ".join(new_hobbies)
                if new_photo is not None: df.at[idx,"photo"]=save_photo(new_photo, st.session_state.user_phone)
                df.to_csv(FILE,index=False); st.success("Saved!"); st.rerun()
            if st.button("Logout", use_container_width=True): st.session_state.user_phone=None; st.session_state.page="Home"; st.rerun()
elif st.session_state.page=="Chats":
    st.header("💬 My Chats")
    if st.button("⬅ Back to Home", use_container_width=True): st.session_state.page="Home"; st.rerun()
    if not st.session_state.user_phone: st.warning("Login first")
    else:
        my=msgs[(msgs["from_phone"].astype(str)==str(st.session_state.user_phone)) | (msgs["to_phone"].astype(str)==str(st.session_state.user_phone))]
        if len(my)==0: st.info("No chats yet.")
        else:
            people=set(my["from_phone"].tolist()+my["to_phone"].tolist()); people.discard(str(st.session_state.user_phone))
            for p in people:
                person=df[df["phone"].astype(str)==str(p)]; pname=person.iloc[0]["name"] if len(person)>0 else p
                if st.button(f"💬 Open chat with {pname}", key=f"open_{p}", use_container_width=True): st.session_state.chat_with=str(p); st.session_state.page="Chat"; st.rerun()
elif st.session_state.page=="Chat":
    if not st.session_state.user_phone: st.warning("Login first")
    elif not st.session_state.chat_with: st.warning("Go Home and pick someone")
    else:
        other=df[df["phone"].astype(str)==str(st.session_state.chat_with)]; other_name=other.iloc[0]["name"] if len(other)>0 else st.session_state.chat_with
        st.header(f"💬 {other_name}")
        if st.button("⬅ Back", use_container_width=True): st.session_state.page="FineLove"; st.rerun()
        cur=load_csv(MSG_FILE, ["from_phone","from_name","to_phone","to_name","text","time"])
        conv=cur[((cur["from_phone"].astype(str)==str(st.session_state.user_phone)) & (cur["to_phone"].astype(str)==str(st.session_state.chat_with))) | ((cur["from_phone"].astype(str)==str(st.session_state.chat_with)) & (cur["to_phone"].astype(str)==str(st.session_state.user_phone)))]
        if len(conv)==0: st.info("No messages yet. Say Hi! 👋")
        for _,m in conv.iterrows():
            is_me=str(m["from_phone"])==str(st.session_state.user_phone); who="You" if is_me else m["from_name"]; bg="#FCE7F3" if is_me else "white"; align="right" if is_me else "left"
            st.markdown(f"<div style='background:{bg}; border-radius:16px; padding:10px; margin:6px 0; text-align:{align}; border:1px solid #FCE7F3;'><b>{who}</b><br>{m['text']}<br><small>{m['time']}</small></div>", unsafe_allow_html=True)
        with st.form("send_msg", clear_on_submit=True):
            txt=st.text_input("Type message..."); send=st.form_submit_button("Send 💜")
            if send and txt:
                new_msg=pd.DataFrame([{"from_phone":str(st.session_state.user_phone),"from_name":get_my_name(),"to_phone":str(st.session_state.chat_with),"to_name":str(other_name),"text":txt,"time":datetime.now().strftime("%Y-%m-%d %H:%M")}])
                old=load_csv(MSG_FILE, ["from_phone","from_name","to_phone","to_name","text","time"]); cur=pd.concat([old,new_msg], ignore_index=True); cur.to_csv(MSG_FILE,index=False); st.rerun()
