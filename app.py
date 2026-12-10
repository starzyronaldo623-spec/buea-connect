
import os
import uuid
import html
import hashlib
import secrets
import hmac
from datetime import datetime

import pandas as pd
import streamlit as st

# =====================================================
# BUEA CONNECT
# =====================================================

st.set_page_config(
    page_title="Buea Connect",
    page_icon="💜",
    layout="centered"
)

st.markdown("""
<style>
.stApp {
    background: #FFF7FB;
    font-family: 'Segoe UI', sans-serif;
}
div.stButton > button {
    background: white !important;
    color: #222 !important;
    border: 1px solid #F3D5E5 !important;
    border-radius: 16px !important;
    width: 100%;
    padding: 12px;
    font-weight: 700;
}
div.stButton > button:hover {
    border-color: #D9468D !important;
    color: #A21CAF !important;
}
[data-testid="stVerticalBlockBorderWrapper"] {
    background: white;
    border-radius: 20px;
    border: 1px solid #F4DCE9;
    padding: 14px;
}
</style>
""", unsafe_allow_html=True)

# =====================================================
# FILES AND DATA
# =====================================================

PROFILE_FILE = "profiles.csv"
MESSAGE_FILE = "messages.csv"
QUEUE_FILE = "blind_date_queue.csv"
DATE_FILE = "blind_dates.csv"
DATE_MESSAGE_FILE = "blind_date_messages.csv"

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

INTENTIONS = [
    "Serious Relationship",
    "Marriage",
    "Sugar Daddy",
    "Sugar Mommy",
    "Friendship",
    "Friends with Benefits",
    "Companionship"
]

HOBBIES = [
    "Football ⚽", "Music 🎵", "Dancing 💃", "Reading 📚",
    "Cooking 🍲", "Travelling ✈️", "Gym 💪", "Movies 🎬",
    "Gaming 🎮", "Church ⛪", "Business 💼", "Fashion 👗",
    "Photography 📸", "Swimming 🏊", "Praying 🙏", "Party 🎉"
]

PROFILE_COLUMNS = [
    "name", "age", "gender", "area", "phone", "pin",
    "category", "intentions", "password_salt", "password_hash",
    "hobbies", "bio", "photo"
]

MESSAGE_COLUMNS = [
    "from_phone", "from_name", "to_phone",
    "to_name", "text", "time"
]

QUEUE_COLUMNS = [
    "phone", "gender", "preferred_gender",
    "min_age", "max_age", "mode", "created"
]

DATE_COLUMNS = [
    "date_id", "phone1", "phone2",
    "reveal1", "reveal2", "decision1",
    "decision2", "status", "created"
]

DATE_MESSAGE_COLUMNS = [
    "date_id", "sender", "text", "time"
]


def load_csv(filename, columns):
    if os.path.exists(filename):
        try:
            data = pd.read_csv(filename).fillna("")
        except Exception:
            data = pd.DataFrame(columns=columns)
    else:
        data = pd.DataFrame(columns=columns)

    for column in columns:
        if column not in data.columns:
            data[column] = ""

    return data


def save_csv(data, filename):
    data.to_csv(filename, index=False)


profiles = load_csv(PROFILE_FILE, PROFILE_COLUMNS)
messages = load_csv(MESSAGE_FILE, MESSAGE_COLUMNS)
queue = load_csv(QUEUE_FILE, QUEUE_COLUMNS)
dates = load_csv(DATE_FILE, DATE_COLUMNS)
date_messages = load_csv(DATE_MESSAGE_FILE, DATE_MESSAGE_COLUMNS)

# Preserve existing profiles and old account information.
for column in PROFILE_COLUMNS:
    if column not in profiles.columns:
        profiles[column] = ""

# Convert old single-category profiles to the new intentions format.
OLD_INTENTION_MAP = {
    "Ready For Marriage": "Marriage",
    "Sugar Mummy": "Sugar Mommy",
    "Bestie With Benefit": "Friends with Benefits",
    "Come We Stay": "Companionship"
}

for index, row in profiles.iterrows():
    if not str(row.get("intentions", "")).strip():
        old_category = str(row.get("category", "")).strip()

        if old_category in INTENTIONS:
            profiles.at[index, "intentions"] = old_category
        elif old_category in OLD_INTENTION_MAP:
            profiles.at[index, "intentions"] = OLD_INTENTION_MAP[old_category]

save_csv(profiles, PROFILE_FILE)

# =====================================================
# SESSION STATE
# =====================================================

defaults = {
    "user_phone": "",
    "page": "Find Love",
    "chat_with": "",
    "blind_date_id": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def now_text():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def current_user():
    phone = str(st.session_state.user_phone)

    if not phone:
        return None

    found = profiles[profiles["phone"].astype(str) == phone]

    if found.empty:
        return None

    return found.iloc[0]


def my_name():
    user = current_user()
    return str(user["name"]) if user is not None else "Member"


def get_intentions(row):
    raw = str(row.get("intentions", "")).strip()

    if raw:
        return [x.strip() for x in raw.split("|") if x.strip()]

    old = str(row.get("category", "")).strip()
    return [old] if old in INTENTIONS else []


def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)

    result = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        200000
    ).hex()

    return salt, result


def verify_password(row, password):
    stored_hash = str(row.get("password_hash", ""))
    stored_salt = str(row.get("password_salt", ""))

    if stored_hash and stored_salt:
        _, entered_hash = hash_password(password, stored_salt)
        return hmac.compare_digest(stored_hash, entered_hash)

    # Allow existing accounts using the old plain-text password.
    return str(row.get("pin", "")) == password


def migrate_password(index, password):
    salt, password_hash = hash_password(password)

    profiles.at[index, "password_salt"] = salt
    profiles.at[index, "password_hash"] = password_hash
    profiles.at[index, "pin"] = ""

    save_csv(profiles, PROFILE_FILE)


def save_photo(uploaded, phone):
    if uploaded is None:
        return ""

    extension = uploaded.name.rsplit(".", 1)[-1].lower()
    filename = (
        f"{phone}_{datetime.now().strftime('%Y%m%d%H%M%S')}.{extension}"
    )
    path = os.path.join(UPLOAD_DIR, filename)

    with open(path, "wb") as file:
        file.write(uploaded.getbuffer())

    return path


def show_photo(photo):
    photo = str(photo or "")

    if photo.startswith(("https://", "http://")):
        st.image(photo, use_container_width=True)
    elif photo and os.path.exists(photo):
        st.image(photo, use_container_width=True)
    else:
        st.markdown("""
        <div style="
        background:#FCE7F3;
        padding:35px;
        border-radius:18px;
        text-align:center;
        font-size:48px;">👤</div>
        """, unsafe_allow_html=True)


def active_blind_date(phone):
    found = dates[
        (
            (dates["phone1"].astype(str) == str(phone)) |
            (dates["phone2"].astype(str) == str(phone))
        ) &
        (dates["status"].isin(["active", "revealed", "matched"]))
    ]

    if found.empty:
        return None

    return found.iloc[-1]


def update_date(date_id, column, value):
    global dates

    dates.loc[dates["date_id"].astype(str) == str(date_id), column] = value
    save_csv(dates, DATE_FILE)


def match_preferences(a, b):
    if str(a["phone"]) == str(b["phone"]):
        return False

    if str(a["gender"]) != str(b["preferred_gender"]):
        return False

    if str(b["gender"]) != str(a["preferred_gender"]):
        return False

    age_a = int(a["age"])
    age_b = int(b["age"])

    if not int(a["min_age"]) <= age_b <= int(a["max_age"]):
        return False

    if not int(b["min_age"]) <= age_a <= int(b["max_age"]):
        return False

    return str(a["mode"]) == str(b["mode"]) == "Text"


def join_blind_date(gender, preferred_gender, min_age, max_age):
    global queue, dates

    phone = str(st.session_state.user_phone)

    queue = queue[queue["phone"].astype(str) != phone]

    me = {
        "phone": phone,
        "gender": gender,
        "preferred_gender": preferred_gender,
        "min_age": int(min_age),
        "max_age": int(max_age),
        "mode": "Text",
        "created": now_text()
    }

    partner = None

    for _, candidate in queue.iterrows():
        if match_preferences(me, candidate):
            partner = candidate
            break

    if partner is not None:
        date_id = str(uuid.uuid4())

        new_date = pd.DataFrame([{
            "date_id": date_id,
            "phone1": phone,
            "phone2": str(partner["phone"]),
            "reveal1": "No",
            "reveal2": "No",
            "decision1": "",
            "decision2": "",
            "status": "active",
            "created": now_text()
        }])

        dates = pd.concat([dates, new_date], ignore_index=True)

        queue = queue[
            queue["phone"].astype(str) != str(partner["phone"])
        ]

        save_csv(dates, DATE_FILE)
        save_csv(queue, QUEUE_FILE)

        return "matched"

    queue = pd.concat(
        [queue, pd.DataFrame([me])],
        ignore_index=True
    )

    save_csv(queue, QUEUE_FILE)
    return "waiting"


def send_blind_message(date_id, text):
    global date_messages

    new_message = pd.DataFrame([{
        "date_id": date_id,
        "sender": st.session_state.user_phone,
        "text": text,
        "time": now_text()
    }])

    date_messages = pd.concat(
        [date_messages, new_message],
        ignore_index=True
    )

    save_csv(date_messages, DATE_MESSAGE_FILE)


# =====================================================
# HEADER
# =====================================================

st.markdown("""
<div style="
background:linear-gradient(135deg,#FF2E63,#A855F7);
padding:25px 15px;
border-radius:24px;
text-align:center;
color:white;
margin-bottom:15px;">
<div style="font-size:12px;letter-spacing:2px;">BUEA • CAMEROON</div>
<h1 style="color:white;margin:6px 0;">Buea Connect 💜</h1>
<p style="margin:0;">Meet people. Explore connections. Find your kind of love.</p>
</div>
""", unsafe_allow_html=True)


# =====================================================
# LOGIN AND REGISTRATION
# =====================================================

with st.sidebar:
    st.title("💜 Your Account")

    if st.session_state.user_phone:
        st.success("Welcome, " + my_name())

        if st.button("Log out"):
            st.session_state.user_phone = ""
            st.session_state.chat_with = ""
            st.session_state.page = "Find Love"
            st.rerun()

    else:
        st.caption("Login to connect with members.")

        with st.expander("Login", expanded=True):
            login_phone = st.text_input("Phone number", key="login_phone")
            login_password = st.text_input(
                "Password",
                type="password",
                key="login_password"
            )

            if st.button("LOGIN", key="login_button"):
                found = profiles[
                    profiles["phone"].astype(str) == str(login_phone)
                ]

                if found.empty or not verify_password(
                    found.iloc[0], login_password
                ):
                    st.error("Incorrect phone number or password.")
                else:
                    index = found.index[0]

                    if not str(profiles.at[index, "password_hash"]):
                        migrate_password(index, login_password)

                    st.session_state.user_phone = str(login_phone)
                    st.success("Login successful!")
                    st.rerun()

        with st.expander("Create an account"):
            with st.form("register_form"):
                reg_name = st.text_input("Full name")
                reg_age = st.number_input(
                    "Age", min_value=18, max_value=100, value=22
                )
                reg_gender = st.selectbox(
                    "Gender", ["Male", "Female"]
                )
                reg_area = st.text_input("Location")
                reg_phone = st.text_input("Phone number")
                reg_password = st.text_input(
                    "Create password", type="password"
                )
                reg_intentions = st.multiselect(
                    "Relationship intentions", INTENTIONS
                )
                reg_hobbies = st.multiselect("Hobbies", HOBBIES)
                reg_bio = st.text_area("About yourself")
                reg_photo = st.file_uploader(
                    "Profile photo",
                    type=["jpg", "jpeg", "png"]
                )
                reg_agree = st.checkbox(
                    "I confirm that I am at least 18 years old."
                )

                submit_register = st.form_submit_button("CREATE ACCOUNT")

            if submit_register:
                if not all([
                    reg_name.strip(),
                    reg_area.strip(),
                    reg_phone.strip(),
                    reg_password,
                    reg_bio.strip()
                ]):
                    st.error("Please complete all required fields.")
                elif reg_phone in profiles["phone"].astype(str).values:
                    st.error("This phone number is already registered.")
                elif len(reg_password) < 8:
                    st.error("Password must have at least 8 characters.")
                elif not reg_agree:
                    st.error("You must confirm that you are 18 or older.")
                elif not reg_intentions:
                    st.error("Choose at least one relationship intention.")
                else:
                    salt, password_hash = hash_password(reg_password)
                    photo_path = save_photo(reg_photo, reg_phone)

                    new_profile = pd.DataFrame([{
                        "name": reg_name.strip(),
                        "age": int(reg_age),
                        "gender": reg_gender,
                        "area": reg_area.strip(),
                        "phone": reg_phone.strip(),
                        "pin": "",
                        "category": "",
                        "intentions": "|".join(reg_intentions),
                        "password_salt": salt,
                        "password_hash": password_hash,
                        "hobbies": ", ".join(reg_hobbies),
                        "bio": reg_bio.strip(),
                        "photo": photo_path
                    }])

                    profiles = pd.concat(
                        [profiles, new_profile],
                        ignore_index=True
                    )

                    save_csv(profiles, PROFILE_FILE)

                    st.success(
                        "Account created! You can now log in."
                    )


# =====================================================
# MAIN NAVIGATION: FOUR SECTIONS
# =====================================================

section = st.radio(
    "Navigation",
    [
        "Find Love",
        "AI Blind Date",
        "Messages",
        "My Profile"
    ],
    horizontal=True,
    label_visibility="collapsed"
)

user = current_user()


# =====================================================
# 1. FIND LOVE
# =====================================================

if section == "Find Love":

    st.header("💖 Find Love")
    st.write("Discover people and explore connections.")

    selected_intentions = st.multiselect(
        "Filter by relationship intention",
        INTENTIONS
    )

    selected_gender = st.selectbox(
        "Show members",
        ["Everyone", "Male", "Female"]
    )

    show = profiles.copy()

    if user is not None:
        show = show[
            show["phone"].astype(str) !=
            str(st.session_state.user_phone)
        ]

    if selected_gender != "Everyone":
        show = show[show["gender"] == selected_gender]

    if selected_intentions:
        show = show[
            show["intentions"].apply(
                lambda value: any(
                    item in str(value).split("|")
                    for item in selected_intentions
                )
            )
        ]

    if show.empty:
        st.info("No profiles found. Be the first to invite someone!")

    for _, person in show.iterrows():
        with st.container(border=True):
            show_photo(person["photo"])

            st.subheader(
                f"{person['name']} • {person['age']}"
            )

            st.caption(
                f"{person['gender']} • {person['area']}"
            )

            st.write(
                "**Looking for:** " +
                (", ".join(get_intentions(person)) or "Not specified")
            )

            st.write("**Hobbies:** " + str(person["hobbies"]))
            st.write(str(person["bio"]))

            if user is None:
                st.info("Login from the sidebar to message this member.")
            else:
                if st.button(
                    f"💬 Message {person['name']}",
                    key=f"profile_chat_{person['phone']}"
                ):
                    st.session_state.chat_with = str(person["phone"])
                    st.session_state.page = "Messages"
                    st.rerun()


# =====================================================
# 2. AI BLIND DATE
# =====================================================

elif section == "AI Blind Date":

    st.header("🎭 AI Blind Date")

    st.write(
        "Meet someone new through an anonymous conversation."
    )

    st.info(
        "Your profile, photo and phone number are hidden during the "
        "anonymous conversation. Do not share your real name, address, "
        "phone number or social media details."
    )

    if user is None:
        st.warning("Please log in to use AI Blind Date.")

    else:
        phone = str(st.session_state.user_phone)
        active_date = active_blind_date(phone)

        if active_date is None:

            st.subheader("Join the waiting room")

            mode = st.radio(
                "Choose your communication mode",
                ["Text", "Voice — Coming soon"]
            )

            if mode.startswith("Voice"):
                st.warning(
                    "Live voice calling is not connected yet. "
                    "Text Blind Date is available now."
                )

            preferred_gender = st.selectbox(
                "Who would you like to meet?",
                ["Male", "Female"]
            )

            min_age = st.slider(
                "Minimum age",
                min_value=18,
                max_value=80,
                value=20
            )

            max_age = st.slider(
                "Maximum age",
                min_value=18,
                max_value=80,
                value=35
            )

            if min_age > max_age:
                st.error("Minimum age cannot exceed maximum age.")

            if st.button("Find my blind date"):
                if mode != "Text":
                    st.warning("Voice is coming soon. Please select Text.")
                else:
                    result = join_blind_date(
                        str(user["gender"]),
                        preferred_gender,
                        min_age,
                        max_age
                    )

                    if result == "matched":
                        st.success("You have been matched!")
                    else:
                        st.info(
                            "You are in the waiting room. "
                            "Check again after another member joins."
                        )

                    st.rerun()

            if st.button("Check for a match"):
                st.rerun()

            if st.button("Leave waiting room"):
                queue = load_csv(QUEUE_FILE, QUEUE_COLUMNS)

                queue = queue[
                    queue["phone"].astype(str) != phone
                ]

                save_csv(queue, QUEUE_FILE)
                st.success("You left the waiting room.")
                st.rerun()

        else:

            date_id = str(active_date["date_id"])
            is_first = str(active_date["phone1"]) == phone

            partner_phone = (
                str(active_date["phone2"])
                if is_first else str(active_date["phone1"])
            )

            if active_date["status"] == "active":

                st.success("💜 Your anonymous date is active.")

                st.subheader("Your AI host")

                st.write(
                    "Welcome! Take your time getting to know each other. "
                    "Be respectful and stay anonymous."
                )

                st.markdown("**Question 1:** What is one thing that always makes you smile?")
                st.markdown("**Question 2:** What would your perfect weekend look like?")
                st.markdown("**Question 3:** What qualities do you value most in a person?")
                st.markdown("**Question 4:** What is something new you would love to try?")
                st.markdown("**Question 5:** What does a good relationship mean to you?")

                st.divider()
                st.subheader("Anonymous conversation")

                conversation = date_messages[
                    date_messages["date_id"].astype(str) == date_id
                ]

                if conversation.empty:
                    st.caption("Say hello to begin!")

                for _, message in conversation.iterrows():
                    sender_label = (
                        "You"
                        if str(message["sender"]) == phone
                        else "Your date"
                    )

                    st.markdown(
                        f"**{sender_label}:** "
                        f"{html.escape(str(message['text']))}"
                    )
                    st.caption(str(message["time"]))

                with st.form("blind_date_message", clear_on_submit=True):
                    blind_text = st.text_input("Write an anonymous message")
                    send = st.form_submit_button("Send")

                if send and blind_text.strip():
                    send_blind_message(date_id, blind_text.strip())
                    st.rerun()

                st.divider()

                my_reveal = "reveal1" if is_first else "reveal2"

                if active_date[my_reveal] == "Yes":
                    st.info("You agreed to reveal. Waiting for the other person.")
                elif st.button("I agree to reveal my identity"):
                    update_date(date_id, my_reveal, "Yes")
                    st.rerun()

                refreshed = dates[
                    dates["date_id"].astype(str) == date_id
                ].iloc[0]

                if (
                    refreshed["reveal1"] == "Yes"
                    and refreshed["reveal2"] == "Yes"
                ):
                    update_date(date_id, "status", "revealed")
                    st.rerun()

                if st.button("End blind date"):
                    update_date(date_id, "status", "closed")
                    st.rerun()

            elif active_date["status"] == "revealed":

                partner = profiles[
                    profiles["phone"].astype(str) == partner_phone
                ]

                st.success("You both agreed to reveal your identities.")

                if not partner.empty:
                    person = partner.iloc[0]

                    show_photo(person["photo"])
                    st.subheader(str(person["name"]))

                    st.write(
                        f"{person['age']} • {person['gender']} • {person['area']}"
                    )

                    st.write(
                        "**Looking for:** " +
                        ", ".join(get_intentions(person))
                    )

                    st.write(str(person["bio"]))

                st.write("Would you like to continue getting to know this person?")

                my_decision = "decision1" if is_first else "decision2"

                if not str(active_date[my_decision]).strip():

                    choice = st.radio(
                        "Your private decision",
                        ["Choose one", "Match", "Pass"],
                        key=f"decision_{date_id}"
                    )

                    if st.button("Submit decision"):
                        if choice == "Choose one":
                            st.warning("Please choose Match or Pass.")
                        else:
                            update_date(date_id, my_decision, choice)
                            st.rerun()

                else:
                    st.info("Your decision has been saved.")

                refreshed = dates[
                    dates["date_id"].astype(str) == date_id
                ].iloc[0]

                if (
                    refreshed["decision1"] == "Match"
                    and refreshed["decision2"] == "Match"
                ):
                    update_date(date_id, "status", "matched")
                    st.rerun()

                elif (
                    refreshed["decision1"] == "Pass"
                    or refreshed["decision2"] == "Pass"
                ):
                    update_date(date_id, "status", "closed")
                    st.rerun()

            elif active_date["status"] == "matched":

                partner = profiles[
                    profiles["phone"].astype(str) == partner_phone
                ]

                st.success("🎉 It's a mutual match!")

                if not partner.empty:
                    person = partner.iloc[0]
                    show_photo(person["photo"])
                    st.subheader(str(person["name"]))

                    if st.button("Message your match"):
                        st.session_state.chat_with = partner_phone
                        st.session_state.page = "Messages"
                        st.rerun()

            elif active_date["status"] == "closed":
                st.info("This blind date has ended.")

                if st.button("Return to Blind Date"):
                    st.rerun()


# =====================================================
# 3. MESSAGES
# =====================================================

elif section == "Messages":

    st.header("💬 Messages")

    if user is None:
        st.warning("Please log in to view your messages.")

    else:

        phone = str(st.session_state.user_phone)

        if st.session_state.chat_with:

            other_phone = str(st.session_state.chat_with)

            person = profiles[
                profiles["phone"].astype(str) == other_phone
            ]

            if person.empty:
                st.warning("Member not found.")
                st.session_state.chat_with = ""

            else:

                other_name = str(person.iloc[0]["name"])

                st.subheader("Conversation with " + other_name)

                if st.button("Back to conversations"):
                    st.session_state.chat_with = ""
                    st.rerun()

                conversation = messages[
                    (
                        (messages["from_phone"].astype(str) == phone) &
                        (messages["to_phone"].astype(str) == other_phone)
                    ) |
                    (
                        (messages["from_phone"].astype(str) == other_phone) &
                        (messages["to_phone"].astype(str) == phone)
                    )
                ]

                for _, message in conversation.iterrows():

                    sender = (
                        "You"
                        if str(message["from_phone"]) == phone
                        else other_name
                    )

                    st.markdown(
                        f"**{sender}:** "
                        f"{html.escape(str(message['text']))}"
                    )
                    st.caption(str(message["time"]))

                with st.form("normal_message_form", clear_on_submit=True):
                    text = st.text_input("Write a message")
                    send = st.form_submit_button("Send 💜")

                if send and text.strip():

                    new_message = pd.DataFrame([{
                        "from_phone": phone,
                        "from_name": my_name(),
                        "to_phone": other_phone,
                        "to_name": other_name,
                        "text": text.strip(),
                        "time": now_text()
                    }])

                    messages = pd.concat(
                        [messages, new_message],
                        ignore_index=True
                    )

                    save_csv(messages, MESSAGE_FILE)
                    st.rerun()

        else:

            my_messages = messages[
                (
                    (messages["from_phone"].astype(str) == phone) |
                    (messages["to_phone"].astype(str) == phone)
                )
            ]

            contacts = set(
                my_messages["from_phone"].astype(str).tolist() +
                my_messages["to_phone"].astype(str).tolist()
            )

            contacts.discard(phone)

            if not contacts:
                st.info("Your conversations will appear here.")

            for contact in contacts:

                person = profiles[
                    profiles["phone"].astype(str) == contact
                ]

                if person.empty:
                    continue

                person_name = str(person.iloc[0]["name"])

                if st.button(
                    "💬 Open conversation with " + person_name,
                    key="open_chat_" + contact
                ):
                    st.session_state.chat_with = contact
                    st.rerun()


# =====================================================
# 4. MY PROFILE
# =====================================================

elif section == "My Profile":

    st.header("👤 My Profile")

    if user is None:
        st.warning("Please log in to view your profile.")

    else:

        phone = str(st.session_state.user_phone)

        show_photo(user["photo"])

        st.subheader(str(user["name"]))

        st.write(
            f"{user['age']} • {user['gender']} • {user['area']}"
        )

        st.write("**Relationship intentions:**")
        st.write(", ".join(get_intentions(user)))

        st.write("**Hobbies:** " + str(user["hobbies"]))
        st.write(str(user["bio"]))

        st.caption(
            "🔒 Your phone number is private and is not shown on your profile."
        )

        with st.form("edit_profile_form"):

            new_area = st.text_input(
                "Location",
                value=str(user["area"])
            )

            new_intentions = st.multiselect(
                "Relationship intentions",
                INTENTIONS,
                default=get_intentions(user)
            )

            new_hobbies = st.multiselect(
                "Hobbies",
                HOBBIES,
                default=[
                    hobby for hobby in HOBBIES
                    if hobby in str(user["hobbies"])
                ]
            )

            new_bio = st.text_area(
                "About you",
                value=str(user["bio"])
            )

            new_photo = st.file_uploader(
                "Change profile photo",
                type=["jpg", "jpeg", "png"]
            )

            save_profile = st.form_submit_button("Save changes")

        if save_profile:

            index = profiles[
                profiles["phone"].astype(str) == phone
            ].index[0]

            profiles.at[index, "area"] = new_area
            profiles.at[index, "intentions"] = "|".join(new_intentions)
            profiles.at[index, "hobbies"] = ", ".join(new_hobbies)
            profiles.at[index, "bio"] = new_bio

            if new_photo is not None:
                profiles.at[index, "photo"] = save_photo(
                    new_photo,
                    phone
                )

            save_csv(profiles, PROFILE_FILE)

            st.success("Your profile has been updated.")
            st.rerun()


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    "Buea Connect 💜 • Connect respectfully. Keep each other safe."
)
