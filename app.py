# CareBridge - Elderly Companion - FINAL FIXED
# Features: Login, Medicines (Caregiver Adds, Elder Sees), 12 Games, Health, Mood, SOS, Leaderboard
# AI Friend, Wellness Score /100, Memory Photos, Inactivity Alert, Large Text, Weekly Report
# Music & Yoga Posters, Affirmations, Caregiver Sends Music Based on Mood
# FIXED: Voice = Google TTS Audio, YouTube = Real IDs Only, Games List = Short Lines
import streamlit as st
import sqlite3, random, datetime, pandas as pd, io, re
import streamlit.components.v1 as components
import urllib.parse

st.set_page_config(page_title="CareBridge - Elder Companion", page_icon="💖", layout="wide")

# CSS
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

# DATABASE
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

# VOICE - Google TTS Audio Player - No gTTS needed
LANGS = {"English": "en", "Hindi - Hindi": "hi", "Kannada - Kannada": "kn", "Tamil - Tamil": "ta", "Telugu - Telugu": "te", "Marathi - Marathi": "mr"}
if "voice_lang" not in st.session_state:
    st.session_state.voice_lang = "English"
st.sidebar.markdown("### 🔊 Voice Language")
st.session_state.voice_lang = st.sidebar.selectbox("Choose Your Language", list(LANGS.keys()), index=list(LANGS.keys()).index(st.session_state.voice_lang))

def speak(text, label="🔊 TAP TO LISTEN"):
    clean = text.replace("'", "").replace('"', "")[:180]
    lang_short = LANGS.get(st.session_state.voice_lang, "en")
    q = urllib.parse.quote(clean)
    audio_url = f"https://translate.google.com/translate_tts?ie=UTF-8&q={q}&tl={lang_short}&client=tw-ob"
    components.html(f"""
    <div style="background:#F3E8FF; padding:12px; border-radius:16px; text-align:center;">
    <p style="font-size:18px; font-weight:700; color:#6D28D9; margin:0 0 8px 0;">{label} - {st.session_state.voice_lang}</p>
    <audio controls style="width:100%;" preload="none">
      <source src="{audio_url}" type="audio/mpeg">
    </audio>
    <p style="font-size:14px; color:#666; margin:6px 0 0 0;">Press Play Above! Volume UP</p>
    </div>
    """, height=130)

def voice_box(t):
    st.info(f"🔊 {t}")
    speak(t)

# YOUTUBE - Real iframe player
def play_youtube(link, title=""):
    m = re.search(r'(?:v=|youtu\.be/|shorts/|embed/)([A-Za-z0-9_-]{11})', link or "")
    if m:
        vid = m.group(1)
        st.markdown(f"**🎥 {title} - Press Play Below!**")
        components.html(f"""
        <iframe width="100%" height="315" src="https://www.youtube-nocookie.com/embed/{vid}?rel=0" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen style="border-radius:16px;"></iframe>
        <p style="text-align:center;"><a href="https://www.youtube.com/watch?v={vid}" target="_blank">If video not showing, Tap Here To Open In YouTube</a></p>
        """, height=360)
    elif link:
        st.markdown(f"[▶️ Open Video - Tap Here]({link})")
    else:
        st.info("No video link.")

# MUSIC - REAL IDs ONLY
MUSIC = {
    "Happy - Happy Music": [
        ("Happy Lofi Music - Relax & Smile", "https://www.youtube.com/watch?v=5qap5aO4i9A"),
        ("Lofi Girl - Happy Beats", "https://www.youtube.com/watch?v=jfKfPfyJRdk"),
        ("Morning Happy Flute", "https://www.youtube.com/watch?v=1ZYbU82GVz4"),
    ],
    "Sad / Lonely - Calm Music": [
        ("Beautiful Relaxing Music - Peace", "https://www.youtube.com/watch?v=1ZYbU82GVz4"),
        ("Calm Piano - Relax Mind", "https://www.youtube.com/watch?v=2OEL4P1Rz04"),
        ("Soothing Meditation Music", "https://www.youtube.com/watch?v=inpok4MKVLM"),
    ],
    "Tired / Sleep - Sleep Music": [
        ("Deep Sleep Music", "https://www.youtube.com/watch?v=77ZozI0rw7w"),
        ("Peaceful Sleep Piano", "https://www.youtube.com/watch?v=2OEL4P1Rz04"),
    ],
    "Meditation - Om & Peace": [
        ("Morning Meditation Music", "https://www.youtube.com/watch?v=inpok4MKVLM"),
        ("Om Meditation - Calm", "https://www.youtube.com/watch?v=1ZYbU82GVz4"),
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

# ELDER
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
        st.header("💊 My Medicines")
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
        st.subheader("1. How Are You Feeling? Video Plays HERE!")
        speak("How are you feeling? Choose your mood. I will play video for you inside this app.")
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
        st.header("🤖 AI Friend")
        voice_box("I am your AI friend. Tell me how you feel. I will suggest music, yoga and meditation.")
        cur.execute("SELECT role,msg FROM chat WHERE elder=? ORDER BY rowid ASC LIMIT 20", (elder,))
        hist = cur.fetchall()
        for r, msg in hist:
            st.markdown(f"**🧑 You:** {msg}" if r == "user" else f"**🤖 AI Friend:** {msg}")
            if r == "ai":
                speak(msg)
        user_msg = st.text_input("Type Here - e.g. I feel lonely / I want yoga / I want music", key="ai_in")
        if st.button("Send to AI Friend 💬"):
            if user_msg.strip() == "":
                st.warning("Type something!")
            else:
                cur.execute("INSERT INTO chat VALUES(?,?,?,?)", (elder, "user", user_msg, today))
                con.commit()
                low = user_msg.lower()
                if any(w in low for w in ["lonely", "sad", "alone"]):
                    reply = "I am here for you. You are not alone. Let's listen to calm music and do deep breathing. Go to Music tab and play Calm Music."
                elif any(w in low for w in ["yoga", "exercise", "walk"]):
                    reply = "Great! Go to Music and Yoga tab. See Chair Yoga poster. Sit on chair, raise hands up, breathe in and out 5 times."
                elif any(w in low for w in ["music", "song", "meditation"]):
                    reply = "Go to Music and Yoga tab! If you are happy, play Happy Music. If sad, play Calm Music."
                elif any(w in low for w in ["happy"]):
                    reply = "Wonderful! You are happy! Play Happy Music, dance a little, and see your happy memories!"
                elif any(w in low for w in ["joke"]):
                    reply = "Why did the banana go to the doctor? Because it wasn't peeling well!"
                elif any(w in low for w in ["hello", "hi", "namaste"]):
                    reply = f"Hello {name}! So happy to see you! How are you? Tell me your mood, I will suggest music for you!"
                else:
                    reply = f"Thank you for sharing, {name}. You are strong. Would you like Music, Yoga, or a Game?"
                cur.execute("INSERT INTO chat VALUES(?,?,?,?)", (elder, "ai", reply, today))
                con.commit()
                st.rerun()
    with t5:
        st.header("🎮 Brain Games")
        voice_box("Choose a game. Play and win stars. Your score is on top.")
        cur.execute("SELECT COALESCE(SUM(marks),0), COUNT(*) FROM games WHERE elder=?", (elder,))
        tot, cnt = cur.fetchone()
        c1, c2, c3 = st.columns(3)
        c1.metric("⭐ Total Score", tot)
        c2.metric("🎮 Games Played", cnt)
        c3.metric("🏆 Stars", cnt)
        game = st.selectbox("Choose Game", GAMES_LIST)
        if game.startswith("1."):
            st.subheader("1. Memory Match")
            speak("Tap question mark cards. Find matching fruits.")
            if "mem_board" not in st.session_state or st.button("New Memory Game"):
                cards = ["Apple", "Apple", "Banana", "Banana", "Grapes", "Grapes", "Mango", "Mango"]
                random.shuffle(cards)
                st.session_state.mem_board = cards
                st.session_state.mem_flipped = []
                st.session_state.mem_matched = []
            cols = st.columns(4)
            for i, card in enumerate(st.session_state.mem_board):
                if i in st.session_state.mem_matched:
                    cols[i % 4].button(f"{card} ✅", key=f"m{i}", disabled=True)
                elif i in st.session_state.mem_flipped:
                    cols[i % 4].button(card, key=f"m{i}", disabled=True)
                elif cols[i % 4].button("?", key=f"m{i}"):
                    st.session_state.mem_flipped.append(i)
                    if len(st.session_state.mem_flipped) == 2:
                        a, b = st.session_state.mem_flipped
                        if st.session_state.mem_board[a] == st.session_state.mem_board[b]:
                            st.session_state.mem_matched.extend([a, b])
                            st.success("MATCH!")
                        else:
                            st.error("Not Match!")
                        st.session_state.mem_flipped = []
                    st.rerun()
            if len(st.session_state.mem_matched) == 8:
                st.balloons()
                st.success("YOU WON! +100")
                if st.button("Save 100"):
                    save_game(elder, "Memory Match", 100)
                    st.rerun()
        if game.startswith("2."):
            st.subheader("2. Snake Game")
            speak("Use buttons to move snake to apple.")
            if "snake_pos" not in st.session_state or st.button("Start New Snake"):
                st.session_state.snake_pos = 12
                st.session_state.snake_food = 18
                st.session_state.snake_score = 0
            grid = ["."] * 25
            grid[st.session_state.snake_food] = "🍎"
            grid[st.session_state.snake_pos] = "🐍"
            for r in range(5):
                cols = st.columns(5)
                for c in range(5):
                    cols[c].write(grid[r * 5 + c])
            st.write(f"Score: {st.session_state.snake_score}")
            b1, b2, b3, b4 = st.columns(4)
            moved = False
            if b1.button("⬆️ Up"):
                if st.session_state.snake_pos >= 5:
                    st.session_state.snake_pos -= 5
                    moved = True
            if b2.button("⬇️ Down"):
                if st.session_state.snake_pos < 20:
                    st.session_state.snake_pos += 5
                    moved = True
            if b3.button("⬅️ Left"):
                if st.session_state.snake_pos % 5 != 0:
                    st.session_state.snake_pos -= 1
                    moved = True
            if b4.button("➡️ Right"):
                if st.session_state.snake_pos % 5 != 4:
                    st.session_state.snake_pos += 1
                    moved = True
            if moved:
                if st.session_state.snake_pos == st.session_state.snake_food:
                    st.session_state.snake_score += 10
                    st.success("Yummy! +10")
                    st.session_state.snake_food = random.randint(0, 24)
                    if st.session_state.snake_score >= 30:
                        st.balloons()
                        save_game(elder, "Snake Game", 80)
                        st.success("YOU WIN! Saved 80!")
                st.rerun()
        if game.startswith("3."):
            st.subheader("3. Tic-Tac-Toe - You Are X")
            speak("You are X. Tap any box.")
            if "ttt" not in st.session_state or st.button("New Game"):
                st.session_state.ttt = [""] * 9
                st.session_state.ttt_over = False
            for i in range(9):
                if st.columns(3)[i % 3].button(st.session_state.ttt[i] or " ", key=f"ttt{i}"):
                    if st.session_state.ttt[i] == "" and not st.session_state.ttt_over:
                        st.session_state.ttt[i] = "X"
                        empty = [j for j, v in enumerate(st.session_state.ttt) if v == ""]
                        if empty:
                            st.session_state.ttt[random.choice(empty)] = "O"
                        st.rerun()
            w = [[0, 1, 2], [3, 4, 5], [6, 7, 8], [0, 3, 6], [1, 4, 7], [2, 5, 8], [0, 4, 8], [2, 4, 6]]
            winner = [st.session_state.ttt[a] for a, b, c in w if st.session_state.ttt[a] != "" and st.session_state.ttt[a] == st.session_state.ttt[b] == st.session_state.ttt[c]]
            if winner:
                st.success(f"{winner[0]} WINS!")
            if winner and winner[0] == "X" and st.button("Save Win 100"):
                save_game(elder, "Tic-Tac-Toe", 100)
                st.rerun()
        if game.startswith("4."):
            st.subheader("4. Word Scramble")
            speak("Guess the fruit.")
            if "scr_word" not in st.session_state or st.button("New Word"):
                word = random.choice(["APPLE", "MANGO", "BANANA", "ORANGE", "GRAPES"])
                lst = list(word)
                random.shuffle(lst)
                st.session_state.scr_word = word
                st.session_state.scr_mix = "".join(lst)
            st.markdown(f"### Scrambled: **{' '.join(st.session_state.scr_mix)}**")
            ans = st.text_input("Type Correct Word")
            if st.button("Check Word"):
                if ans.strip().upper() == st.session_state.scr_word:
                    st.success("CORRECT! +100")
                    save_game(elder, "Word Scramble", 100)
                else:
                    st.error("Try Again!")
        if game.startswith("5."):
            st.subheader("5. Sudoku")
            speak("Find missing numbers.")
            st.write("1 | ? | 3 | 4 -> ? = 2 | 5 | 6 | ? | 8 -> ? = 7")
            a = st.number_input("First ?", 0, 9, 0, key="sud1")
            b = st.number_input("Second ?", 0, 9, 0, key="sud2")
            if st.button("Check Sudoku"):
                if a == 2 and b == 7:
                    st.success("Solved! +100")
                    save_game(elder, "Sudoku", 100)
                else:
                    st.error("Try Again!")
        if game.startswith("6."):
            st.subheader("6. Sequence Memory")
            speak("Guess next number.")
            if "seq" not in st.session_state or st.button("New Sequence"):
                s = random.randint(2, 5)
                step = random.randint(2, 4)
                st.session_state.seq = [s + i * step for i in range(4)]
                st.session_state.seq_ans = st.session_state.seq[-1] + step
            st.markdown(f"### {' - '.join(map(str, st.session_state.seq))} - ?")
            ans = st.number_input("Next?", 0, 100, 0, key="seqans")
            if st.button("Check Sequence"):
                if ans == st.session_state.seq_ans:
                    st.success("Perfect! +100")
                    save_game(elder, "Sequence Memory", 100)
                else:
                    st.error("Try Again!")
        if game.startswith("7."):
            st.subheader("7. Spot The Difference")
            speak("One apple is green. Find it.")
            st.markdown("### 🍎 🍎 🍎 🍏 🍎 🍎")
            pos = st.selectbox("Which is Different?", ["Select", "1", "2", "3", "4", "5", "6"])
            if st.button("Check Difference"):
                if pos == "4":
                    st.success("Found It! +100")
                    save_game(elder, "Spot Difference", 100)
                else:
                    st.error("Hint: 4th is Green!")
        if game.startswith("8."):
            st.subheader("8. Quiz")
            speak("Answer three easy questions.")
            q1 = st.radio("Days in week?", ["5", "7", "10"], key="q1")
            q2 = st.radio("Sun Color?", ["Yellow", "Blue", "Green"], key="q2")
            q3 = st.radio("10+10?", ["10", "20", "30"], key="q3")
            if st.button("Submit Quiz"):
                sc = (q1 == "7") + (q2 == "Yellow") + (q3 == "20")
                st.success(f"You Got {sc}/3!")
                if sc == 3:
                    save_game(elder, "Quiz", 100)
                    st.balloons()
        if game.startswith("9."):
            st.subheader("9. Missing Number")
            speak("Ten, twenty, missing, forty, fifty.")
            st.write("10, 20, __, 40, 50")
            a = st.number_input("Missing?", 0, 100, 0, key="missnum")
            if st.button("Check Missing"):
                if a == 30:
                    st.success("Correct! +100")
                    save_game(elder, "Missing Number", 100)
                else:
                    st.error("Try Again!")
        if game.startswith("10."):
            st.subheader("10. Number Matching")
            speak("Add two numbers.")
            if "nm_x" not in st.session_state or st.button("New Numbers"):
                st.session_state.nm_x = random.randint(5, 20)
                st.session_state.nm_y = random.randint(5, 20)
            st.write(f"{st.session_state.nm_x} + {st.session_state.nm_y} = ?")
            a = st.number_input("Answer", 0, 100, 0, key="nmans")
            if st.button("Check Number"):
                if a == st.session_state.nm_x + st.session_state.nm_y:
                    st.success("Correct! +100")
                    save_game(elder, "Number Matching", 100)
                    del st.session_state.nm_x
                else:
                    st.error("Try Again!")
        if game.startswith("11."):
            st.subheader("11. Word Matching")
            speak("Sun is to day, moon is to what?")
            st.write("SUN is to DAY, MOON is to ?")
            a = st.selectbox("Choose", ["Select", "NIGHT", "MORNING"], key="wm")
            if st.button("Check Word Match"):
                if a == "NIGHT":
                    st.success("Correct! +100")
                    save_game(elder, "Word Matching", 100)
                else:
                    st.error("Try Again!")
        if game.startswith("12."):
            st.subheader("12. Mathematics")
            speak("Add two numbers.")
            if "math_x" not in st.session_state or st.button("New Math"):
                st.session_state.math_x = random.randint(10, 30)
                st.session_state.math_y = random.randint(5, 15)
            st.write(f"{st.session_state.math_x} + {st.session_state.math_y} = ?")
            a = st.number_input("Answer", 0, 100, 0, key="mathans")
            if st.button("Check Maths"):
                if a == st.session_state.math_x + st.session_state.math_y:
                    st.success("Math Genius! +100")
                    save_game(elder, "Mathematics", 100)
                    del st.session_state.math_x
                else:
                    st.error("Try Again!")
        cur.execute("SELECT game,marks,date FROM games WHERE elder=? ORDER BY rowid DESC LIMIT 10", (elder,))
        rows = cur.fetchall()
        if rows:
            st.dataframe(pd.DataFrame(rows, columns=["Game", "Marks", "Date"]), use_container_width=True)
    with t6:
        st.header("❤️ My Health")
        voice_box("Add your BP, Sugar and Weight.")
        bp = st.text_input("BP - e.g. 120/80")
        sg = st.text_input("Sugar")
        wt = st.text_input("Weight")
        if st.button("Save Health"):
            cur.execute("INSERT INTO health VALUES(?,?,?,?,?)", (elder, bp, sg, wt, today))
            con.commit()
            st.success("Health Saved!")
        cur.execute("SELECT bp,sugar,weight,date FROM health WHERE elder=? ORDER BY rowid DESC LIMIT 10", (elder,))
        rows = cur.fetchall()
        if rows:
            st.dataframe(pd.DataFrame(rows, columns=["BP", "Sugar", "Weight", "Date"]), use_container_width=True)
    with t7:
        st.header("😊 How Are You Feeling?")
        voice_box("Tell me your mood. Caregiver will send music for your mood.")
        mood = st.selectbox("My Mood", ["😊 Happy", "😐 Okay", "😔 Sad", "😡 Angry", "😴 Tired"])
        note = st.text_input("Note - What Happened?")
        if st.button("Save Mood"):
            cur.execute("INSERT INTO mood VALUES(?,?,?,?)", (elder, mood, note, today))
            con.commit()
            st.success("Mood Saved! Caregiver will send music!")
            st.balloons()
        cur.execute("SELECT mood,note,date FROM mood WHERE elder=? ORDER BY rowid DESC LIMIT 10", (elder,))
        rows = cur.fetchall()
        if rows:
            st.dataframe(pd.DataFrame(rows, columns=["Mood", "Note", "Date"]), use_container_width=True)
    with t8:
        st.header("📸 Memory Lane")
        voice_box("Upload family photos. I will speak your memory story.")
        up = st.file_uploader("📷 Upload Family Photo", type=["jpg", "png", "jpeg"])
        ptitle = st.text_input("Memory Title")
        pdesc = st.text_area("Memory Story")
        if st.button("💾 Save This Memory"):
            if up is None:
                st.error("Upload Photo First!")
            else:
                cur.execute("INSERT INTO photos VALUES(?,?,?,?,?)", (elder, ptitle, pdesc, up.read(), today))
                con.commit()
                st.success("Memory Saved!")
                st.balloons()
        cur.execute("SELECT title,desc,photo,date FROM photos WHERE elder=? ORDER BY rowid DESC", (elder,))
        prows = cur.fetchall()
        for title, desc, blob, date in prows:
            st.markdown(f"### 💖 {title} - {date}")
            try:
                st.image(io.BytesIO(blob), width=400)
            except:
                pass
            st.write(desc)
            speak(f"This is your memory {title}. {desc}")
            st.markdown("---")
    with t9:
        st.header("📞 SOS")
        voice_box("If you need help, press SOS button. Caregiver will see it immediately.")
        st.error("Need help? Press below!")
        if st.button("🚨 SEND SOS - I NEED HELP!", use_container_width=True):
            cur.execute("INSERT INTO sos VALUES(?,?,?)", (elder, "NEED HELP!", today))
            con.commit()
            st.success("SOS Sent! Help is Coming!")
            st.balloons()
    with t10:
        st.header("📊 Weekly Report")
        voice_box("Here is your weekly report. Your progress is beautiful.")
        cur.execute("SELECT date,score FROM wellness WHERE elder=? ORDER BY date DESC LIMIT 7", (elder,))
        wrows = cur.fetchall()
        cur.execute("SELECT mood,note,date FROM mood WHERE elder=? ORDER BY rowid DESC LIMIT 7", (elder,))
        mrows = cur.fetchall()
        cur.execute("SELECT game,marks,date FROM games WHERE elder=? ORDER BY rowid DESC LIMIT 10", (elder,))
        grows = cur.fetchall()
        if wrows:
            wdf = pd.DataFrame(wrows, columns=["Date", "Wellness Score"])
            st.dataframe(wdf, use_container_width=True)
            st.bar_chart(wdf.set_index("Date")["Wellness Score"])
        if mrows:
            st.subheader("😊 Mood History")
            st.dataframe(pd.DataFrame(mrows, columns=["Mood", "Note", "Date"]), use_container_width=True)
        if grows:
            st.subheader("🎮 Game History")
            st.dataframe(pd.DataFrame(grows, columns=["Game", "Marks", "Date"]), use_container_width=True)
        if wrows or mrows or grows:
            report = f"CareBridge Weekly Report for {name}\n{wrows}\n{mrows}\n{grows}"
            st.download_button("📥 Download Weekly Report", data=report, file_name=f"CareBridge_Weekly_{elder}.txt", mime="text/plain")
        st.header("🏆 Leaderboard")
        cur.execute("SELECT elder, COALESCE(SUM(marks),0) as total FROM games GROUP BY elder ORDER BY total DESC")
        rows = cur.fetchall()
        if rows:
            st.dataframe(pd.DataFrame(rows, columns=["Elder", "Total Score"]), use_container_width=True)
    with t11:
        st.header("💌 For You - From Caregiver")
        voice_box("Your caregiver sent you special music and love. Watch video here.")
        cur.execute("SELECT type,title,link,message,mood_for FROM caregiver_content WHERE elder=? ORDER BY rowid DESC", (elder,))
        rows = cur.fetchall()
        if rows:
            for typ, title, link, msg, moodfor in rows:
                st.markdown(f'<div class="music-card"><h3>💌 {typ} - For {moodfor}</h3><h3>{title}</h3><p>{msg}</p></div>', unsafe_allow_html=True)
                if link:
                    play_youtube(link, title)
                speak(msg)
        else:
            st.info("No message yet. Tell caregiver your mood!")

# CAREGIVER
else:
    st.markdown(f'<div class="welcome">Caregiver Dashboard - {name} 👀<br><span style="font-size:20px">Add Medicines - Send Music - Send Love</span></div>', unsafe_allow_html=True)
    voice_box(f"Welcome caregiver {name}. You can add medicines and send music for elder mood.")
    code_in = st.text_input("Enter Elder Pairing Code to Connect")
    if st.button("Connect Elder"):
        cur.execute("SELECT username,name FROM users WHERE pair_code=? AND role='Elder'", (code_in,))
        r = cur.fetchone()
        if r:
            cur.execute("INSERT OR IGNORE INTO links VALUES(?,?)", (username, r[0]))
            con.commit()
            st.success(f"Connected to {r[1]}!")
        else:
            st.error("Wrong Code!")
    cur.execute("SELECT elder FROM links WHERE caregiver=?", (username,))
    linked = [x[0] for x in cur.fetchall()]
    if not linked:
        st.warning("No Elder Connected Yet.")
        st.stop()
    elder_sel = st.selectbox("Select Elder to Monitor", linked)
    cur.execute("SELECT name,age,phone,emergency FROM users WHERE username=?", (elder_sel,))
    info = cur.fetchone()
    st.success(f"Monitoring: {info[0]} | Age: {info[1]} | Phone: {info[2]} | Emergency: {info[3]}")
    cur.execute("SELECT last_checkin FROM checkins WHERE elder=?", (elder_sel,))
    ck = cur.fetchone()
    if ck:
        try:
            last_dt = datetime.datetime.strptime(ck[0], "%Y-%m-%d %H:%M")
            diff = (datetime.datetime.now() - last_dt).total_seconds() / 3600
            if diff > 24:
                st.error(f"🚨 INACTIVITY ALERT! Last active: {ck[0]} - 24+ hrs ago! CALL THEM!")
            elif diff > 6:
                st.warning(f"⚠️ Last active {ck[0]} - {diff:.1f} hrs ago.")
            else:
                st.success(f"✅ Active Recently: {ck[0]}")
        except:
            st.info(f"Last: {ck[0]}")
    else:
        st.error("🚨 INACTIVITY ALERT! Elder NEVER checked in!")
    cur.execute("SELECT mood,note,date FROM mood WHERE elder=? ORDER BY rowid DESC LIMIT 1", (elder_sel,))
    latest_mood = cur.fetchone()
    if latest_mood:
        st.info(f"💬 Elder's Latest Mood: **{latest_mood[0]}** - {latest_mood[1]} - Send Music for THIS mood below!")
    c1, c2, c3, c4, c5, c6 = st.tabs(["👀 Overview", "💊 Medicines - YOU ADD", "💌 Send Music / Yoga / Affirmation", "🎮 Games - VIEW ONLY", "📞 SOS + Memories", "📊 Weekly Report"])
    with c1:
        st.header("👀 Overview")
        voice_box("Here is elder overview.")
        cur.execute("SELECT COALESCE(SUM(marks),0), COUNT(*) FROM games WHERE elder=?", (elder_sel,))
        tot, cnt = cur.fetchone()
        cur.execute("SELECT score FROM wellness WHERE elder=? ORDER BY date DESC LIMIT 1", (elder_sel,))
        ws = cur.fetchone()
        cc1, cc2, cc3 = st.columns(3)
        cc1.metric("Game Score", tot)
        cc2.metric("Games Played", cnt)
        cc3.metric("Wellness /100", ws[0] if ws else 0)
        cur.execute("SELECT mood,note,date FROM mood WHERE elder=? ORDER BY rowid DESC LIMIT 5", (elder_sel,))
        rows = cur.fetchall()
        st.subheader("Recent Mood")
        if rows:
            st.dataframe(pd.DataFrame(rows, columns=["Mood", "Note", "Date"]), use_container_width=True)
        cur.execute("SELECT bp,sugar,weight,date FROM health WHERE elder=? ORDER BY rowid DESC LIMIT 5", (elder_sel,))
        rows = cur.fetchall()
        st.subheader("Recent Health")
        if rows:
            st.dataframe(pd.DataFrame(rows, columns=["BP", "Sugar", "Weight", "Date"]), use_container_width=True)
    with c2:
        st.header("💊 Add Medicine For Elder")
        voice_box("Only you can add medicines. Elder only sees them.")
        mn = st.text_input("Medicine Name")
        mt = st.text_input("Time - e.g. 8 AM")
        md = st.selectbox("Days", ["Daily", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])
        if st.button("➕ Add Medicine For Elder", use_container_width=True):
            if mn.strip() == "":
                st.error("Type Medicine Name!")
            else:
                cur.execute("INSERT INTO medicines VALUES(?,?,?,?)", (elder_sel, mn, mt, md))
                con.commit()
                st.success("Added! Elder can see it now!")
                st.rerun()
        cur.execute("SELECT name,time,days FROM medicines WHERE elder=?", (elder_sel,))
        rows = cur.fetchall()
        for i, (mname, mtime, mdays) in enumerate(rows):
            col1, col2 = st.columns([4, 1])
            col1.write(f"💊 **{mname}** - ⏰ {mtime} - 📅 {mdays}")
            if col2.button("🗑️ Delete", key=f"delmed{i}"):
                cur.execute("DELETE FROM medicines WHERE elder=? AND name=? AND time=?", (elder_sel, mname, mtime))
                con.commit()
                st.rerun()
    with c3:
        st.header("💌 Send Music / Meditation / Yoga / Affirmation")
        voice_box("Elder told their mood. Now send music for that mood. Video will play inside elder app.")
        send_type = st.selectbox("What Are You Sending?", ["🎵 Music", "🧘 Meditation", "🧘 Yoga Poster", "✨ Affirmation", "💖 Love Message"])
        mood_for = st.selectbox("For Which Mood?", ["😊 Happy", "😔 Sad / Lonely", "😴 Tired / Sleep", "😡 Angry / Stress", "😐 Okay", "🧘 Meditation Time", "🌅 Morning Energy"])
        send_title = st.text_input("Title")
        send_link = st.text_input("YouTube Link - Paste Full YouTube Link")
        send_msg = st.text_area("Your Loving Message")
        if st.button("💌 SEND TO ELDER NOW!", use_container_width=True):
            if send_title.strip() == "":
                st.error("Type a Title!")
            else:
                cur.execute("INSERT INTO caregiver_content VALUES(?,?,?,?,?,?,?)", (elder_sel, send_type, send_title, send_link, send_msg, today, mood_for))
                con.commit()
                st.success(f"Sent {send_type} to Elder!")
                st.balloons()
        st.write("Preview - How Elder Will See It:")
        if send_link:
            play_youtube(send_link, "Preview")
        qq1, qq2, qq3 = st.columns(3)
        if qq1.button("😊 Send Happy Song"):
            cur.execute("INSERT INTO caregiver_content VALUES(?,?,?,?,?,?,?)", (elder_sel, "🎵 Music", "Happy Morning Song", "https://www.youtube.com/watch?v=5qap5aO4i9A", "You are happy today! Dance a little! Love you!", today, "😊 Happy"))
            con.commit()
            st.success("Happy Song Sent!")
        if qq2.button("😔 Send Calm Meditation"):
            cur.execute("INSERT INTO caregiver_content VALUES(?,?,?,?,?,?,?)", (elder_sel, "🧘 Meditation", "Calm Meditation - You Are Not Alone", "https://www.youtube.com/watch?v=1ZYbU82GVz4", "Close eyes, breathe slowly. I am always with you.", today, "😔 Sad / Lonely"))
            con.commit()
            st.success("Calm Meditation Sent!")
        if qq3.button("✨ Send Affirmation"):
            cur.execute("INSERT INTO caregiver_content VALUES(?,?,?,?,?,?,?)", (elder_sel, "✨ Affirmation", "You Are Loved", "", "You are loved. You are strong. You are my world.", today, "💖 Love"))
            con.commit()
            st.success("Affirmation Sent!")
        cur.execute("SELECT type,title,message,mood_for,date FROM caregiver_content WHERE elder=? ORDER BY rowid DESC LIMIT 10", (elder_sel,))
        rows = cur.fetchall()
        if rows:
            st.dataframe(pd.DataFrame(rows, columns=["Type", "Title", "Message", "For Mood", "Date"]), use_container_width=True)
    with c4:
        st.header("🎮 Elder Game Scores - VIEW ONLY")
        cur.execute("SELECT game,marks,date FROM games WHERE elder=? ORDER BY rowid DESC", (elder_sel,))
        rows = cur.fetchall()
        if rows:
            df = pd.DataFrame(rows, columns=["Game", "Marks", "Date"])
            st.dataframe(df, use_container_width=True)
            st.bar_chart(df.set_index("Game")["Marks"])
        else:
            st.info("Elder Has Not Played Yet.")
    with c5:
        st.header("📞 SOS + Memories")
        cur.execute("SELECT msg,date FROM sos WHERE elder=? ORDER BY rowid DESC", (elder_sel,))
        rows = cur.fetchall()
        if rows:
            for r in rows:
                st.error(f"🚨 SOS: {r[0]} on {r[1]}")
        else:
            st.success("No SOS. Elder is Safe ✅")
        cur.execute("SELECT title,desc,photo,date FROM photos WHERE elder=? ORDER BY rowid DESC LIMIT 5", (elder_sel,))
        prows = cur.fetchall()
        for title, desc, blob, date in prows:
            st.markdown(f"**{title}** - {date}")
            try:
                st.image(io.BytesIO(blob), width=300)
            except:
                pass
            st.write(desc)
    with c6:
        st.header("📊 Elder Weekly Report")
        cur.execute("SELECT date,score FROM wellness WHERE elder=? ORDER BY date DESC LIMIT 7", (elder_sel,))
        wrows = cur.fetchall()
        if wrows:
            wdf = pd.DataFrame(wrows, columns=["Date", "Wellness Score"])
            st.dataframe(wdf, use_container_width=True)
            st.bar_chart(wdf.set_index("Date")["Wellness Score"])
            st.download_button("📥 Download Elder Weekly Report", data=f"CareBridge Report for {elder_sel}\n{wdf.to_string()}", file_name=f"CareBridge_Weekly_{elder_sel}.txt", mime="text/plain")
        else:
            st.info("No Wellness Data Yet.")
