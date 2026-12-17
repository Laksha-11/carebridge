import streamlit as st
import sqlite3, datetime, random, csv, io
import pandas as pd

st.set_page_config(page_title="CareBridge - Two Dashboards", page_icon="💜", layout="wide")

# ---------- CSS ----------
st.markdown("""
<style>
.stApp{background:#F5F0FF}
h1,h2,h3{color:#6D28D9 !important}
.big-btn button{background:#A855F7 !important;color:white !important;font-size:22px !important;font-weight:bold !important;border-radius:20px !important;padding:15px !important;height:70px !important}
.sos-btn button{background:#EF4444 !important;color:white !important;font-size:30px !important;font-weight:bold !important;border-radius:25px !important;height:100px !important}
.card{background:white;padding:20px;border-radius:20px;border-left:6px solid #EC4899;margin-bottom:15px}
.code-box{background:#6D28D9;color:white;padding:20px;border-radius:20px;text-align:center;font-size:28px;font-weight:bold}
.alert-box{background:#FEE2E2;border:3px solid #EF4444;padding:20px;border-radius:20px;text-align:center}
.ok-box{background:#D1FAE5;border:2px solid #10B981;padding:15px;border-radius:20px}
</style>
""", unsafe_allow_html=True)

# ---------- DB ----------
def get_con():
    c=sqlite3.connect("carebridge.db",check_same_thread=False)
    c.execute("CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY,password TEXT,name TEXT,role TEXT,age INTEGER,mycode TEXT,phone TEXT,emergency_contact TEXT,font_size INTEGER DEFAULT 18,voice_rate REAL DEFAULT 0.9)")
    c.execute("CREATE TABLE IF NOT EXISTS medicines(id INTEGER PRIMARY KEY AUTOINCREMENT,elder TEXT, name TEXT,dosage TEXT,time TEXT,created_by TEXT,status TEXT DEFAULT 'Pending',date TEXT, taken_at TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS health(id INTEGER PRIMARY KEY AUTOINCREMENT,elder TEXT,date TEXT,bp TEXT,pulse TEXT,temp TEXT,sugar TEXT,symptoms TEXT,notes TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS mood(id INTEGER PRIMARY KEY AUTOINCREMENT,elder TEXT,date TEXT,mood TEXT,note TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS games(id INTEGER PRIMARY KEY AUTOINCREMENT,elder TEXT,game TEXT,marks INTEGER,level TEXT,date TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS emergencies(id INTEGER PRIMARY KEY AUTOINCREMENT,elder TEXT,msg TEXT,time TEXT,status TEXT DEFAULT 'NEW',ack_by TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS connections(elder TEXT,caregiver TEXT,PRIMARY KEY(elder,caregiver))")
    c.execute("CREATE TABLE IF NOT EXISTS wellness(id INTEGER PRIMARY KEY AUTOINCREMENT,elder TEXT,date TEXT,water INTEGER,movement TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS checkups(id INTEGER PRIMARY KEY AUTOINCREMENT,elder TEXT,title TEXT,date TEXT,notes TEXT)")
    c.commit()
    cur=c.cursor()
    cur.execute("SELECT username FROM users WHERE mycode IS NULL OR mycode=''")
    for (u,) in cur.fetchall():
        code=u[:4].upper()+"-"+str(random.randint(1000,9999))
        cur.execute("UPDATE users SET mycode=? WHERE username=?",(code,u))
    c.commit()
    return c
con=get_con(); cur=con.cursor()

# ---------- VOICE ----------
import streamlit.components.v1 as comp
def voice_box(text):
    safe=text.replace('"','').replace("'","")
    html=f"""
    <div style="background:white;padding:15px;border-radius:20px;text-align:center;border:2px solid #A855F7">
    <h3>🎤 Voice Assistant</h3><p>{safe}</p>
    <button onclick="speak()" style="background:#A855F7;color:white;padding:12px 25px;border:none;border-radius:15px;font-size:18px;">🔊 Speak Aloud</button>
    <button onclick="listen()" style="background:#EC4899;color:white;padding:12px 25px;border:none;border-radius:15px;font-size:18px;">🎙️ Talk To Me</button>
    <p id="heard"></p><label>Speed: </label><input type="range" id="sp" min="0.5" max="1.5" step="0.1" value="0.9" onchange="document.getElementById('spv').innerText=this.value"><span id="spv">0.9</span>
    <script>
    function speak(){{var u=new SpeechSynthesisUtterance("{safe}");u.rate=parseFloat(document.getElementById('sp').value);speechSynthesis.speak(u);}}
    function listen(){{var r=new (window.SpeechRecognition||window.webkitSpeechRecognition)();r.lang='en-IN';r.start();r.onresult=function(e){{var t=e.results[0][0].transcript;document.getElementById('heard').innerText="You said: "+t;var u=new SpeechSynthesisUtterance("I heard you say "+t);speechSynthesis.speak(u);}};}}
    </script></div>"""
    comp.html(html,height=280)
def speak_text(t):
    voice_box(t)

def export_csv(df, name):
    if df.empty: return st.info("No data to export")
    buf=io.StringIO(); df.to_csv(buf,index=False); st.download_button(f"Download {name} CSV",buf.getvalue(),f"{name}.csv","text/csv")
def export_pdf_text(title, lines):
    txt=f"{title}\n"+"="*40+"\n"+"\n".join(lines)
    st.download_button(f"Download {title} PDF (Text)",txt,f"{title}.txt","text/plain")

# ---------- SESSION ----------
for k,v in {"user":None,"role":None,"name":"","mycode":"","view_elder":None,"font":18}.items():
    if k not in st.session_state: st.session_state[k]=v

# ---------- LOGIN ----------
if st.session_state.user is None:
    st.markdown("<h1 style='text-align:center'>💜 CareBridge</h1>",unsafe_allow_html=True)
    st.markdown("<p style='text-align:center;font-size:22px'>Love Meets Care - Two Dashboards, One Family</p>",unsafe_allow_html=True)
    t1,t2=st.tabs(["Login","Create Account"])
    with t1:
        u=st.text_input("Username"); p=st.text_input("Password",type="password")
        if st.button("Login Now"):
            cur.execute("SELECT * FROM users WHERE username=? AND password=?",(u,p)); r=cur.fetchone()
            if r:
                st.session_state.user=r[0]; st.session_state.role=r[3]; st.session_state.name=r[2]; st.session_state.mycode=r[5]; st.session_state.font=r[8] or 18
                st.session_state.view_elder=r[0] if r[3]=="Elder" else None; st.rerun()
            else: st.error("Wrong username / password")
    with t2:
        name=st.text_input("Full Name"); nu=st.text_input("Choose Username"); npw=st.text_input("Choose Password",type="password")
        role=st.selectbox("I am a",["Elder","Caregiver"]); age=st.number_input("Age",1,120,65); phone=st.text_input("Phone"); emerg=st.text_input("Emergency Contact Name + Phone")
        if st.button("Create My Account"):
            code=nu[:4].upper()+"-"+str(random.randint(1000,9999))
            try:
                cur.execute("INSERT INTO users(username,password,name,role,age,mycode,phone,emergency_contact) VALUES(?,?,?,?,?,?,?,?)",(nu,npw,name,role,age,code,phone,emerg)); con.commit(); st.success("Account Created! Your Code:"); st.code(code)
            except: st.error("Username already taken!")
    st.stop()

# ---------- SIDEBAR ----------
st.sidebar.markdown(f"### Hello, {st.session_state.name} 👋")
st.sidebar.write(f"Role: **{st.session_state.role}**")
if st.session_state.role=="Elder":
    st.sidebar.markdown(f"<div class='code-box'>YOUR PAIRING CODE<br>{st.session_state.mycode}</div>",unsafe_allow_html=True)
    st.sidebar.code(st.session_state.mycode); st.sidebar.caption("Share this code with your Caretaker on WhatsApp")
if st.sidebar.button("Logout"):
    for k in ["user","role","name","view_elder"]: st.session_state[k]=None
    st.rerun()

# ============================================================
# A. ELDER DASHBOARD
# ============================================================
if st.session_state.role=="Elder":
    elder=st.session_state.user
    st.markdown(f"<h1>👴 Welcome, {st.session_state.name}</h1>")
    voice_box(f"Hello {st.session_state.name}. Welcome to CareBridge. Your medicines, games, health and SOS are here. Tap SOS if you need help.")
    # SOS - Always visible
    st.markdown("<div class='sos-btn'>",unsafe_allow_html=True)
    if st.button("🆘 EMERGENCY SOS - PRESS FOR HELP",key="sos_big"):
        st.session_state.show_sos=True
    st.markdown("</div>",unsafe_allow_html=True)
    if st.session_state.get("show_sos"):
        st.warning("Are you sure you want to send SOS? Your caretaker will get alert immediately.")
        msg=st.text_area("What happened? (Optional)",placeholder="I am feeling dizzy...")
        c1,c2=st.columns(2)
        if c1.button("✅ YES, SEND SOS NOW"):
            now=datetime.datetime.now().strftime("%d %b %Y, %I:%M %p")
            if not msg: msg="Elder pressed SOS - Needs Help!"
            cur.execute("INSERT INTO emergencies(elder,msg,time,status) VALUES(?,?,?, 'NEW')",(elder,msg,now)); con.commit(); st.success("SOS SENT! Caretaker will see ALERT!"); st.balloons(); st.session_state.show_sos=False; st.rerun()
        if c2.button("❌ Cancel"): st.session_state.show_sos=False; st.rerun()
    # SOS status
    cur.execute("SELECT msg,time,status,ack_by FROM emergencies WHERE elder=? ORDER BY id DESC LIMIT 3",(elder,)); sos_rows=cur.fetchall()
    if sos_rows:
        for m,t,s,a in sos_rows: st.info(f"SOS: {m} | {t} | Status: {s} | Ack by: {a or 'Waiting...'}")

    tabs=st.tabs(["🏠 Daily Wellness","💊 Medicines","🎮 Games (12)","🩺 Health Check-Up","😊 Mood","👤 Profile & Settings"])
    # --- Wellness ---
    with tabs[0]:
        st.header("🌞 Daily Wellness Routine")
        today=datetime.date.today().strftime("%d %b %Y")
        cur.execute("SELECT water,movement FROM wellness WHERE elder=? AND date=?",(elder,today)); w=cur.fetchone()
        water=w[0] if w else 0
        st.write(f"💧 Water Today: {water} glasses")
        if st.button("➕ I Drank 1 Glass Water"):
            if w: cur.execute("UPDATE wellness SET water=water+1 WHERE elder=? AND date=?",(elder,today))
            else: cur.execute("INSERT INTO wellness(elder,date,water,movement) VALUES(?,?,1,'')",(elder,today))
            con.commit(); st.rerun()
        move=st.selectbox("🚶 Gentle Movement Today?",["Not yet","Walked 5 min","Walked 10 min","Light Stretching","Yoga"])
        if st.button("Save Movement"):
            if w: cur.execute("UPDATE wellness SET movement=? WHERE elder=? AND date=?",(move,elder,today))
            else: cur.execute("INSERT INTO wellness(elder,date,water,movement) VALUES(?,?,0,?)",(elder,today,move))
            con.commit(); st.success("Movement Saved!")
        # Summary
        cur.execute("SELECT COUNT(*) FROM medicines WHERE elder=? AND date=? AND status='Taken'",(elder,today)); taken=cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM games WHERE elder=? AND date=?",(elder,today)); games_today=cur.fetchone()[0]
        cur.execute("SELECT mood FROM mood WHERE elder=? AND date=?",(elder,today)); mood_today=cur.fetchone()
        c1,c2,c3,c4=st.columns(4); c1.metric("💊 Medicines Taken",taken); c2.metric("💧 Water",water); c3.metric("🎮 Games Today",games_today); c4.metric("😊 Mood",mood_today[0] if mood_today else "Not yet")
        st.markdown("<div class='card'><h3>Today's Reminder</h3><p>💊 Take Medicines | 💧 Drink Water | 🚶 Walk a little | 🎮 Play 1 Game | 😊 Check Mood | 🩺 Health Check</p></div>",unsafe_allow_html=True)
        voice_box("Today remember to take medicines, drink water, walk a little, play a game, and check your mood.")
    # --- Medicines ---
    with tabs[1]:
        st.header("💊 My Medicines - Today")
        voice_box("Here are your medicines for today. Tap Mark as Taken after you take it.")
        cur.execute("SELECT id,name,dosage,time,status FROM medicines WHERE elder=? AND date=?",(elder,today)); meds=cur.fetchall()
        if not meds:
            cur.execute("SELECT id,name,dosage,time,status FROM medicines WHERE elder=? ORDER BY id DESC LIMIT 10",(elder,)); meds=cur.fetchall(); st.caption("Showing recent medicines (Caretaker can add today's schedule)")
        taken_n=sum(1 for m in meds if m[4]=="Taken"); pending_n=sum(1 for m in meds if m[4]=="Pending"); missed_n=sum(1 for m in meds if m[4]=="Missed")
        c1,c2,c3=st.columns(3); c1.metric("✅ Taken",taken_n); c2.metric("⏳ Pending",pending_n); c3.metric("❌ Missed",missed_n)
        for mid,name,dos,tm,status in meds:
            col1,col2=st.columns([3,1])
            col1.markdown(f"<div class='card'><b>💊 {name}</b> - {dos} | ⏰ {tm} | Status: <b>{status}</b></div>",unsafe_allow_html=True)
            if status!="Taken":
                if col2.button(f"✅ Taken",key=f"take_{mid}"):
                    cur.execute("UPDATE medicines SET status='Taken',taken_at=? WHERE id=?",(datetime.datetime.now().strftime("%I:%M %p"),mid)); con.commit(); st.success(f"{name} marked Taken! Caretaker will see it!"); st.rerun()
                if col2.button(f"❌ Missed",key=f"miss_{mid}"):
                    cur.execute("UPDATE medicines SET status='Missed' WHERE id=?",(mid,)); con.commit(); st.rerun()
        st.info("🔔 Reminder: Caretaker added medicines will appear here automatically.")
    # --- Games 12 ---
    with tabs[2]:
        st.header("🎮 Brain Games - 12 Games! Play & Win!")
        voice_box("Choose a game. I will explain how to play. You can win Brain Star!")
        game=st.selectbox("Choose Game",["Memory Match","Word Scramble","Sudoku Easy","Picture Puzzle","Sequence Memory","Spot the Difference","Quiz","Missing Number","Number Matching","Word Matching","Pattern Recognition","Mathematics"])
        level=st.selectbox("Level",["Easy","Medium","Hard"]); hint=st.checkbox("Show Hint?")
        def win_game(msg):
            now=datetime.date.today().strftime("%d %b %Y")
            cur.execute("INSERT INTO games(elder,game,marks,level,date) VALUES(?,?,?,?,?)",(elder,game,100,level,now)); con.commit(); st.success("🎉 CORRECT! "+msg); st.success("🏆 Achievement: Brain Star Unlocked!"); st.balloons()
        if hint: st.info("💡 Hint: Take your time, think slowly, you can do it!")
        # 1 Memory
        if game=="Memory Match":
            st.write("Pair: 🍎 🍌 🍎 🍌 - Which fruit appears 2 times?")
            a=st.selectbox("Answer",["Select","Apple","Banana"],key="g1")
            if st.button("Check",key="b1"):
                if a=="Apple": win_game("Great Memory!")
                else: st.error("Try again!")
        elif game=="Word Scramble":
            st.write("Unscramble: **PPLEA** - Red fruit")
            a=st.text_input("Your Answer",key="g2")
            if st.button("Check",key="b2"):
                if a.strip().lower()=="apple": win_game("Superb!")
                else: st.error("Try again!")
        elif game=="Sudoku Easy":
            st.write("Sudoku Row: 1 _ 3 - What is missing? (1,2,3)")
            a=st.number_input("Missing Number",0,9,0,key="g3")
            if st.button("Check",key="b3"):
                if a==2: win_game("Sudoku Star!")
                else: st.error("Try again!")
        elif game=="Picture Puzzle":
            st.write("Picture: 🐶 🐱 🐶 - Which is different?")
            a=st.selectbox("Answer",["Select","Dog","Cat"],key="g4")
            if st.button("Check",key="b4"):
                if a=="Cat": win_game("Sharp Eyes!")
                else: st.error("Try again!")
        elif game=="Sequence Memory":
            st.write("Sequence: 2 - 5 - 8 - 11 - ? (+3)")
            a=st.number_input("Next?",0,100,0,key="g5")
            if st.button("Check",key="b5"):
                if a==14: win_game("Pattern Cracked!")
                else: st.error("Try again!")
        elif game=="Spot the Difference":
            st.write("🍎🍎🍎🍏 - Which apple is different?")
            a=st.selectbox("Answer",["Select","Green Apple","Red Apple"],key="g6")
            if st.button("Check",key="b6"):
                if a=="Green Apple": win_game("Eagle Eyes!")
                else: st.error("Try again!")
        elif game=="Quiz":
            st.write("How many days in a week?")
            a=st.number_input("Answer",0,20,0,key="g7")
            if st.button("Check",key="b7"):
                if a==7: win_game("Awesome!")
                else: st.error("Try again!")
        elif game=="Missing Number":
            st.write("10, 20, __, 40 - Missing?")
            a=st.number_input("Answer",0,100,0,key="g8")
            if st.button("Check",key="b8"):
                if a==30: win_game("Number Master!")
                else: st.error("Try again!")
        elif game=="Number Matching":
            st.write("Match: 5 + 5 = ?")
            a=st.number_input("Answer",0,50,0,key="g9")
            if st.button("Check",key="b9"):
                if a==10: win_game("Math Star!")
                else: st.error("Try again!")
        elif game=="Word Matching":
            st.write("Match: SUN is to DAY, MOON is to ?")
            a=st.selectbox("Answer",["Select","Night","Morning"],key="g10")
            if st.button("Check",key="b10"):
                if a=="Night": win_game("Smart!")
                else: st.error("Try again!")
        elif game=="Pattern Recognition":
            st.write("Pattern: 🔴 🔵 🔴 🔵 🔴 - Next?")
            a=st.selectbox("Next?",["Select","Red","Blue"],key="g11")
            if st.button("Check",key="b11"):
                if a=="Blue": win_game("Perfect Pattern!")
                else: st.error("Try again!")
        elif game=="Mathematics":
            st.write("What is 15 + 27 = ?")
            a=st.number_input("Answer",0,100,0,key="g12")
            if st.button("Check",key="b12"):
                if a==42: win_game("Math Genius!")
                else: st.error("Try again!")
        cur.execute("SELECT game,marks,level,date FROM games WHERE elder=? ORDER BY id DESC LIMIT 10",(elder,)); grows=cur.fetchall()
        if grows: st.dataframe(pd.DataFrame(grows,columns=["Game","Marks","Level","Date"]),use_container_width=True)
    # --- Health ---
    with tabs[3]:
        st.header("🩺 Health Check-Up")
        voice_box("Record your health today. Blood pressure, pulse, temperature, symptoms.")
        with st.form("health_form"):
            bp=st.text_input("Blood Pressure (e.g. 120/80)"); pulse=st.text_input("Pulse (e.g. 72)"); temp=st.text_input("Temperature (e.g. 98.6 F)"); sugar=st.text_input("Sugar (optional)"); sym=st.text_area("Symptoms"); notes=st.text_area("Health Notes")
            if st.form_submit_button("💾 Save Health Check-Up"):
                today=datetime.date.today().strftime("%d %b %Y"); cur.execute("INSERT INTO health(elder,date,bp,pulse,temp,sugar,symptoms,notes) VALUES(?,?,?,?,?,?,?,?)",(elder,today,bp,pulse,temp,sugar,sym,notes)); con.commit(); st.success("Health Saved! Caretaker can see it!")
        st.subheader("Upcoming Check-Up Reminders")
        cur.execute("SELECT title,date,notes FROM checkups WHERE elder=? ORDER BY id DESC",(elder,)); ups=cur.fetchall()
        if ups:
            for t,d,n in ups: st.info(f"📅 {t} - {d} - {n}")
        else: st.info("No upcoming check-ups. Ask caretaker to add one.")
        cur.execute("SELECT date,bp,pulse,temp,sugar,symptoms FROM health WHERE elder=? ORDER BY id DESC",(elder,)); hrows=cur.fetchall()
        if hrows:
            df=pd.DataFrame(hrows,columns=["Date","BP","Pulse","Temp","Sugar","Symptoms"]); st.dataframe(df,use_container_width=True)
            st.line_chart(df[["Pulse"]].apply(pd.to_numeric,errors="coerce").fillna(0))
            export_csv(df,"Health_History"); export_pdf_text("Health_Report",[f"{r}" for r in hrows])
        else: st.info("No health records yet.")
    # --- Mood ---
    with tabs[4]:
        st.header("😊 How Are You Feeling Today?")
        voice_box("Tap a face to tell us how you feel today.")
        mood_map={"😊 Happy":"Happy","😌 Calm":"Calm","😐 Neutral":"Neutral","😢 Sad":"Sad","😟 Worried":"Worried","😴 Tired":"Tired"}
        cols=st.columns(6)
        chosen=None
        for i,(emoji,label) in enumerate(mood_map.items()):
            if cols[i].button(emoji,key=f"mood_{label}"): chosen=label
        if chosen: st.session_state.mood_choice=chosen
        if st.session_state.get("mood_choice"): st.success(f"You selected: {st.session_state.mood_choice}")
        note=st.text_input("Mood Note (Optional)")
        if st.button("Save My Mood"):
            if st.session_state.get("mood_choice"):
                today=datetime.date.today().strftime("%d %b %Y"); cur.execute("INSERT INTO mood(elder,date,mood,note) VALUES(?,?,?,?)",(elder,today,st.session_state.mood_choice,note)); con.commit(); st.success("Mood Saved! Caretaker can see it!")
            else: st.error("Please tap an emoji first!")
        cur.execute("SELECT date,mood,note FROM mood WHERE elder=? ORDER BY id DESC LIMIT 10",(elder,)); mrows=cur.fetchall()
        if mrows: st.dataframe(pd.DataFrame(mrows,columns=["Date","Mood","Note"]),use_container_width=True)
    # --- Profile ---
    with tabs[5]:
        st.header("👤 My Profile & Settings")
        cur.execute("SELECT name,age,phone,emergency_contact,font_size,voice_rate FROM users WHERE username=?",(elder,)); pr=cur.fetchone()
        st.write(f"**Name:** {pr[0]} | **Age:** {pr[1]} | **Phone:** {pr[2]}")
        st.write(f"**Emergency Contact:** {pr[3]}")
        new_phone=st.text_input("Update Phone",value=pr[2] or ""); new_emerg=st.text_input("Update Emergency Contact",value=pr[3] or "")
        font=st.slider("Font Size (Accessibility)",14,28,pr[4] or 18)
        vrate=st.slider("Voice Speed",0.5,1.5,pr[5] or 0.9)
        notif=st.selectbox("Notification Preference",["All Notifications","Only SOS + Medicines","Silent"])
        if st.button("Save Settings"):
            cur.execute("UPDATE users SET phone=?,emergency_contact=?,font_size=?,voice_rate=? WHERE username=?",(new_phone,new_emerg,font,vrate,elder)); con.commit(); st.success(f"Settings Saved! Font: {font}, Voice Speed: {vrate}, Notifications: {notif}")

# ============================================================
# B. CARETAKER DASHBOARD
# ============================================================
else:
    care=st.session_state.user
    st.markdown(f"<h1>🩺 Caretaker Dashboard - {st.session_state.name}</h1>")
    # Urgent SOS Alerts Top
    cur.execute("SELECT emergencies.id,emergencies.elder,users.name,emergencies.msg,emergencies.time,emergencies.status FROM emergencies JOIN users ON emergencies.elder=users.username JOIN connections ON emergencies.elder=connections.elder WHERE connections.caregiver=? AND emergencies.status='NEW' ORDER BY emergencies.id DESC",(care,))
    alerts=cur.fetchall()
    if alerts:
        st.markdown("<div class='alert-box'><h2>🚨 URGENT SOS ALERTS!</h2></div>",unsafe_allow_html=True)
        for aid,eu,ename,msg,tm,stt in alerts:
            st.error(f"🚨 {ename} ({eu}) - {msg} | {tm} | Status: {stt}")
            if st.button(f"✅ Acknowledge - {ename} {tm}",key=f"ack_{aid}"):
                cur.execute("UPDATE emergencies SET status='Acknowledged',ack_by=? WHERE id=?",(st.session_state.name,aid)); con.commit(); st.success("Acknowledged! Elder will see status updated!"); st.rerun()
    # Connect Elder
    st.markdown("<div class='card'><h2>🔗 Connect Elder</h2><p>Ask Elder for Pairing Code</p></div>",unsafe_allow_html=True)
    code_in=st.text_input("Enter Elder Pairing Code",placeholder="Example: SPOO-4821")
    if st.button("Connect Now"):
        cur.execute("SELECT username,name FROM users WHERE mycode=? AND role='Elder'",(code_in.strip(),)); el=cur.fetchone()
        if el:
            cur.execute("INSERT OR IGNORE INTO connections VALUES(?,?)",(el[0],care)); con.commit(); st.session_state.view_elder=el[0]; st.success(f"Connected to {el[1]}!"); st.rerun()
        else: st.error("Wrong Code!")
    cur.execute("SELECT elder FROM connections WHERE caregiver=?",(care,)); my_elders=cur.fetchall()
    if not my_elders:
        st.info("No elders connected yet. Enter code above to connect.")
        st.stop()
    # Select Elder
    elder_names=[]
    for (eu,) in my_elders:
        cur.execute("SELECT name FROM users WHERE username=?",(eu,)); elder_names.append((eu,cur.fetchone()[0]))
    sel=st.selectbox("Select Elder to Manage",[f"{n} ({u})" for u,n in elder_names])
    view_user=sel.split("(")[-1].replace(")","").strip(); st.session_state.view_elder=view_user
    cur.execute("SELECT name FROM users WHERE username=?",(view_user,)); view_name=cur.fetchone()[0]
    st.markdown(f"<div class='card'><h2>Viewing: {view_name} ({view_user})</h2></div>",unsafe_allow_html=True)
    if st.button(f"Disconnect {view_name}"):
        cur.execute("DELETE FROM connections WHERE elder=? AND caregiver=?",(view_user,care)); con.commit(); st.success("Disconnected"); st.rerun()

    ctabs=st.tabs(["📊 Care Overview","💊 Medicine Management","🎮 Game Monitoring","🩺 Health Monitoring","😊 Mood Monitoring","🚨 Emergency Management","📈 Reports & Analytics","⚙️ Caretaker Settings"])
    today=datetime.date.today().strftime("%d %b %Y")
    # Overview
    with ctabs[0]:
        cur.execute("SELECT COUNT(*) FROM medicines WHERE elder=? AND date=? AND status='Taken'",(view_user,today)); taken=cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM medicines WHERE elder=? AND date=?",(view_user,today)); total_med=cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM games WHERE elder=?",(view_user,)); gcount=cur.fetchone()[0]
        cur.execute("SELECT COALESCE(SUM(marks),0) FROM games WHERE elder=?",(view_user,)); gmarks=cur.fetchone()[0]
        cur.execute("SELECT mood FROM mood WHERE elder=? ORDER BY id DESC LIMIT 1",(view_user,)); last_mood=cur.fetchone()
        cur.execute("SELECT COUNT(*) FROM emergencies WHERE elder=? AND status='NEW'",(view_user,)); pending_alerts=cur.fetchone()[0]
        c1,c2,c3,c4=st.columns(4); c1.metric("💊 Medicines Taken Today",f"{taken}/{total_med}"); c2.metric("🎮 Games Played",gcount); c3.metric("⭐ Total Marks",gmarks); c4.metric("🚨 Pending Alerts",pending_alerts)
        st.write(f"**Latest Mood:** {last_mood[0] if last_mood else 'No mood yet'}")
        cur.execute("SELECT date,bp,pulse,temp FROM health WHERE elder=? ORDER BY id DESC LIMIT 3",(view_user,)); hrs=cur.fetchall()
        if hrs: st.dataframe(pd.DataFrame(hrs,columns=["Date","BP","Pulse","Temp"]),use_container_width=True)
        cur.execute("SELECT game,marks,date FROM games WHERE elder=? ORDER BY id DESC LIMIT 5",(view_user,)); grs=cur.fetchall()
        if grs: st.write("Recent Games:"); st.dataframe(pd.DataFrame(grs,columns=["Game","Marks","Date"]),use_container_width=True)
    # Medicine Management
    with ctabs[1]:
        st.header(f"💊 Medicine Management - {view_name}")
        with st.form("add_med"):
            mname=st.text_input("Medicine Name"); mdos=st.text_input("Dosage (e.g. 1 Tablet)"); mtime=st.time_input("Time",datetime.time(9,0)); mdate=st.text_input("Date",today)
            if st.form_submit_button("➕ Add Medicine"):
                cur.execute("INSERT INTO medicines(elder,name,dosage,time,created_by,status,date) VALUES(?,?,?,?,?,'Pending',?)",(view_user,mname,mdos,str(mtime),st.session_state.name,mdate)); con.commit(); st.success("Medicine Added! Elder will see it!"); st.rerun()
        cur.execute("SELECT id,name,dosage,time,status,date,taken_at,created_by FROM medicines WHERE elder=? ORDER BY id DESC",(view_user,)); mrows=cur.fetchall()
        if mrows:
            df=pd.DataFrame(mrows,columns=["ID","Name","Dosage","Time","Status","Date","Taken At","Given By"]); st.dataframe(df,use_container_width=True); export_csv(df,"Medicine_History")
            st.subheader("Edit / Delete / Mark Administration")
            for mid,name,dos,tm,status,dt,taken,by in mrows:
                cc1,cc2,cc3,cc4=st.columns(4)
                cc1.write(f"{name} - {dos} - {tm} - {status}")
                if cc2.button("✅ Mark Given",key=f"giv_{mid}"): cur.execute("UPDATE medicines SET status='Taken',taken_at=? WHERE id=?",(datetime.datetime.now().strftime("%I:%M %p"),mid)); con.commit(); st.rerun()
                if cc3.button("✏️ Edit to Pending",key=f"ed_{mid}"): cur.execute("UPDATE medicines SET status='Pending' WHERE id=?",(mid,)); con.commit(); st.rerun()
                if cc4.button("🗑️ Delete",key=f"del_{mid}"): cur.execute("DELETE FROM medicines WHERE id=?",(mid,)); con.commit(); st.rerun()
        else: st.info("No medicines yet.")
    # Game Monitoring
    with ctabs[2]:
        st.header(f"🎮 Game Monitoring - {view_name}")
        st.caption("Scores are for brain training progress, NOT medical diagnosis.")
        cur.execute("SELECT game,marks,level,date FROM games WHERE elder=? ORDER BY id DESC",(view_user,)); grows=cur.fetchall()
        if grows:
            df=pd.DataFrame(grows,columns=["Game","Marks","Level","Date"]); st.dataframe(df,use_container_width=True); st.bar_chart(df.groupby("Game")["Marks"].sum()); st.line_chart(df["Marks"]); export_csv(df,"Game_Report")
            st.write("🏆 Achievements:"); st.success(f"Brain Star x {len([r for r in grows if r[1]>=100])} | Total Games: {len(grows)} | Avg Marks: {sum(r[1] for r in grows)/len(grows):.1f}")
        else: st.info("No games yet.")
    # Health Monitoring
    with ctabs[3]:
        st.header(f"🩺 Health Monitoring - {view_name}")
        cur.execute("SELECT date,bp,pulse,temp,sugar,symptoms,notes FROM health WHERE elder=? ORDER BY id DESC",(view_user,)); hrows=cur.fetchall()
        if hrows:
            df=pd.DataFrame(hrows,columns=["Date","BP","Pulse","Temp","Sugar","Symptoms","Notes"]); st.dataframe(df,use_container_width=True); export_csv(df,"Health_Report"); export_pdf_text("Health_Report",[str(r) for r in hrows])
        else: st.info("No health records.")
        st.subheader("Add Upcoming Check-Up Reminder")
        with st.form("checkup"):
            title=st.text_input("Check-Up Title (e.g. Doctor Visit)"); cdate=st.text_input("Date",today); cnotes=st.text_area("Notes")
            if st.form_submit_button("Add Reminder"):
                cur.execute("INSERT INTO checkups(elder,title,date,notes) VALUES(?,?,?,?)",(view_user,title,cdate,cnotes)); con.commit(); st.success("Reminder Added! Elder will see it!")
        cur.execute("SELECT title,date,notes FROM checkups WHERE elder=?",(view_user,)); ups=cur.fetchall()
        if ups: st.dataframe(pd.DataFrame(ups,columns=["Title","Date","Notes"]),use_container_width=True)
    # Mood Monitoring
    with ctabs[4]:
        st.header(f"😊 Mood Monitoring - {view_name}")
        cur.execute("SELECT date,mood,note FROM mood WHERE elder=? ORDER BY id DESC",(view_user,)); mrows=cur.fetchall()
        if mrows:
            df=pd.DataFrame(mrows,columns=["Date","Mood","Note"]); st.dataframe(df,use_container_width=True); st.bar_chart(df["Mood"].value_counts()); export_csv(df,"Mood_Report")
        else: st.info("No mood check-ins.")
    # Emergency Management
    with ctabs[5]:
        st.header("🚨 Emergency Alert Management")
        cur.execute("SELECT id,msg,time,status,ack_by FROM emergencies WHERE elder=? ORDER BY id DESC",(view_user,)); erows=cur.fetchall()
        if erows:
            for eid,msg,tm,status,ack in erows:
                st.write(f"**{tm}** - {msg} - Status: **{status}** - Ack by: {ack or '-'}")
                if status=="NEW":
                    if st.button(f"✅ Acknowledge {tm}",key=f"ack2_{eid}"): cur.execute("UPDATE emergencies SET status='Acknowledged',ack_by=? WHERE id=?",(st.session_state.name,eid)); con.commit(); st.rerun()
                if st.button(f"✔️ Mark Resolved {tm}",key=f"res_{eid}"): cur.execute("UPDATE emergencies SET status='Resolved' WHERE id=?",(eid,)); con.commit(); st.rerun()
            df=pd.DataFrame(erows,columns=["ID","Message","Time","Status","Ack By"]); export_csv(df,"Emergency_Report")
        else: st.info("No emergencies.")
    # Reports
    with ctabs[6]:
        st.header("📈 Reports & Analytics")
        cur.execute("SELECT COUNT(*) FROM medicines WHERE elder=? AND status='Taken'",(view_user,)); taken_all=cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM medicines WHERE elder=?",(view_user,)); total_all=cur.fetchone()[0]
        adherence=(taken_all/total_all*100) if total_all else 0
        st.metric("💊 Medicine Adherence %",f"{adherence:.1f}%")
        cur.execute("SELECT date,COUNT(*) FROM games WHERE elder=? GROUP BY date",(view_user,)); gweek=cur.fetchall()
        if gweek: st.bar_chart(pd.DataFrame(gweek,columns=["Date","Games"]).set_index("Date"))
        cur.execute("SELECT date,mood FROM mood WHERE elder=?",(view_user,)); mood_week=cur.fetchall()
        if mood_week: st.dataframe(pd.DataFrame(mood_week,columns=["Date","Mood"]),use_container_width=True)
        # Combined CSV
        cur.execute("SELECT 'Medicine' as Type, name as Detail, status as Result, date as Date FROM medicines WHERE elder=? UNION ALL SELECT 'Game', game, CAST(marks AS TEXT), date FROM games WHERE elder=? UNION ALL SELECT 'Mood', mood, note, date FROM mood WHERE elder=?",(view_user,view_user,view_user)); allrows=cur.fetchall()
        if allrows:
            df=pd.DataFrame(allrows,columns=["Type","Detail","Result","Date"]); st.dataframe(df,use_container_width=True); export_csv(df,"Full_Weekly_Report"); export_pdf_text("Weekly_Report",[str(r) for r in allrows])
    # Caretaker Settings
    with ctabs[7]:
        st.header("⚙️ Caretaker Settings")
        cur.execute("SELECT name,phone,emergency_contact FROM users WHERE username=?",(care,)); pr=cur.fetchone()
        np=st.text_input("Phone",value=pr[1] or ""); ne=st.text_input("Emergency Contact",value=pr[2] or "")
        notif=st.selectbox("Notifications",["All","Only SOS","Silent"])
        if st.button("Save Caretaker Settings"):
            cur.execute("UPDATE users SET phone=?,emergency_contact=? WHERE username=?",(np,ne,care)); con.commit(); st.success(f"Saved! Notifications: {notif}")
        st.write("**Connected Elders:**")
        for eu,en in elder_names:
            st.write(f"- {en} ({eu})")
