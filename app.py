import streamlit as st
import sqlite3
import datetime
import random
import streamlit.components.v1 as components

st.set_page_config(page_title="CareBridge 💜", page_icon="💜", layout="wide")

st.markdown("""
<style>
.stApp { background: linear-gradient(135deg, #FFF5F7 0%, #EDE9FE 50%, #DBEAFE 100%); }
h1,h2,h3 { color: #6D28D9 !important; }
div[data-testid="stMetric"] { background: white; padding: 15px; border-radius: 20px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); border-left: 5px solid #A855F7; }
.stButton>button { background: linear-gradient(90deg, #A855F7, #EC4899) !important; color: white !important; font-size: 18px !important; font-weight: bold !important; border-radius: 15px !important; padding: 12px 25px !important; border: none !important; }
.big-card { background: white; padding: 20px; border-radius: 20px; box-shadow: 0 4px 15px rgba(0,0,0,0.08); margin: 10px 0px; border-left: 6px solid #EC4899; }
.code-box { background: #6D28D9; color: white; padding: 20px; border-radius: 20px; text-align: center; font-size: 30px; font-weight: bold; }
.alert-box { background: #FEE2E2; border: 3px solid #EF4444; padding: 20px; border-radius: 20px; text-align: center; }
</style>
""", unsafe_allow_html=True)

def voice_assistant(text_to_speak="Welcome to CareBridge. I am your voice friend."):
    safe = text_to_speak.replace('"', '').replace("'", "")
    html = f"""
    <div style="background:white; padding:15px; border-radius:20px; border-left:6px solid #A855F7; text-align:center;">
    <h3>🎙️ Voice Assistant - Your Voice Friend</h3>
    <p>{safe}</p>
    <button onclick="speak()" style="background:#A855F7;color:white;padding:12px 25px;border:none;border-radius:15px;font-size:18px;font-weight:bold;cursor:pointer;">🔊 Speak Out Loud</button>
    <button onclick="listen()" style="background:#EC4899;color:white;padding:12px 25px;border:none;border-radius:15px;font-size:18px;font-weight:bold;cursor:pointer; margin-left:10px;">🎤 Talk To Me</button>
    <p id="heard" style="margin-top:10px; font-size:18px; color:#6D28D9; font-weight:bold;"></p>
    <script>
    function speak(){{ var u = new SpeechSynthesisUtterance("{safe}"); u.rate=0.9; speechSynthesis.speak(u); }}
    function listen(){{
        var rec = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
        rec.lang='en-IN'; rec.start();
        rec.onresult = function(e){{
            var t = e.results[0][0].transcript.toLowerCase();
            document.getElementById('heard').innerText = "You said: " + t + " ❤️ I heard you!";
            var u = new SpeechSynthesisUtterance("I heard you say " + t + ". Very good!");
            speechSynthesis.speak(u);
        }};
    }}
    </script>
    </div>
    """
    components.html(html, height=230)

def get_con():
    c = sqlite3.connect("carebridge.db", check_same_thread=False)
    c.execute("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT, name TEXT, role TEXT, age INTEGER, mycode TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS health (username TEXT, date TEXT, bp TEXT, sugar TEXT, mood TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS medicines (username TEXT, name TEXT, time TEXT, given_by TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS connections (elder TEXT, caregiver TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS game_scores (username TEXT, game TEXT, marks INTEGER, time TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS emergencies (elder TEXT, msg TEXT, time TEXT, seen TEXT)")
    try:
        c.execute("ALTER TABLE users ADD COLUMN mycode TEXT")
    except:
        pass
    try:
        c.execute("ALTER TABLE medicines ADD COLUMN given_by TEXT")
    except:
        pass
    try:
        c.execute("ALTER TABLE emergencies ADD COLUMN seen TEXT")
    except:
        pass
    c.commit()
    cur2 = c.cursor()
    cur2.execute("SELECT username FROM users WHERE mycode IS NULL OR mycode=''")
    for (u,) in cur2.fetchall():
        new_code = (u[:4].upper() if u else "USER") + "-" + str(random.randint(1000, 9999))
        cur2.execute("UPDATE users SET mycode=? WHERE username=?", (new_code, u))
    c.commit()
    return c

con = get_con()
cur = con.cursor()

for k, v in {"user": None, "role": None, "name": "", "mycode": "", "view_elder": None, "wise_no": 0}.items():
    if k not in st.session_state:
        st.session_state[k] = v

if st.session_state.user is None:
    st.markdown("<h1 style='text-align:center; font-size:50px;'>💜 CareBridge</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; font-size:20px;'>Where Love Meets Care • Elders • Family • Caregivers</p>", unsafe_allow_html=True)
    t1, t2 = st.tabs(["🔐 Login", "✨ Create Account"])
    with t1:
        u = st.text_input("Username")
        p = st.text_input("Password", type="password")
        if st.button("Login Now 💜"):
            cur.execute("SELECT * FROM users WHERE username=? AND password=?", (u, p))
            r = cur.fetchone()
            if r:
                st.session_state.user = r[0]
                st.session_state.role = r[3]
                st.session_state.name = r[2]
                st.session_state.mycode = r[5] if len(r) > 5 else ""
                st.session_state.view_elder = r[0] if r[3] == "Elder" else None
                st.rerun()
            else:
                st.error("Wrong username / password")
    with t2:
        name = st.text_input("Full Name")
        nu = st.text_input("Choose Username")
        npw = st.text_input("Choose Password", type="password")
        role = st.selectbox("I am a", ["Elder", "Caregiver", "Family"])
        age = st.number_input("Age", 1, 120, 65)
        if st.button("Create My Account ✨"):
            code = (nu[:4].upper() if nu else "USER") + "-" + str(random.randint(1000, 9999))
            try:
                cur.execute("INSERT INTO users VALUES (?,?,?,?,?,?)", (nu, npw, name, role, age, code))
                con.commit()
                st.success(f"Account Created! Your Code is: {code}")
                st.code(code)
            except:
                st.error("Username already taken!")
    st.stop()

st.sidebar.markdown(f"### 👋 Hello, {st.session_state.name}")
st.sidebar.write(f"Role: **{st.session_state.role}**")
if st.session_state.role == "Elder":
    st.sidebar.markdown(f"<div class='code-box'>🔗 YOUR CODE<br>{st.session_state.mycode}</div>", unsafe_allow_html=True)
    st.sidebar.write("👇 **Copy Your Code Here - Long Press > Copy:**")
    st.sidebar.code(st.session_state.mycode)
    st.sidebar.write("Send this code to your Caregiver on WhatsApp 💬")
if st.sidebar.button("Logout"):
    for k in ["user", "role", "name", "view_elder"]:
        st.session_state[k] = None
    st.rerun()

view_user = st.session_state.view_elder if st.session_state.view_elder else st.session_state.user
view_name = st.session_state.name
is_caregiver = st.session_state.role in ["Caregiver", "Family"]

if is_caregiver:
    cur.execute("SELECT elder, msg, time FROM emergencies WHERE seen='NO' AND elder IN (SELECT elder FROM connections WHERE caregiver=?)", (st.session_state.user,))
    alerts = cur.fetchall()
    if alerts:
        for elder_u, msg, tm in alerts:
            cur.execute("SELECT name FROM users WHERE username=?", (elder_u,))
            en = cur.fetchone()[0]
            st.markdown(f"<div class='alert-box'><h2>🚨🚨 EMERGENCY ALERT! 🚨🚨</h2><h3>{en} NEEDS HELP!</h3><p><b>Message:</b> {msg}</p><p><b>Time:</b> {tm}</p><p>Please CALL them NOW!</p></div>", unsafe_allow_html=True)
            if st.button(f"Mark as Seen - {en}", key=f"seen_{elder_u}_{tm}"):
                cur.execute("UPDATE emergencies SET seen='YES' WHERE elder=? AND time=?", (elder_u, tm))
                con.commit()
                st.rerun()
    st.markdown("<div class='big-card'><h2>🔗 Connect to Your Elder</h2><p>Ask Elder for CODE and enter below:</p></div>", unsafe_allow_html=True)
    code_in = st.text_input("Enter Elder's Connect Code", placeholder="Example: SPOO-4821")
    if st.button("Connect Now 🤝"):
        cur.execute("SELECT username, name FROM users WHERE mycode=? AND role='Elder'", (code_in.strip(),))
        elder = cur.fetchone()
        if elder:
            cur.execute("SELECT * FROM connections WHERE elder=? AND caregiver=?", (elder[0], st.session_state.user))
            if not cur.fetchone():
                cur.execute("INSERT INTO connections VALUES (?,?)", (elder[0], st.session_state.user))
                con.commit()
            st.session_state.view_elder = elder[0]
            st.success(f"Connected to {elder[1]} 💜")
            st.rerun()
        else:
            st.error("Wrong Code! Ask Elder to copy code from sidebar white box.")
    cur.execute("SELECT elder FROM connections WHERE caregiver=?", (st.session_state.user,))
    my_elders = cur.fetchall()
    if my_elders:
        st.write("### 👴👵 Your Connected Elders - Click to View Full Dashboard:")
        cols = st.columns(len(my_elders))
        for i, (eu,) in enumerate(my_elders):
            cur.execute("SELECT name FROM users WHERE username=?", (eu,))
            info = cur.fetchone()
            if cols[i].button(f"👀 View {info[0]}", key=f"view_{eu}"):
                st.session_state.view_elder = eu
                st.rerun()
    if view_user != st.session_state.user:
        cur.execute("SELECT name FROM users WHERE username=?", (view_user,))
        view_name = cur.fetchone()[0]
        st.markdown(f"<div class='big-card'><h2>👀 Viewing: {view_name}'s Full Dashboard</h2><p>Games + Time + Marks + Health Report + Medicines + Everything!</p></div>", unsafe_allow_html=True)

voice_assistant(f"Hello {view_name}. Welcome to CareBridge. I am your voice friend. You can play games, check health and medicines.")

st.markdown(f"<h1>💜 Welcome, {view_name}</h1>", unsafe_allow_html=True)
cur.execute("SELECT COUNT(*), COALESCE(SUM(marks),0) FROM game_scores WHERE username=?", (view_user,))
gp, tm_total = cur.fetchone()
tabs = st.tabs(["🏠 Home", "🎮 Games", "📖 Wise Words", "❤️ Health", "💊 Medicines", "🆘 Emergency"])

with tabs[0]:
    c1, c2, c3 = st.columns(3)
    c1.metric("🎮 Games Played", gp)
    c2.metric("⭐ Total Marks", tm_total)
    c3.metric("📅 Today", datetime.date.today().strftime("%d %b %Y"))
    st.markdown("<div class='big-card'><h3>🌞 Good Day!</h3><p>Play Game 🧠 • Read Wise Story 📖 • Check Health ❤️ • Take Medicine 💊</p></div>", unsafe_allow_html=True)
    if is_caregiver and view_user != st.session_state.user:
        st.markdown("### 📊 Elder's Full Game History - For Caregiver")
        cur.execute("SELECT game, marks, time FROM game_scores WHERE username=? ORDER BY time DESC", (view_user,))
        rows = cur.fetchall()
        if rows:
            st.dataframe(rows, use_container_width=True)
        else:
            st.info("Elder has not played any game yet.")

with tabs[1]:
    st.header("🧠 Brain Games - Play & Win!")
    game = st.selectbox("Choose Game", ["Memory Match", "Word Puzzle", "Math Challenge", "Sequence Memory", "Color Match", "Reaction Time", "Odd One Out", "Pattern Complete", "Riddle Me", "Quick Recall", "Number Sort", "Trivia Quiz"])
    def win(msg="Amazing! You are a Brain Star"):
        now = datetime.datetime.now().strftime("%d %b %Y, %I:%M %p")
        try:
            cur.execute("INSERT INTO game_scores VALUES (?,?,?,?)", (view_user, game, 100, now))
            con.commit()
        except Exception as e:
            st.error(f"Score save error: {e}")
        st.success(f"🎉 CORRECT! {msg}")
        st.balloons()
        st.write("🏆 Achievement Unlocked: Brain Star ⭐")
    can_play = (st.session_state.role == "Elder")
    if not can_play and view_user != st.session_state.user:
        st.info("👀 Caregiver View: You are watching Elder's games. Elder plays from their own login.")
    if game == "Memory Match":
        st.write("Find the pair: 🍎 🍌 🍎 🍌 - Which fruit appears 2 times?")
        a = st.selectbox("Your Answer", ["Select", "Apple 🍎", "Banana 🍌"], key="g1")
        if st.button("Check", key="b1") and can_play:
            if a == "Apple 🍎": win("Great Memory!")
            else: st.error("Try again!")
    elif game == "Word Puzzle":
        st.write("Unscramble: **PPLEA** - Hint: Red fruit")
        a = st.text_input("Your Answer", key="g2")
        if st.button("Check", key="b2") and can_play:
            if a.strip().lower() == "apple": win("Superb!")
            else: st.error("Try again!")
    elif game == "Math Challenge":
        st.write("What is **15 + 27 = ?**")
        a = st.number_input("Your Answer", min_value=0, step=1, key="g3")
        if st.button("Check", key="b3") and can_play:
            if a == 42: win("Math Genius!")
            else: st.error("Try again! 15+27=42")
    elif game == "Sequence Memory":
        st.write("Sequence: **2 - 5 - 8 - 11 - ?** Hint: +3")
        a = st.number_input("Next Number?", min_value=0, step=1, key="g4")
        if st.button("Check", key="b4") and can_play:
            if a == 14: win("You cracked the pattern!")
            else: st.error("Try again! 11+3=?")
    elif game == "Color Match":
        st.write("What colour is the word **RED**?")
        a = st.selectbox("Your Answer", ["Select", "Red", "Blue", "Green"], key="g5")
        if st.button("Check", key="b5") and can_play:
            if a == "Red": win("Sharp Eyes!")
            else: st.error("Try again!")
    elif game == "Reaction Time":
        st.write("Quick! **5 x 5 = ?**")
        a = st.number_input("Your Answer", min_value=0, step=1, key="g6")
        if st.button("Check", key="b6") and can_play:
            if a == 25: win("Super Fast!")
            else: st.error("Try again!")
    elif game == "Odd One Out":
        st.write("Odd? 🍎 Apple, 🍌 Banana, 🚗 Car, 🍇 Grapes")
        a = st.selectbox("Your Answer", ["Select", "Apple", "Banana", "Car", "Grapes"], key="g7")
        if st.button("Check", key="b7") and can_play:
            if a == "Car": win("Smart!")
            else: st.error("Try again!")
    elif game == "Pattern Complete":
        st.write("Pattern: **🔴 🔵 🔴 🔵 🔴 - ?**")
        a = st.selectbox("Next?", ["Select", "🔴 Red", "🔵 Blue"], key="g8")
        if st.button("Check", key="b8") and can_play:
            if a == "🔵 Blue": win("Perfect Pattern!")
            else: st.error("Try again!")
    elif game == "Riddle Me":
        st.write("Riddle: I speak without a mouth. What am I?")
        a = st.text_input("Your Answer", key="g9")
        if st.button("Check", key="b9") and can_play:
            if "echo" in a.strip().lower(): win("Genius!")
            else: st.error("Hint: E-C-H-O")
    elif game == "Quick Recall":
        st.write("Remember: **7 - 3 - 9** - Type it back!")
        a = st.text_input("Type numbers", key="g10")
        if st.button("Check", key="b10") and can_play:
            if a.strip() in ["7 - 3 - 9", "739", "7,3,9"]: win("Amazing Memory!")
            else: st.error("It was 7-3-9")
    elif game == "Number Sort":
        st.write("Which is SMALLEST? 45, 12, 89, 33")
        a = st.number_input("Your Answer", min_value=0, step=1, key="g11")
        if st.button("Check", key="b11") and can_play:
            if a == 12: win("Number Master!")
            else: st.error("Try again!")
    elif game == "Trivia Quiz":
        st.write("How many days in a week?")
        a = st.number_input("Your Answer", min_value=0, step=1, key="g12")
        if st.button("Check", key="b12") and can_play:
            if a == 7: win("Awesome!")
            else: st.error("Mon to Sun = ?")
    st.divider()
    st.subheader(f"📊 Game Progress - {view_name}")
    cc1, cc2 = st.columns(2)
    cc1.metric("🎮 Games Played", gp)
    cc2.metric("⭐ Total Marks", tm_total)
    cur.execute("SELECT game, marks, time FROM game_scores WHERE username=? ORDER BY time DESC", (view_user,))
    grows = cur.fetchall()
    if grows:
        st.write("### 🕒 Full History - Game | Marks | Exact Time Played")
        st.dataframe(grows, use_container_width=True)
    else:
        st.info("No games played yet.")

with tabs[2]:
    st.header("📖 Wise Words")
    quotes = ["Age is wisdom, not weakness. Keep shining! ✨", "Every day is a new blessing. Smile and be happy! 😊", "Your stories are the best gift for your grandchildren! ❤️", "Walk a little, laugh a lot, live a lot! 🚶‍♂️", "Never stop learning. Your brain is like a muscle! 🧠", "Kindness never gets old. Be kind today! 💜", "You are loved, you are valued, you are special! 🌹", "Good health is true wealth. Take care of yourself! ❤️"]
    q = quotes[st.session_state.wise_no % len(quotes)]
    st.markdown(f"<div class='big-card'><h2>{q}</h2><p>Wise Word {st.session_state.wise_no + 1} of {len(quotes)}</p></div>", unsafe_allow_html=True)
    voice_assistant(q)
    if st.button("Next Wise Word ➡️"):
        st.session_state.wise_no += 1
        st.rerun()
    st.write("**Story:** Old man planted a tree every birthday. After 20 years, village had a forest. He said - 'I plant shade for children I will never meet.' 🌳")

with tabs[3]:
    st.header(f"❤️ Health Report - {view_name}")
    if st.session_state.role == "Elder":
        bp = st.text_input("Blood Pressure (e.g. 120/80)")
        sugar = st.text_input("Sugar Level (e.g. 110)")
        mood = st.selectbox("How are you feeling?", ["Happy 😊", "Okay 🙂", "Tired 😴", "Sad 😔", "Pain 🤕"])
        if st.button("Save My Health ❤️"):
            today = datetime.date.today().strftime("%d %b %Y")
            cur.execute("INSERT INTO health VALUES (?,?,?,?,?)", (view_user, today, bp, sugar, mood))
            con.commit()
            st.success("Health Saved!")
    else:
        st.info(f"👀 Caregiver View: This is {view_name}'s COMPLETE Health Report.")
    cur.execute("SELECT date, bp, sugar, mood FROM health WHERE username=?", (view_user,))
    hrows = cur.fetchall()
    if hrows:
        st.write("### 📋 Complete Health History")
        st.dataframe(hrows, use_container_width=True)
    else:
        st.info("No health records yet.")

with tabs[4]:
    st.header(f"💊 Medicines - {view_name}")
    if is_caregiver and view_user != st.session_state.user:
        st.markdown("<div class='big-card'><h3>👩‍⚕️ Caregiver: Add Medicine for Elder</h3><p>Elder will see this automatically!</p></div>", unsafe_allow_html=True)
        mname = st.text_input("Medicine Name")
        mtime = st.time_input("Time to Take", datetime.time(9, 0))
        if st.button("Give Medicine to Elder 💊"):
            try:
                cur.execute("INSERT INTO medicines VALUES (?,?,?,?)", (view_user, mname, str(mtime), st.session_state.name))
                con.commit()
                st.success(f"Medicine {mname} given! Elder will see it now.")
            except Exception as e:
                st.error(f"Error: {e} - Please Reboot App once")
    elif st.session_state.role == "Elder":
        st.info("💊 Your medicines are given by your Caregiver. You cannot add yourself - just follow them! That's correct ✅")
    else:
        st.info("Connect to an Elder to give medicines.")
    cur.execute("SELECT name, time, given_by FROM medicines WHERE username=?", (view_user,))
    mrows = cur.fetchall()
    if mrows:
        st.write("### 💊 Medicines to Take")
        st.dataframe(mrows, use_container_width=True)
    else:
        st.info("No medicines yet.")

with tabs[5]:
    st.header("🆘 Emergency Help")
    st.error("If you feel unwell, press SOS now!")
    if st.session_state.role == "Elder":
        msg = st.text_area("What happened?", placeholder="I am feeling dizzy, please help...")
        if st.button("🚨 SEND SOS TO CAREGIVER 🚨"):
            now = datetime.datetime.now().strftime("%d %b %Y, %I:%M %p")
            try:
                cur.execute("INSERT INTO emergencies VALUES (?,?,?,?)", (view_user, msg if msg else "Elder pressed SOS - Please Call!", now, "NO"))
                con.commit()
                st.success("SOS SENT! ✅ Your caregiver will see RED ALERT now! Stay calm 🙏 Some
