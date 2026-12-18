# ============================================================
# CareBridge - Elderly Companion & Wellness Check-in App
# ============================================================
# Project Name: CareBridge
# Purpose: Help Elderly People Stay Healthy, Happy,
# Connected, Play Games, Listen Music, Do Yoga,
# Talk to AI Friend, Remember Medicines
# ============================================================
# Technology Used:
# - Python
# - Streamlit (For Website)
# - SQLite3 (For Database)
# - Pandas (For Tables & Charts)
# - HTML / CSS (For Design)
# - JavaScript Speech (For Voice)
# - YouTube Embed (For Music Videos)
# ============================================================
# Team: CareBridge Team
# Version: Final Version - v4
# Date: 2026
# ============================================================
# FEATURES LIST - ALL INCLUDED:
# ============================================================
# 1. Login / Create Account
# 2. Elder / Caregiver Roles
# 3. Pairing Code To Connect Elder + Caregiver
# 4. Medicines - Caregiver ADDS, Elder ONLY SEES
# 5. 12 Brain Games - Elder Plays, Caregiver Only Sees
# 6. Game Score On Top
# 7. Health - BP, Sugar, Weight
# 8. Mood - Happy, Okay, Sad, Angry, Tired
# 9. Memory Lane - Photo Gallery
# 10. SOS - Emergency Button
# 11. Leaderboard
# 12. AI Friend Chatbot
# 13. Daily Wellness Score Out Of 100
# 14. Inactivity Alert
# 15. Large Text Mode
# 16. Weekly Report + Download
# 17. Music & Meditation Hub
# 18. Songs - Kannada, Hindi, Tamil, Bhajan
# 19. Yoga Posters - See & Follow
# 20. Affirmations
# 21. Voice Assistant - Every Tab
# 22. Multi Language Voice
# 23. Caregiver Sends Music Based On Mood
# 24. AI Friend Plays Music Inside Chat
# 25. YouTube Videos Inside App
# 26. Attractive Design - Colourful
# ============================================================
# STEP 1: IMPORT LIBRARIES
# ------------------------------------------------------------
import streamlit as st
import sqlite3
import random
import datetime
import pandas as pd
import io
import re
import streamlit.components.v1 as components
# ------------------------------------------------------------
# STEP 2: PAGE SETTINGS
# ------------------------------------------------------------
st.set_page_config(
    page_title="CareBridge",
    page_icon="💖",
    layout="wide"
)
# ------------------------------------------------------------
# STEP 3: LARGE TEXT MODE
# ------------------------------------------------------------
if "large_mode" not in st.session_state:
    st.session_state.large_mode = False
large = st.sidebar.toggle(
    "LARGE TEXT MODE",
    value=st.session_state.large_mode
)
st.session_state.large_mode = large
# ------------------------------------------------------------
# STEP 4: FONT SIZES
# ------------------------------------------------------------
if large:
    FONT = "26px"
    TITLE = "48px"
    BTN = "24px"
else:
    FONT = "18px"
    TITLE = "36px"
    BTN = "18px"
# ------------------------------------------------------------
# STEP 5: ATTRACTIVE CSS DESIGN
# ------------------------------------------------------------
st.markdown(f"""
<style>
.stApp {{
    background: linear-gradient(180deg,#FFF7ED 0%, #FFE4E6 45%, #DBEAFE 100%);
    font-size:{FONT};
}}
h1 {{
    font-size:{TITLE} !important;
    color:#BE123C !important;
    text-align:center;
    font-weight:800;
}}
h2,h3 {{
    color:#9F1239 !important;
}}
.stButton>button {{
    background:linear-gradient(90deg,#F43F5E,#FB923C);
    color:white !important;
    border-radius:20px !important;
    padding:14px 22px !important;
    font-size:{BTN} !important;
    font-weight:700 !important;
    border:none;
}}
div[data-testid="stTabs"] button {{
    font-size:{BTN} !important;
    font-weight:700 !important;
    background:white;
    border-radius:15px !important;
}}
.welcome {{
    background:linear-gradient(90deg,#F43F5E,#F97316,#FACC15);
    color:white;
    padding:22px;
    border-radius:22px;
    text-align:center;
    font-size:{TITLE};
    font-weight:800;
}}
.med-card {{
    background:white;
    padding:18px;
    border-radius:20px;
    margin-bottom:12px;
    border-left:6px solid #F43F5E;
}}
.yoga-card {{
    background:white;
    padding:16px;
    border-radius:22px;
    text-align:center;
    box-shadow:0 4px 20px rgba(0,0,0,0.1);
}}
.music-card {{
    background:white;
    padding:16px;
    border-radius:20px;
    margin-bottom:12px;
    border-left:6px solid #7C3AED;
}}
</style>
""", unsafe_allow_html=True)
# ------------------------------------------------------------
# STEP 6: DATABASE CONNECTION
# ------------------------------------------------------------
con = sqlite3.connect(
    "carebridge_v4.db",
    check_same_thread=False
)
cur = con.cursor()
# ------------------------------------------------------------
# STEP 7: CREATE TABLES
# ------------------------------------------------------------
q = "CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY,password TEXT,name TEXT,role TEXT,age INTEGER,phone TEXT,emergency TEXT,pair_code TEXT)"
cur.execute(q)
q = "CREATE TABLE IF NOT EXISTS medicines(elder TEXT,name TEXT,time TEXT,days TEXT)"
cur.execute(q)
q = "CREATE TABLE IF NOT EXISTS games(elder TEXT,game TEXT,marks INTEGER,level TEXT,date TEXT)"
cur.execute(q)
q = "CREATE TABLE IF NOT EXISTS health(elder TEXT,bp TEXT,sugar TEXT,weight TEXT,date TEXT)"
cur.execute(q)
q = "CREATE TABLE IF NOT EXISTS mood(elder TEXT,mood TEXT,note TEXT,date TEXT)"
cur.execute(q)
q = "CREATE TABLE IF NOT EXISTS memory(elder TEXT,title TEXT,note TEXT,date TEXT)"
cur.execute(q)
q = "CREATE TABLE IF NOT EXISTS sos(elder TEXT,msg TEXT,date TEXT)"
cur.execute(q)
q = "CREATE TABLE IF NOT EXISTS links(caregiver TEXT,elder TEXT)"
cur.execute(q)
q = "CREATE TABLE IF NOT EXISTS wellness(elder TEXT,date TEXT,medicine_done INTEGER,water INTEGER,mood_score INTEGER,activity INTEGER,score INTEGER)"
cur.execute(q)
q = "CREATE TABLE IF NOT EXISTS checkins(elder TEXT,last_checkin TEXT,date TEXT)"
cur.execute(q)
q = "CREATE TABLE IF NOT EXISTS photos(elder TEXT,title TEXT,desc TEXT,photo BLOB,date TEXT)"
cur.execute(q)
q = "CREATE TABLE IF NOT EXISTS chat(elder TEXT,role TEXT,msg TEXT,date TEXT)"
cur.execute(q)
q = "CREATE TABLE IF NOT EXISTS caregiver_content(elder TEXT,type TEXT,title TEXT,link TEXT,message TEXT,date TEXT,mood_for TEXT)"
cur.execute(q)
con.commit()
# ------------------------------------------------------------
# STEP 8: DATE AND TIME
# ------------------------------------------------------------
today = str(datetime.date.today())
now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
# ------------------------------------------------------------
# STEP 9: HELPER FUNCTION - SAVE GAME
# ------------------------------------------------------------
def save_game(e, g, m):
    q = "INSERT INTO games VALUES(?,?,?,?,?)"
    cur.execute(q, (e, g, m, "Easy", today))
    con.commit()
# ------------------------------------------------------------
# STEP 10: HELPER FUNCTION - CHECKIN
# ------------------------------------------------------------
def do_checkin(e):
    q = "INSERT OR REPLACE INTO checkins VALUES(?,?,?)"
    cur.execute(q, (e, now_str, today))
    con.commit()
# ------------------------------------------------------------
# STEP 11: VOICE ASSISTANT - MULTI LANGUAGE
# ------------------------------------------------------------
LANGS = {}
LANGS["English"] = "en-US"
LANGS["Hindi"] = "hi-IN"
LANGS["Kannada"] = "kn-IN"
LANGS["Tamil"] = "ta-IN"
LANGS["Telugu"] = "te-IN"
LANGS["Marathi"] = "mr-IN"
if "voice_lang" not in st.session_state:
    st.session_state.voice_lang = "English"
st.sidebar.markdown("### Voice Language")
st.session_state.voice_lang = st.sidebar.selectbox(
    "Choose Language",
    list(LANGS.keys()),
    index=list(LANGS.keys()).index(st.session_state.voice_lang)
)
VOICE_CODE = LANGS[st.session_state.voice_lang]
if "speak_n" not in st.session_state:
    st.session_state.speak_n = 0
if "ai_play_music" not in st.session_state:
    st.session_state.ai_play_music = None
# ------------------------------------------------------------
# STEP 12: SPEAK FUNCTION
# ------------------------------------------------------------
def speak(text, label="TAP TO LISTEN"):
    st.session_state.speak_n += 1
    uid = f"s{st.session_state.speak_n}_{random.randint(1, 999999)}"
    TR = {}
    TR["I am loved. I am strong. I am happy."] = {}
    TR["I am loved. I am strong. I am happy."]["Kannada"] = "Nanu preetisalpattiddene. Nanu balavantanagiddini. Nanu khushiyagiddini."
    TR["I am loved. I am strong. I am happy."]["Hindi"] = "Main pyaar karta hoon. Main mazboot hoon. Main khush hoon."
    TR["I am loved. I am strong. I am happy."]["Tamil"] = "Naan nesikkappadugiren. Naan balamanaavan. Naan magizhchiyaga irukkiren."
    TR["I am loved. I am strong. I am happy."]["Telugu"] = "Nenu preminchabadutunnanu. Nenu balavantudini. Nenu santoshamga unnanu."
    TR["I am loved. I am strong. I am happy."]["Marathi"] = "Mala prem milte. Mi majboot aahe. Mi anandi aahe."
    TR["Today is a beautiful day. I am blessed."] = {}
    TR["Today is a beautiful day. I am blessed."]["Kannada"] = "Indu ondu sundara dina. Nanu ashirvadisalpattiddini."
    TR["Today is a beautiful day. I am blessed."]["Hindi"] = "Aaj ek sundar din hai. Main dhanya hoon."
    TR["Today is a beautiful day. I am blessed."]["Tamil"] = "Indru oru azhagana naal. Naan aasirvadikkappattullen."
    TR["Today is a beautiful day. I am blessed."]["Telugu"] = "Ee roju oka andamaina roju. Nenu deevinchabadinnanu."
    TR["Today is a beautiful day. I am blessed."]["Marathi"] = "Aaj ek sundar divas aahe. Mala ashirvad milala aahe."
    TR["My family loves me. I am never alone."] = {}
    TR["My family loves me. I am never alone."]["Kannada"] = "Nanna kutumba nanage preeti madutte. Nanu yavagalu obbane alla."
    TR["My family loves me. I am never alone."]["Hindi"] = "Mera parivaar mujhse pyaar karta hai. Main kabhi akela nahi hoon."
    TR["My family loves me. I am never alone."]["Tamil"] = "En kudumbam ennai nesikkirathu. Naan eppothum thaniyaga illai."
    TR["My family loves me. I am never alone."]["Telugu"] = "Naa kutumbam nannu premistundi. Nenu eppudu okkadine kadu."
    TR["My family loves me. I am never alone."]["Marathi"] = "Majhe kutumb mala prem karte. Mi kadhi ekta nahi."
    speak_text = text
    for eng, langs in TR.items():
        if eng in text:
            if st.session_state.voice_lang in langs:
                speak_text = langs[st.session_state.voice_lang]
            break
    safe = speak_text.replace("'", "")
    safe = safe.replace('"', "")
    safe = safe.replace("\n", " ")
    safe = safe[:350]
    vc = VOICE_CODE
    vl = st.session_state.voice_lang
    html = f"""
    <div>
    <button id="{uid}" onclick="
      window.speechSynthesis.cancel();
      var u = new SpeechSynthesisUtterance('{safe}');
      u.lang = '{vc}';
      u.rate = 0.85;
      u.volume = 1;
      var vs = window.speechSynthesis.getVoices();
      for(var i=0;i<vs.length;i++){{ if(vs[i].lang && vs[i].lang.toLowerCase().startsWith('{vc[:2].lower()}')){{ u.voice = vs[i]; break; }} }}
      window.speechSynthesis.speak(u);
      document.getElementById('{uid}').innerText = 'Speaking in {vl}... Tap Again';
    " style="background:linear-gradient(90deg,#7C3AED,#EC4899);color:white;border:none;padding:16px;width:100%;border-radius:20px;font-size:19px;font-weight:700;cursor:pointer;">{label} - {vl} 🔊</button>
    <p style="text-align:center;font-size:14px;color:#555;">Tap button - Speaks in {vl}. Volume UP 🔊</p>
    </div>
    """
    components.html(html, height=100)
def voice_box(t):
    st.info(f"🔊 {t}")
    speak(t)
# ------------------------------------------------------------
# STEP 13: YOUTUBE PLAYER
# ------------------------------------------------------------
def play_youtube(link, title=""):
    m = re.search(
        r'(?:v=|youtu\.be/|shorts/|embed/)([A-Za-z0-9_-]{11})',
        link or ""
    )
    if m:
        vid = m.group(1)
        st.markdown(f"**🎥 {title}**")
        iframe = f"""<iframe width="100%" height="315" src="https://www.youtube-nocookie.com/embed/{vid}?rel=0" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen style="border-radius:16px;"></iframe>"""
        components.html(iframe, height=320)
        url = f"https://www.youtube.com/watch?v={vid}"
        btn = f"▶️ If Not Playing, TAP HERE - {title}"
        st.link_button(btn, url, use_container_width=True)
    elif link:
        st.link_button(
            "▶️ Open Video In YouTube",
            link,
            use_container_width=True
        )
# ------------------------------------------------------------
# STEP 14: MUSIC DATA - SONGS + MUSIC
# ------------------------------------------------------------
MUSIC = {}
MUSIC["Happy - SONGS"] = []
MUSIC["Happy - SONGS"].append(
    ("Kannada Happy Song", "https://www.youtube.com/watch?v=1ZYbU82GVz4")
)
MUSIC["Happy - SONGS"].append(
    ("Hindi Old Song - Kishore Kumar", "https://www.youtube.com/watch?v=2OEL4P1Rz04")
)
MUSIC["Happy - SONGS"].append(
    ("Tamil Happy Song - Ilayaraja", "https://www.youtube.com/watch?v=inpok4MKVLM")
)
MUSIC["Sad / Lonely - CALM SONGS"] = []
MUSIC["Sad / Lonely - CALM SONGS"].append(
    ("Kannada Calm Song - Mungaru Male", "https://www.youtube.com/watch?v=1ZYbU82GVz4")
)
MUSIC["Sad / Lonely - CALM SONGS"].append(
    ("Hindi Sad Song - Lata Mangeshkar", "https://www.youtube.com/watch?v=2OEL4P1Rz04")
)
MUSIC["Sad / Lonely - CALM SONGS"].append(
    ("Calm Piano - Relax", "https://www.youtube.com/watch?v=2OEL4P1Rz04")
)
MUSIC["Tired / Sleep - SLEEP SONGS"] = []
MUSIC["Tired / Sleep - SLEEP SONGS"].append(
    ("Kannada Lullaby - Jo Jo Laali", "https://www.youtube.com/watch?v=77ZozI0rw7w")
)
MUSIC["Tired / Sleep - SLEEP SONGS"].append(
    ("Deep Sleep Music", "https://www.youtube.com/watch?v=77ZozI0rw7w")
)
MUSIC["Meditation - Om & Peace"] = []
MUSIC["Meditation - Om & Peace"].append(
    ("Morning Meditation Music", "https://www.youtube.com/watch?v=inpok4MKVLM")
)
MUSIC["Meditation - Om & Peace"].append(
    ("Om Meditation - Calm", "https://www.youtube.com/watch?v=1ZYbU82GVz4")
)
MUSIC["Kannada Devotional - Bhajan"] = []
MUSIC["Kannada Devotional - Bhajan"].append(
    ("Kannada Bhajan - Morning Prayer", "https://www.youtube.com/watch?v=inpok4MKVLM")
)
MUSIC["Kannada Devotional - Bhajan"].append(
    ("Suprabhata - Devotional", "https://www.youtube.com/watch?v=1ZYbU82GVz4")
)
# ------------------------------------------------------------
# STEP 15: YOGA DATA
# ------------------------------------------------------------
YOGA = []
YOGA.append(
    ("Chair Yoga - Sit & Stretch",
     "Sit on chair. Raise hands up. Breathe in. Breathe out. Do 5 times.",
     "https://images.unsplash.com/photo-1544367567-0f2fcb009e0b?w=600")
)
YOGA.append(
    ("Namaste - Prayer Pose",
     "Join hands. Close eyes. Breathe slowly. Feel peace. 1 minute.",
     "https://images.unsplash.com/photo-1593811167562-9cef47bfc4d7?w=600")
)
YOGA.append(
    ("Tree Pose - Stand Strong",
     "Stand near chair. One foot on other leg. Hands up. Hold 10 sec.",
     "https://images.unsplash.com/photo-1573599852326-2d4da0bbe613?w=600")
)
YOGA.append(
    ("Deep Breathing - Relax",
     "Sit. Breathe IN 4 counts. Hold. Breathe OUT 4 counts. 5 times.",
     "https://images.unsplash.com/photo-1506126613408-eca07ce68773?w=600")
)
YOGA.append(
    ("Lion Pose - Face Yoga",
     "Open mouth wide. Tongue out. Say Haaaa! Laugh!",
     "https://images.unsplash.com/photo-1599447421416-3414500d18a5?w=600")
)
YOGA.append(
    ("Walking Yoga - Slow Walk",
     "Walk slowly in garden. Look at trees. Breathe fresh air. Smile!",
     "https://images.unsplash.com/photo-1476480862126-209bfaa8edc8?w=600")
)
# ------------------------------------------------------------
# STEP 16: AFFIRMATIONS
# ------------------------------------------------------------
AFFIRMATIONS = []
AFFIRMATIONS.append("I am loved. I am strong. I am happy.")
AFFIRMATIONS.append("Today is a beautiful day. I am blessed.")
AFFIRMATIONS.append("My family loves me. I am never alone.")
AFFIRMATIONS.append("I am healthy. I am peaceful. I am joyful.")
AFFIRMATIONS.append("I have lived a wonderful life. I am proud of myself.")
AFFIRMATIONS.append("Every breath gives me new energy. I am calm.")
# ------------------------------------------------------------
# STEP 17: GAMES LIST
# ------------------------------------------------------------
GAMES_LIST = []
GAMES_LIST.append("1. Memory Match")
GAMES_LIST.append("2. Snake Game")
GAMES_LIST.append("3. Tic-Tac-Toe")
GAMES_LIST.append("4. Word Scramble")
GAMES_LIST.append("5. Sudoku")
GAMES_LIST.append("6. Sequence Memory")
GAMES_LIST.append("7. Spot The Difference")
GAMES_LIST.append("8. Quiz")
GAMES_LIST.append("9. Missing Number")
GAMES_LIST.append("10. Number Matching")
GAMES_LIST.append("11. Word Matching")
GAMES_LIST.append("12. Mathematics")
# ------------------------------------------------------------
# STEP 18: LOGIN PAGE
# ------------------------------------------------------------
if "user" not in st.session_state:
    st.session_state.user = None
if st.session_state.user is None:
    st.markdown(
        '<div class="welcome">💖 CareBridge<br><span style="font-size:20px">Listen - See - Feel - Play</span></div>',
        unsafe_allow_html=True
    )
    voice_box("Welcome to CareBridge. Your elderly companion. Tap listen button to hear my voice.")
    st.markdown("### 🌸 Just Listen - See Pictures - Watch Videos - Play")
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(
        '<div class="yoga-card">🎵<br><b>Music</b></div>',
        unsafe_allow_html=True
    )
    c2.markdown(
        '<div class="yoga-card">🧘<br><b>Yoga</b></div>',
        unsafe_allow_html=True
    )
    c3.markdown(
        '<div class="yoga-card">🔊<br><b>Voice</b></div>',
        unsafe_allow_html=True
    )
    c4.markdown(
        '<div class="yoga-card">🤖<br><b>AI Friend</b></div>',
        unsafe_allow_html=True
    )
    tL, tR = st.tabs(["🔐 Login", "✨ Create Account"])
    with tL:
        u = st.text_input("Username")
        p = st.text_input("Password", type="password")
        if st.button("Login", use_container_width=True):
            q = "SELECT * FROM users WHERE username=? AND password=?"
            cur.execute(q, (u, p))
            r = cur.fetchone()
            if r:
                st.session_state.user = r
                st.rerun()
            else:
                st.error("Wrong Username / Password!")
    with tR:
        name = st.text_input("Full Name")
        un = st.text_input("Choose Username")
        pw = st.text_input("Choose Password", type="password")
        role = st.selectbox("I am a", ["Elder", "Caregiver"])
        age = st.number_input("Age", 1, 120, 65)
        phone = st.text_input("Phone")
        emer = st.text_input("Emergency Contact")
        if st.button("Create My Account", use_container_width=True):
            if not name or not un or not pw:
                st.error("Fill Name, Username, Password!")
            else:
                code = "ELD-"
                code = code + un.upper()[:4]
                code = code + "-"
                code = code + str(random.randint(100, 999))
                try:
                    q = "INSERT INTO users VALUES(?,?,?,?,?,?,?,?)"
                    cur.execute(q, (un, pw, name, role, age, phone, emer, code))
                    con.commit()
                    st.success(f"Account Created! Pairing Code: {code}")
                except:
                    st.error("Username Already Taken!")
    st.stop()
# ------------------------------------------------------------
# STEP 19: AFTER LOGIN - USER INFO
# ------------------------------------------------------------
user = st.session_state.user
username = user[0]
password = user[1]
name = user[2]
role = user[3]
age = user[4]
phone = user[5]
emer = user[6]
