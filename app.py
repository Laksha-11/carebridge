# CareBridge - FINAL - ENGLISH ONLY - YOUTUBE SEARCH IDEA
# Elder taps button -> Opens YouTube Search -> Elder selects ANY video!
import streamlit as st
import sqlite3, random, datetime, pandas as pd, io, re
import streamlit.components.v1 as components

st.set_page_config(page_title="CareBridge", page_icon="💖", layout="wide")
st.markdown("""
<style>
.stApp {background: linear-gradient(180deg,#FFF7ED,#FFE4E6,#DBEAFE);}
.welcome {background:linear-gradient(90deg,#F43F5E,#F97316,#FACC15);color:white;padding:20px;border-radius:20px;text-align:center;font-size:32px;font-weight:800;}
.med-card {background:white;padding:15px;border-radius:15px;margin-bottom:10px;border-left:6px solid #F43F5E;}
.music-card {background:white;padding:15px;border-radius:15px;margin-bottom:10px;border-left:6px solid #7C3AED;}
</style>
""", unsafe_allow_html=True)

con = sqlite3.connect("carebridge_v4.db", check_same_thread=False)
cur = con.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY,password TEXT,name TEXT,role TEXT,age INTEGER,phone TEXT,emergency TEXT,pair_code TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS medicines(elder TEXT,name TEXT,time TEXT,days TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS games(elder TEXT,game TEXT,marks INTEGER,level TEXT,date TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS health(elder TEXT,bp TEXT,sugar TEXT,weight TEXT,date TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS mood(elder TEXT,mood TEXT,note TEXT,date TEXT)")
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

# VOICE - ENGLISH ONLY
if "speak_n" not in st.session_state:
    st.session_state.speak_n = 0
if "ai_music" not in st.session_state:
    st.session_state.ai_music = None

def speak(text, label="TAP TO LISTEN"):
    st.session_state.speak_n += 1
    uid = f"s{st.session_state.speak_n}_{random.randint(1, 99999)}"
    safe = text.replace("'", "").replace('"', "").replace("\n", " ")[:300]
    html = f"""
    <div>
    <button id="{uid}" onclick="
      window.speechSynthesis.cancel();
      var u = new SpeechSynthesisUtterance('{safe}');
      u.lang = 'en-US';
      u.rate = 0.85;
      u.volume = 1;
      window.speechSynthesis.speak(u);
      document.getElementById('{uid}').innerText='Speaking... Tap Again';
    " style="background:linear-gradient(90deg,#7C3AED,#EC4899);color:white;border:none;padding:15px;width:100%;border-radius:18px;font-size:18px;font-weight:700;cursor:pointer;">{label} 🔊</button>
    <p style="text-align:center;font-size:13px;color:#555;">Tap button - Speaks in English - Volume UP 🔊</p>
    </div>
    """
    components.html(html, height=90)

def voice_box(t):
    st.info(f"🔊 {t}")
    speak(t)

# YOUTUBE - SEARCH LINKS OPEN DIRECTLY IN YOUTUBE - ELDER SELECTS ANY VIDEO!
def play_youtube(link, title=""):
    if not link:
        return
    if "results?search_query=" in link:
        st.markdown(f"**🎥 {title}**")
        st.link_button(f"▶️ TAP HERE - Open {title} In YouTube - Select Any Video!", link, use_container_width=True)
        return
    m = re.search(r'(?:v=|youtu\\.be/|shorts/|embed/)([A-Za-z0-9_-]{{11}})', link or "")
    if m:
        vid = m.group(1)
        st.markdown(f"**🎥 {title}**")
        iframe = f'<iframe width="100%" height="315" src="https://www.youtube-nocookie.com/embed/{vid}?rel=0" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>'
        components.html(iframe, height=320)
        st.link_button(f"▶️ If Not Playing, TAP HERE To Open In YouTube - {title}", f"https://www.youtube.com/watch?v={vid}", use_container_width=True)
    else:
        st.link_button(f"▶️ TAP HERE - Open {title} In YouTube", link, use_container_width=True)

# SEARCH MUSIC - NO FIXED SONGS - TAP -> YOUTUBE SEARCH -> ELDER SELECTS!
SEARCH_MUSIC = {
    "😊 Happy Songs": "happy songs kannada telugu hindi old songs",
    "😔 Sad / Calm Songs": "calm soothing songs hindi kannada",
    "😴 Sleep Songs": "deep sleep music relaxing",
    "🧘 Meditation Music": "meditation music om chanting",
    "🙏 Devotional - Bhajan": "kannada devotional bhajan suprabhata",
    "🙏 Happy Devotional": "happy devotional songs kannada",
    "🎵 Old Hindi Songs": "old hindi songs kishore kumar lata mangeshkar",
    "🎵 Kannada Songs": "kannada old songs hits",
}
# For AI Friend - maps mood to search query
AI_SEARCH = {
    "Happy - SONGS": "happy songs",
    "Sad - CALM SONGS": "calm soothing songs",
    "Sleep - SLEEP": "deep sleep music",
    "Meditation - MUSIC": "meditation music om chanting",
}
YOGA = [
    ("Chair Yoga - Sit & Stretch", "Sit on chair. Raise hands up. Breathe in. Breathe out. Do 5 times.", "https://images.unsplash.com/photo-1544367567-0f2fcb009e0b?w=600"),
    ("Namaste - Prayer Pose", "Join hands. Close eyes. Breathe slowly. Feel peace. 1 minute.", "https://images.unsplash.com/photo-1593811167562-9cef47bfc4d7?w=600"),
    ("Tree Pose - Stand Strong", "Stand near chair. One foot on other leg. Hands up. Hold 10 sec.", "https://images.unsplash.com/photo-1573599852326-2d4da0bbe613?w=600"),
    ("Deep Breathing - Relax", "Sit. Breathe IN 4 counts. Hold. Breathe OUT 4 counts. Repeat 5 times.", "https://images.unsplash.com/photo-1506126613408-eca07ce68773?w=600"),
    ("Lion Pose - Face Yoga", "Open mouth wide. Tongue out. Say Haaaa! Laugh! Very fun!", "https://images.unsplash.com/photo-1599447421416-3414500d18a5?w=600"),
    ("Walking Yoga - Slow Walk", "Walk slowly in garden. Look at trees. Breathe fresh air. Smile!", "https://images.unsplash.com/photo-1476480862126-209bfaa8edc8?w=600"),
]
AFF = ["I am loved. I am strong. I am happy.", "Today is a beautiful day. I am blessed.", "My family loves me. I am never alone.", "I am healthy. I am peaceful. I am joyful."]
GAMES = ["1. Memory Match", "2. Snake Game", "3. Tic-Tac-Toe", "4. Word Scramble", "5. Sudoku", "6. Sequence Memory", "7. Spot Difference", "8. Quiz", "9. Missing Number", "10. Number Matching", "11. Word Matching", "12. Maths"]

if "user" not in st.session_state:
    st.session_state.user = None
if st.session_state.user is None:
    st.markdown('<div class="welcome">💖 CareBridge<br><span style="font-size:18px">Listen - See - Play</span></div>', unsafe_allow_html=True)
    voice_box("Welcome to CareBridge. Your elderly companion. Tap listen button to hear my voice.")
    tL, tR = st.tabs(["Login", "Create Account"])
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
                code = str(random.randint(100000, 999999))
                try:
                    cur.execute("INSERT INTO users VALUES(?,?,?,?,?,?,?,?)", (un, pw, name, role, age, phone, emer, code))
                    con.commit()
                    st.success(f"Account Created! Your 6-Digit Pairing Code: {code}")
                    st.markdown(f"# 🔑 YOUR CODE: {code}")
                    st.info("Elder: Give this code to Caregiver. Caregiver: Type this code to connect!")
                except:
                    st.error("Username Already Taken!")
    st.stop()

user = st.session_state.user
username, password, name, role, age, phone, emer, mycode = user
st.sidebar.title(f"Hi, {name}")
st.sidebar.write(f"Role: {role}")
if role == "Elder":
    st.sidebar.markdown("### 🔑 YOUR PAIRING CODE")
    st.sidebar.markdown(f"# **{mycode}**")
    st.sidebar.info("Give this 6-digit code to your Caregiver!")
if st.sidebar.button("Logout"):
    st.session_state.user = None
    st.rerun()

if role == "Elder":
    elder = username
    do_checkin(elder)
    st.markdown(f'<div class="welcome">Welcome {name} ❤️</div>', unsafe_allow_html=True)
    voice_box("Welcome. Today is a beautiful day.")
    cur.execute("SELECT name,time,days FROM medicines WHERE elder=?", (elder,))
    med_rows = cur.fetchall()
    if med_rows:
        st.markdown("### 💊 Your Medicines Today - From Caregiver")
        for mn, mt, md in med_rows:
            st.markdown(f'<div class="med-card"><h3>💊 {mn}</h3><p>⏰ {mt} | 📅 {md}</p></div>', unsafe_allow_html=True)
    cur.execute("SELECT score FROM wellness WHERE elder=? AND date=?", (elder, today))
    wr = cur.fetchone()
    wscore = wr[0] if wr else 0
    st.markdown(f"### 💖 Wellness Score: **{wscore} / 100**")
    st.progress(wscore / 100)
    cur.execute("SELECT type,title,link,message,mood_for FROM caregiver_content WHERE elder=? ORDER BY rowid DESC LIMIT 3", (elder,))
    sent = cur.fetchall()
    if sent:
        st.markdown("### 💌 Caregiver Sent You Love!")
        for typ, title, link, msg, moodfor in sent:
            st.markdown(f'<div class="music-card"><h3>💌 {typ} - {title}</h3><p>{msg}</p></div>', unsafe_allow_html=True)
            if link:
                play_youtube(link, title)
            speak(msg)
    t1, t2, t3, t4, t5, t6, t7, t8, t9, t10, t11 = st.tabs(["💊 Medicines", "🎵 Music & Yoga", "💖 Wellness", "🤖 AI Friend", "🎮 Games", "❤️ Health Report", "😊 Mood Check", "📸 Memory", "📞 SOS", "📊 Report", "💌 For You"])
    with t1:
        st.header("💊 My Medicines - Caregiver Added")
        voice_box("Your caregiver added these medicines. You only need to take them on time.")
        if med_rows:
            for mn, mt, md in med_rows:
                st.markdown(f'<div class="med-card"><h3>💊 {mn}</h3><p>⏰ {mt} | 📅 {md}</p></div>', unsafe_allow_html=True)
                speak(f"Medicine {mn}. Take at {mt}.")
            if st.button("✅ I Took My Medicine Today", use_container_width=True):
                st.balloons()
                st.success("Great! Well Done!")
        else:
            st.warning("No Medicines Yet. Ask Caregiver to Add!")
    with t2:
        st.header("🎵 Music, Meditation & Yoga")
        voice_box("Welcome to Music and Yoga. Tap button. YouTube will open. You can select any video you like.")
        aff = random.choice(AFF)
        st.markdown(f'<div class="welcome" style="font-size:22px;">✨ {aff}</div>', unsafe_allow_html=True)
        st.markdown(f"### 🔊 {aff}")
        speak(aff, label="🔊 TAP TO HEAR AFFIRMATION")
        if st.button("🔄 New Affirmation"):
            st.rerun()
        st.markdown("---")
        st.subheader("1. What Do You Want To Listen? TAP Button - Opens YouTube Search!")
        speak("What do you want to listen? Tap button. YouTube will open. You can select any video you like.")
        for label, query in SEARCH_MUSIC.items():
            st.markdown(f"### {label}")
            search_url = "https://www.youtube.com/results?search_query=" + query.replace(" ", "+")
            st.link_button(f"▶️ TAP HERE - Open {label} In YouTube - Select Any Video!", search_url, use_container_width=True)
            st.markdown("---")
        st.markdown("---")
        st.subheader("2. 🧘 Yoga Posters - SEE & FOLLOW!")
        speak("Look at yoga posters. Follow picture. Do slowly.")
        for ytitle, ydesc, yimg in YOGA:
            st.markdown(f"### {ytitle}")
            st.image(yimg, width=400)
            st.write(f"👉 {ydesc}")
            speak(ydesc)
            st.markdown("---")
    with t3:
        st.header("💖 Wellness / 100")
        voice_box("Let's check your wellness today.")
        med_done = st.checkbox("✅ I Took Medicine (25)")
        water = st.slider("💧 Glasses of Water?", 0, 8, 0)
        mood_sel = st.selectbox("😊 Feeling?", ["😊 Happy (25)", "😐 Okay (15)", "😔 Sad (5)", "😴 Tired (10)"])
        activity = st.selectbox("🚶 Walk?", ["Yes - 30 mins (25)", "Yes - Light Walk (15)", "No Walk (0)"])
        mp = {"😊 Happy (25)": 25, "😐 Okay (15)": 15, "😔 Sad (5)": 5, "😴 Tired (10)": 10}[mood_sel]
        ap = {"Yes - 30 mins (25)": 25, "Yes - Light Walk (15)": 15, "No Walk (0)": 0}[activity]
        total = (25 if med_done else 0) + int((water / 8) * 25) + mp + ap
        st.markdown(f"### Score: **{total} / 100**")
        st.progress(total / 100)
        speak(f"Your wellness score is {total} out of 100.")
        if st.button("💾 Save Wellness"):
            cur.execute("INSERT INTO wellness VALUES(?,?,?,?,?,?,?)", (elder, today, 25 if med_done else 0, water, mp, ap, total))
            cur.execute("INSERT INTO mood VALUES(?,?,?,?)", (elder, mood_sel, "Wellness Check", today))
            con.commit()
            st.success(f"Saved! {total}/100")
            st.balloons()
        cur.execute("SELECT date,score FROM wellness WHERE elder=? ORDER BY date DESC LIMIT 7", (elder,))
        rows = cur.fetchall()
        if rows:
            df = pd.DataFrame(rows, columns=["Date", "Score"])
            st.dataframe(df, use_container_width=True)
            st.bar_chart(df.set_index("Date")["Score"])
    with t4:
        st.header("🤖 AI Friend - Chat, Joke, Music!")
        voice_box("I am your AI friend. Tell me how you feel. Ask me for a joke or music.")
        cur.execute("SELECT role,msg FROM chat WHERE elder=? ORDER BY rowid ASC LIMIT 20", (elder,))
        hist = cur.fetchall()
        for r, msg in hist:
            if r == "user":
                st.markdown(f"**🧑 You:** {msg}")
            else:
                st.markdown(f"**🤖 AI Friend:** {msg}")
                speak(msg)
        if st.session_state.ai_music:
            st.markdown(f"### 🎵 AI Suggests: **{st.session_state.ai_music}**")
            qtext = AI_SEARCH.get(st.session_state.ai_music, "happy songs")
            search_url = "https://www.youtube.com/results?search_query=" + qtext.replace(" ", "+")
            st.link_button(f"▶️ TAP HERE - Open {st.session_state.ai_music} In YouTube - Select Any Video!", search_url, use_container_width=True)
        user_msg = st.text_input("Type Here - I am sad, I want music / Tell me a joke / I want yoga", key="ai_in")
        if st.button("Send to AI Friend"):
            if user_msg.strip() == "":
                st.warning("Type something!")
            else:
                cur.execute("INSERT INTO chat VALUES(?,?,?,?)", (elder, "user", user_msg, today))
                con.commit()
                low = user_msg.lower()
                if any(w in low for w in ["joke", "funny", "laugh"]):
                    reply = "Why did the banana go to the doctor? Because it wasn't peeling well! Ha ha ha! Want another joke?"
                    st.session_state.ai_music = None
                elif any(w in low for w in ["lonely", "sad", "alone"]):
                    reply = "I am here for you. You are not alone. Tap the button below - YouTube will open with Calm Songs. Select any song you like!"
                    st.session_state.ai_music = "Sad - CALM SONGS"
                elif any(w in low for w in ["music", "song"]):
                    reply = "Yes! Tap button below - YouTube will open with Happy Songs. Select any song you like!"
                    st.session_state.ai_music = "Happy - SONGS"
                elif any(w in low for w in ["happy"]):
                    reply = "Wonderful! You are happy! Tap button below - YouTube will open with Happy Songs. Select any!"
                    st.session_state.ai_music = "Happy - SONGS"
                elif any(w in low for w in ["meditation", "devotional", "bhajan"]):
                    reply = "Tap button below - YouTube will open with Meditation / Devotional. Select any video you like!"
                    st.session_state.ai_music = "Meditation - MUSIC"
                elif any(w in low for w in ["yoga", "walk", "exercise"]):
                    reply = "Great! Go to Music and Yoga tab. See Chair Yoga poster. Sit, raise hands up, breathe in and out 5 times."
                    st.session_state.ai_music = None
                elif any(w in low for w in ["hello", "hi", "namaste"]):
                    reply = f"Hello {name}! So happy to see you! How are you? Tell me - do you want music, a joke, or yoga?"
                    st.session_state.ai_music = None
                else:
                    reply = f"Thank you for sharing, {name}. You are strong. Do you want Happy Music, Calm Music, or a Joke? Tell me!"
                    st.session_state.ai_music = None
                cur.execute("INSERT INTO chat VALUES(?,?,?,?)", (elder, "ai", reply, today))
                con.commit()
                st.rerun()
        q1, q2, q3 = st.columns(3)
        if q1.button("😂 Tell Me A Joke"):
            cur.execute("INSERT INTO chat VALUES(?,?,?,?)", (elder, "user", "Tell me a joke", today))
            cur.execute("INSERT INTO chat VALUES(?,?,?,?)", (elder, "ai", "Why did the chicken cross the road? To get to the other side! Ha ha! Want another?", today))
            con.commit()
            st.rerun()
        if q2.button("💬 I Feel Lonely"):
            cur.execute("INSERT INTO chat VALUES(?,?,?,?)", (elder, "user", "I feel lonely", today))
            cur.execute("INSERT INTO chat VALUES(?,?,?,?)", (elder, "ai", "I am here. You are never alone. Tap button below - YouTube will open with Calm Songs.", today))
            con.commit()
            st.session_state.ai_music = "Sad - CALM SONGS"
            st.rerun()
        if q3.button("🎵 I Want Music"):
            cur.execute("INSERT INTO chat VALUES(?,?,?,?)", (elder, "user", "I want music", today))
            cur.execute("INSERT INTO chat VALUES(?,?,?,?)", (elder, "ai", "Tap button below - YouTube will open with Happy Songs. Select any!", today))
            con.commit()
            st.session_state.ai_music = "Happy - SONGS"
            st.rerun()
    with t5:
        st.header("🎮 Brain Games")
        voice_box("Choose a game. Play and win stars.")
        cur.execute("SELECT COALESCE(SUM(marks),0), COUNT(*) FROM games WHERE elder=?", (elder,))
        tot, cnt = cur.fetchone()
        c1, c2, c3 = st.columns(3)
        c1.metric("⭐ Total Score", tot)
        c2.metric("🎮 Games Played", cnt)
        c3.metric("🏆 Stars", cnt)
        game = st.selectbox("Choose Game", GAMES)
        if game.startswith("1."):
            st.subheader("1. Memory Match")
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
            if "ttt" not in st.session_state or st.button("New Game"):
                st.session_state.ttt = [""] * 9
            for i in range(9):
                if st.columns(3)[i % 3].button(st.session_state.ttt[i] or " ", key=f"ttt{i}"):
                    if st.session_state.ttt[i] == "":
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
            st.subheader("7. Spot Difference")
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
            st.write("SUN is to DAY, MOON is to ?")
            a = st.selectbox("Choose", ["Select", "NIGHT", "MORNING"], key="wm")
            if st.button("Check Word Match"):
                if a == "NIGHT":
                    st.success("Correct! +100")
                    save_game(elder, "Word Matching", 100)
                else:
                    st.error("Try Again!")
        if game.startswith("12."):
            st.subheader("12. Maths")
            if "math_x" not in st.session_state or st.button("New Math"):
                st.session_state.math_x = random.randint(10, 30)
                st.session_state.math_y = random.randint(5, 15)
            st.write(f"{st.session_state.math_x} + {st.session_state.math_y} = ?")
            a = st.number_input("Answer", 0, 100, 0, key="mathans")
            if st.button("Check Maths"):
                if a == st.session_state.math_x + st.session_state.math_y:
                    st.success("Math Genius! +100")
                    save_game(elder, "Maths", 100)
                    del st.session_state.math_x
                else:
                    st.error("Try Again!")
        cur.execute("SELECT game,marks,date FROM games WHERE elder=? ORDER BY rowid DESC LIMIT 10", (elder,))
        rows = cur.fetchall()
        if rows:
            st.dataframe(pd.DataFrame(rows, columns=["Game", "Marks", "Date"]), use_container_width=True)
    with t6:
        st.header("❤️ My Health Report - I Add My Own")
        voice_box("Add your BP, Sugar and Weight. Your caregiver will see it in Weekly Report.")
        bp = st.text_input("BP - e.g. 120/80")
        sg = st.text_input("Sugar")
        wt = st.text_input("Weight")
        if st.button("Save My Health Report"):
            cur.execute("INSERT INTO health VALUES(?,?,?,?,?)", (elder, bp, sg, wt, today))
            con.commit()
            st.success("Health Report Saved! Caregiver can see it!")
        cur.execute("SELECT bp,sugar,weight,date FROM health WHERE elder=? ORDER BY rowid DESC LIMIT 10", (elder,))
        rows = cur.fetchall()
        if rows:
            st.markdown("### 📋 My Health History")
            st.dataframe(pd.DataFrame(rows, columns=["BP", "Sugar", "Weight", "Date"]), use_container_width=True)
        else:
            st.info("No Health Report Yet. Add Above!")
    with t7:
        st.header("😊 Mood Check - How Are You Feeling?")
        voice_box("Tell me your mood. Your caregiver will send music for your mood.")
        mood = st.selectbox("My Mood Now", ["😊 Happy", "😐 Okay", "😔 Sad", "😡 Angry", "😴 Tired"])
        note = st.text_input("Note - What Happened?")
        if st.button("Save Mood Check"):
            cur.execute("INSERT INTO mood VALUES(?,?,?,?)", (elder, mood, note, today))
            con.commit()
            st.success("Mood Saved! Caregiver will send music for this mood!")
            st.balloons()
        cur.execute("SELECT mood,note,date FROM mood WHERE elder=? ORDER BY rowid DESC LIMIT 10", (elder,))
        rows = cur.fetchall()
        if rows:
            st.markdown("### 😊 My Mood History")
            st.dataframe(pd.DataFrame(rows, columns=["Mood", "Note", "Date"]), use_container_width=True)
    with t8:
        st.header("📸 Memory Lane")
        voice_box("Upload family photos. See your memories.")
        up = st.file_uploader("📷 Upload Photo", type=["jpg", "png", "jpeg"])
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
    with t9:
        st.header("📞 SOS - Emergency Alert")
        voice_box("If you need help, press SOS. Caregiver will see it immediately.")
        st.error("Need help? Press below!")
        if st.button("🚨 SEND SOS - I NEED HELP!", use_container_width=True):
            cur.execute("INSERT INTO sos VALUES(?,?,?)", (elder, "NEED HELP!", today))
            con.commit()
            st.success("SOS Sent! Help is Coming! Caregiver Alerted!")
            st.balloons()
    with t10:
        st.header("📊 My Weekly Report")
        voice_box("Here is your weekly report.")
        cur.execute("SELECT date,score FROM wellness WHERE elder=? ORDER BY date DESC LIMIT 7", (elder,))
        wrows = cur.fetchall()
        cur.execute("SELECT mood,note,date FROM mood WHERE elder=? ORDER BY rowid DESC LIMIT 7", (elder,))
        mrows = cur.fetchall()
        cur.execute("SELECT game,marks,date FROM games WHERE elder=? ORDER BY rowid DESC LIMIT 10", (elder,))
        grows = cur.fetchall()
        cur.execute("SELECT bp,sugar,weight,date FROM health WHERE elder=? ORDER BY rowid DESC LIMIT 5", (elder,))
        hrows = cur.fetchall()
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
        if hrows:
            st.subheader("❤️ Health History")
            st.dataframe(pd.DataFrame(hrows, columns=["BP", "Sugar", "Weight", "Date"]), use_container_width=True)
        if wrows or mrows or grows:
            report = f"CareBridge Report for {name}\n{wrows}\n{mrows}\n{grows}\n{hrows}"
            st.download_button("📥 Download My Weekly Report", data=report, file_name=f"CareBridge_{elder}.txt", mime="text/plain")
        st.header("🏆 Leaderboard")
        cur.execute("SELECT elder, COALESCE(SUM(marks),0) as total FROM games GROUP BY elder ORDER BY total DESC")
        rows = cur.fetchall()
        if rows:
            st.dataframe(pd.DataFrame(rows, columns=["Elder", "Total Score"]), use_container_width=True)
    with t11:
        st.header("💌 For You - From Caregiver")
        voice_box("Your caregiver sent you special music and love.")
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
else:
    st.markdown(f'<div class="welcome">Caregiver - {name} 👀</div>', unsafe_allow_html=True)
    voice_box("Welcome caregiver. You can add medicines and send music. You can view elder weekly report.")
    st.markdown("### 🔑 Connect Elder - Type 6-Digit Code")
    code_in = st.text_input("Enter Elder 6-Digit Pairing Code - e.g. 123456")
    code_in = code_in.strip()
    if st.button("Connect Elder"):
        if code_in == "":
            st.error("Type Code First!")
        else:
            cur.execute("SELECT username,name FROM users WHERE pair_code=? AND role='Elder'", (code_in,))
            r = cur.fetchone()
            if r:
                cur.execute("INSERT OR IGNORE INTO links VALUES(?,?)", (username, r[0]))
                con.commit()
                st.success(f"✅ Connected to {r[1]}! Now you can see Elder below!")
                st.balloons()
            else:
                st.error(f"Wrong Code {code_in}! Ask Elder to check Sidebar - Pairing Code is 6 digits!")
                cur.execute("SELECT name,pair_code FROM users WHERE role='Elder'")
                all_e = cur.fetchall()
                st.write("Elder Codes in App (for testing):")
                for nm, cd in all_e:
                    st.write(f"{nm} - Code: {cd}")
    cur.execute("SELECT elder FROM links WHERE caregiver=?", (username,))
    linked = [x[0] for x in cur.fetchall()]
    if not linked:
        st.warning("No Elder Connected Yet. Type Code Above!")
        st.stop()
    elder_sel = st.selectbox("Select Elder", linked)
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
                st.error(f"🚨 INACTIVITY ALERT! Last active: {ck[0]} - CALL THEM!")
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
        st.info(f"💬 Elder Latest Mood: {latest_mood[0]} - {latest_mood[1]} - Send Music for this mood!")
    c1, c2, c3, c4, c5, c6 = st.tabs(["👀 Overview", "💊 Medicines - YOU ADD", "💌 Send Music", "🎮 Games - VIEW ONLY", "📞 SOS + Memories", "📊 Weekly Report - ELDER"])
    with c1:
        st.header("👀 Overview")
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
        if rows:
            st.subheader("Recent Mood")
            st.dataframe(pd.DataFrame(rows, columns=["Mood", "Note", "Date"]), use_container_width=True)
        cur.execute("SELECT bp,sugar,weight,date FROM health WHERE elder=? ORDER BY rowid DESC LIMIT 5", (elder_sel,))
        rows = cur.fetchall()
        if rows:
            st.subheader("Recent Health - Elder Added")
            st.dataframe(pd.DataFrame(rows, columns=["BP", "Sugar", "Weight", "Date"]), use_container_width=True)
    with c2:
        st.header("💊 Add Medicine For Elder - Shows On Elder Dashboard")
        mn = st.text_input("Medicine Name")
        mt = st.text_input("Time - e.g. 8 AM")
        md = st.selectbox("Days", ["Daily", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])
        if st.button("➕ Add Medicine", use_container_width=True):
            if mn.strip() == "":
                st.error("Type Medicine Name!")
            else:
                cur.execute("INSERT INTO medicines VALUES(?,?,?,?)", (elder_sel, mn, mt, md))
                con.commit()
                st.success("Added! Elder can see it on Dashboard now!")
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
        st.header("💌 Send Music / Meditation / Affirmation")
        send_type = st.selectbox("What?", ["🎵 Music", "🧘 Meditation", "✨ Affirmation", "💖 Love Message"])
        mood_for = st.selectbox("For Mood?", ["😊 Happy", "😔 Sad / Lonely", "😴 Tired / Sleep", "😡 Angry", "😐 Okay"])
        send_title = st.text_input("Title")
        send_link = st.text_input("YouTube Link - Or Leave Empty, We Use Search!")
        send_msg = st.text_area("Your Message")
        if st.button("💌 SEND TO ELDER NOW!", use_container_width=True):
            if send_title.strip() == "":
                st.error("Type a Title!")
            else:
                if send_link.strip() == "":
                    send_link = "https://www.youtube.com/results?search_query=happy+songs"
                cur.execute("INSERT INTO caregiver_content VALUES(?,?,?,?,?,?,?)", (elder_sel, send_type, send_title, send_link, send_msg, today, mood_for))
                con.commit()
                st.success("Sent! Elder will see it!")
                st.balloons()
        if send_link:
            play_youtube(send_link, "Preview")
        qq1, qq2, qq3 = st.columns(3)
        if qq1.button("😊 Send Happy Songs - YouTube Search"):
            cur.execute("INSERT INTO caregiver_content VALUES(?,?,?,?,?,?,?)", (elder_sel, "🎵 Music", "Happy Songs - Tap To Open YouTube", "https://www.youtube.com/results?search_query=happy+songs", "Tap button - YouTube will open with Happy Songs. Select any song you like! Love you!", today, "😊 Happy"))
            con.commit()
            st.success("Happy Songs Search Sent!")
        if qq2.button("😔 Send Calm Meditation - YouTube Search"):
            cur.execute("INSERT INTO caregiver_content VALUES(?,?,?,?,?,?,?)", (elder_sel, "🧘 Meditation", "Calm Meditation - Tap To Open YouTube", "https://www.youtube.com/results?search_query=calm+meditation+music", "Tap button - YouTube will open with Meditation. Select any video!", today, "😔 Sad"))
            con.commit()
            st.success("Calm Search Sent!")
        if qq3.button("✨ Send Affirmation"):
            cur.execute("INSERT INTO caregiver_content VALUES(?,?,?,?,?,?,?)", (elder_sel, "✨ Affirmation", "You Are Loved", "", "You are loved. You are strong.", today, "💖 Love"))
            con.commit()
            st.success("Affirmation Sent!")
    with c4:
        st.header("🎮 Elder Games - VIEW ONLY")
        cur.execute("SELECT game,marks,date FROM games WHERE elder=? ORDER BY rowid DESC", (elder_sel,))
        rows = cur.fetchall()
        if rows:
            df = pd.DataFrame(rows, columns=["Game", "Marks", "Date"])
            st.dataframe(df, use_container_width=True)
            st.bar_chart(df.set_index("Game")["Marks"])
        else:
            st.info("Elder Has Not Played Yet.")
    with c5:
        st.header("📞 SOS + Memories - Emergency Alerts")
        cur.execute("SELECT msg,date FROM sos WHERE elder=? ORDER BY rowid DESC", (elder_sel,))
        rows = cur.fetchall()
        if rows:
            for r in rows:
                st.error(f"🚨 SOS ALERT: {r[0]} on {r[1]} - CALL ELDER NOW!")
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
        st.header("📊 Weekly Report - ELDER - Caregiver View")
        voice_box("Here is elder weekly report.")
        cur.execute("SELECT date,score FROM wellness WHERE elder=? ORDER BY date DESC LIMIT 7", (elder_sel,))
        wrows = cur.fetchall()
        cur.execute("SELECT mood,note,date FROM mood WHERE elder=? ORDER BY rowid DESC LIMIT 7", (elder_sel,))
        mrows = cur.fetchall()
        cur.execute("SELECT game,marks,date FROM games WHERE elder=? ORDER BY rowid DESC LIMIT 10", (elder_sel,))
        grows = cur.fetchall()
        cur.execute("SELECT bp,sugar,weight,date FROM health WHERE elder=? ORDER BY rowid DESC LIMIT 7", (elder_sel,))
        hrows = cur.fetchall()
        if wrows:
            wdf = pd.DataFrame(wrows, columns=["Date", "Wellness Score"])
            st.subheader("💖 Wellness")
            st.dataframe(wdf, use_container_width=True)
            st.bar_chart(wdf.set_index("Date")["Wellness Score"])
        if mrows:
            st.subheader("😊 Mood - Elder Mood Check")
            st.dataframe(pd.DataFrame(mrows, columns=["Mood", "Note", "Date"]), use_container_width=True)
        if grows:
            st.subheader("🎮 Games")
            st.dataframe(pd.DataFrame(grows, columns=["Game", "Marks", "Date"]), use_container_width=True)
        if hrows:
            st.subheader("❤️ Health Report - Elder Added")
            st.dataframe(pd.DataFrame(hrows, columns=["BP", "Sugar", "Weight", "Date"]), use_container_width=True)
        if wrows or mrows or grows or hrows:
            report = f"CareBridge Weekly Report for {elder_sel}\nWellness: {wrows}\nMood: {mrows}\nGames: {grows}\nHealth: {hrows}"
            st.download_button("📥 Download Elder Weekly Report", data=report, file_name=f"CareBridge_Weekly_{elder_sel}.txt", mime="text/plain")
        else:
            st.info("No Data Yet. Elder needs to fill Wellness, Mood, Health, Games.")
