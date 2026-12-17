import streamlit as st
import sqlite3, datetime, random, io
import pandas as pd

st.set_page_config(page_title="CareBridge", page_icon="💜", layout="wide")

st.markdown("""
<style>
.stApp{background:#F6F0FF !important}
.block-container{padding-top:10px !important; max-width:1200px !important}
h1,h2,h3{color:#6D28D9 !important}
.topbar{background:white; padding:18px 22px; border-radius:22px; display:flex; justify-content:space-between; align-items:center; box-shadow:0 4px 20px rgba(0,0,0,0.06); margin-bottom:14px}
.topbar h1{font-size:32px !important; margin:0 !important}
.topbar p{color:#6B7280; margin:0}
.card{background:white; padding:22px; border-radius:24px; box-shadow:0 4px 18px rgba(0,0,0,0.05); margin-bottom:14px}
.card-icon{font-size:42px}
.card h3{font-size:22px !important; color:#111827 !important; margin:4px 0 !important}
.card p{color:#6B7280; font-size:15px}
.sos-card{background:#FEF2F2; border:2px solid #FECACA; padding:22px; border-radius:24px}
.metric-card{background:white; padding:16px; border-radius:20px; text-align:center; box-shadow:0 3px 12px rgba(0,0,0,0.05)}
.stButton>button{border-radius:14px; font-weight:700}
</style>
""", unsafe_allow_html=True)

def get_con():
    c=sqlite3.connect("carebridge_v2.db",check_same_thread=False)
    cur=c.cursor()
    try:
        cur.execute("SELECT username FROM users LIMIT 1")
        cur.execute("SELECT mycode FROM users LIMIT 1")
    except Exception:
        for t in ["users","medicines","health","mood","games","emergencies","connections","wellness","checkups"]:
            cur.execute(f"DROP TABLE IF EXISTS {t}")
        c.commit()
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
    cur.execute("SELECT username FROM users WHERE mycode IS NULL OR mycode=''")
    for (u,) in cur.fetchall():
        cur.execute("UPDATE users SET mycode=? WHERE username=?",(u[:4].upper()+"-"+str(random.randint(1000,9999)),u))
    c.commit()
    return c

con=get_con(); cur=con.cursor()

def voice_box(text):
    st.info("Voice: " + text)
    if st.button("Listen - " + text[:25], key="voice_"+text[:10]+str(random.randint(1,9999))):
        st.success("Speaking: " + text)

def export_csv(df,name):
    if df.empty:
        st.info("No data")
        return
    buf=io.StringIO()
    df.to_csv(buf,index=False)
    st.download_button(f"Download {name} CSV",buf.getvalue(),f"{name}.csv","text/csv")

def export_pdf(title,lines):
    txt=title+"\n"+"="*40+"\n"+"\n".join(lines)
    st.download_button(f"Download {title} PDF",txt,f"{title}.txt","text/plain")

for k,v in {"user":None,"role":None,"name":"","mycode":"","view_elder":None,"page":"Create Account","show_sos":False,"font":18,"mood_choice":None,"elder_tab":"Home"}.items():
    if k not in st.session_state:
        st.session_state[k]=v

if st.session_state.user is None:
    st.markdown("<div style='text-align:center'><h1>CareBridge</h1><p style='color:#6B7280'>Elderly Companion - Create Your Own Account, Then Login!</p></div>",unsafe_allow_html=True)
    c1,c2=st.columns(2)
    if c1.button("CREATE ACCOUNT"):
        st.session_state.page="Create Account"; st.rerun()
    if c2.button("LOGIN"):
        st.session_state.page="Login"; st.rerun()
    if st.session_state.page=="Create Account":
        st.markdown("<div class='card'><h3>Create New Account</h3><p>You choose your own username and password.</p></div>",unsafe_allow_html=True)
        name=st.text_input("Full Name"); nu=st.text_input("Choose Username"); npw=st.text_input("Choose Password",type="password")
        role=st.selectbox("I am a",["Elder","Caregiver"]); age=st.number_input("Age",1,120,65); phone=st.text_input("Phone"); emerg=st.text_input("Emergency Contact Name + Phone")
        if st.button("Create My Account"):
            if not nu.strip() or not npw.strip() or not name.strip():
                st.error("Fill Name, Username, Password!")
            else:
                cur.execute("SELECT username FROM users WHERE username=?",(nu.strip(),))
                if cur.fetchone():
                    st.error("This Username Already Taken!")
                else:
                    code=nu.strip()[:4].upper()+"-"+str(random.randint(1000,9999))
                    cur.execute("INSERT INTO users(username,password,name,role,age,mycode,phone,emergency_contact) VALUES(?,?,?,?,?,?,?,?)",(nu.strip(),npw.strip(),name,role,age,code,phone,emerg))
                    con.commit()
                    st.success("Account Created!")
                    st.success(f"Your Username: {nu}")
                    st.success(f"Your Pairing Code: {code}")
                    st.info("Now Click LOGIN!")
                    st.session_state.page="Login"
    if st.session_state.page=="Login":
        st.markdown("<div class='card'><h3>Login</h3><p>Only with account YOU created!</p></div>",unsafe_allow_html=True)
        u=st.text_input("Username"); p=st.text_input("Password",type="password")
        if st.button("Login Now"):
            if not u.strip() or not p.strip():
                st.error("Enter Username and Password!")
            else:
                cur.execute("SELECT * FROM users WHERE username=? AND password=?",(u.strip(),p.strip())); r=cur.fetchone()
                if r:
                    st.session_state.user=r[0]; st.session_state.role=r[3]; st.session_state.name=r[2]; st.session_state.mycode=r[5]
                    st.session_state.view_elder=r[0] if r[3]=="Elder" else None; st.rerun()
                else:
                    st.error("Wrong! No Such Account! Please Create Account First!")
    st.stop()

st.sidebar.markdown(f"### Hello, {st.session_state.name}")
st.sidebar.write(f"Role: **{st.session_state.role}**")
if st.session_state.role=="Elder":
    st.sidebar.markdown(f"<div style='background:#6D28D9;color:white;padding:14px;border-radius:16px;text-align:center'><b>YOUR PAIRING CODE</b><br><span style='font-size:24px'>{st.session_state.mycode}</span></div>",unsafe_allow_html=True)
if st.sidebar.button("Logout"):
    for k in ["user","role","name","view_elder"]:
        st.session_state[k]=None
    st.session_state.page="Login"; st.rerun()

if st.session_state.role=="Elder":
    elder=st.session_state.user
    today=datetime.date.today().strftime("%d %b %Y")
    dstr=datetime.date.today().strftime("%A, %B %d, %Y")
    st.markdown(f"<div class='topbar'><div><h1>Welcome, {st.session_state.name}!</h1><p>{dstr} - Your gentle companion</p></div><div style='text-align:right'><p>Voice and Text Size</p><p>Pairing Code: <b>{st.session_state.mycode}</b></p></div></div>",unsafe_allow_html=True)
    c1,c2,c3,c4,c5,c6=st.columns([1,1,1,0.5,0.5,0.6])
    with c1:
        if st.button("Listen"): voice_box(f"Hello {st.session_state.name}. Welcome to CareBridge.")
    with c2:
        if st.button("Read Page"): voice_box("Home, Medicines, Games, Health, Mood, SOS, Profile.")
    with c3:
        if st.button("Stop"): st.info("Voice Stopped")
    with c4:
        if st.button("A"): st.session_state.font=16
    with c5:
        if st.button("A+"): st.session_state.font=20
    with c6:
        if st.button("A++"): st.session_state.font=26
    st.caption(f"Text Size: {st.session_state.font}")
    voice_box(f"Hello {st.session_state.name}. Tap any card below.")
    cur.execute("SELECT msg,time,status,ack_by FROM emergencies WHERE elder=? ORDER BY id DESC LIMIT 2",(elder,))
    for m,t,s,a in cur.fetchall():
        st.info(f"SOS: {m} | {t} | {s} | Ack: {a or 'Waiting...'}")
    st.markdown("### Choose What You Want To Do Today")
    r1c1,r1c2=st.columns(2)
    with r1c1:
        st.markdown("<div class='card'><div class='card-icon'>Home</div><h3>Home and Routine</h3><p>Daily wellness, water, movement, summary</p></div>",unsafe_allow_html=True)
        if st.button("Open Home and Routine",key="open_home"): st.session_state.elder_tab="Home"; st.rerun()
    with r1c2:
        st.markdown("<div class='card'><div class='card-icon'>Medicines</div><h3>Medicines</h3><p>See medicines, mark as taken, pending, missed</p></div>",unsafe_allow_html=True)
        if st.button("Open Medicines",key="open_med"): st.session_state.elder_tab="Medicines"; st.rerun()
    r2c1,r2c2=st.columns(2)
    with r2c1:
        st.markdown("<div class='card'><div class='card-icon'>Games</div><h3>Brain Games (12)</h3><p>12 real games - Memory, Snake, Tic-Tac-Toe, Sudoku</p></div>",unsafe_allow_html=True)
        if st.button("Play Games",key="open_game"): st.session_state.elder_tab="Games"; st.rerun()
    with r2c2:
        st.markdown("<div class='card'><div class='card-icon'>Health</div><h3>Health Check-Up</h3><p>Record BP, pulse, temp, symptoms, history</p></div>",unsafe_allow_html=True)
        if st.button("Open Health",key="open_health"): st.session_state.elder_tab="Health"; st.rerun()
    r3c1,r3c2=st.columns(2)
    with r3c1:
        st.markdown("<div class='card'><div class='card-icon'>Mood</div><h3>Mood Check-In</h3><p>Tap a face - Happy, Calm, Sad, Worried</p></div>",unsafe_allow_html=True)
        if st.button("Check Mood",key="open_mood"): st.session_state.elder_tab="Mood"; st.rerun()
    with r3c2:
        st.markdown("<div class='sos-card'><div class='card-icon'>SOS</div><h3>Emergency SOS</h3><p>Large SOS - Caretaker gets alert instantly</p></div>",unsafe_allow_html=True)
        if st.button("OPEN SOS",key="open_sos"): st.session_state.elder_tab="SOS"; st.rerun()
    r4c1,r4c2=st.columns(2)
    with r4c1:
        st.markdown("<div class='card'><div class='card-icon'>Profile</div><h3>Profile and Settings</h3><p>Profile, contacts, font, voice</p></div>",unsafe_allow_html=True)
        if st.button("Open Profile",key="open_prof"): st.session_state.elder_tab="Profile"; st.rerun()
    with r4c2:
        st.markdown("<div class='card'><div class='card-icon'>Voice</div><h3>Voice Assistant</h3><p>Listen to medicines, instructions</p></div>",unsafe_allow_html=True)
        if st.button("Open Voice Assistant",key="open_voice"): st.session_state.elder_tab="Voice"; st.rerun()
    st.markdown(f"## Opened: {st.session_state.elder_tab}")

    if st.session_state.elder_tab=="Home":
        st.markdown("<div class='card'><h3>Daily Wellness Routine</h3><p>Medicine - Water - Movement - Game - Mood - Health</p></div>",unsafe_allow_html=True)
        cur.execute("SELECT water,movement FROM wellness WHERE elder=? AND date=?",(elder,today)); w=cur.fetchone(); water=w[0] if w else 0
        st.write(f"Water Today: {water} glasses")
        if st.button("I Drank 1 Glass Water"):
            if w: cur.execute("UPDATE wellness SET water=water+1 WHERE elder=? AND date=?",(elder,today))
            else: cur.execute("INSERT INTO wellness(elder,date,water,movement) VALUES(?,?,1,'')",(elder,today))
            con.commit(); st.rerun()
        move=st.selectbox("Gentle Movement?",["Not yet","Walked 5 min","Walked 10 min","Light Stretching","Yoga"])
        if st.button("Save Movement"):
            if w: cur.execute("UPDATE wellness SET movement=? WHERE elder=? AND date=?",(move,elder,today))
            else: cur.execute("INSERT INTO wellness(elder,date,water,movement) VALUES(?,?,0,?)",(elder,today,move))
            con.commit(); st.success("Movement Saved!")
        cur.execute("SELECT COUNT(*) FROM medicines WHERE elder=? AND date=? AND status='Taken'",(elder,today)); taken=cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM games WHERE elder=? AND date=?",(elder,today)); gt=cur.fetchone()[0]
        cur.execute("SELECT mood FROM mood WHERE elder=? AND date=?",(elder,today)); mt=cur.fetchone()
        cc1,cc2,cc3,cc4=st.columns(4)
        cc1.markdown(f"<div class='metric-card'><h2>{taken}</h2><p>Medicines Taken</p></div>",unsafe_allow_html=True)
        cc2.markdown(f"<div class='metric-card'><h2>{water}</h2><p>Water</p></div>",unsafe_allow_html=True)
        cc3.markdown(f"<div class='metric-card'><h2>{gt}</h2><p>Games Today</p></div>",unsafe_allow_html=True)
        cc4.markdown(f"<div class='metric-card'><h2>{mt[0] if mt else '-'}</h2><p>Mood</p></div>",unsafe_allow_html=True)

    if st.session_state.elder_tab=="Medicines":
        st.markdown("<div class='card'><h3>My Medicines - Today</h3><p>Tap Taken after you take it</p></div>",unsafe_allow_html=True)
        voice_box("Here are your medicines. Tap Taken after you take it.")
        cur.execute("SELECT id,name,dosage,time,status FROM medicines WHERE elder=? AND date=?",(elder,today)); meds=cur.fetchall()
        if not meds:
            cur.execute("SELECT id,name,dosage,time,status FROM medicines WHERE elder=? ORDER BY id DESC LIMIT 10",(elder,)); meds=cur.fetchall()
        tn=sum(1 for m in meds if m[4]=="Taken"); pn=sum(1 for m in meds if m[4]=="Pending"); mn=sum(1 for m in meds if m[4]=="Missed")
        cc1,cc2,cc3=st.columns(3); cc1.metric("Taken",tn); cc2.metric("Pending",pn); cc3.metric("Missed",mn)
        for mid,name,dos,tm,status in meds:
            col1,col2=st.columns([3,1])
            col1.markdown(f"<div class='card'><b>{name}</b> - {dos} | {tm} | Status: <b>{status}</b></div>",unsafe_allow_html=True)
            if status!="Taken":
                if col2.button("Taken",key=f"take_{mid}"):
                    cur.execute("UPDATE medicines SET status='Taken',taken_at=? WHERE id=?",(datetime.datetime.now().strftime("%I:%M %p"),mid)); con.commit(); st.success(f"{name} Taken!"); st.rerun()
                if col2.button("Missed",key=f"miss_{mid}"):
                    cur.execute("UPDATE medicines SET status='Missed' WHERE id=?",(mid,)); con.commit(); st.rerun()

    if st.session_state.elder_tab=="Games":
        st.markdown("<div class='card'><h3>Brain Games - 12 Real Games!</h3><p>Real play - Memory, Snake, Tic-Tac-Toe, Sudoku</p></div>",unsafe_allow_html=True)
        voice_box("Choose a game. Play for real.")
        def save_game_score(gname,marks):
            cur.execute("INSERT INTO games(elder,game,marks,level,date) VALUES(?,?,?,?,?)",(elder,gname,marks,"Easy",today)); con.commit()
        game=st.selectbox("Choose Real Game",["1. Memory Match","2. Snake Game","3. Tic-Tac-Toe","4. Word Scramble","5. Sudoku","6. Sequence Memory","7. Spot The Difference","8. Quiz","9. Missing Number","10. Number Matching","11. Word Matching","12. Mathematics"])
        if game.startswith("1."):
            st.subheader("Memory Match - Tap Card!")
            if "mem_board" not in st.session_state or st.button("New Game"):
                cards=["Apple","Apple","Banana","Banana","Grapes","Grapes","Mango","Mango"]
                random.shuffle(cards)
                st.session_state.mem_board=cards; st.session_state.mem_flipped=[]; st.session_state.mem_matched=[]; st.session_state.mem_moves=0
            cols=st.columns(4)
            for i,card in enumerate(st.session_state.mem_board):
                if i in st.session_state.mem_matched:
                    cols[i%4].button(f"{card} OK",key=f"mem_{i}",disabled=True)
                elif i in st.session_state.mem_flipped:
                    cols[i%4].button(card,key=f"mem_{i}",disabled=True)
                else:
                    if cols[i%4].button("?",key=f"mem_{i}"):
                        st.session_state.mem_flipped.append(i); st.session_state.mem_moves+=1
                        if len(st.session_state.mem_flipped)==2:
                            a,b=st.session_state.mem_flipped
                            if st.session_state.mem_board[a]==st.session_state.mem_board[b]:
                                st.session_state.mem_matched.extend([a,b]); st.success("MATCH!")
                            else: st.error("Not Match!")
                            st.session_state.mem_flipped=[]
                        st.rerun()
            st.write(f"Moves: {st.session_state.mem_moves} | Matched: {len(st.session_state.mem_matched)//2}/4")
            if len(st.session_state.mem_matched)==8:
                st.balloons(); st.success("YOU WON!")
                if st.button("Save Score 100"): save_game_score("Memory Match",100); st.success("Saved!")
        elif game.startswith("2."):
            st.subheader("Snake Game - Use Buttons!")
            st.write("Move snake to eat apple!")
            if "snake_pos" not in st.session_state or st.button("Start New Snake"):
                st.session_state.snake_pos=12; st.session_state.snake_food=18; st.session_state.snake_score=0
            grid=["."]*25
            grid[st.session_state.snake_food]="APPLE"
            grid[st.session_state.snake_pos]="SNAKE"
            for r in range(5):
                cols=st.columns(5)
                for c in range(5):
                    cols[c].write(grid[r*5+c])
            st.write(f"Score: {st.session_state.snake_score}")
            b1,b2,b3,b4=st.columns(4)
            moved=False
            if b1.button("Up"):
                if st.session_state.snake_pos>=5: st.session_state.snake_pos-=5; moved=True
            if b2.button("Down"):
                if st.session_state.snake_pos<20: st.session_state.snake_pos+=5; moved=True
            if b3.button("Left"):
                if st.session_state.snake_pos%5!=0: st.session_state.snake_pos-=1; moved=True
            if b4.button("Right"):
                if st.session_state.snake_pos%5!=4: st.session_state.snake_pos+=1; moved=True
            if moved:
                if st.session_state.snake_pos==st.session_state.snake_food:
                    st.session_state.snake_score+=10
                    st.success("Yummy! +10")
                    st.session_state.snake_food=random.randint(0,24)
                    if st.session_state.snake_score>=30:
                        st.balloons(); st.success("YOU WIN SNAKE!"); save_game_score("Snake Game",80)
                st.rerun()
            if st.button("I Played Snake - Save 80"): save_game_score("Snake Game",80); st.success("Saved!")
        elif game.startswith("3."):
            st.subheader("Tic-Tac-Toe - You Are X")
            if "ttt" not in st.session_state or st.button("New Game"):
                st.session_state.ttt=[""]*9; st.session_state.ttt_over=False
            cols=st.columns(3)
            for i in range(9):
                if cols[i%3].button(st.session_state.ttt[i] or " ",key=f"ttt_{i}"):
                    if st.session_state.ttt[i]=="" and not st.session_state.ttt_over:
                        st.session_state.ttt[i]="X"
                        empty=[j for j,v in enumerate(st.session_state.ttt) if v==""]
                        if empty: st.session_state.ttt[random.choice(empty)]="O"
                        st.rerun()
            w=[[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]]
            winner = [st.session_state.ttt[a] for a,b,c in w if st.session_state.ttt[a]!="" and st.session_state.ttt[a]==st.session_state.ttt[b]==st.session_state.ttt[c]]
            if winner: st.success(f"{winner[0]} WINS!"); st.session_state.ttt_over=True
            if winner and winner[0]=="X" and st.button("Save Win 100"): save_game_score("Tic-Tac-Toe",100)
            if "" not in st.session_state.ttt and not st.session_state.ttt_over: st.info("Draw!")
