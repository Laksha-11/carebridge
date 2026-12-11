import streamlit as st
import sqlite3, hashlib, random, datetime, pandas as pd, io, json

DB="carebridge.db"
st.set_page_config(page_title="CareBridge", page_icon="❤️", layout="wide")

# ---------- DB ----------
def conn(): return sqlite3.connect(DB, check_same_thread=False)
def init():
    c=conn()
    c.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, pass TEXT, role TEXT, code TEXT, paired_with INTEGER, font INTEGER DEFAULT 20, voice_rate INTEGER DEFAULT 1, emergency TEXT DEFAULT '')")
    c.execute("CREATE TABLE IF NOT EXISTS medicines(id INTEGER PRIMARY KEY, elder_id INTEGER, name TEXT, dose TEXT, time TEXT, status TEXT DEFAULT 'Pending', date TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS games(id INTEGER PRIMARY KEY, elder_id INTEGER, game TEXT, score INTEGER, date TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS health(id INTEGER PRIMARY KEY, elder_id INTEGER, bp TEXT, pulse INTEGER, temp REAL, symptoms TEXT, notes TEXT, date TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS moods(id INTEGER PRIMARY KEY, elder_id INTEGER, mood TEXT, notes TEXT, date TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS sos(id INTEGER PRIMARY KEY, elder_id INTEGER, date TEXT, status TEXT DEFAULT 'Pending')")
    c.commit(); c.close()
init()

def hashp(p): return hashlib.sha256(p.encode()).hexdigest()
def get_user_by_email(e):
    c=conn(); cur=c.execute("SELECT * FROM users WHERE email=?", (e,)); r=cur.fetchone(); c.close(); return r
def get_user_by_id(i):
    c=conn(); cur=c.execute("SELECT * FROM users WHERE id=?", (i,)); r=cur.fetchone(); c.close(); return r
def add_game(elder, game, score):
    c=conn(); c.execute("INSERT INTO games(elder_id,game,score,date) VALUES(?,?,?,?)",(elder,game,score,datetime.datetime.now().strftime("%Y-%m-%d %H:%M"))); c.commit(); c.close()

def speak(text):
    # Voice Assistant - uses browser speech
    st.components.v1.html(f"""<button onclick="let u=new SpeechSynthesisUtterance(`{text}`); u.rate={st.session_state.get('vr',1)}; speechSynthesis.speak(u)">🔊 Listen</button>""", height=40)

# ---------- LOGIN ----------
if 'user' not in st.session_state: st.session_state.user=None
if not st.session_state.user:
    st.title("❤️ CareBridge - Login / Signup")
    st.write("Two separate dashboards. One database. Fully connected.")
    tab1, tab2 = st.tabs(["Login","Signup"])
    with tab1:
        em=st.text_input("Email"); pw=st.text_input("Password", type="password")
        if st.button("Login"):
            u=get_user_by_email(em)
            if u and u[3]==hashp(pw):
                st.session_state.user=u; st.rerun()
            else: st.error("Wrong login")
    with tab2:
        name=st.text_input("Full Name"); em2=st.text_input("New Email"); pw2=st.text_input("New Password", type="password"); role=st.selectbox("I am", ["elderly","caretaker"])
        if st.button("Create Account"):
            code=f"CB{random.randint(1000,9999)}" if role=="elderly" else ""
            try:
                c=conn(); c.execute("INSERT INTO users(name,email,pass,role,code) VALUES(?,?,?,?,?)",(name,em2,hashp(pw2),role,code)); c.commit(); c.close()
                st.success(f"Account created! {'Your Pairing Code is: '+code+' - Share with caretaker' if role=='elderly' else 'Now login as caretaker'}")
            except: st.error("Email already exists")
    st.stop()

u=st.session_state.user
uid, uname, uemail, _, role, mycode = u[0], u[1], u[2], u[3], u[4], u[5]
st.sidebar.write(f"Logged in: **{uname}** ({role})")
if st.sidebar.button("Logout"): st.session_state.user=None; st.rerun()

# ---------- CARETAKER PAIRING ----------
if role=="caretaker":
    st.sidebar.header("🔗 Connect Elderly")
    code_in=st.sidebar.text_input("Enter Elderly Pairing Code")
    if st.sidebar.button("Connect"):
        c=conn();cur=c.execute("SELECT * FROM users WHERE code=? AND role='elderly'", (code_in,)); e=cur.fetchone()
        if e:
            c.execute("UPDATE users SET paired_with=? WHERE id=?", (uid, e[0])); c.commit(); st.success(f"Connected to {e[1]}"); st.rerun()
        else: st.error("Invalid code")
        c.close()
   con=conn(); cur=con.cursor(); cur.execute("SELECT * FROM users WHERE paired_with=?", (uid,)); elders=cur.fetchall(); con.close()
else:
    st.sidebar.info(f"Your Pairing Code: **{mycode}** - Share with caretaker")
    elders=[u]

# ============ ELDERLY DASHBOARD ============
if role=="elderly":
    st.title(f"👴 Welcome {uname} - Elderly Dashboard")
    st.markdown(f"<style>html{{font-size:{u[7] if len(u)>7 else 20}px}} .stButton>button{{font-size:22px!important; padding:15px!important}}</style>", unsafe_allow_html=True)
    speak("Welcome to CareBridge. I am here to help you.")
    tabs=st.tabs(["💊 Medicines","🎮 Games","🔊 Voice","🩺 Health","😊 Mood","🚨 SOS","🌿 Wellness","⚙️ Profile"])
    # 1 MEDICINES
    with tabs[0]:
        st.header("💊 Today's Medicines")
        speak("Here are your medicines for today.")
        c=conn(); meds=c.execute("SELECT * FROM medicines WHERE elder_id=? AND date=?", (uid, datetime.date.today().isoformat())).fetchall(); c.close()
        for m in meds:
            col1,col2=st.columns([3,1])
            col1.write(f"**{m[2]}** - {m[3]} at {m[4]} - Status: {m[5]}")
            if m[5]=="Pending" and col2.button("✅ Taken", key=f"med{m[0]}"):
                c=conn(); c.execute("UPDATE medicines SET status='Taken' WHERE id=?", (m[0],)); c.commit(); c.close(); st.rerun()
        if not meds: st.info("No medicines today. Ask caretaker to add.")
    # 2 GAMES - 12 GAMES - PLAYABLE + SCORE HISTORY
with tabs[1]:
    st.header("🧠 Brain Games - Play & Win!")

    # --- SCORE TRACKING SETUP ---
    if "games_played" not in st.session_state:
        st.session_state.games_played = 0
    if "total_marks" not in st.session_state:
        st.session_state.total_marks = 0
    if "game_history" not in st.session_state:
        st.session_state.game_history = []

    game = st.selectbox("Choose Game", ["Memory Match","Word Puzzle","Math Challenge","Sequence Memory","Color Match","Reaction Time","Odd One Out","Pattern Complete","Riddle Me","Quick Recall","Number Sort","Trivia Quiz"])

    def win(msg="Amazing! You are a Brain Star ⭐"):
        import datetime
        now = datetime.datetime.now().strftime("%d %b %Y, %I:%M %p")
        st.session_state.games_played += 1
        st.session_state.total_marks += 100
        st.session_state.game_history.append({"Game": game, "Marks": 100, "Time": now})
        st.success(f"🎉 CORRECT! {msg}")
        st.balloons()
        st.write("🏆 Achievement Unlocked: Brain Star ⭐")

    # 1
    if game == "Memory Match":
        st.write("Find the pair: 🍎 🍌 🍎 🍌 - Which fruit appears 2 times?")
        a = st.selectbox("Your Answer", ["Select","Apple 🍎","Banana 🍌"], key="g1")
        if st.button("Check", key="b1"):
            win("Great Memory!") if a=="Apple 🍎" else st.error("Try again! Look carefully 👀")
    elif game == "Word Puzzle":
        st.write("Unscramble: **PPLEA** - Hint: Red fruit")
        a = st.text_input("Your Answer", key="g2")
        if st.button("Check", key="b2"):
            win("Superb! Word Master!") if a.strip().lower()=="apple" else st.error("Oops! Try again!")
    elif game == "Math Challenge":
        st.write("What is **15 + 27 = ?**")
        a = st.number_input("Your Answer", min_value=0, step=1, key="g3")
        if st.button("Check", key="b3"):
            win("Brilliant! Math Genius! 🧮") if a==42 else st.error("Wrong! Hint: 15+27 = 42")
    elif game == "Sequence Memory":
        st.write("Sequence: **2 - 5 - 8 - 11 - ?** Hint: +3 each time")
        a = st.number_input("Next Number?", min_value=0, step=1, key="g4")
        if st.button("Check", key="b4"):
            win("Excellent! You cracked the pattern!") if a==14 else st.error("Try again! 11 + 3 = ?")
    elif game == "Color Match":
        st.write("What colour is the word **RED**?")
        a = st.selectbox("Your Answer", ["Select","Red","Blue","Green"], key="g5")
        if st.button("Check", key="b5"):
            win("Sharp Eyes! 👀") if a=="Red" else st.error("Try again!")
    elif game == "Reaction Time":
        st.write("Quick! What is **5 x 5 = ?**")
        a = st.number_input("Your Answer", min_value=0, step=1, key="g6")
        if st.button("Check", key="b6"):
            win("Wow! Super Fast! ⚡") if a==25 else st.error("Try again!")
    elif game == "Odd One Out":
        st.write("Which is Odd? 🍎 Apple, 🍌 Banana, 🚗 Car, 🍇 Grapes")
        a = st.selectbox("Your Answer", ["Select","Apple","Banana","Car","Grapes"], key="g7")
        if st.button("Check", key="b7"):
            win("Smart! You found it!") if a=="Car" else st.error("Try again! Which is not a fruit?")
    elif game == "Pattern Complete":
        st.write("Pattern: **🔴 🔵 🔴 🔵 🔴 - ?**")
        a = st.selectbox("Next?", ["Select","🔴 Red","🔵 Blue"], key="g8")
        if st.button("Check", key="b8"):
            win("Perfect Pattern!") if a=="🔵 Blue" else st.error("Try again!")
    elif game == "Riddle Me":
        st.write("Riddle: I speak without a mouth. What am I?")
        a = st.text_input("Your Answer", key="g9")
        if st.button("Check", key="b9"):
            win("Genius! You solved the riddle!") if "echo" in a.strip().lower() else st.error("Try again! Hint: E-C-H-O")
    elif game == "Quick Recall":
        st.write("Remember: **7 - 3 - 9** - Now type it back!")
        a = st.text_input("Type the numbers", key="g10")
        if st.button("Check", key="b10"):
            win("Amazing Memory! 🧠") if a.strip() in ["7 - 3 - 9","739","7,3,9"] else st.error("Try again! It was 7-3-9")
    elif game == "Number Sort":
        st.write("Which is the **SMALLEST** number? 45, 12, 89, 33")
        a = st.number_input("Your Answer", min_value=0, step=1, key="g11")
        if st.button("Check", key="b11"):
            win("Great! Number Master!") if a==12 else st.error("Try again! Which is smallest?")
    elif game == "Trivia Quiz":
        st.write("Trivia: How many days are there in a week?")
        a = st.number_input("Your Answer", min_value=0, step=1, key="g12")
        if st.button("Check", key="b12"):
            win("Awesome! You know everything!") if a==7 else st.error("Try again! Mon to Sun = ?")

    # --- BOTTOM SCORE BOARD ---
    st.divider()
    st.subheader("📊 Your Game Progress")
    c1, c2, c3 = st.columns(3)
    c1.metric("🎮 Games Played", st.session_state.games_played)
    c2.metric("⭐ Total Marks", st.session_state.total_marks)
    c3.metric("🏆 Best Score", "100" if st.session_state.games_played>0 else "0")

    if len(st.session_state.game_history) > 0:
        st.write("### 🕒 Game History - When You Played")
        st.dataframe(st.session_state.game_history, use_container_width=True)
    else:
        st.info("No games played yet. Play a game above to see your score here!")

    if st.button("🔄 Reset My Score"):
        st.session_state.games_played = 0
        st.session_state.total_marks = 0
        st.session_state.game_history = []
        st.rerun()
    # 3 VOICE
    with tabs[2]:
        st.header("🔊 Voice Assistant")
        st.write("Press Listen to hear instructions.")
        speak("Hello. I can read your medicines, games and health reminders aloud. Press listen anytime.")
        st.slider("Speech Speed", 0.5, 2.0, 1.0, key="vr")
        if st.button("🔊 Read Medicine Reminders"): speak("Take your medicine at 8 AM, 1 PM and 8 PM. Drink water.")
        if st.button("🔊 How to Play Games"): speak("Choose a game, follow the instructions, and press complete to save your score.")
        if st.button("🔊 Read Wellness Routine"): speak("Drink water, walk gently, play one game, check your mood and health.")
    # 4 HEALTH
    with tabs[3]:
        st.header("🩺 Health Check-Up")
        bp=st.text_input("Blood Pressure (e.g. 120/80)"); pulse=st.number_input("Pulse", 40, 180, 72); temp=st.number_input("Temperature", 95.0, 105.0, 98.6); sym=st.text_input("Symptoms"); notes=st.text_area("Notes")
        if st.button("Save Health Check-Up"):
            c=conn(); c.execute("INSERT INTO health(elder_id,bp,pulse,temp,symptoms,notes,date) VALUES(?,?,?,?,?,?,?)",(uid,bp,pulse,temp,sym,notes,datetime.datetime.now().strftime("%Y-%m-%d %H:%M"))); c.commit(); c.close(); st.success("Saved!")
        c=conn(); df=pd.read_sql("SELECT bp,pulse,temp,symptoms,date FROM health WHERE elder_id=? ORDER BY date DESC", c, params=(uid,)); c.close()
        st.dataframe(df); 
        if not df.empty: st.line_chart(df[['pulse','temp']])
        if st.button("Export Health PDF/CSV"): st.download_button("Download CSV", df.to_csv(index=False), "health.csv")
    # 5 MOOD
    with tabs[4]:
        st.header("😊 How are you feeling?")
        cols=st.columns(6)
        moods=["Happy 😊","Calm 😌","Neutral 😐","Sad 😔","Worried 😟","Tired 😴"]
        for i,m in enumerate(moods):
            if cols[i].button(m, key=f"mood{i}"):
                c=conn(); c.execute("INSERT INTO moods(elder_id,mood,notes,date) VALUES(?,?,?,?)",(uid,m,"",datetime.datetime.now().strftime("%Y-%m-%d %H:%M"))); c.commit(); c.close(); st.success(f"Mood {m} saved!"); st.rerun()
        mn=st.text_input("Mood notes (optional)")
        c=conn(); df=pd.read_sql("SELECT mood,date FROM moods WHERE elder_id=? ORDER BY date DESC", c, params=(uid,)); c.close(); st.dataframe(df)
    # 6 SOS
    with tabs[5]:
        st.markdown("<h1 style='color:red; font-size:50px'>🚨 EMERGENCY</h1>", unsafe_allow_html=True)
        if st.button("🚨 SOS - I NEED HELP", key="sosbig"):
            st.warning("Are you sure? Press Confirm to send alert to caretaker.")
            if st.button("✅ CONFIRM SOS"):
                c=conn(); c.execute("INSERT INTO sos(elder_id,date,status) VALUES(?,?,?)",(uid,datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),"Pending")); c.commit(); c.close(); st.error("SOS Sent! Caretaker will see it now.")
        c=conn(); df=pd.read_sql("SELECT date,status FROM sos WHERE elder_id=?", c, params=(uid,)); c.close(); st.write("Your SOS History:"); st.dataframe(df)
    # 7 WELLNESS
    with tabs[6]:
        st.header("🌿 Daily Wellness Routine")
        water2=st.slider("Water glasses today", 0, 12, 4); st.write(f"Water: {water2}/8 glasses")
        st.checkbox("Gentle walk done"); st.checkbox("Brain game done"); st.checkbox("Mood check done"); st.checkbox("Health check done")
        st.success("Daily Summary: Keep going, you are doing great!")
    # 8 PROFILE
    with tabs[7]:
        st.header("⚙️ Profile & Settings")
        emc=st.text_input("Emergency Contact", u[8] if len(u)>8 else "")
        fs=st.slider("Font Size", 16, 30, 20)
        if st.button("Save Settings"):
            c=conn(); c.execute("UPDATE users SET emergency=?, font=? WHERE id=?", (emc,fs,uid)); c.commit(); c.close(); st.success("Saved! Refresh to apply font.")

# ============ CARETAKER DASHBOARD ============
else:
    st.title(f"👩‍⚕️ Caretaker Dashboard - {uname}")
    if not elders: st.warning("No elderly connected yet. Ask elderly for Pairing Code and connect in sidebar."); st.stop()
    elder=st.selectbox("Select Elderly User", elders, format_func=lambda x: x[1])
    eid=elder[0]
    tabs=st.tabs(["📊 Overview","💊 Medicines","🎮 Games","🩺 Health","😊 Mood","🚨 Alerts","📈 Reports","⚙️ Settings"])
    with tabs[0]:
        c=conn()
        med_done=c.execute("SELECT COUNT(*) FROM medicines WHERE elder_id=? AND status='Taken'", (eid,)).fetchone()[0]
        med_total=c.execute("SELECT COUNT(*) FROM medicines WHERE elder_id=?", (eid,)).fetchone()[0]
        mood_last=c.execute("SELECT mood,date FROM moods WHERE elder_id=? ORDER BY date DESC LIMIT 1", (eid,)).fetchone()
        sos_p=c.execute("SELECT COUNT(*) FROM sos WHERE elder_id=? AND status='Pending'", (eid,)).fetchone()[0]
        c.close()
        k1,k2,k3,k4=st.columns(4); k1.metric("Medicine Taken", f"{med_done}/{med_total}"); k2.metric("Last Mood", mood_last[0] if mood_last else "No data"); k3.metric("Pending SOS", sos_p); k4.metric("Elderly", elder[1])
        st.write("Recent Activity: Medicines, moods, health and games are live from elderly dashboard.")
    with tabs[1]:
        st.header("Manage Medicines")
        mn=st.text_input("Medicine Name"); dose=st.text_input("Dosage"); tm=st.time_input("Time")
        if st.button("Add Medicine"):
            c=conn(); c.execute("INSERT INTO medicines(elder_id,name,dose,time,date) VALUES(?,?,?,?,?)",(eid,mn,dose,str(tm),datetime.date.today().isoformat())); c.commit(); c.close(); st.success("Medicine added - Elderly will see it now!"); st.rerun()
        c=conn(); df=pd.read_sql("SELECT id,name,dose,time,status,date FROM medicines WHERE elder_id=?", c, params=(eid,)); c.close(); st.dataframe(df)
        del_id=st.number_input("Delete Medicine ID", step=1)
        if st.button("Delete"): c=conn(); c.execute("DELETE FROM medicines WHERE id=?", (int(del_id),)); c.commit(); c.close(); st.rerun()
    with tabs[2]:
        st.header("Game Monitoring")
        c=conn(); df=pd.read_sql("SELECT game,score,date FROM games WHERE elder_id=? ORDER BY date DESC", c, params=(eid,)); c.close(); st.dataframe(df)
        if not df.empty: st.bar_chart(df.set_index("game")["score"])
    with tabs[3]:
        st.header("Health Records")
        c=conn(); df=pd.read_sql("SELECT bp,pulse,temp,symptoms,notes,date FROM health WHERE elder_id=? ORDER BY date DESC", c, params=(eid,)); c.close(); st.dataframe(df)
    with tabs[4]:
        st.header("Mood Monitoring")
        c=conn(); df=pd.read_sql("SELECT mood,date FROM moods WHERE elder_id=? ORDER BY date DESC", c, params=(eid,)); c.close(); st.dataframe(df)
        if not df.empty: st.bar_chart(df["mood"].value_counts())
    with tabs[5]:
        st.header("🚨 Emergency Alert Center")
        c=conn(); df=pd.read_sql("SELECT id,date,status FROM sos WHERE elder_id=? ORDER BY date DESC", c, params=(eid,)); c.close(); st.dataframe(df)
        aid=st.number_input("Alert ID to Acknowledge", step=1)
        if st.button("Acknowledge Alert"):
            c=conn(); c.execute("UPDATE sos SET status='Acknowledged' WHERE id=?", (int(aid),)); c.commit(); c.close(); st.success("Acknowledged - Elderly will see status updated"); st.rerun()
    with tabs[6]:
        st.header("📈 Reports & Analytics")
        c=conn(); df1=pd.read_sql("SELECT * FROM medicines WHERE elder_id=?", c, params=(eid,)); df2=pd.read_sql("SELECT * FROM games WHERE elder_id=?", c, params=(eid,)); df3=pd.read_sql("SELECT * FROM moods WHERE elder_id=?", c, params=(eid,)); c.close()
        st.write("Medicine Adherence:", df1); st.write("Game Participation:", df2); st.write("Mood Report:", df3)
        st.download_button("Download Medicine CSV", df1.to_csv(index=False), "medicines.csv")
        st.download_button("Download Games CSV", df2.to_csv(index=False), "games.csv")
    with tabs[7]:
        st.header("Caretaker Settings")
        st.write("Manage profile, notifications, emergency contacts. Disconnect elderly in DB if needed.")
        st.info(f"Your connected elderly: {elder[1]} - Code: {elder[5]}")
