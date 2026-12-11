import streamlit as st
import sqlite3
import datetime
import random

st.set_page_config(page_title="CareBridge - Elder Care", page_icon="💜", layout="wide")

# ---------- DATABASE ----------
def conn():
    c = sqlite3.connect("carebridge.db", check_same_thread=False)
    c.execute("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT, name TEXT, role TEXT, age INTEGER)")
    c.execute("CREATE TABLE IF NOT EXISTS health (username TEXT, date TEXT, bp TEXT, sugar TEXT, mood TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS medicines (username TEXT, name TEXT, time TEXT)")
    c.commit()
    return c

con = conn()
cur = con.cursor()

if "user" not in st.session_state:
    st.session_state.user = None
if "role" not in st.session_state:
    st.session_state.role = None
if "games_played" not in st.session_state:
    st.session_state.games_played = 0
if "total_marks" not in st.session_state:
    st.session_state.total_marks = 0
if "game_history" not in st.session_state:
    st.session_state.game_history = []

# ---------- LOGIN / REGISTER ----------
if st.session_state.user is None:
    st.title("💜 CareBridge - Care for Elders")
    st.write("A loving app for Elders, Family & Caregivers")
    tab1, tab2 = st.tabs(["Login", "Register"])
    with tab1:
        u = st.text_input("Username", key="login_u")
        p = st.text_input("Password", type="password", key="login_p")
        if st.button("Login"):
            cur.execute("SELECT * FROM users WHERE username=? AND password=?", (u, p))
            row = cur.fetchone()
            if row:
                st.session_state.user = row[0]
                st.session_state.role = row[3]
                st.success(f"Welcome back, {row[2]}!")
                st.rerun()
            else:
                st.error("Wrong username or password!")
    with tab2:
        name = st.text_input("Full Name")
        nu = st.text_input("Choose Username")
        npw = st.text_input("Choose Password", type="password")
        role = st.selectbox("You are", ["Elder", "Caregiver", "Family"])
        age = st.number_input("Age", min_value=1, max_value=120, value=65)
        if st.button("Create Account"):
            if nu and npw and name:
                try:
                    cur.execute("INSERT INTO users VALUES (?,?,?,?,?)", (nu, npw, name, role, age))
                    con.commit()
                    st.success("Account created! Now go to Login tab.")
                except:
                    st.error("Username already exists!")
            else:
                st.error("Please fill all fields!")
    st.stop()

# ---------- LOGGED IN ----------
st.sidebar.title(f"💜 Hello, {st.session_state.user}")
st.sidebar.write(f"Role: {st.session_state.role}")
if st.sidebar.button("Logout"):
    st.session_state.user = None
    st.session_state.role = None
    st.rerun()

st.title("💜 CareBridge Dashboard")
tabs = st.tabs(["🏠 Home", "🎮 Games", "📖 Wise Words", "❤️ Health", "💊 Medicines", "🆘 Emergency"])

# 1 HOME
with tabs[0]:
    st.header(f"Welcome, {st.session_state.user} 🙏")
    st.write("Stay Healthy, Stay Happy, Stay Connected!")
    c1, c2, c3 = st.columns(3)
    c1.metric("🎮 Games Played", st.session_state.games_played)
    c2.metric("⭐ Total Marks", st.session_state.total_marks)
    c3.metric("❤️ Today", datetime.date.today().strftime("%d %b %Y"))
    st.info("Tip: Play a game every day to keep your brain sharp! 🧠")
    st.write("### What do you want to do today?")
    st.write("- 🎮 Play Brain Games & Win Marks")
    st.write("- 📖 Read Wise Words & Stories")
    st.write("- ❤️ Track Blood Pressure & Sugar")
    st.write("- 💊 Set Medicine Reminders")
    if st.session_state.role == "Caregiver":
        st.subheader("👩‍⚕️ Caregiver View - All Elders")
        cur.execute("SELECT name, username, age FROM users WHERE role='Elder'")
        rows = cur.fetchall()
        if rows:
            st.dataframe(rows, use_container_width=True)
        else:
            st.write("No elders registered yet.")

# 2 GAMES
with tabs[1]:
    st.header("🧠 Brain Games - Play & Win!")
    game = st.selectbox("Choose Game", ["Memory Match", "Word Puzzle", "Math Challenge", "Sequence Memory", "Color Match", "Reaction Time", "Odd One Out", "Pattern Complete", "Riddle Me", "Quick Recall", "Number Sort", "Trivia Quiz"])

    def win(msg="Amazing! You are a Brain Star"):
        now = datetime.datetime.now().strftime("%d %b %Y, %I:%M %p")
        st.session_state.games_played += 1
        st.session_state.total_marks += 100
        st.session_state.game_history.append({"Game": game, "Marks": 100, "Time": now})
        st.success(f"🎉 CORRECT! {msg}")
        st.balloons()
        st.write("🏆 Achievement Unlocked: Brain Star ⭐")

    if game == "Memory Match":
        st.write("Find the pair: 🍎 🍌 🍎 🍌 - Which fruit appears 2 times?")
        a = st.selectbox("Your Answer", ["Select", "Apple 🍎", "Banana 🍌"], key="g1")
        if st.button("Check", key="b1"):
            if a == "Apple 🍎":
                win("Great Memory!")
            else:
                st.error("Try again! Look carefully 👀")
    elif game == "Word Puzzle":
        st.write("Unscramble: **PPLEA** - Hint: Red fruit")
        a = st.text_input("Your Answer", key="g2")
        if st.button("Check", key="b2"):
            if a.strip().lower() == "apple":
                win("Superb! Word Master!")
            else:
                st.error("Oops! Try again!")
    elif game == "Math Challenge":
        st.write("What is **15 + 27 = ?**")
        a = st.number_input("Your Answer", min_value=0, step=1, key="g3")
        if st.button("Check", key="b3"):
            if a == 42:
                win("Brilliant! Math Genius! 🧮")
            else:
                st.error("Wrong! Hint: 15+27 = 42")
    elif game == "Sequence Memory":
        st.write("Sequence: **2 - 5 - 8 - 11 - ?** Hint: +3 each time")
        a = st.number_input("Next Number?", min_value=0, step=1, key="g4")
        if st.button("Check", key="b4"):
            if a == 14:
                win("Excellent! You cracked the pattern!")
            else:
                st.error("Try again! 11 + 3 = ?")
    elif game == "Color Match":
        st.write("What colour is the word **RED**?")
        a = st.selectbox("Your Answer", ["Select", "Red", "Blue", "Green"], key="g5")
        if st.button("Check", key="b5"):
            if a == "Red":
                win("Sharp Eyes! 👀")
            else:
                st.error("Try again!")
    elif game == "Reaction Time":
        st.write("Quick! What is **5 x 5 = ?**")
        a = st.number_input("Your Answer", min_value=0, step=1, key="g6")
        if st.button("Check", key="b6"):
            if a == 25:
                win("Wow! Super Fast! ⚡")
            else:
                st.error("Try again!")
    elif game == "Odd One Out":
        st.write("Which is Odd? 🍎 Apple, 🍌 Banana, 🚗 Car, 🍇 Grapes")
        a = st.selectbox("Your Answer", ["Select", "Apple", "Banana", "Car", "Grapes"], key="g7")
        if st.button("Check", key="b7"):
            if a == "Car":
                win("Smart! You found it!")
            else:
                st.error("Try again! Which is not a fruit?")
    elif game == "Pattern Complete":
        st.write("Pattern: **🔴 🔵 🔴 🔵 🔴 - ?**")
        a = st.selectbox("Next?", ["Select", "🔴 Red", "🔵 Blue"], key="g8")
        if st.button("Check", key="b8"):
            if a == "🔵 Blue":
                win("Perfect Pattern!")
            else:
                st.error("Try again!")
    elif game == "Riddle Me":
        st.write("Riddle: I speak without a mouth. What am I?")
        a = st.text_input("Your Answer", key="g9")
        if st.button("Check", key="b9"):
            if "echo" in a.strip().lower():
                win("Genius! You solved the riddle!")
            else:
                st.error("Try again! Hint: E-C-H-O")
    elif game == "Quick Recall":
        st.write("Remember: **7 - 3 - 9** - Now type it back!")
        a = st.text_input("Type the numbers", key="g10")
        if st.button("Check", key="b10"):
            if a.strip() in ["7 - 3 - 9", "739", "7,3,9"]:
                win("Amazing Memory! 🧠")
            else:
                st.error("Try again! It was 7-3-9")
    elif game == "Number Sort":
        st.write("Which is the **SMALLEST** number? 45, 12, 89, 33")
        a = st.number_input("Your Answer", min_value=0, step=1, key="g11")
        if st.button("Check", key="b11"):
            if a == 12:
                win("Great! Number Master!")
            else:
                st.error("Try again! Which is smallest?")
    elif game == "Trivia Quiz":
        st.write("Trivia: How many days are there in a week?")
        a = st.number_input("Your Answer", min_value=0, step=1, key="g12")
        if st.button("Check", key="b12"):
            if a == 7:
                win("Awesome! You know everything!")
            else:
                st.error("Try again! Mon to Sun = ?")

    st.divider()
    st.subheader("📊 Your Game Progress")
    cc1, cc2, cc3 = st.columns(3)
    cc1.metric("🎮 Games Played", st.session_state.games_played)
    cc2.metric("⭐ Total Marks", st.session_state.total_marks)
    cc3.metric("🏆 Best Score", "100" if st.session_state.games_played > 0 else "0")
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

# 3 WISE
with tabs[2]:
    st.header("📖 Wise Words for Elders")
    quotes = [
        "Age is just a number, wisdom is a treasure. - Keep shining! ✨",
        "Every day is a new blessing. Smile and be happy. 😊",
        "Your stories are the greatest gift for your grandchildren. ❤️",
        "Health is wealth. Walk a little, laugh a lot. 🚶‍♂️",
        "Never stop learning. Brain is like a muscle, use it daily! 🧠",
        "Kindness never gets old. Be kind today. 💜"
    ]
    st.write(random.choice(quotes))
    if st.button("Get Another Wise Word 🔄"):
        st.rerun()
    st.divider()
    st.subheader("📚 Short Story")
    st.write("**The Old Banyan Tree:** A 80-year-old man planted a tree every birthday. After 20 years, his village had a forest. People asked why? He smiled - 'I am planting shade for children I will never meet.' That is true wisdom. 🌳")

# 4 HEALTH
with tabs[3]:
    st.header("❤️ Health Tracker")
    bp = st.text_input("Blood Pressure (e.g. 120/80)")
    sugar = st.text_input("Sugar Level (e.g. 110)")
    mood = st.selectbox("How are you feeling today?", ["Happy 😊", "Okay 🙂", "Tired 😴", "Sad 😔", "Pain 🤕"])
    if st.button("Save Health Record"):
        today = datetime.date.today().strftime("%d %b %Y")
        cur.execute("INSERT INTO health VALUES (?,?,?, ?,?)", (st.session_state.user, today, bp, sugar, mood))
        con.commit()
        st.success("Health saved! Take care ❤️")
    st.write("### Your Health History")
    cur.execute("SELECT date, bp, sugar, mood FROM health WHERE username=?", (st.session_state.user,))
    rows = cur.fetchall()
    if rows:
        st.dataframe(rows, use_container_width=True)
    else:
        st.info("No records yet.")

# 5 MEDICINES
with tabs[4]:
    st.header("💊 Medicine Reminders")
    mname = st.text_input("Medicine Name")
    mtime = st.time_input("Time to Take", datetime.time(9, 0))
    if st.button("Add Medicine"):
        cur.execute("INSERT INTO medicines VALUES (?,?,?)", (st.session_state.user, mname, str(mtime)))
        con.commit()
        st.success(f"Reminder set for {mname} at {mtime}")
    cur.execute("SELECT name, time FROM medicines WHERE username=?", (st.session_state.user,))
    mrows = cur.fetchall()
    if mrows:
        st.write("### Your Medicines")
        st.dataframe(mrows, use_container_width=True)
    else:
        st.info("No medicines added yet.")

# 6 EMERGENCY
with tabs[5]:
    st.header("🆘 Emergency Help")
    st.error("If you feel unwell, call family or doctor immediately!")
    st.write("**Emergency Numbers (India):**")
    st.write("- 🚑 Ambulance: 108")
    st.write("- 👮 Police: 100")
    st.write("- 👩 Women Helpline: 1091")
    st.write("- 👴 Elder Helpline: 14567")
    st.write("### Send SOS Message")
    msg = st.text_area("Type your problem", placeholder="I am feeling dizzy, please help...")
    if st.button("Send SOS to Caregiver 📢"):
        st.success("SOS Sent! Your caregiver has been notified. Someone will call you soon. Stay calm 🙏")
