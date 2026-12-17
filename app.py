import streamlit as st
import sqlite3, datetime, random, io
import pandas as pd
import streamlit.components.v1 as comp

st.set_page_config(page_title="CareBridge - Elderly Companion", page_icon="💜", layout="wide")

# ---------- ATTRACTIVE CSS LIKE YOUR PHOTO ----------
st.markdown("""
<style>
.stApp{background:#F6F0FF !important}
.block-container{padding-top:10px !important; max-width:1200px !important}
h1,h2,h3{color:#6D28D9 !important; font-family:'Segoe UI',sans-serif}
.topbar{background:white; padding:18px 22px; border-radius:22px; display:flex; justify-content:space-between; align-items:center; box-shadow:0 4px 20px rgba(0,0,0,0.06); margin-bottom:14px}
.topbar h1{font-size:32px !important; margin:0 !important}
.topbar p{color:#6B7280; margin:0}
.pillbtn button{background:#F3E8FF !important; color:#6D28D9 !important; border:1px solid #E9D5FF !important; border-radius:999px !important; padding:6px 14px !important; font-weight:700 !important}
.fontbtn button{background:white !important; color:#6D28D9 !important; border:1.5px solid #D8B4FE !important; border-radius:12px !important; font-weight:800 !important}
.card{background:white; padding:22px; border-radius:24px; box-shadow:0 4px 18px rgba(0,0,0,0.05); margin-bottom:14px; text-align:left}
.card-icon{font-size:42px; margin-bottom:8px}
.card h3{font-size:22px !important; margin:4px 0 !important; color:#111827 !important}
.card p{color:#6B7280; font-size:15px; margin:0}
.card button{background:#F3E8FF !important; color:#6D28D9 !important; border:none !important; border-radius:12px !important; font-weight:700 !important; width:100% !important; margin-top:12px !important}
.sos-card{background:#FEF2F2; border:2px solid #FECACA; padding:22px; border-radius:24px; text-align:left}
.sos-card button{background:#EF4444 !important; color:white !important; font-weight:800 !important; border-radius:14px !important; width:100% !important; margin-top:12px !important}
.big-title{font-size:36px; font-weight:800; color:#111827}
.sub{color:#6B7280; font-size:16px}
.metric-card{background:white; padding:16px; border-radius:20px; text-align:center; box-shadow:0 3px 12px rgba(0,0,0,0.05)}
.stButton>button{border-radius:14px; font-weight:700}
div[data-testid="stTabs"] button{font-size:16px; font-weight:700}
</style>
""", unsafe_allow_html=True)

# ---------- DB - NO HARDCODED USER ----------
def get_con():
    c=sqlite3.connect("carebridge.db",check_same_thread=False)
    c.execute("CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY,password TEXT,name TEXT,role TEXT,age INTEGER,mycode TEXT,phone TEXT,emergency_contact TEXT,font_size INTEGER DEFAULT 18,voice_rate REAL DEFAULT 0.9)")
    c.execute("CREATE TABLE IF NOT EXISTS medicines(id INTEGER PRIMARY KEY AUTOINCREMENT,elder TEXT,name TEXT,dosage TEXT,time TEXT,created_by TEXT,status TEXT DEFAULT 'Pending',date TEXT,taken_at TEXT)")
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
        cur.execute("UPDATE users SET mycode=? WHERE username=?",(u[:4].upper()+"-"+str(random.randint(1000,9999)),u))
    c.commit(); return c
con=get_con(); cur=con.cursor()

def voice_box(text):
    safe=text.replace('"','').replace("'","")
    html=f"""<div style="background:white;padding:14px;border-radius:20px;text-align:center;border:2px solid #A855F7">
    <h3>🎤 Voice Assistant</h3><p>{safe}</p>
    <button onclick="speak()" style="background:#A855F7;color:white;padding:10px 22px;border:none;border-radius:12px;">🔊 Listen</button>
    <button onclick="listen()" style="background:#EC4899;color:white;padding:10px 22px;border:none;border-radius:12px;">🎙️ Talk</button>
    <button onclick="speechSynthesis.cancel()" style="background:#E5E7EB;padding:10px 18px;border:none;border-radius:12px;">⏹️ Stop</button>
    <p id="heard"></p><label>Speed </label><input type="range" id="sp" min="0.5" max="1.5" step="0.1" value="0.9"><script>
    function speak(){{var u=new SpeechSynthesisUtterance("{safe}");u.rate=parseFloat(document.getElementById('sp').value);speechSynthesis.speak(u);}}
    function listen(){{var r=new (window.SpeechRecognition||window.webkitSpeechRecognition)();r.lang='en-IN';r.start();r.onresult=function(e){{var t=e.results[0][0].transcript;document.getElementById('heard').innerText="You said: "+t;var u=new SpeechSynthesisUtterance("I heard you say "+t);speechSynthesis.speak(u);}};}}
    </script></div>"""
    comp.html(html,height=270)
def export_csv(df,name):
    if df.empty: return st.info("No data")
    buf=io.StringIO(); df.to_csv(buf,index=False); st.download_button(f"Download {name} CSV",buf.getvalue(),f"{name}.csv","text/csv")
def export_pdf(title,lines):
    txt=f"{title}\n"+"="*40+"\n"+"\n".join(lines); st.download_button(f"Download {title} PDF",txt,f"{title}.txt","text/plain")

for k,v in {"user":None,"role":None,"name":"","mycode":"","view_elder":None,"page":"Create Account","show_sos":False,"font":18,"mood_choice":None}.items():
    if k not in st.session_state: st.session_state[k]=v

# ---------- LOGIN / CREATE - NO HARDCODED ----------
if st.session_state.user is None:
    st.markdown("<div style='text-align:center'><h1>💜 CareBridge</h1><p style='color:#6B7280'>Elderly Companion - Create Your Own Account, Then Login!</p></div>",unsafe_allow_html=True)
    c1,c2=st.columns(2)
    if c1.button("📝 CREATE ACCOUNT"): st.session_state.page="Create Account"; st.rerun()
    if c2.button("🔑 LOGIN"): st.session_state.page="Login"; st.rerun()
    if st.session_state.page=="Create Account":
        st.markdown("<div class='card'><h3>📝 Create New Account</h3><p>You can create as many accounts as you want. You choose your own username & password.</p></div>",unsafe_allow_html=True)
        name=st.text_input("Full Name"); nu=st.text_input("Choose Username"); npw=st.text_input("Choose Password",type="password")
        role=st.selectbox("I am a",["Elder","Caregiver"]); age=st.number_input("Age",1,120,65); phone=st.text_input("Phone"); emerg=st.text_input("Emergency Contact Name + Phone")
        if st.button("✅ Create My Account"):
            if not nu.strip() or not npw.strip() or not name.strip(): st.error("Fill Name, Username, Password!")
            else:
                cur.execute("SELECT username FROM users WHERE username=?",(nu.strip(),))
                if cur.fetchone(): st.error("This Username Already Taken! Choose Another!")
                else:
                    code=nu[:4].upper()+"-"+str(random.randint(1000,9999))
                    cur.execute("INSERT INTO users(username,password,name,role,age,mycode,phone,emergency_contact) VALUES(?,?,?,?,?,?,?,?)",(nu.strip(),npw.strip(),name,role,age,code,phone,emerg)); con.commit()
                    st.success("✅ Account Created!"); st.success(f"Your Username: {nu}"); st.success(f"Your Pairing Code: {code}"); st.info("Now Click LOGIN!")
                    st.session_state.page="Login"
    if st.session_state.page=="Login":
        st.markdown("<div class='card'><h3>🔑 Login</h3><p>Only with account YOU created! Random login will NOT work.</p></div>",unsafe_allow_html=True)
        u=st.text_input("Username"); p=st.text_input("Password",type="password")
        if st.button("Login Now"):
            if not u.strip() or not p.strip(): st.error("Enter Username and Password!")
            else:
                cur.execute("SELECT * FROM users WHERE username=? AND password=?",(u.strip(),p.strip())); r=cur.fetchone()
                if r: st.session_state.user=r[0]; st.session_state.role=r[3]; st.session_state.name=r[2]; st.session_state.mycode=r[5]; st.session_state.view_elder=r[0] if r[3]=="Elder" else None; st.rerun()
                else: st.error("❌ Wrong! No Such Account! Please Create Account First!")
    st.stop()

# ---------- SIDEBAR ----------
st.sidebar.markdown(f"### Hello, {st.session_state.name} 👋"); st.sidebar.write(f"Role: **{st.session_state.role}**")
if st.session_state.role=="Elder":
    st.sidebar.markdown(f"<div style='background:#6D28D9;color:white;padding:14px;border-radius:16px;text-align:center'><b>YOUR PAIRING CODE</b><br><span style='font-size:24px'>{st.session_state.mycode}</span></div>",unsafe_allow_html=True)
    st.sidebar.caption("Share this code with Caretaker")
if st.sidebar.button("Logout"):
    for k in ["user","role","name","view_elder"]: st.session_state[k]=None
    st.session_state.page="Login"; st.rerun()

# ============================================================
# A. ELDER DASHBOARD - LIKE PHOTO
# ============================================================
if st.session_state.role=="Elder":
    elder=st.session_state.user; today=datetime.date.today().strftime("%d %b %Y")
    dstr=datetime.date.today().strftime("%A, %B %d, %Y")
    # TOP BAR LIKE PHOTO
    st.markdown(f"""<div class="topbar"><div><h1>Welcome, {st.session_state.name}! 👋</h1><p>{dstr} • Your gentle companion for today</p></div>
    <div style="text-align:right"><p style="font-weight:700;color:#111">🔊 Voice & Text Size</p><p>Pairing Code: <b>{st.session_state.mycode}</b></p></div></div>""",unsafe_allow_html=True)
    # Listen / Read / Stop + Font buttons
    c1,c2,c3,c4,c5,c6=st.columns([1,1,1,0.5,0.5,0.6])
    with c1: 
        if st.button("🔊 Listen"): voice_box(f"Hello {st.session_state.name}. Welcome to CareBridge. Today is {dstr}. Your medicines, games, health, mood and SOS are here.")
    with c2:
        if st.button("📖 Read Page"): voice_box("This page has Home and Routine, Medicines, Brain Games, Health Check Up, Mood Check In, SOS and Profile. Tap any card to open.")
    with c3:
        if st.button("⏹️ Stop"): st.info("Voice Stopped")
    with c4:
        if st.button("A"): st.session_state.font=16
    with c5:
        if st.button("A+"): st.session_state.font=20
    with c6:
        if st.button("A++"): st.session_state.font=26
    st.caption(f"Text Size: {st.session_state.font} • Tap A / A+ / A++ to change size")
    voice_box(f"Hello {st.session_state.name}. I am your companion. Tap any card below.")
    # SOS STATUS
    cur.execute("SELECT msg,time,status,ack_by FROM emergencies WHERE elder=? ORDER BY id DESC LIMIT 2",(elder,))
    for m,t,s,a in cur.fetchall(): st.info(f"🆘 SOS: {m} | {t} | Status: {s} | Ack: {a or 'Waiting...'}")
    # MENU LIKE PHOTO - 2 COLUMNS GRID
    st.markdown("### Choose What You Want To Do Today 👇")
    # Row 1
    r1c1,r1c2=st.columns(2)
    with r1c1:
        st.markdown("<div class='card'><div class='card-icon'>🏠</div><h3>Home & Routine</h3><p>Your daily wellness routine, water, movement and summary</p></div>",unsafe_allow_html=True)
        if st.button("Open Home & Routine",key="open_home"): st.session_state.elder_tab="Home"
    with r1c2:
        st.markdown("<div class='card'><div class='card-icon'>💊</div><h3>Medicines</h3><p>See today's medicines, mark as taken, check pending & missed</p></div>",unsafe_allow_html=True)
        if st.button("Open Medicines",key="open_med"): st.session_state.elder_tab="Medicines"
    r2c1,r2c2=st.columns(2)
    with r2c1:
        st.markdown("<div class='card'><div class='card-icon'>🧩</div><h3>Brain Games (12)</h3><p>12 real playable games - Memory, Snake, Tic-Tac-Toe, Sudoku & more</p></div>",unsafe_allow_html=True)
        if st.button("Play Games",key="open_game"): st.session_state.elder_tab="Games"
    with r2c2:
        st.markdown("<div class='card'><div class='card-icon'>🩺</div><h3>Health Check-Up</h3><p>Record BP, pulse, temperature, symptoms & see history + chart</p></div>",unsafe_allow_html=True)
        if st.button("Open Health",key="open_health"): st.session_state.elder_tab="Health"
    r3c1,r3c2=st.columns(2)
    with r3c1:
        st.markdown("<div class='card'><div class='card-icon'>😊</div><h3>Mood Check-In</h3><p>Tap a face - Happy, Calm, Neutral, Sad, Worried, Tired</p></div>",unsafe_allow_html=True)
        if st.button("Check Mood",key="open_mood"): st.session_state.elder_tab="Mood"
    with r3c2:
        st.markdown("<div class='sos-card'><div class='card-icon'>🆘</div><h3>Emergency SOS & Contacts</h3><p>Large SOS button - Caretaker gets alert instantly</p></div>",unsafe_allow_html=True)
        if st.button("🆘 OPEN SOS",key="open_sos"): st.session_state.elder_tab="SOS"
    r4c1,r4c2=st.columns(2)
    with r4c1:
        st.markdown("<div class='card'><div class='card-icon'>👤</div><h3>Profile & Settings</h3><p>Profile, emergency contacts, font size, voice & notifications</p></div>",unsafe_allow_html=True)
        if st.button("Open Profile",key="open_prof"): st.session_state.elder_tab="Profile"
    with r4c2:
        st.markdown("<div class='card'><div class='card-icon'>🎤</div><h3>Voice Assistant</h3><p>Listen to medicines, instructions, notifications - Speak aloud</p></div>",unsafe_allow_html=True)
        if st.button("Open Voice Assistant",key="open_voice"): st.session_state.elder_tab="Voice"
    if "elder_tab" not in st.session_state: st.session_state.elder_tab="Home"
    st.markdown(f"## 📂 Opened: {st.session_state.elder_tab}")
    # ===== HOME =====
    if st.session_state.elder_tab=="Home":
        st.markdown("<div class='card'><h3>🌞 Daily Wellness Routine</h3><p>Medicine • Water • Movement • Game • Mood • Health</p></div>",unsafe_allow_html=True)
        cur.execute("SELECT water,movement FROM wellness WHERE elder=? AND date=?",(elder,today)); w=cur.fetchone(); water=w[0] if w else 0
        st.write(f"💧 Water Today: {water} glasses")
        if st.button("➕ I Drank 1 Glass Water"):
            if w: cur.execute("UPDATE wellness SET water=water+1 WHERE elder=? AND date=?",(elder,today))
            else: cur.execute("INSERT INTO wellness(elder,date,water,movement) VALUES(?,?,1,'')",(elder,today))
            con.commit(); st.rerun()
        move=st.selectbox("🚶 Gentle Movement?",["Not yet","Walked 5 min","Walked 10 min","Light Stretching","Yoga"])
        if st.button("Save Movement"):
            if w: cur.execute("UPDATE wellness SET movement=? WHERE elder=? AND date=?",(move,elder,today))
            else: cur.execute("INSERT INTO wellness(elder,date,water,movement) VALUES(?,?,0,?)",(elder,today,move))
            con.commit(); st.success("Movement Saved!")
        cur.execute("SELECT COUNT(*) FROM medicines WHERE elder=? AND date=? AND status='Taken'",(elder,today)); taken=cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM games WHERE elder=? AND date=?",(elder,today)); gt=cur.fetchone()[0]
        cur.execute("SELECT mood FROM mood WHERE elder=? AND date=?",(elder,today)); mt=cur.fetchone()
        cc1,cc2,cc3,cc4=st.columns(4)
        cc1.markdown(f"<div class='metric-card'><h2>{taken}</h2><p>💊 Medicines Taken</p></div>",unsafe_allow_html=True); cc2.markdown(f"<div class='metric-card'><h2>{water}</h2><p>💧 Water</p></div>",unsafe_allow_html=True); cc3.markdown(f"<div class='metric-card'><h2>{gt}</h2><p>🎮 Games Today</p></div>",unsafe_allow_html=True); cc4.markdown(f"<div class='metric-card'><h2>{mt[0] if mt else '—'}</h2><p>😊 Mood</p></div>",unsafe_allow_html=True)
    # ===== MEDICINES =====
    if st.session_state.elder_tab=="Medicines":
        st.markdown("<div class='card'><h3>💊 My Medicines - Today</h3><p>Tap Mark as Taken after you take it</p></div>",unsafe_allow_html=True)
        voice_box("Here are your medicines. Tap Mark as Taken after you take it.")
        cur.execute("SELECT id,name,dosage,time,status FROM medicines WHERE elder=? AND date=?",(elder,today)); meds=cur.fetchall()
        if not meds: cur.execute("SELECT id,name,dosage,time,status FROM medicines WHERE elder=? ORDER BY id DESC LIMIT 10",(elder,)); meds=cur.fetchall()
        tn=sum(1 for m in meds if m[4]=="Taken"); pn=sum(1 for m in meds if m[4]=="Pending"); mn=sum(1 for m in meds if m[4]=="Missed")
        cc1,cc2,cc3=st.columns(3); cc1.metric("✅ Taken",tn); cc2.metric("⏳ Pending",pn); cc3.metric("❌ Missed",mn)
        for mid,name,dos,tm,status in meds:
            col1,col2=st.columns([3,1]); col1.markdown(f"<div class='card'><b>💊 {name}</b> - {dos} | ⏰ {tm} | Status: <b>{status}</b></div>",unsafe_allow_html=True)
            if status!="Taken":
                if col2.button("✅ Taken",key=f"take_{mid}"):
                    cur.execute("UPDATE medicines SET status='Taken',taken_at=? WHERE id=?",(datetime.datetime.now().strftime("%I:%M %p"),mid)); con.commit(); st.success(f"{name} Taken! Caretaker will see!"); st.rerun()
                if col2.button("❌ Missed",key=f"miss_{mid}"):
                    cur.execute("UPDATE medicines SET status='Missed' WHERE id=?",(mid,)); con.commit(); st.rerun()
    # ===== REAL GAMES =====
    if st.session_state.elder_tab=="Games":
        st.markdown("<div class='card'><h3>🎮 Brain Games - 12 Real Games!</h3><p>Real play - Flip cards, Snake, Tic-Tac-Toe, Sudoku & more!</p></div>",unsafe_allow_html=True)
        voice_box("Choose a game. Play for real. You can win Brain Star!")
        def save_game_score(gname,marks):
            cur.execute("INSERT INTO games(elder,game,marks,level,date) VALUES(?,?,?,?,?)",(elder,gname,marks,"Easy",today)); con.commit()
        game=st.selectbox("Choose Real Game",["1. Memory Match - Flip Cards","2. Snake Game - Real Snake","3. Tic-Tac-Toe","4. Word Scramble","5. Sudoku","6. Sequence Memory","7. Spot The Difference","8. Quiz","9. Missing Number","10. Number Matching","11. Word Matching","12. Mathematics"])
        if game.startswith("1."):
            st.subheader("🃏 Memory Match - Tap Card To Flip!")
            if "mem_board" not in st.session_state or st.button("🔄 New Game"):
                cards=["🍎","🍎","🍌","🍌","🍇","🍇","🍓","🍓"]; random.shuffle(cards); st.session_state.mem_board=cards; st.session_state.mem_flipped=[]; st.session_state.mem_matched=[]; st.session_state.mem_moves=0
            cols=st.columns(4)
            for i,card in enumerate(st.session_state.mem_board):
                if i in st.session_state.mem_matched: cols[i%4].button(f"{card} ✅",key=f"mem_{i}",disabled=True)
                elif i in st.session_state.mem_flipped: cols[i%4].button(card,key=f"mem_{i}",disabled=True)
                else:
                    if cols[i%4].button("❓",key=f"mem_{i}"):
                        st.session_state.mem_flipped.append(i); st.session_state.mem_moves+=1
                        if len(st.session_state.mem_flipped)==2:
                            a,b=st.session_state.mem_flipped
                            if st.session_state.mem_board[a]==st.session_state.mem_board[b]: st.session_state.mem_matched.extend([a,b]); st.success("🎉 MATCH!")
                            else: st.error("Not Match!")
                            st.session_state.mem_flipped=[]
                        st.rerun()
            st.write(f"Moves: {st.session_state.mem_moves} | Matched: {len(st.session_state.mem_matched)//2}/4")
            if len(st.session_state.mem_matched)==8:
                st.balloons(); st.success("🏆 YOU WON!")
                if st.button("Save Score 100"): save_game_score("Memory Match",100); st.success("Saved! Caretaker Can See!")
        elif game.startswith("2."):
            st.subheader("🐍 Real Snake - Arrow Keys!")
            comp.html("""<div style="text-align:center"><p>Score: <span id="sc">0</span></p><canvas id="c" width="300" height="300" style="background:#111;border-radius:15px"></canvas><br><button onclick="start()">▶️ Start Snake</button><p>Use Arrow Keys!</p></div><script>var cv=document.getElementById('c'),ctx=cv.getContext('2d'),snake,food,dir,score,iv;function start(){snake=[{x:150,y:150},{x:130,y:150}];food={x:100,y:100};dir={x:20,y:0};score=0;clearInterval(iv);iv=setInterval(draw,150);}document.onkeydown=function(e){if(e.key=='ArrowUp')dir={x:0,y:-20};if(e.key=='ArrowDown')dir={x:0,y:20};if(e.key=='ArrowLeft')dir={x:-20,y:0};if(e.key=='ArrowRight')dir={x:20,y:0};}function draw(){var h={x:snake[0].x+dir.x,y:snake[0].y+dir.y};if(h.x<0||h.x>=300||h.y<0||h.y>=300){clearInterval(iv);alert('Game Over! Score: '+score);return;}snake.unshift(h);if(h.x==food.x&&h.y==food.y){score+=10;document.getElementById('sc').innerText=score;food={x:Math.floor(Math.random()*15)*20,y:Math.floor(Math.random()*15)*20};}else snake.pop();ctx.fillStyle='#111';ctx.fillRect(0,0,300,300);ctx.fillStyle='red';ctx.fillRect(food.x,food.y,20,20);ctx.fillStyle='lime';snake.forEach(s=>ctx.fillRect(s.x,s.y,18,18));}</script>""",height=430)
            if st.button("I Played Snake - Save 80"): save_game_score("Snake Game",80); st.success("Saved!")
        elif game.startswith("3."):
            st.subheader("❌⭕ Tic-Tac-Toe - You Are ❌")
            if "ttt" not in st.session_state or st.button("🔄 New Game"): st.session_state.ttt=[""]*9; st.session_state.ttt_over=False
            cols=st.columns(3)
            for i in range(9):
                if cols[i%3].button(st.session_state.ttt[i] or " ",key=f"ttt_{i}"):
                    if st.session_state.ttt[i]=="" and not st.session_state.ttt_over:
                        st.session_state.ttt[i]="❌"; empty=[j for j,v in enumerate(st.session_state.ttt) if v==""]
                        if empty: st.session_state.ttt[random.choice(empty)]="⭕"
                        st.rerun()
            w=[[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]]
            for a,b,c in w:
                if st.session_state.ttt[a]!="" and st.session_state.ttt[a]==st.session_state.ttt[b]==st.session_state.ttt[c]:
                    st.success(f"{st.session_state.ttt[a]} WINS!"); st.session_state.ttt_over=True
                    if st.session_state.ttt[a]=="❌" and st.button("Save Win 100"): save_game_score("Tic-Tac-Toe",100)
            if "" not in st.session_state.ttt and not st.session_state.ttt_over: st.info("Draw!")
        elif game.startswith("4."):
            st.subheader("🔤 Word Scramble")
            if "scr_word" not in st.session_state or st.button("New Word"):
                word=random.choice(["APPLE","MANGO","BANANA","ORANGE","GRAPES"]); lst=list(word); random.shuffle(lst); st.session_state.scr_word=word; st.session_state.scr_mix="".join(lst)
            st.markdown(f"### Scrambled: **{' '.join(st.session_state.scr_mix)}** (Fruit)")
            ans=st.text_input("Type Correct Word")
            if st.button("Check Word"):
                if ans.strip().upper()==st.session_state.scr_word: st.success("🎉 CORRECT!"); st.balloons(); save_game_score("Word Scramble",100)
                else: st.error("Try Again!")
        elif game.startswith("5."):
            st.subheader("🔢 Sudoku"); st.write("Row: 1 | ? | 3 | 4 -> ? = 2"); st.write("Row: 5 | 6 | ? | 8 -> ? = 7")
            a=st.number_input("First ?",0,9,0); b=st.number_input("Second ?",0,9,0)
            if st.button("Check Sudoku"):
                if a==2 and b==7: st.success("🎉 Solved!"); save_game_score("Sudoku",100)
                else: st.error("Try Again!")
        elif game.startswith("6."):
            st.subheader("🔢 Sequence Memory")
            if "seq" not in st.session_state or st.button("New Sequence"):
                s=random.randint(2,5); step=random.randint(2,4); st.session_state.seq=[s+i*step for i in range(4)]; st.session_state.seq_ans=st.session_state.seq[-1]+step
            st.markdown(f"### {' - '.join(map(str,st.session_state.seq))} - ?")
            ans=st.number_input("Next?",0,100,0)
            if st.button("Check Sequence"):
                if ans==st.session_state.seq_ans: st.success("🎉 Perfect!"); save_game_score("Sequence Memory",100)
                else: st.error("Try Again!")
        elif game.startswith("7."):
            st.subheader("👀 Spot The Difference!"); st.markdown("### 🍎 🍎 🍎 🍏 🍎 🍎")
            pos=st.selectbox("Which Position?",["Select","1","2","3","4","5","6"])
            if st.button("Check"):
                if pos=="4": st.success("🎉 Found It!"); save_game_score("Spot Difference",100)
                else: st.error("Look Carefully!")
        elif game.startswith("8."):
            st.subheader("🧠 Quiz")
            q1=st.radio("1. Days in a week?",["5","7","10"]); q2=st.radio("2. Sun Color?",["Yellow","Blue","Green"]); q3=st.radio("3. 10+10=?",["10","20","30"])
            if st.button("Submit Quiz"):
                sc=(q1=="7")+(q2=="Yellow")+(q3=="20"); st.success(f"You Got {sc}/3!")
                if sc==3: save_game_score("Quiz",100); st.balloons()
        elif game.startswith("9."):
            st.subheader("🔢 Missing Number"); st.write("10, 20, __, 40, 50")
            a=st.number_input("Missing?",0,100,0)
            if st.button("Check"):
                if a==30: st.success("Correct!"); save_game_score("Missing Number",100)
                else: st.error("Try Again!")
        elif game.startswith("10."):
            st.subheader("🔢 Number Matching")
            x=random.randint(5,20); y=random.randint(5,20); st.write(f"What is {x} + {y} = ?")
            a=st.number_input("Answer",0,100,0)
            if st.button("Check"):
                if a==x+y: st.success("Correct!"); save_game_score("Number Matching",100)
                else: st.error("Try Again!")
        elif game.startswith("11."):
            st.subheader("🔤 Word Matching"); st.write("SUN is to DAY, MOON is to ?")
            a=st.selectbox("Choose",["Select","NIGHT","MORNING"])
            if st.button("Check"):
                if a=="NIGHT": st.success("Correct!"); save_game_score("Word Matching",100)
                else: st.error("Try Again!")
        elif game.startswith("12."):
            st.subheader("➗ Mathematics Race")
            x=random.randint(10,30); y=random.randint(5,15); st.write(f"What is {x} + {y} = ?")
            a=st.number_input("Answer",0,100,0)
            if st.button("Check"):
                if a==x+y: st.success("Math Genius!"); save_game_score("Mathematics",100)
                else: st.error("Try Again!")
        st.markdown("---"); st.subheader("🏆 My Scores")
        cur.execute("SELECT game,marks,date FROM games WHERE elder=? ORDER BY id DESC LIMIT 10",(elder,)); rows=cur.fetchall()
        if rows: st.dataframe(pd.DataFrame(rows,columns=["Game","Marks","Date"]),use_container_width=True)
    # ===== HEALTH =====
    if st.session_state.elder_tab=="Health":
        st.markdown("<div class='card'><h3>🩺 Health Check-Up</h3><p>Record BP, Pulse, Temp, Symptoms</p></div>",unsafe_allow_html=True)
        voice_box("Record your health. Blood pressure, pulse, temperature.")
        with st.form("health_form"):
            bp=st.text_input("Blood Pressure (e.g. 120/80)"); pulse=st.text_input("Pulse"); temp=st.text_input("Temperature"); sugar=st.text_input("Sugar (optional)"); sym=st.text_area("Symptoms"); notes=st.text_area("Health Notes")
            if st.form_submit_button("💾 Save Health Check-Up"):
                cur.execute("INSERT INTO health(elder,date,bp,pulse,temp,sugar,symptoms,notes) VALUES(?,?,?,?,?,?,?,?)",(elder,today,bp,pulse,temp,sugar,sym,notes)); con.commit(); st.success("Health Saved! Caretaker can see!")
        st.subheader("Upcoming Check-Up Reminders")
        cur.execute("SELECT title,date,notes FROM checkups WHERE elder=? ORDER BY id DESC",(elder,))
        for t,d,n in cur.fetchall(): st.info(f"📅 {t} - {d} - {n}")
        cur.execute("SELECT date,bp,pulse,temp,sugar,symptoms FROM health WHERE elder=? ORDER BY id DESC",(elder,)); hrows=cur.fetchall()
        if hrows:
            df=pd.DataFrame(hrows,columns=["Date","BP","Pulse","Temp","Sugar","Symptoms"]); st.dataframe(df,use_container_width=True); st.line_chart(df[["Pulse"]].apply(pd.to_numeric,errors="coerce").fillna(0)); export_csv(df,"Health_History"); export_pdf("Health_Report",[str(r) for r in hrows])
    # ===== MOOD =====
    if st.session_state.elder_tab=="Mood":
        st.markdown("<div class='card'><h3>😊 Mood Check-In</h3><p>Tap a face - How are you feeling?</p></div>",unsafe_allow_html=True)
        voice_box("Tap a face to tell us how you feel today.")
        mood_map={"😊 Happy":"Happy","😌 Calm":"Calm","😐 Neutral":"Neutral","😢 Sad":"Sad","😟 Worried":"Worried","😴 Tired":"Tired"}
        cols=st.columns(6)
        for i,(em,label) in enumerate(mood_map.items()):
            if cols[i].button(em,key=f"mood_{label}"): st.session_state.mood_choice=label
        if st.session_state.mood_choice: st.success(f"You selected: {st.session_state.mood_choice}")
        note=st.text_input("Mood Note (Optional)")
        if st.button("Save My Mood"):
            if st.session_state.mood_choice: cur.execute("INSERT INTO mood(elder,date,mood,note) VALUES(?,?,?,?)",(elder,today,st.session_state.mood_choice,note)); con.commit(); st.success("Mood Saved! Caretaker can see!")
            else: st.error("Tap an emoji first!")
        cur.execute("SELECT date,mood,note FROM mood WHERE elder=? ORDER BY id DESC LIMIT 10",(elder,)); mrows=cur.fetchall()
        if mrows: st.dataframe(pd.DataFrame(mrows,columns=["Date","Mood","Note"]),use_container_width=True)
    # ===== SOS =====
    if st.session_state.elder_tab=="SOS":
        st.markdown("<div class='sos-card'><h2>🆘 Emergency SOS</h2><p>Press SOS - Caretaker gets alert instantly. Confirmation required.</p></div>",unsafe_allow_html=True)
        cur.execute("SELECT emergency_contact FROM users WHERE username=?",(elder,)); ec=cur.fetchone()
        st.info(f"📞 Emergency Contact: {ec[0] if ec else 'Not set - Add in Profile'}")
        if st.button("🆘 EMERGENCY SOS - PRESS FOR HELP",key="sos_big2"): st.session_state.show_sos=True
        if st.session_state.show_sos:
            st.warning("Are you sure? Caretaker will get alert!")
            msg=st.text_area("What happened? (Optional)")
            cc1,cc2=st.columns(2)
            if cc1.button("✅ YES, SEND SOS NOW"):
                now=datetime.datetime.now().strftime("%d %b %Y, %I:%M %p")
                if not msg: msg="Elder pressed SOS - Needs Help!"
                cur.execute("INSERT INTO emergencies(elder,msg,time,status) VALUES(?,?,?,'NEW')",(elder,msg,now)); con.commit(); st.success("SOS SENT!"); st.balloons(); st.session_state.show_sos=False; st.rerun()
            if cc2.button("❌ Cancel"): st.session_state.show_sos=False; st.rerun()
        cur.execute("SELECT msg,time,status,ack_by FROM emergencies WHERE elder=? ORDER BY id DESC LIMIT 5",(elder,))
        for m,t,s,a in cur.fetchall(): st.write(f"🆘 {m} | {t} | {s} | Ack: {a or 'Waiting'}")
    # ===== PROFILE =====
    if st.session_state.elder_tab=="Profile":
        st.markdown("<div class='card'><h3>👤 Profile & Settings</h3></div>",unsafe_allow_html=True)
        cur.execute("SELECT name,age,phone,emergency_contact,font_size,voice_rate FROM users WHERE username=?",(elder,)); pr=cur.fetchone()
        st.write(f"**Name:** {pr[0]} | **Age:** {pr[1]} | **Phone:** {pr[2]}"); st.write(f"**Emergency Contact:** {pr[3]}")
        new_phone=st.text_input("Update Phone",value=pr[2] or ""); new_emerg=st.text_input("Update Emergency Contact",value=pr[3] or "")
        font=st.slider("Font Size (Accessibility)",14,28,pr[4] or 18); vrate=st.slider("Voice Speed",0.5,1.5,pr[5] or 0.9)
        notif=st.selectbox("Notifications",["All Notifications","Only SOS + Medicines","Silent"])
        if st.button("Save Settings"):
            cur.execute("UPDATE users SET phone=?,emergency_contact=?,font_size=?,voice_rate=? WHERE username=?",(new_phone,new_emerg,font,vrate,elder)); con.commit(); st.success(f"Saved! Font: {font}, Voice: {vrate}, Notif: {notif}")
    # ===== VOICE =====
    if st.session_state.elder_tab=="Voice":
        st.markdown("<div class='card'><h3>🎤 Voice Assistant</h3><p>Listen to everything - Medicines, Games, Health, SOS</p></div>",unsafe_allow_html=True)
        voice_box("Hello. I can read your medicines, explain games, read notifications and guide you. Tap Listen to hear me.")
        cur.execute("SELECT name,time FROM medicines WHERE elder=? AND date=?",(elder,today))
        for n,t in cur.fetchall(): voice_box(f"Medicine: {n} at {t}. Please take it on time.")

# ============================================================
# B. CARETAKER DASHBOARD - PROFESSIONAL
# ============================================================
else:
    care=st.session_state.user; today=datetime.date.today().strftime("%d %b %Y")
    st.markdown(f"<div class='topbar'><div><h1>🩺 Caretaker Dashboard</h1><p>Welcome, {st.session_state.name} • Manage your elders</p></div><div><p>{today}</p></div></div>",unsafe_allow_html=True)
    cur.execute("SELECT emergencies.id,emergencies.elder,users.name,emergencies.msg,emergencies.time,emergencies.status FROM emergencies JOIN users ON emergencies.elder=users.username JOIN connections ON emergencies.elder=connections.elder WHERE connections.caregiver=? AND emergencies.status='NEW' ORDER BY emergencies.id DESC",(care,))
    alerts=cur.fetchall()
    if alerts:
        st.markdown("<div style='background:#FEE2E2;border:3px solid #EF4444;padding:16px;border-radius:20px;text-align:center'><h2>🚨 URGENT SOS ALERTS!</h2></div>",unsafe_allow_html=True)
        for aid,eu,ename,msg,tm,stt in alerts:
            st.error(f"🚨 {ename} ({eu}) - {msg} | {tm} | {stt}")
            if st.button(f"✅ Acknowledge - {ename} {tm}",key=f"ack_{aid}"):
                cur.execute("UPDATE emergencies SET status='Acknowledged',ack_by=? WHERE id=?",(st.session_state.name,aid)); con.commit(); st.success("Acknowledged! Elder will see!"); st.rerun()
    st.markdown("<div class='card'><h3>🔗 Connect Elder</h3><p>Ask Elder for Pairing Code</p></div>",unsafe_allow_html=True)
    code_in=st.text_input("Enter Elder Pairing Code")
    if st.button("Connect Now"):
        cur.execute("SELECT username,name FROM users WHERE mycode=? AND role='Elder'",(code_in.strip(),)); el=cur.fetchone()
        if el: cur.execute("INSERT OR IGNORE INTO connections VALUES(?,?)",(el[0],care)); con.commit(); st.session_state.view_elder=el[0]; st.success(f"Connected to {el[1]}!"); st.rerun()
        else: st.error("Wrong Code!")
    cur.execute("SELECT elder FROM connections WHERE caregiver=?",(care,)); my_elders=cur.fetchall()
    if not my_elders: st.info("No elders connected yet. Enter code above."); st.stop()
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
    with ctabs[0]:
        cur.execute("SELECT COUNT(*) FROM medicines WHERE elder=? AND date=? AND status='Taken'",(view_user,today)); taken=cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM medicines WHERE elder=? AND date=?",(view_user,today)); total_med=cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM games WHERE elder=?",(view_user,)); gcount=cur.fetchone()[0]
        cur.execute("SELECT COALESCE(SUM(marks),0) FROM games WHERE elder=?",(view_user,)); gmarks=cur.fetchone()[0]
        cur.execute("SELECT mood FROM mood WHERE elder=? ORDER BY id DESC LIMIT 1",(view_user,)); lm=cur.fetchone()
        cur.execute("SELECT COUNT(*) FROM emergencies WHERE elder=? AND status='NEW'",(view_user,)); pa=cur.fetchone()[0]
        c1,c2,c3,c4=st.columns(4); c1.metric("💊 Medicines Taken",f"{taken}/{total_med}"); c2.metric("🎮 Games",gcount); c3.metric("⭐ Total Marks",gmarks); c4.metric("🚨 Pending Alerts",pa)
        st.write(f"**Latest Mood:** {lm[0] if lm else 'No mood yet'}")
        cur.execute("SELECT date,bp,pulse,temp FROM health WHERE elder=? ORDER BY id DESC LIMIT 3",(view_user,)); hrs=cur.fetchall()
        if hrs: st.dataframe(pd.DataFrame(hrs,columns=["Date","BP","Pulse","Temp"]),use_container_width=True)
        cur.execute("SELECT game,marks,date FROM games WHERE elder=? ORDER BY id DESC LIMIT 5",(view_user,)); grs=cur.fetchall()
        if grs: st.dataframe(pd.DataFrame(grs,columns=["Game","Marks","Date"]),use_container_width=True)
    with ctabs[1]:
        st.header(f"💊 Medicine Management - {view_name}")
        with st.form("add_med"):
            mname=st.text_input("Medicine Name"); mdos=st.text_input("Dosage"); mtime=st.time_input("Time",datetime.time(9,0)); mdate=st.text_input("Date",today)
            if st.form_submit_button("➕ Add Medicine"):
                cur.execute("INSERT INTO medicines(elder,name,dosage,time,created_by,status,date) VALUES(?,?,?,?,?,'Pending',?)",(view_user,mname,mdos,str(mtime),st.session_state.name,mdate)); con.commit(); st.success("Added! Elder will see!"); st.rerun()
        cur.execute("SELECT id,name,dosage,time,status,date,taken_at,created_by FROM medicines WHERE elder=? ORDER BY id DESC",(view_user,)); mrows=cur.fetchall()
        if mrows:
            df=pd.DataFrame(mrows,columns=["ID","Name","Dosage","Time","Status","Date","Taken At","Given By"]); st.dataframe(df,use_container_width=True); export_csv(df,"Medicine_History")
            for mid,name,dos,tm,status,dt,taken,by in mrows:
                cc1,cc2,cc3,cc4=st.columns(4); cc1.write(f"{name} - {dos} - {tm} - {status}")
                if cc2.button("✅ Mark Given",key=f"giv_{mid}"): cur.execute("UPDATE medicines SET status='Taken',taken_at=? WHERE id=?",(datetime.datetime.now().strftime("%I:%M %p"),mid)); con.commit(); st.rerun()
                if cc3.button("✏️ Pending",key=f"ed_{mid}"): cur.execute("UPDATE medicines SET status='Pending' WHERE id=?",(mid,)); con.commit(); st.rerun()
                if cc4.button("🗑️ Delete",key=f"del_{mid}"): cur.execute("DELETE FROM medicines WHERE id=?",(mid,)); con.commit(); st.rerun()
    with ctabs[2]:
        st.header(f"🎮 Game Monitoring - {view_name}"); st.caption("Scores are for brain training progress, NOT medical diagnosis.")
        cur.execute("SELECT game,marks,level,date FROM games WHERE elder=? ORDER BY id DESC",(view_user,)); grows=cur.fetchall()
        if grows:
            df=pd.DataFrame(grows,columns=["Game","Marks","Level","Date"]); st.dataframe(df,use_container_width=True); st.bar_chart(df.groupby("Game")["Marks"].sum()); st.line_chart(df["Marks"]); export_csv(df,"Game_Report")
            st.success(f"Brain Star x {len([r for r in grows if r[1]>=100])} | Total: {len(grows)} | Avg: {sum(r[1] for r in grows)/len(grows):.1f}")
        else: st.info("No games yet.")
    with ctabs[3]:
        st.header(f"🩺 Health Monitoring - {view_name}")
        cur.execute("SELECT date,bp,pulse,temp,sugar,symptoms,notes FROM health WHERE elder=? ORDER BY id DESC",(view_user,)); hrows=cur.fetchall()
        if hrows:
            df=pd.DataFrame(hrows,columns=["Date","BP","Pulse","Temp","Sugar","Symptoms","Notes"]); st.dataframe(df,use_container_width=True); export_csv(df,"Health_Report"); export_pdf("Health_Report",[str(r) for r in hrows])
        else: st.info("No health records.")
        st.subheader("Add Upcoming Check-Up Reminder")
        with st.form("checkup"):
            title=st.text_input("Check-Up Title"); cdate=st.text_input("Date",today); cnotes=st.text_area("Notes")
            if st.form_submit_button("Add Reminder"):
                cur.execute("INSERT INTO checkups(elder,title,date,notes) VALUES(?,?,?,?)",(view_user,title,cdate,cnotes)); con.commit(); st.success("Reminder Added! Elder will see!")
        cur.execute("SELECT title,date,notes FROM checkups WHERE elder=?",(view_user,)); ups=cur.fetchall()
        if ups: st.dataframe(pd.DataFrame(ups,columns=["Title","Date","Notes"]),use_container_width=True)
    with ctabs[4]:
        st.header(f"😊 Mood Monitoring - {view_name}")
        cur.execute("SELECT date,mood,note FROM mood WHERE elder=? ORDER BY id DESC",(view_user,)); mrows=cur.fetchall()
        if mrows:
            df=pd.DataFrame(mrows,columns=["Date","Mood","Note"]); st.dataframe(df,use_container_width=True); st.bar_chart(df["Mood"].value_counts()); export_csv(df,"Mood_Report")
        else: st.info("No mood check-ins.")
    with ctabs[5]:
        st.header("🚨 Emergency Alert Management")
        cur.execute("SELECT id,msg,time,status,ack_by FROM emergencies WHERE elder=? ORDER BY id DESC",(view_user,)); erows=cur.fetchall()
        if erows:
            for eid,msg,tm,status,ack in erows:
                st.write(f"**{tm}** - {msg} - Status: **{status}** - Ack: {ack or '-'}")
                if status=="NEW" and st.button(f"✅ Acknowledge {tm}",key=f"ack2_{eid}"): cur.execute("UPDATE emergencies SET status='Acknowledged',ack_by=? WHERE id=?",(st.session_state.name,eid)); con.commit(); st.rerun()
                if st.button(f"✔️ Mark Resolved {tm}",key=f"res_{eid}"): cur.execute("UPDATE emergencies SET status='Resolved' WHERE id=?",(eid,)); con.commit(); st.rerun()
            df=pd.DataFrame(erows,columns=["ID","Message","Time","Status","Ack By"]); export_csv(df,"Emergency_Report")
        else: st.info("No emergencies.")
    with ctabs[6]:
        st.header("📈 Reports & Analytics")
        cur.execute("SELECT COUNT(*) FROM medicines WHERE elder=? AND status='Taken'",(view_user,)); taken_all=cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM medicines WHERE elder=?",(view_user,)); total_all=cur.fetchone()[0]
        adh=(taken_all/total_all*100) if total_all else 0; st.metric("💊 Medicine Adherence %",f"{adh:.1f}%")
        cur.execute("SELECT date,COUNT(*) FROM games WHERE elder=? GROUP BY date",(view_user,)); gweek=cur.fetchall()
        if gweek: st.bar_chart(pd.DataFrame(gweek,columns=["Date","Games"]).set_index("Date"))
        cur.execute("SELECT 'Medicine',name,status,date FROM medicines WHERE elder=? UNION ALL SELECT 'Game',game,CAST(marks AS TEXT),date FROM games WHERE elder=? UNION ALL SELECT 'Mood',mood,note,date FROM mood WHERE elder=?",(view_user,view_user,view_user)); allrows=cur.fetchall()
        if allrows:
            df=pd.DataFrame(allrows,columns=["Type","Detail","Result","Date"]); st.dataframe(df,use_container_width=True); export_csv(df,"Full_Weekly_Report"); export_pdf("Weekly_Report",[str(r) for r in allrows])
    with ctabs[7]:
        st.header("⚙️ Caretaker Settings")
        cur.execute("SELECT name,phone,emergency_contact FROM users WHERE username=?",(care,)); pr=cur.fetchone()
        np=st.text_input("Phone",value=pr[1] or ""); ne=st.text_input("Emergency Contact",value=pr[2] or "")
        notif=st.selectbox("Notifications",["All","Only SOS","Silent"])
        if st.button("Save Caretaker Settings"):
            cur.execute("UPDATE users SET phone=?,emergency_contact=? WHERE username=?",(np,ne,care)); con.commit(); st.success(f"Saved! Notifications: {notif}")
        st.write("**Connected Elders:**")
        for eu,en in elder_names: st.write(f"- {en} ({eu})")
