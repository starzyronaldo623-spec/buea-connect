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
        if old in INTENTIONS: profiles.at[idx,"intentions"] = old
        elif old in OLD_MAP: profiles.at[idx,"intentions"] = OLD_MAP[old]
save_csv(profiles, PROFILE_FILE)

defaults = {"user_phone":"","chat_with":"","blind_date_id":""}
for k,v in defaults.items():
    if k not in st.session_state: st.session_state[k] = v

def now_text(): return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
def norm(v): return str(v or "").strip()
def current_user():
    p = norm(st.session_state.user_phone)
    found = profiles[profiles.phone.astype(str) == p]
    return None if not p or found.empty else found.iloc[0]
def my_name():
    u=current_user()
    return norm(u["name"]) if u is not None else "Member"
def get_intentions(row):
    raw=norm(row.get("intentions",""))
    if raw: return [x.strip() for x in raw.split("|") if x.strip()]
    old=norm(row.get("category",""))
    return [OLD_MAP.get(old,old)] if old in INTENTIONS or old in OLD_MAP else []
def hash_password(password,salt=None):
    salt=salt or secrets.token_hex(16)
    digest=hashlib.pbkdf2_hmac("sha256",password.encode(),bytes.fromhex(salt),250000).hex()
    return salt,digest
def verify_password(row,password):
    salt=norm(row.get("password_salt","")); digest=norm(row.get("password_hash",""))
    if salt and digest:
        return hmac.compare_digest(digest,hash_password(password,salt)[1])
    # Legacy plaintext PIN is supported once, then migrated on successful login.
    return hmac.compare_digest(norm(row.get("pin","")),password)
def save_photo(uploaded, phone):
    if uploaded is None: return ""
    data=uploaded.getvalue()
    if len(data)>5*1024*1024: raise ValueError("Please choose a photo smaller than 5 MB.")
    ext=uploaded.name.rsplit(".",1)[-1].lower()
    if ext not in ("jpg","jpeg","png"): raise ValueError("Only JPG and PNG photos are accepted.")
    filename=f"{uuid.uuid4().hex}.{ext}"
    path=os.path.join(UPLOAD_DIR,filename)
    with open(path,"wb") as f: f.write(data)
    return path
def show_photo(photo):
    photo=norm(photo)
    if photo.startswith(("https://","http://")) or (photo and os.path.isfile(photo)):
        st.image(photo,use_container_width=True)
    else:
        st.markdown('<div style="background:#fbe8f1;padding:30px;border-radius:16px;text-align:center;font-size:42px">👤</div>',unsafe_allow_html=True)
def is_blocked(a,b):
    return not blocks[(blocks.blocker.astype(str)==str(a)) & (blocks.blocked.astype(str)==str(b))].empty or not blocks[(blocks.blocker.astype(str)==str(b)) & (blocks.blocked.astype(str)==str(a))].empty
def accepted_connection(a,b):
    rows=requests[((requests.from_phone.astype(str)==str(a))&(requests.to_phone.astype(str)==str(b)))|((requests.from_phone.astype(str)==str(b))&(requests.to_phone.astype(str)==str(a)))]
    return not rows[rows.status=="Accepted"].empty and not is_blocked(a,b)
def mutual_blind_match(a,b):
    rows=dates[((dates.phone1.astype(str)==str(a))&(dates.phone2.astype(str)==str(b)))|((dates.phone1.astype(str)==str(b))&(dates.phone2.astype(str)==str(a)))]
    return not rows[rows.status=="matched"].empty and not is_blocked(a,b)
def can_message(a,b): return accepted_connection(a,b) or mutual_blind_match(a,b)
def send_request(sender,recipient,intro):
    global requests
    if sender==recipient or is_blocked(sender,recipient): return "You cannot send this request."
    existing=requests[((requests.from_phone==sender)&(requests.to_phone==recipient))|((requests.from_phone==recipient)&(requests.to_phone==sender))]
    if not existing.empty:
        status=norm(existing.iloc[-1].status)
        if status=="Accepted": return "You are already connected."
        if status=="Pending": return "A connection request already exists between you."
    new={"request_id":uuid.uuid4().hex,"from_phone":sender,"to_phone":recipient,"intro":intro[:300],"status":"Pending","created":now_text(),"updated":now_text()}
    requests=pd.concat([requests,pd.DataFrame([new])],ignore_index=True); save_csv(requests,REQUEST_FILE)
    return "Request sent."
def update_request(request_id,status):
    global requests
    idx=requests[requests.request_id==request_id].index
    if len(idx):
        requests.loc[idx,"status"]=status; requests.loc[idx,"updated"]=now_text(); save_csv(requests,REQUEST_FILE)
def active_blind_date(phone):
    found=dates[((dates.phone1.astype(str)==str(phone))|(dates.phone2.astype(str)==str(phone))) & dates.status.isin(["active","revealed","matched"])]
    return None if found.empty else found.iloc[-1]
def update_date(date_id,column,value):
    global dates
    dates.loc[dates.date_id.astype(str)==str(date_id),column]=value; save_csv(dates,DATE_FILE)
def match_preferences(a,b):
    try:
        return (str(a["phone"])!=str(b["phone"]) and str(a["gender"])==str(b["preferred_gender"]) and str(b["gender"])==str(a["preferred_gender"]) and int(a["min_age"])<=int(b["age"])<=int(a["max_age"]) and int(b["min_age"])<=int(a["age"])<=int(b["max_age"]) and str(a["mode"])==str(b["mode"])=="Text")
    except (ValueError,TypeError): return False
def join_blind_date(gender,preferred_gender,min_age,max_age):
    global queue,dates
    phone=norm(st.session_state.user_phone)
    queue=queue[queue.phone.astype(str)!=phone]
    me={"phone":phone,"gender":gender,"preferred_gender":preferred_gender,"min_age":int(min_age),"max_age":int(max_age),"mode":"Text","created":now_text()}
    partner=None
    for _,candidate in queue.iterrows():
        if match_preferences(me,candidate) and not is_blocked(phone,candidate.phone):
            partner=candidate; break
    if partner is not None:
        date_id=uuid.uuid4().hex
        new={"date_id":date_id,"phone1":phone,"phone2":norm(partner.phone),"reveal1":"No","reveal2":"No","decision1":"","decision2":"","status":"active","created":now_text()}
        dates=pd.concat([dates,pd.DataFrame([new])],ignore_index=True)
        queue=queue[queue.phone.astype(str)!=norm(partner.phone)]
        save_csv(dates,DATE_FILE); save_csv(queue,QUEUE_FILE)
        return "matched"
    queue=pd.concat([queue,pd.DataFrame([me])],ignore_index=True); save_csv(queue,QUEUE_FILE)
    return "waiting"
def send_blind_message(date_id,text):
    global date_messages
    new={"date_id":date_id,"sender":norm(st.session_state.user_phone),"text":text[:2000],"time":now_text()}
    date_messages=pd.concat([date_messages,pd.DataFrame([new])],ignore_index=True); save_csv(date_messages,DATE_MESSAGE_FILE)
def add_block(blocker,blocked):
    global blocks,queue
    if blocker==blocked: return
    if not is_blocked(blocker,blocked):
        blocks=pd.concat([blocks,pd.DataFrame([{"blocker":blocker,"blocked":blocked,"created":now_text()}])],ignore_index=True)
        save_csv(blocks,BLOCK_FILE)
    queue=queue[queue.phone.astype(str)!=str(blocked)]
    save_csv(queue,QUEUE_FILE)
def add_report(reporter,reported,reason,details):
    global reports
    new={"report_id":uuid.uuid4().hex,"reporter":reporter,"reported":reported,"reason":reason,"details":details[:1000],"created":now_text(),"status":"New"}
    reports=pd.concat([reports,pd.DataFrame([new])],ignore_index=True); save_csv(reports,REPORT_FILE)

# Account panel
with st.sidebar:
    st.markdown("## 💜 Your account")
    if st.session_state.user_phone:
        st.success(f"Welcome, {my_name()}")
        if st.button("Log out",use_container_width=True):
            st.session_state.user_phone=""; st.session_state.chat_with=""; st.rerun()
    else:
        st.caption("Sign in or create your account.")
        with st.expander("Login",expanded=True):
            login_phone=st.text_input("Phone number",key="login_phone")
            login_password=st.text_input("Password",type="password",key="login_password")
            if st.button("Log in",key="login_btn"):
                found=profiles[profiles.phone.astype(str)==norm(login_phone)]
                if found.empty or not verify_password(found.iloc[0],login_password):
                    st.error("Incorrect phone number or password.")
                else:
                    ix=found.index[0]
                    if not norm(profiles.at[ix,"password_hash"]):
                        salt,digest=hash_password(login_password)
                        profiles.at[ix,"password_salt"]=salt; profiles.at[ix,"password_hash"]=digest; profiles.at[ix,"pin"]=""
                        save_csv(profiles,PROFILE_FILE)
                    st.session_state.user_phone=norm(login_phone); st.rerun()
        with st.expander("Create an account"):
            with st.form("register_form"):
                reg_name=st.text_input("Full name")
                reg_age=st.number_input("Age",18,100,22)
                reg_gender=st.selectbox("Gender",["Male","Female"])
                reg_area=st.text_input("Location")
                reg_phone=st.text_input("Phone number")
                reg_password=st.text_input("Create password",type="password")
                reg_intentions=st.multiselect("Relationship intentions",INTENTIONS)
                reg_hobbies=st.multiselect("Hobbies",HOBBIES)
                reg_bio=st.text_area("About yourself")
                reg_photo=st.file_uploader("Profile photo (JPG/PNG, max 5 MB)",type=["jpg","jpeg","png"])
                reg_agree=st.checkbox("I confirm that I am at least 18 years old.")
                submitted=st.form_submit_button("Create account")
            if submitted:
                if not all([reg_name.strip(),reg_area.strip(),reg_phone.strip(),reg_password,reg_bio.strip()]):
                    st.error("Please complete all required fields.")
                elif profiles.phone.astype(str).eq(reg_phone.strip()).any():
                    st.error("This phone number is already registered.")
                elif len(reg_password)<8:
                    st.error("Password must contain at least 8 characters.")
                elif not reg_agree:
                    st.error("You must confirm that you are 18 or older.")
                elif not reg_intentions:
                    st.error("Choose at least one relationship intention.")
                else:
                    try: photo=save_photo(reg_photo,reg_phone.strip())
                    except ValueError as e: st.error(str(e)); photo=None
                    if photo is not None:
                        salt,digest=hash_password(reg_password)
                        new={"name":reg_name.strip(),"age":str(int(reg_age)),"gender":reg_gender,"area":reg_area.strip(),"phone":reg_phone.strip(),"pin":"","category":"","intentions":"|".join(reg_intentions),"password_salt":salt,"password_hash":digest,"hobbies":", ".join(reg_hobbies),"bio":reg_bio.strip(),"photo":photo}
                        profiles=pd.concat([profiles,pd.DataFrame([new])],ignore_index=True); save_csv(profiles,PROFILE_FILE)
                        st.success("Account created. You can now log in.")

section=st.radio("Main navigation",["💗 Find Love","✨ AI Blind Date","💬 Messages","👤 My Profile"],horizontal=True,label_visibility="collapsed")
section=section.split(" ",1)[1]
user=current_user()
phone=norm(st.session_state.user_phone)

# FIND LOVE
if section=="Find Love":
    st.title("Find Love")
    st.caption("Discover members and send a connection request when someone interests you.")
    c1,c2=st.columns(2)
    with c1: selected_intentions=st.multiselect("Relationship intention",INTENTIONS)
    with c2: selected_gender=st.selectbox("Show members",["Everyone","Male","Female"])
    show=profiles.copy()
    if user is not None: show=show[show.phone.astype(str)!=phone]
    if selected_gender!="Everyone": show=show[show.gender==selected_gender]
    if selected_intentions:
        show=show[show.intentions.apply(lambda v:any(x in str(v).split("|") for x in selected_intentions))]
    if user is not None: show=show[~show.phone.astype(str).apply(lambda p:is_blocked(phone,p))]
    if show.empty: st.info("No profiles found yet. Try changing your filters.")
    for _,person in show.iterrows():
        target=norm(person.phone)
        with st.container(border=True):
            show_photo(person.photo)
            st.subheader(f"{person['name']} · {person['age']}")
            st.caption(f"{person['gender']} · {person['area']}")
            st.write("**Looking for:** "+(", ".join(get_intentions(person)) or "Not specified"))
            st.write("**Hobbies:** "+norm(person.hobbies))
            st.write(norm(person.bio))
            if user is None: st.info("Log in to send a connection request.")
            elif accepted_connection(phone,target): st.success("You are connected. Find them in Messages.")
            else:
                pending=requests[((requests.from_phone==phone)&(requests.to_phone==target)&(requests.status=="Pending"))]
                incoming=requests[((requests.from_phone==target)&(requests.to_phone==phone)&(requests.status=="Pending"))]
                if not pending.empty: st.info("Connection request sent.")
                elif not incoming.empty: st.info("This person has sent you a request. Open Messages to respond.")
                else:
                    with st.form(f"request_{target}"):
                        intro=st.text_input("Short introduction (optional)",max_chars=300,placeholder="Hi! I'd like to get to know you.")
                        send=st.form_submit_button("♡ Send connection request")
                    if send:
                        st.success(send_request(phone,target,intro)); st.rerun()
                with st.expander("Safety options"):
                    reason=st.selectbox("Report reason",["Fake profile","Harassment","Inappropriate content","Underage concern","Other"],key=f"reason_{target}")
                    details=st.text_area("Additional details (optional)",key=f"details_{target}")
                    if st.button("Submit report",key=f"report_{target}"):
                        add_report(phone,target,reason,details); st.success("Report submitted.")
                    if st.button("Block this member",key=f"block_{target}"):
                        add_block(phone,target); st.success("Member blocked."); st.rerun()

# AI BLIND DATE
elif section=="AI Blind Date":
    st.title("AI Blind Date")
    st.caption("A guided, anonymous text date. Voice dates are planned, but not connected yet.")
    st.info("Keep your identity private. Do not share your full name, phone number, address, workplace or social accounts during the anonymous chat.")
    if user is None: st.warning("Please log in to use Blind Date.")
    else:
        active=active_blind_date(phone)
        if active is None:
            st.subheader("Join the waiting room")
            st.write("Choose who you'd like to meet. The match must fit both members' preferences.")
            pref=st.selectbox("Who would you like to meet?",["Male","Female"])
            age1,age2=st.columns(2)
            with age1: min_age=st.slider("Minimum age",18,80,20)
            with age2: max_age=st.slider("Maximum age",18,80,35)
            if min_age>max_age: st.error("Minimum age cannot exceed maximum age.")
            if st.button("Find my blind date",disabled=min_age>max_age):
                result=join_blind_date(norm(user.gender),pref,min_age,max_age)
                st.success("You have been matched!" if result=="matched" else "You're in the waiting room. Check again after another member joins.")
                st.rerun()
            if phone in queue.phone.astype(str).values:
                st.info("You are currently in the waiting room.")
                if st.button("Check for a match"): st.rerun()
                if st.button("Leave waiting room"):
                    queue=queue[queue.phone.astype(str)!=phone]; save_csv(queue,QUEUE_FILE); st.success("You left the waiting room."); st.rerun()
        else:
            did=norm(active.date_id); first=norm(active.phone1)==phone
            partner_phone=norm(active.phone2 if first else active.phone1)
            status=norm(active.status)
            if status=="active":
                st.success("Your anonymous date is active.")
                st.markdown("**Your AI host suggests these questions:**")
                for i,q in enumerate(["What is one thing that always makes you smile?","What would your perfect weekend look like?","What qualities do you value most in a person?","What is something new you would love to try?","What does a good relationship mean to you?"],1):
                    st.write(f"{i}. {q}")
                chat=date_messages[date_messages.date_id.astype(str)==did]
                for _,m in chat.iterrows():
                    st.markdown(f"**{'You' if norm(m.sender)==phone else 'Your date'}:** {html.escape(norm(m.text))}")
                    st.caption(norm(m.time))
                with st.form("blind_chat_form",clear_on_submit=True):
                    msg=st.text_input("Write an anonymous message",max_chars=2000)
                    send=st.form_submit_button("Send")
                if send and msg.strip():
                    send_blind_message(did,msg.strip()); st.rerun()
                reveal_col,end_col=st.columns(2)
                my_reveal="reveal1" if first else "reveal2"
                with reveal_col:
                    if norm(active[my_reveal])=="Yes": st.info("You agreed to reveal. Waiting for the other person.")
                    elif st.button("Agree to reveal identity"):
                        update_date(did,my_reveal,"Yes"); st.rerun()
                with end_col:
                    if st.button("End this date"):
                        update_date(did,"status","closed"); st.rerun()
                fresh=dates[dates.date_id.astype(str)==did].iloc[0]
                if fresh.reveal1=="Yes" and fresh.reveal2=="Yes":
                    update_date(did,"status","revealed"); st.rerun()
            elif status=="revealed":
                partner=profiles[profiles.phone.astype(str)==partner_phone]
                st.success("You both agreed to reveal your identities.")
                if not partner.empty:
                    p=partner.iloc[0]; show_photo(p.photo); st.subheader(f"{p['name']} · {p['age']}")
                    st.caption(f"{p.gender} · {p.area}"); st.write(", ".join(get_intentions(p))); st.write(norm(p.bio))
                st.write("Privately decide whether you'd like to continue.")
                field="decision1" if first else "decision2"
                if not norm(active[field]):
                    choice=st.radio("Your decision",["Choose one","Match","Pass"],horizontal=True,key=f"decision_{did}")
                    if st.button("Submit decision"):
                        if choice=="Choose one": st.warning("Choose Match or Pass.")
                        else: update_date(did,field,choice); st.rerun()
                else: st.info("Your decision has been saved.")
                fresh=dates[dates.date_id.astype(str)==did].iloc[0]
                if fresh.decision1=="Match" and fresh.decision2=="Match": update_date(did,"status","matched"); st.rerun()
                elif fresh.decision1=="Pass" or fresh.decision2=="Pass": update_date(did,"status","closed"); st.rerun()
            elif status=="matched":
                partner=profiles[profiles.phone.astype(str)==partner_phone]
                st.success("🎉 It's a mutual match! Private messaging is now unlocked.")
                if not partner.empty: st.subheader(norm(partner.iloc[0]["name"]))
                if st.button("Message your match"):
                    st.session_state.chat_with=partner_phone; st.rerun()
            else:
                st.info("This Blind Date has ended.")
                if st.button("Return to Blind Date"): st.rerun()

# MESSAGES
elif section=="Messages":
    st.title("Messages")
    if user is None: st.warning("Please log in to view messages.")
    else:
        st.caption("Private chats are available only after an accepted connection or a mutual Blind Date match.")
        pending_in=requests[(requests.to_phone==phone)&(requests.status=="Pending")]
        pending_out=requests[(requests.from_phone==phone)&(requests.status=="Pending")]
        if not pending_in.empty:
            st.subheader("Connection requests")
            for _,r in pending_in.iterrows():
                sender=profiles[profiles.phone.astype(str)==norm(r.from_phone)]
                sender_name=norm(sender.iloc[0]["name"]) if not sender.empty else "Member"
                with st.container(border=True):
                    st.write(f"**{sender_name}** wants to connect.")
                    if norm(r.intro): st.write(norm(r.intro))
                    a,b=st.columns(2)
                    with a:
                        if st.button("Accept",key=f"accept_{r.request_id}"):
                            update_request(r.request_id,"Accepted"); st.success("Connection accepted."); st.rerun()
                    with b:
                        if st.button("Decline",key=f"decline_{r.request_id}"):
                            update_request(r.request_id,"Declined"); st.rerun()
        if not pending_out.empty:
            st.caption(f"You have {len(pending_out)} outgoing request(s) awaiting a response.")
        if st.session_state.chat_with:
            other=norm(st.session_state.chat_with)
            if not can_message(phone,other):
                st.warning("This conversation is not available. An accepted connection or mutual Blind Date match is required.")
                st.session_state.chat_with=""
            else:
                person=profiles[profiles.phone.astype(str)==other]
                if person.empty: st.warning("Member not found."); st.session_state.chat_with=""
                else:
                    name=norm(person.iloc[0]["name"]); st.subheader(f"Conversation with {name}")
                    if st.button("Back to messages"): st.session_state.chat_with=""; st.rerun()
                    convo=messages[((messages.from_phone==phone)&(messages.to_phone==other))|((messages.from_phone==other)&(messages.to_phone==phone))]
                    for _,m in convo.iterrows():
                        st.markdown(f"**{'You' if norm(m.from_phone)==phone else html.escape(name)}:** {html.escape(norm(m.text))}")
                        st.caption(norm(m.time))
                    with st.form("normal_message_form",clear_on_submit=True):
                        body=st.text_input("Write a message",max_chars=2000)
                        send=st.form_submit_button("Send 💜")
                    if send and body.strip():
                        if can_message(phone,other) and not is_blocked(phone,other):
                            new={"from_phone":phone,"from_name":my_name(),"to_phone":other,"to_name":name,"text":body.strip(),"time":now_text()}
                            messages=pd.concat([messages,pd.DataFrame([new])],ignore_index=True); save_csv(messages,MESSAGE_FILE); st.rerun()
                        else: st.error("Messaging is no longer available.")
                    with st.expander("Safety options"):
                        if st.button("Block this member",key=f"chat_block_{other}"):
                            add_block(phone,other); st.session_state.chat_with=""; st.rerun()
                        reason=st.selectbox("Report reason",["Harassment","Inappropriate messages","Threats","Fake profile","Other"],key=f"chat_reason_{other}")
                        detail=st.text_area("Details (optional)",key=f"chat_detail_{other}")
                        if st.button("Report this member",key=f"chat_report_{other}"):
                            add_report(phone,other,reason,detail); st.success("Report submitted.")
        else:
            st.subheader("Your connections")
            contacts=set()
            for _,r in requests[requests.status=="Accepted"].iterrows():
                if norm(r.from_phone)==phone: contacts.add(norm(r.to_phone))
                if norm(r.to_phone)==phone: contacts.add(norm(r.from_phone))
            for _,r in dates[dates.status=="matched"].iterrows():
                if norm(r.phone1)==phone: contacts.add(norm(r.phone2))
                if norm(r.phone2)==phone: contacts.add(norm(r.phone1))
            contacts={c for c in contacts if c and not is_blocked(phone,c)}
            if not contacts: st.info("Accepted connections and mutual Blind Date matches will appear here.")
            for contact in sorted(contacts):
                p=profiles[profiles.phone.astype(str)==contact]
                if p.empty: continue
                name=norm(p.iloc[0]["name"])
                if st.button(f"💬 Message {name}",key=f"open_{contact}"):
                    st.session_state.chat_with=contact; st.rerun()

# MY PROFILE
elif section=="My Profile":
    st.title("My Profile")
    if user is None: st.warning("Please log in to view your profile.")
    else:
        show_photo(user.photo); st.subheader(f"{user['name']} · {user['age']}")
        st.caption(f"{user.gender} · {user.area}")
        st.write("**Relationship intentions:** "+", ".join(get_intentions(user)))
        st.write("**Hobbies:** "+norm(user.hobbies)); st.write(norm(user.bio))
        st.caption("Your phone number and password are not displayed to other members.")
        with st.form("edit_profile_form"):
            area=st.text_input("Location",value=norm(user.area))
            intentions=st.multiselect("Relationship intentions",INTENTIONS,default=get_intentions(user))
            hobbies=st.multiselect("Hobbies",HOBBIES,default=[h for h in HOBBIES if h in norm(user.hobbies)])
            bio=st.text_area("About you",value=norm(user.bio),max_chars=1000)
            photo_upload=st.file_uploader("Change profile photo",type=["jpg","jpeg","png"])
            save=st.form_submit_button("Save changes")
        if save:
            ix=profiles[profiles.phone.astype(str)==phone].index[0]
            profiles.at[ix,"area"]=area.strip(); profiles.at[ix,"intentions"]="|".join(intentions)
            profiles.at[ix,"hobbies"]=", ".join(hobbies); profiles.at[ix,"bio"]=bio.strip()
            try:
                if photo_upload is not None: profiles.at[ix,"photo"]=save_photo(photo_upload,phone)
                save_csv(profiles,PROFILE_FILE); st.success("Profile updated."); st.rerun()
            except ValueError as e: st.error(str(e))
        st.divider()
        st.subheader("Blocked members")
        mine=blocks[blocks.blocker.astype(str)==phone]
        if mine.empty: st.caption("You haven't blocked anyone.")
        for _,b in mine.iterrows():
            p=profiles[profiles.phone.astype(str)==norm(b.blocked)]
            name=norm(p.iloc[0]["name"]) if not p.empty else "Member"
            if st.button(f"Unblock {name}",key=f"unblock_{b.blocked}"):
                blocks=blocks[~((blocks.blocker.astype(str)==phone)&(blocks.blocked.astype(str)==norm(b.blocked)))]
                save_csv(blocks,BLOCK_FILE); st.rerun()

st.divider()
st.caption("Buea Connect 💜 · Connect respectfully. Keep each other safe.")
st.caption("Development notice: CSV files are not encrypted or transactional. This prototype is for testing, not public launch. Back up your CSV files and uploads folder regularly.")
