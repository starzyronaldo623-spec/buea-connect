import streamlit as st
import pandas as pd
import os
from datetime import datetime

st.set_page_config(page_title="Buea Connect", page_icon="💜", layout="centered")

st.markdown("""
<style>
.stApp { background: linear-gradient(180deg, #fdf2f8, #f5f3ff); }
h1 { text-align:center; color:#d63384; font-size:42px !important; }
div.stButton > button {
    background: linear-gradient(90deg, #ff4d8d, #a855f7) !important;
    color: white !important; border-radius: 20px !important; border: none !important;
    width: 100% !important; padding: 16px 5px !important; font-weight: bold !important; font-size: 17px !important;
    margin-bottom: 8px !important; box-shadow: 0 4px 12px rgba(217,70,239,0.3);
}
[data-testid="stVerticalBlockBorderWrapper"] {
    background: white !important; border-radius: 22px !important; padding: 16px !important;
    box-shadow: 0 4px 15px rgba(0,0,0,0.06) !important;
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
CAT_ICONS={"All":"🌍 All","Serious Relationship":"❤️ Serious Relationship","Ready For Marriage":"💍 Ready For Marriage","One Night Stand / Hookup":"🔥 One Night Stand / Hookup","Surrogate Mom":"🤰 Surrogate Mom","Sugar Daddy":"🍬 Sugar Daddy","Sugar Mummy":"🍭 Sugar Mummy","Single Guys":"😎 Single Guys","Bestie With Benefit":"😘 Bestie With Benefit","Friendship":"🤝 Friendship","Come We Stay":"🏠 Come We Stay"}
HOBBIES_LIST=["Football ⚽","Music 🎵","Dancing 💃","Reading 📚","Cooking 🍲","Travelling ✈️","Gym 💪","Movies 🎬","Gaming 🎮","Church ⛪","Business 💼","Fashion 👗","Photography 📸","Swimming 🏊","Praying 🙏","Party 🎉"]
COLS=["name","age","gender","area","phone","pin","category","hobbies","bio","photo"]

DEFAULT_PARTIES=[{"name":"🎉 Molyko Night Party","location":"Molyko, Buea","date":"Every Friday - 9PM","organiser":"Buea Connect","desc":"Biggest Friday night turn up! Music, drinks, dancing!"},
{"name":"🏔️ Mountain Party - Fako","location":"Buea Town","date":"Saturday - 7PM","organiser":"Buea Connect","desc":"Party with mountain view! Meet new friends!"},
{"name":"🎂 Birthday & Celebration Group","location":"Great Soppo","date":"Weekends","organiser":"Buea Connect","desc":"Celebrating birthday? Let's celebrate together!"},
{"name":"🕺 Bonduma Turn Up","location":"Bonduma, Buea","date":"Every Saturday - 10PM","organiser":"Buea Connect","desc":"Bonduma boys and girls, let's turn up!"}]
DEFAULT_SPORTS=[{"name":"⚽ Molyko Sunday Football","location":"Molyko Stadium","date":"Every Sunday - 4PM","organiser":"Buea Connect","desc":"Join our Sunday football! All levels welcome. Come mingle & play!"},
{"name":"💪 Buea Gym & Fitness Group","location":"Buea Town","date":"Mon / Wed / Fri - 6AM","organiser":"Buea Connect","desc":"Gym partners, running, fitness. Let's stay fit together!"},
{"name":"🏀 Basketball - UB Court","location":"University of Buea","date":"Saturday - 5PM","organiser":"Buea Connect","desc":"Basketball lovers, come ball!"},
{"name":"🏊 Swimming & Chill Group","location":"Limbe / Buea","date":"Weekends","organiser":"Buea Connect","desc":"Swimming, chill, mingle!"}]
DEFAULT_STUDY=[{"name":"📚 UB Law Study Group","location":"University of Buea","date":"Tue / Thu - 3PM","organiser":"Buea Connect","desc":"Law students, let's study together, share notes & ideas!"},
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
        st.markdown("<div style='text-align:center; font-size:60px; background:#fce7f3; border-radius:18px; padding:20px;'>👤</div>", unsafe_allow_html=True); return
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

st.markdown("<h1>💜 Buea Connect</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:#7c3aed; font-weight:bold; font-size:18px;'>Love, Friends, Jobs, Housing, Sports, Study & Party - All in Buea ✨</p>", unsafe_allow_html=True)
if st.session_state.user_phone: st.success(f"Logged in as {get_my_name()} ✅")

# NAVIGATION - UNDER EACH OTHER
if st.button("🏠 Home - Love & Friends"): st.session_state.page="Home"; st.rerun()
if st.button("🎉 Party & Events Groups"): st.session_state.page="Party"; st.rerun()
if st.button("💼 Jobs & Hustle"): st.session_state.page="Jobs"; st.rerun()
if st.button("🏠 Housing & Rooms"): st.session_state.page="Housing"; st.rerun()
if st.button("⚽ Sports Groups - Play & Mingle"): st.session_state.page="Sports"; st.rerun()
if st.button("📚 Study Groups - Study Together"): st.session_state.page="Study"; st.rerun()
if st.button("📝 Register"): st.session_state.page="Register"; st.rerun()
if st.button("🔑 Login"): st.session_state.page="Login"; st.rerun()
if st.button("👤 My Profile"): st.session_state.page="Profile"; st.rerun()
if st.button("💬 My Chats"): st.session_state.page="Chats"; st.rerun()

# ===== GENERIC GROUP CHAT FUNCTION =====
def group_page(page_name, groups_df, file_groups, msgs_df, file_msgs, group_key, name_key, chat_page, title, subtitle, create_label):
    st.header(title); st.write(subtitle)
    with st.expander(f"➕ {create_label}"):
        g_name=st.text_input("Group Name", key=f"{page_name}_name")
        g_loc=st.text_input("Location", key=f"{page_name}_loc")
        g_date=st.text_input("Date & Time", key=f"{page_name}_date")
        g_desc=st.text_area("About this Group", key=f"{page_name}_desc")
        if st.button(f"Create Group", key=f"{page_name}_create"):
            if g_name:
                new_g=pd.DataFrame([{"name":g_name,"location":g_loc,"date":g_date,"organiser":st.session_state[name_key] or get_my_name(),"desc":g_desc}])
                groups_df=pd.concat([groups_df,new_g], ignore_index=True); groups_df.to_csv(file_groups,index=False)
                st.success("Group Created! 🎉"); st.rerun()
            else: st.error("Give group a name")
    st.write("### Choose a Group to Join - Under Each Other")
    for idx,r in groups_df.iterrows():
        with st.container(border=True):
            st.markdown(f"### {safe(r,'name')}")
            st.write(f"📍 {safe(r,'location')} | 🗓️ {safe(r,'date')}")
            st.write(f"👑 Organiser: {safe(r,'organiser')}")
            st.write(safe(r,'desc'))
            if st.button(f"Join {safe(r,'name')}", key=f"join_{page_name}_{idx}", use_container_width=True):
                st.session_state[group_key]=safe(r,'name'); st.session_state.page=chat_page; st.rerun()
    if st.button("⬅ Back to Home", key=f"{page_name}_back"): st.session_state.page="Home"; st.rerun()

def group_chat_page(group_key, name_key, file_msgs, chat_title, back_page):
    if not st.session_state[group_key]:
        st.warning("Pick a group first")
        if st.button("Go to Groups"): st.session_state.page=back_page; st.rerun()
    else:
        st.header(f"{st.session_state[group_key]}")
        if st.button("⬅ Leave / Back to Groups"): st.session_state.page=back_page; st.rerun()
        if not st.session_state[name_key]:
            st.write("### 👋 Join this group - No big account needed!")
            nick=st.text_input("Your Nickname e.g Ronaldo", key=f"nick_{group_key}")
            if st.button("Join Group Chat 🎉", key=f"joinchat_{group_key}"):
                if nick: st.session_state[name_key]=nick; st.rerun()
                else: st.error("Type your nickname")
        else:
            st.success(f"You joined as {st.session_state[name_key]} 🎉 - Your number is NOT needed!")
            cur = load_csv(file_msgs, ["group","sender","text","time"])
            conv=cur[cur["group"]==st.session_state[group_key]]
            if len(conv)==0: st.info("No messages yet. Be the first! Say Hi! 👋")
            for _,m in conv.iterrows():
                is_me=str(m["sender"])==st.session_state[name_key]; bg="#e9d5ff" if is_me else "white"; align="right" if is_me else "left"
                st.markdown(f"<div style='background:{bg}; border-radius:15px; padding:10px; margin:5px 0; text-align:{align}; border:1px solid #fbcfe8;'><b>{m['sender']}:</b><br>{m['text']}<br><small>{m['time']}</small></div>", unsafe_allow_html=True)
            with st.form(f"send_{group_key}", clear_on_submit=True):
                txt=st.text_input("Type your message to the group...")
                send=st.form_submit_button("Send to Group 🎉")
                if send and txt:
                    new_msg=pd.DataFrame([{"group":st.session_state[group_key],"sender":st.session_state[name_key],"text":txt,"time":datetime.now().strftime("%Y-%m-%d %H:%M")}])
                    old=load_csv(file_msgs, ["group","sender","text","time"])
                    cur=pd.concat([old,new_msg], ignore_index=True); cur.to_csv(file_msgs,index=False); st.rerun()

# ===== PAGES =====
if st.session_state.page=="Party":
    group_page("party", party_groups, PARTY_GROUPS_FILE, party_msgs, PARTY_MSG_FILE, "party_group","party_name","PartyChat","🎉 Party & Events Groups","No account needed! Just join with nickname and party! 🥳","Organise Your Own Party - Create Group")
elif st.session_state.page=="PartyChat":
    group_chat_page("party_group","party_name",PARTY_MSG_FILE,"Party","Party")
elif st.session_state.page=="Sports":
    group_page("sports", sports_groups, SPORTS_FILE, sports_msgs, SPORTS_MSG_FILE, "sports_group","sports_name","SportsChat","⚽ Sports Groups","Mingle & Play! Join football, gym, basketball. No big account, just nickname!","Create Your Own Sports Group")
elif st.session_state.page=="SportsChat":
    group_chat_page("sports_group","sports_name",SPORTS_MSG_FILE,"Sports","Sports")
elif st.session_state.page=="Study":
    group_page("study", study_groups, STUDY_FILE, study_msgs, STUDY_MSG_FILE, "study_group","study_name","StudyChat","📚 Study Groups","Study together, share ideas, share notes, pass together! Just join with nickname!","Create Your Own Study Group")
elif st.session_state.page=="StudyChat":
    group_chat_page("study_group","study_name",STUDY_MSG_FILE,"Study","Study")

elif st.session_state.page=="Jobs":
    st.header("💼 Jobs & Hustle")
    st.write("Look for job OR Post a job for others! No account needed to view, just post!")
    with st.expander("➕ Post a Job / Post Your Hustle"):
        jt=st.text_input("Job Title e.g Waiter Needed / I Can Braid Hair")
        jtype=st.selectbox("Type", ["I am hiring - I need worker","I am looking for work - I can work"])
        jloc=st.text_input("Location e.g Molyko")
        jsal=st.text_input("Salary / Pay e.g 30k/month or 5k/day")
        jdesc=st.text_area("Describe the job")
        jname=st.text_input("Your Name (for contact)")
        if st.button("Post Job 💼"):
            if jt and jname:
                new=pd.DataFrame([{"title":jt,"type":jtype,"location":jloc,"salary":jsal,"desc":jdesc,"contact_name":jname,"time":datetime.now().strftime("%Y-%m-%d %H:%M")}])
                jobs=pd.concat([jobs,new], ignore_index=True); jobs.to_csv(JOBS_FILE,index=False); st.success("Job Posted! 🎉"); st.rerun()
            else: st.error("Fill Title and Your Name")
    st.write("### Latest Jobs & Hustles - Under Each Other")
    if len(jobs)==0: st.info("No jobs yet. Be first to post! 👑")
    for _,r in jobs.iloc[::-1].iterrows():
        with st.container(border=True):
            st.markdown(f"### {safe(r,'title')}")
            st.write(f"📌 {safe(r,'type')} | 📍 {safe(r,'location')} | 💰 {safe(r,'salary')}")
            st.write(safe(r,'desc'))
            st.write(f"👤 Contact Name: {safe(r,'contact_name')} | 🕐 {safe(r,'time')}")
            st.info("💡 To contact, go to Home and chat, or ask in Party / Sports groups. Your phone is NOT shown here for safety.")

elif st.session_state.page=="Housing":
    st.header("🏠 Housing & Rooms")
    st.write("Need room? Have room? Post it here!")
    with st.expander("➕ Post a Room / Look for Room"):
        ht=st.text_input("Title e.g Room for rent in Bonduma / I need room in Molyko")
        htype=st.selectbox("Type", ["I have a room - For rent","I need a room - Looking for"])
        hloc=st.text_input("Location e.g Bonduma, Molyko, Great Soppo")
        hprice=st.text_input("Price e.g 25k/month")
        hdesc=st.text_area("Describe - Water? Light? Self-contained?")
        hname=st.text_input("Your Name")
        if st.button("Post Housing 🏠"):
            if ht and hname:
                new=pd.DataFrame([{"title":ht,"type":htype,"location":hloc,"price":hprice,"desc":hdesc,"contact_name":hname,"time":datetime.now().strftime("%Y-%m-%d %H:%M")}])
                housing=pd.concat([housing,new], ignore_index=True); housing.to_csv(HOUSING_FILE,index=False); st.success("Housing Posted! 🎉"); st.rerun()
            else: st.error("Fill Title and Name")
    st.write("### Latest Housing - Under Each Other")
    if len(housing)==0: st.info("No housing yet. Be first to post! 👑")
    for _,r in housing.iloc[::-1].iterrows():
        with st.container(border=True):
            st.markdown(f"### {safe(r,'title')}")
            st.write(f"📌 {safe(r,'type')} | 📍 {safe(r,'location')} | 💰 {safe(r,'price')}")
            st.write(safe(r,'desc'))
            st.write(f"👤 Contact: {safe(r,'contact_name')} | 🕐 {safe(r,'time')}")

elif st.session_state.page=="Home":
    st.write("### 🔥 Choose Your Category")
    for cat in CATEGORIES:
        label=("✅ " if st.session_state.filter_cat==cat else "")+CAT_ICONS.get(cat,cat)
        if st.button(label, key=f"cat_{cat}", use_container_width=True):
            st.session_state.filter_cat=cat; st.session_state.page="Home"; st.rerun()
    st.write(f"**Showing: {st.session_state.filter_cat}**")
    show=df.copy()
    if st.session_state.filter_cat!="All": show=show[show["category"]==st.session_state.filter_cat]
    if len(show)==0: st.info("No one here yet. Be the FIRST to Register! 👑")
    for _,r in show.iterrows():
        with st.container(border=True):
            show_photo(safe(r,"photo"))
            st.markdown(f"### {safe(r,'name')} ⭐ {safe(r,'age')} yrs • {safe(r,'gender')}")
            st.markdown(f"📍 **{safe(r,'area')}** | 💜 **{safe(r,'category')}**")
            st.write(f"🎯 Hobbies: {safe(r,'hobbies')}")
            st.markdown(f"<div style='background:#fdf2f8; padding:12px; border-radius:12px;'>{safe(r,'bio')}</div>", unsafe_allow_html=True)
            st.write("")
            if not st.session_state.user_phone:
                if st.button(f"🔑 Login to Chat {safe(r,'name')}", key=f"login_chat_{safe(r,'phone')}", use_container_width=True):
                    st.session_state.page="Login"; st.rerun()
            else:
                if st.button(f"💬 Chat with {safe(r,'name')}", key=f"chat_{safe(r,'phone')}", use_container_width=True):
                    st.session_state.chat_with=str(safe(r,'phone')); st.session_state.page="Chat"; st.rerun()

elif st.session_state.page=="Register":
    st.header("💖 Create Account")
    with st.form("reg"):
        name=st.text_input("Full Name *"); age=st.number_input("Age *", min_value=18, max_value=70, value=22); gender=st.selectbox("Boy or Girl? *", ["Girl","Boy"]); area=st.text_input("Location * e.g Buea, Douala"); phone=st.text_input("Phone / WhatsApp * (HIDDEN - Nobody will see it)"); pin=st.text_input("Create Password *", type="password"); category=st.selectbox("Choose Your Category *", CATEGORIES[1:]); hobbies_selected=st.multiselect("Select Your Hobbies ✅", HOBBIES_LIST); bio=st.text_area("About You *", height=150, placeholder="Hi, my name is... I am from Buea..."); uploaded=st.file_uploader("📸 Upload Your Photo", type=["jpg","jpeg","png"]); photo_link=st.text_input("OR Photo Link (optional)"); agree=st.checkbox("I am 18+"); submit=st.form_submit_button("CREATE MY ACCOUNT ⭐")
        if submit:
            if not name or not phone or not pin or not agree: st.error("Fill Name, Phone, Password and tick 18+")
            elif phone in df["phone"].astype(str).values: st.error("Already registered. Go to Login.")
            else:
                photo_path=""
                if uploaded is not None: photo_path=save_photo(uploaded, phone)
                elif photo_link: photo_path=photo_link
                new=pd.DataFrame([{"name":name,"age":age,"gender":gender,"area":area,"phone":phone,"pin":pin,"category":category,"hobbies":", ".join(hobbies_selected),"bio":bio,"photo":photo_path}])
                df=pd.concat([df,new], ignore_index=True); df.to_csv(FILE,index=False); st.success(f"Welcome {name}! Now Login ⭐"); st.balloons()
elif st.session_state.page=="Login":
    st.header("🔑 Login"); phone=st.text_input("Phone Number"); pin=st.text_input("Password", type="password")
    if st.button("LOGIN 💜"):
        m=df[(df["phone"].astype(str)==str(phone)) & (df["pin"].astype(str)==str(pin))]
        if len(m)>0: st.session_state.user_phone=str(phone); st.session_state.page="Home"; st.success("Login success!"); st.rerun()
        else: st.error("Wrong phone or password")
elif st.session_state.page=="Profile":
    if not st.session_state.user_phone: st.warning("Login first")
    else:
        me=df[df["phone"].astype(str)==st.session_state.user_phone]
        if len(me)>0:
            r=me.iloc[0]; st.header(f"👑 Welcome {safe(r,'name')} ⭐"); show_photo(safe(r,"photo")); st.write(f"{safe(r,'age')} | {safe(r,'gender')} | {safe(r,'area')} | {safe(r,'category')}"); st.write(f"🎯 Hobbies: {safe(r,'hobbies')}"); st.write(f"📝 Bio: {safe(r,'bio')}"); st.info("🔒 Your phone is HIDDEN. Only you can see it here."); st.write(f"Your phone (only you): {safe(r,'phone')}")
            new_bio=st.text_area("Edit Your Bio", value=safe(r,"bio"), height=150); new_hobbies=st.multiselect("Edit Hobbies", HOBBIES_LIST, default=[h for h in HOBBIES_LIST if h in str(safe(r,"hobbies"))]); new_photo=st.file_uploader("📸 Change / Upload New Photo", type=["jpg","jpeg","png"], key="edit_photo")
            if st.button("Save My Changes 💜"):
                idx=df[df["phone"].astype(str)==st.session_state.user_phone].index[0]; df.at[idx,"bio"]=new_bio; df.at[idx,"hobbies"]=", ".join(new_hobbies)
                if new_photo is not None: df.at[idx,"photo"]=save_photo(new_photo, st.session_state.user_phone)
                df.to_csv(FILE,index=False); st.success("Saved! ✅"); st.rerun()
            if st.button("Logout"): st.session_state.user_phone=None; st.session_state.page="Home"; st.rerun()
elif st.session_state.page=="Chats":
    st.header("💬 My Chats")
    if not st.session_state.user_phone: st.warning("Login first")
    else:
        my=msgs[(msgs["from_phone"].astype(str)==str(st.session_state.user_phone)) | (msgs["to_phone"].astype(str)==str(st.session_state.user_phone))]
        if len(my)==0: st.info("No chats yet. Go Home and tap Chat!")
        else:
            people=set(my["from_phone"].tolist()+my["to_phone"].tolist()); people.discard(str(st.session_state.user_phone))
            for p in people:
                person=df[df["phone"].astype(str)==str(p)]; pname=person.iloc[0]["name"] if len(person)>0 else p
                if st.button(f"💬 Open chat with {pname}", key=f"open_{p}"): st.session_state.chat_with=str(p); st.session_state.page="Chat"; st.rerun()
elif st.session_state.page=="Chat":
    if not st.session_state.user_phone: st.warning("Login first")
    elif not st.session_state.chat_with: st.warning("Go Home and pick someone")
    else:
        other=df[df["phone"].astype(str)==str(st.session_state.chat_with)]; other_name=other.iloc[0]["name"] if len(other)>0 else st.session_state.chat_with
        st.header(f"💬 Chat with {other_name}")
        if st.button("⬅ Back"): st.session_state.page="Home"; st.rerun()
        cur=load_csv(MSG_FILE, ["from_phone","from_name","to_phone","to_name","text","time"])
        conv=cur[((cur["from_phone"].astype(str)==str(st.session_state.user_phone)) & (cur["to_phone"].astype(str)==str(st.session_state.chat_with))) | ((cur["from_phone"].astype(str)==str(st.session_state.chat_with)) & (cur["to_phone"].astype(str)==str(st.session_state.user_phone)))]
        if len(conv)==0: st.info("No messages yet. Say Hi! 👋")
        for _,m in conv.iterrows():
            is_me=str(m["from_phone"])==str(st.session_state.user_phone); who="You" if is_me else m["from_name"]
            bg="#e9d5ff" if is_me else "white"; align="right" if is_me else "left"
            st.markdown(f"<div style='background:{bg}; border-radius:15px; padding:10px; margin:5px 0; text-align:{align};'><b>{who}:</b><br>{m['text']}<br><small>{m['time']}</small></div>", unsafe_allow_html=True)
        with st.form("send_msg", clear_on_submit=True):
            txt=st.text_input("Type your message..."); send=st.form_submit_button("Send 💜")
            if send and txt:
                new_msg=pd.DataFrame([{"from_phone":str(st.session_state.user_phone),"from_name":get_my_name(),"to_phone":str(st.session_state.chat_with),"to_name":str(other_name),"text":txt,"time":datetime.now().strftime("%Y-%m-%d %H:%M")}])
                old=load_csv(MSG_FILE, ["from_phone","from_name","to_phone","to_name","text","time"]); cur=pd.concat([old,new_msg], ignore_index=True); cur.to_csv(MSG_FILE,index=False); st.rerun()
