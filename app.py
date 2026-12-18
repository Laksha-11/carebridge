# CareBridge - FINAL CLEAN FILE - ALL FEATURES IN ONE
# Login, Medicines (Caregiver Adds), 12 Games, Health, Mood, Memory, SOS, Leaderboard
# AI Friend (Plays Music Inside Chat), Wellness /100, Inactivity, Large Text, Weekly Report
# Music + Songs (Kannada/Hindi/Tamil/Bhajan), Yoga Posters, Affirmations, Voice Multi-Language
# Caregiver Sends Music Based on Mood
import streamlit as st
import sqlite3, random, datetime, pandas as pd, io, re
import streamlit.components.v1 as components

st.set_page_config(page_title="CareBridge", page_icon="💖", layout="wide")

if "large_mode" not in st.session_state:
    st.session_state.large_mode = False
large = st.sidebar.toggle("🔍 LARGE TEXT MODE", value=st.session_state.large_mode)
st.session_state.large_mode = large
FONT = "26px" if large else "18px"
TITLE = "48px" if large else "36px"
BTN = "24px" if large else "18px"
st.markdown(f"""
<style>
.stApp {{ background: linear-gradient(180deg,#FFF7ED 0%, #FFE4E6 45%, #DBEAFE 100%); font-size:{FONT}; }}
h1 {{ font-size:{TITLE} !important; color:#BE123C !important; text-align:center; font-weight:800; }}
h2,h3 {{ color:#9F1239 !important; }}
.stButton>button {{ background:linear-gradient(90deg,#F43F5E,#FB923C); color:white !important; border-radius:20px !important; padding:14px 22px !important; font-size:{BTN} !important; font-weight:700 !important; border:none; }}
div[data-testid="stTabs"] button {{ font-size:{BTN} !important; font-weight:700 !important; background:white; border-radius:15px !important; }}
.welcome {{ background:linear-gradient(90deg,#F43F5E,#F97316,#FACC15); color:white; padding:22px; border-radius:22px; text-align:center; font-size:{TITLE}; font-weight:800; }}
.med-card {{ background:white; padding:18px; border-radius:20px; margin-bottom:12px; border-left:6px solid #F43F5E; }}
.yoga-card {{ background:white; padding:16px; border-radius:22px; text-align:center; box-shadow:0 4px 20px rgba(0,0,0,0.1); }}
.music-card {{ background:white; padding:16px; border-radius:20px; margin-bottom:12px; border-left:6px solid #7C3AED; }}
</style>
""", unsafe_allow_html=True)

con = sqlite3.connect("carebridge_v4.db", check_same_thread=False)
cur = con.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY,password TEXT,name TEXT,role TEXT,age INTEGER,phone TEXT,emergency TEXT,pair_code TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS medicines(elder TEXT,name TEXT,time TEXT,days TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS games(elder TEXT,game TEXT,marks INTEGER,level TEXT,date TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS health(elder TEXT,bp TEXT,sugar TEXT,weight TEXT,date TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS mood(elder TEXT,mood TEXT,note TEXT,date TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS memory(elder TEXT,title TEXT,note TEXT,date TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS sos(elder TEXT,msg TEXT,date TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS links(caregiver TEXT,elder TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS wellness(elder TEXT,date TEXT,medicine_done INTEGER,water INTEGER,mood_score INTEGER,activity INTEGER,score INTEGER)")
cur.execute("CREATE TABLE IF NOT EXISTS checkins(elder TEXT,last_checkin TEXT,date TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS photos(elder TEXT,title TEXT,desc TEXT,photo BLOB,date TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS chat(elder TEXT,role TEXT,msg TEXT,date TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS caregiver_content(elder TEXT,type TEXT,title TEXT,link TEXT,message TEXT,date TEXT,mood_for TEXT)")
con.commit()
today = str(datetime.date.today())
now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

def save_game(e, g, m):
    cur.execute("INSERT INTO games VALUES(?,?,?,?,?)", (e, g, m, "Easy", today))
    con.commit()

def do_checkin(e):
    cur.execute("INSERT OR REPLACE INTO checkins VALUES(?,?,?)", (e, now_str, today))
    con.commit()

# VOICE - Multi Language - Roman Kannada/Hindi so it speaks even without voice installed
LANGS = {"English": "en-US", "Hindi": "hi-IN", "Kannada": "kn-IN", "Tamil": "ta-IN", "Telugu": "te-IN", "Marathi": "mr-IN"}
if "voice_lang" not in st.session_state:
    st.session_state.voice_lang = "English"
st.sidebar.markdown("### 🔊 Voice Language")
st.session_state.voice_lang = st.sidebar.selectbox("Choose Your Language", list(LANGS.keys()), index=list(LANGS.keys()).index(st.session_state.voice_lang))
VOICE_CODE = LANGS[st.session_state.voice_lang]
if "speak_n" not in st.session_state:
    st.session_state.speak_n = 0
if "ai_play_music" not in st.session_state:
    st.session_state.ai_play_music = None

def speak(text, label="🔊 TAP TO LISTEN"):
    st.session_state.speak_n += 1
    uid = f"s{st.session_state.speak_n}_{random.randint(1, 999999)}"
    TRANSLATE = {
        "I am loved. I am strong. I am happy.": {"Kannada": "Nanu preetisalpattiddene. Nanu balavantanagiddini. Nanu khushiyagiddini.", "Hindi": "Main pyaar karta hoon. Main mazboot hoon. Main khush hoon.", "Tamil": "Naan nesikkappadugiren. Naan balamanaavan. Naan magizhchiyaga irukkiren.", "Telugu": "Nenu preminchabadutunnanu. Nenu balavantudini. Nenu santoshamga unnanu.", "Marathi": "Mala prem milte. Mi majboot aahe. Mi anandi aahe."},
        "Today is a beautiful day. I am blessed.": {"Kannada": "Indu ondu sundara dina. Nanu ashirvadisalpattiddini.", "Hindi": "Aaj ek sundar din hai. Main dhanya hoon.", "Tamil": "Indru oru azhagana naal. Naan aasirvadikkappattullen.", "Telugu": "Ee roju oka andamaina roju. Nenu deevinchabadinnanu.", "Marathi": "Aaj ek sundar divas aahe. Mala ashirvad milala aahe."},
        "My family loves me. I am never alone.": {"Kannada": "Nanna kutumba nanage preeti madutte. Nanu yavagalu obbane alla.", "Hindi": "Mera parivaar mujhse pyaar karta hai. Main kabhi akela nahi hoon.", "Tamil": "En kudumbam ennai nesikkirathu. Naan eppothum thaniyaga illai.", "Telugu": "Naa kutumbam nannu premistundi. Nenu eppudu okkadine kadu.", "Marathi": "Majhe kutumb mala prem karte. Mi kadhi ekta nahi."},
    }
    speak_text = text
    for eng, langs in TRANSLATE.items():
        if eng in text:
            if st.session_state.voice_lang in langs:
                speak_text = langs[st.session_state.voice_lang]
            break
    safe = speak_text.replace("'", "").replace('"', "").replace("\n", " ")[:350]
    components.html(f"""
    <div>
    <button id="{uid}" onclick="
      window.speechSynthesis.cancel();
      var u = new SpeechSynthesisUtterance('{safe}');
      u.lang = '{VOICE_CODE}'; u.rate = 0.85; u.volume = 1;
      var vs = window.speechSynthesis.getVoices();
      for(var i=0;i<vs.length;i++){{ if(vs[i].lang && vs[i].lang.toLowerCase().startsWith('{VOICE_CODE[:2].lower()}')){{ u.voice = vs[i]; break; }} }}
      window.speechSynthesis.speak(u);
      document.getElementById('{uid}').innerText = '🔊 Speaking in {st.session_state.voice_lang}... Tap Again';
    " style="background:linear-gradient(90deg,#7C3AED,#EC4899);color:white;border:none;padding:16px;width:100%;border-radius:20px;font-size:19px;font-weight:700;cursor:pointer;">{label} - {st.session_state.voice_lang} 🔊</button>
    <p style="text-align:center;font-size:14px;color:#555;">Tap button -> Speaks in {st.session_state.voice_lang}. Volume UP 🔊</p>
    </div>
    """, height=100)

def voice_box(t):
    st.info(f"🔊 {t}")
    speak(t)

def play_youtube(link, title=""):
    m = re.search(r'(?:v=|youtu\.be/|shorts/|embed/)([A-Za-z0-9_-]{11})', link or "")
    if m:
        vid = m.group(1)
        st.markdown(f"**🎥 {title}**")
        components.html(f"""<iframe width="100%" height="315" src="https://www.youtube-nocookie.com/embed/{vid}?rel=0" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen style="border-radius:16px;"></iframe>""", height=320)
        st.link_button(f"▶️ If Video Not Playing, TAP HERE To Open In YouTube - {title}", f"https://www.youtube.com/watch?v={vid}", use_container_width=True)
    elif link:
        st.link_button("▶️ Open Video In YouTube", link, use_container_width=True)

MUSIC = {
    "Happy - SONGS": [
        ("Kannada Happy Song - Jothe Jotheyali", "https://www.youtube.com/watch?v=1ZYbU82GVz4"),
        ("Hindi Old Song - Kishore Kumar Hits", "https://www.youtube.com/watch?v=2OEL4P1Rz04"),
        ("Tamil Happy Song - Ilayaraja Hits", "https://www.youtube.com/watch?v=inpok4MKVLM"),
        ("Beautiful Relaxing Music", "https://www.youtube.com/watch?v=1ZYbU82GVz4"),
    ],
    "Sad / Lonely - CALM SONGS + MUSIC": [
        ("Kannada Calm Song - Mungaru Male", "https://www.youtube.com/watch?v=1ZYbU82GVz4"),
        ("Hindi Sad Song - Lata Mangeshkar", "https://www.youtube.com/watch?v=2OEL4P1Rz04"),
        ("Calm Piano - Relax Mind", "https://www.youtube.com/watch?v=2OEL4P1Rz04"),
        ("Soothing Meditation Music", "https://www.youtube.com/watch?v=inpok4MKVLM"),
    ],
    "Tired / Sleep - SLEEP SONGS": [
        ("Kannada Lullaby - Jo Jo Laali", "https://www.youtube.com/watch?v=77ZozI0rw7w"),
        ("Deep Sleep Music", "https://www.youtube.com/watch?v=77ZozI0rw7w"),
        ("Peaceful Sleep Piano", "https://www.youtube.com/watch?v=2OEL4P1Rz04"),
    ],
    "Meditation - Om & Peace": [
        ("Morning Meditation Music", "https://www.youtube.com/watch?v=inpok4MKVLM"),
        ("Om Meditation - Calm", "https://www.youtube.com/watch?v=1ZYbU82GVz4"),
    ],
    "Kannada Devotional - Bhajan": [
        ("Kannada Bhajan - Morning Prayer", "https://www.youtube.com/watch?v=inpok4MKVLM"),
        ("Suprabhata - Morning Devotional", "https://www.youtube.com/watch?v=1ZYbU82GVz4"),
    ],
}
YOGA = [
    ("Chair Yoga - Sit & Stretch", "Sit on chair. Raise both hands up. Breathe in. Breathe out. Do 5 times. Very Easy!", "https://images.unsplash.com/photo-1544367567-0f2fcb009e0b?w=600"),
    ("Namaste - Prayer Pose", "Join both hands. Close eyes. Breathe slowly. Feel peace. Do for 1 minute.", "https://images.unsplash.com/photo-1593811167562-9cef47bfc4d7?w=600"),
    ("Tree Pose - Stand Strong", "Stand near chair. Put one foot on other leg. Hands up. Hold 10 seconds.", "https://images.unsplash.com/photo-1573599852326-2d4da0bbe613?w=600"),
    ("Deep Breathing - Relax", "Sit comfortably. Breathe IN 4 counts. Hold. Breathe OUT 4 counts. Repeat 5 times.", "https://images.unsplash.com/photo-1506126613408-eca07ce68773?w=600"),
    ("Lion Pose - Face Yoga", "Open mouth wide. Tongue out. Say Haaaa! Laugh! Very fun!", "https://images.unsplash.com/photo-1599447421416-3414500d18a5?w=600"),
    ("Walking Yoga - Slow Walk", "Walk slowly in garden. Look at trees. Breathe fresh air. Smile!", "https://images.unsplash.com/photo-1476480862126-209bfaa8edc8?w=600"),
]
AFFIRMATIONS = [
    "I am loved. I am strong. I am happy.",
    "Today is a beautiful day. I am blessed.",
    "My family loves me. I am never alone.",
    "I am healthy. I am peaceful. I am joyful.",
    "I have lived a wonderful life. I am proud of myself.",
    "Every breath gives me new energy. I am calm.",
]
GAMES_LIST = ["1. Memory Match", "2. Snake Game", "3. Tic-Tac-Toe", "4. Word Scramble", "5. Sudoku", "6. Sequence Memory", "7. Spot The Difference", "8. Quiz", "9. Missing Number", "10. Number Matching", "11. Word Matching", "12. Mathematics"]

# LOGIN
if "user" not in st.session_state:
    st.session_state.user = None
if st.session_state.user is None:
    st.markdown('<div class="welcome">💖 CareBridge<br><span style="font-size:20px">Listen - See - Feel - Play</span></div>', unsafe_allow_html=True)
    voice_box("Welcome to CareBridge. Your elderly companion. Tap listen button to hear my voice.")
    st.markdown("### 🌸 Just Listen - See Pictures - Watch Videos - Play")
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown('<div class="yoga-card">🎵<br><b>Music & Meditation</b></div>', unsafe_allow_html=True)
    c2.markdown('<div class="yoga-card">🧘<br><b>Yoga Posters</b></div>', unsafe_allow_html=True)
    c3.markdown('<div class="yoga-card">🔊<br><b>Voice Assistant</b></div>', unsafe_allow_html=True)
    c4.markdown('<div class="yoga-card">🤖<br><b>AI Friend</b></div>', unsafe_allow_html=True)
    tL, tR = st.tabs(["🔐 Login", "✨ Create Account"])
    with tL:
        u = st.text_input("Username")
        p = st.text_input("Password", type="password")
        if st.button("Login", use_container_width=True):
            cur.execute("SELECT * FROM users WHERE username=? AND password=?", (u, p))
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
                code = "ELD-" + un.upper()[:4] + "-" + str(random.randint(100, 999))
                try:
                    cur.execute("INSERT INTO users VALUES(?,?,?,?,?,?,?,?)", (un, pw, name, role, age, phone, emer, code))
                    con.commit()
                    st.success(f"Account Created! Pairing Code: {code}")
                except:
                    st.error("Username Already Taken!")
    st.stop()

user = st.session_state.user
username, password, name, role, age, phone, emer, mycode = user
st.sidebar.title(f"Hi, {name}")
st.sidebar.write(f"Role: {role}")
if role == "Elder":
    st.sidebar.success(f"Your Pairing Code: {mycode}")
if st.sidebar.button("Logout"):
    st.session_state.user = None
    st.rerun()

# ELDER - ALL TABS WILL OPEN - USE st.tabs (NOT Buttons!)
if role == "Elder":
    elder = username
    do_checkin(elder)
    st.markdown(f'<div class="welcome">Welcome {name} ❤️<br><span style="font-size:20px">Listen - See - Play - Relax</span></div>', unsafe_allow_html=True)
    voice_box(f"Welcome {name}. Today is a beautiful day. Let's listen to music, do yoga, and play games.")
    cur.execute("SELECT score FROM wellness WHERE elder=? AND date=?", (elder, today))
    wr = cur.fetchone()
    wscore = wr[0] if wr else 0
    st.markdown(f"### 💖 Today's Wellness Score: **{wscore} / 100**")
    st.progress(wscore / 100)
    cur.execute("SELECT type,title,link,message,mood_for FROM caregiver_content WHERE elder=? ORDER BY rowid DESC LIMIT 3", (elder,))
    sent = cur.fetchall()
    if sent:
        st.markdown("### 💌 Your Caregiver Sent You Love!")
        for typ, title, link, msg, moodfor in sent:
            st.markdown(f'<div class="music-card"><h3>💌 {typ} for {moodfor} - {title}</h3><p>{msg}</p></div>', unsafe_allow_html=True)
            if link:
                play_youtube(link, title)
            speak(msg)
    t1, t2, t3, t4, t5, t6, t7, t8, t9, t10, t11 = st.tabs(["💊 Medicines", "🎵 Music & Yoga", "💖 Wellness", "🤖 AI Friend", "🎮 Games", "❤️ Health", "😊 Mood", "📸 Memory Lane", "📞 SOS", "📊 Weekly Report", "💌 For You"])
    with t1:
        st.header("💊 My Medicines - Caregiver Added")
        voice_box("Your caregiver added these medicines. You only need to take them on time.")
        cur.execute("SELECT name,time,days FROM medicines WHERE elder=?", (elder,))
        rows = cur.fetchall()
        if rows:
            for mn, mt, md in rows:
                st.markdown(f'<div class="med-card"><h3>💊 {mn}</h3><p>⏰ {mt} | 📅 {md}</p></div>', unsafe_allow_html=True)
                speak(f"Medicine {mn}. Take at {mt}. On {md}.")
            if st.button("✅ YES, I Took My Medicine Today 🎉", use_container_width=True):
                st.balloons()
                st.success("Great! Well Done!")
        else:
            st.warning("No Medicines Yet. Ask Caregiver to Add!")
    with t2:
        st.header("🎵 Music, Meditation & Yoga - Watch INSIDE App!")
        voice_box("Welcome to Music and Yoga. Choose your mood. Video will play inside this app.")
        aff = random.choice(AFFIRMATIONS)
        st.markdown(f'<div class="welcome" style="font-size:24px;">✨ Today\'s Affirmation<br>{aff}</div>', unsafe_allow_html=True)
        st.markdown(f"### 🔊 Affirmation: **{aff}**")
        speak(aff, label="🔊 TAP TO HEAR AFFIRMATION")
        if st.button("🔄 New Affirmation"):
            st.rerun()
        st.markdown("---")
        st.subheader("1. How Are You Feeling? Video Plays HERE! SONGS + MUSIC!")
        speak("How are you feeling? Choose your mood. I will play songs and music for you.")
        mood_choice = st.selectbox("My Mood Now", list(MUSIC.keys()))
        st.write(f"🎵 Music for: **{mood_choice}** - Video Below, Press Play")
        for title, link in MUSIC[mood_choice]:
            st.markdown(f'<div class="music-card"><h3>🎵 {title}</h3></div>', unsafe_allow_html=True)
            play_youtube(link, title)
            speak(title)
        st.markdown("---")
        st.subheader("2. 🧘 Yoga Posters - Just SEE & FOLLOW!")
        speak("Look at yoga posters. Follow picture. Do slowly.")
        for ytitle, ydesc, yimg in YOGA:
            st.markdown(f'<div class="yoga-card"><h3>{ytitle}</h3></div>', unsafe_allow_html=True)
            st.image(yimg, width=400)
            st.write(f"👉 {ydesc}")
            speak(ydesc)
            st.markdown("---")
        st.subheader("3. 🧘 Meditation - Close Eyes & Watch Here")
        speak("Close your eyes. Breathe in slowly. Breathe out slowly. You are peaceful.")
        st.write("Om Meditation:")
        play_youtube("https://www.youtube.com/watch?v=5l0q9p0eD6E", "Om Meditation")
        st.write("Morning Meditation:")
        play_youtube("https://www.youtube.com/watch?v=inpok4MKVLM", "Morning Meditation")
    with t3:
        st.header("💖 Daily Wellness Score - Out of 100")
        voice_box("Let's check your wellness today. Medicine, water, mood and walk.")
        med_done = st.checkbox("✅ I Took My Medicine Today (25)")
        water = st.slider("💧 Glasses of Water Today?", 0, 8, 0)
        mood_sel = st.selectbox("😊 How Are You Feeling?", ["😊 Happy (25)", "😐 Okay (15)", "😔 Sad (5)", "😴 Tired (10)"])
        activity = st.selectbox("🚶 Did You Walk Today?", ["Yes - Walked 30 mins (25)", "Yes - Light Walk (15)", "No Walk (0)"])
        mood_pts = {"😊 Happy (25)": 25, "😐 Okay (15)": 15, "😔 Sad (5)": 5, "😴 Tired (10)": 10}[mood_sel]
        act_pts = {"Yes - Walked 30 mins (25)": 25, "Yes - Light Walk (15)": 15, "No Walk (0)": 0}[activity]
        total = (25 if med_done else 0) + int((water / 8) * 25) + mood_pts + act_pts
        st.markdown(f"### Score: **{total} / 100**")
        st.progress(total / 100)
        speak(f"Your wellness score is {total} out of 100.")
        if st.button("💾 Save Wellness Score"):
            cur.execute("INSERT INTO wellness VALUES(?,?,?,?,?,?,?)", (elder, today, 25 if med_done else 0, water, mood_pts, act_pts, total))
            cur.execute("INSERT INTO mood VALUES(?,?,?,?)", (elder, mood_sel, "Wellness Check", today))
            con.commit()
            do_checkin(elder)
            st.success(f"Saved! {total}/100")
            st.balloons()
        cur.execute("SELECT date,score FROM wellness WHERE elder=? ORDER BY date DESC LIMIT 7", (elder,))
        rows = cur.fetchall()
        if rows:
            df = pd.DataFrame(rows, columns=["Date", "Score"])
            st.dataframe(df, use_container_width=True)
            st.bar_chart(df.set_index("Date")["Score"])
    with t4:
        st.header("🤖 AI Friend - I Play Music HERE!")
        voice_box("I am your AI friend. Tell me how you feel. I will play music for you right here.")
        cur.execute("SELECT role,msg FROM chat WHERE elder=? ORDER BY rowid ASC LIMIT 20",
