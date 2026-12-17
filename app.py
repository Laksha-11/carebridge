import streamlit as st
import sqlite3, random, datetime, pandas as pd

st.set_page_config(page_title="Elder Care - Brain Games", page_icon="👵", layout="wide")
con = sqlite3.connect("elder.db", check_same_thread=False)
cur = con.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY,password TEXT,name TEXT,role TEXT,age INTEGER,phone TEXT,emergency TEXT,pair_code TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS medicines(elder TEXT,name TEXT,time TEXT,days TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS games(elder TEXT,game TEXT,marks INTEGER,level TEXT,date TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS health(elder TEXT,bp TEXT,sugar TEXT,weight TEXT,date TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS mood(elder TEXT,mood TEXT,note TEXT,date TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS memory(elder TEXT,title TEXT,note TEXT,date TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS sos(elder TEXT,msg TEXT,date TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS links(caregiver TEXT,elder TEXT)")
con.commit()
today = str(datetime.date.today())

def voice_box(t): st.info(f"🔊 {t}")
def save_game(elder,gname,marks):
    cur.execute("INSERT INTO games(elder,game,marks,level,date) VALUES(?,?,?,?,?)",(elder,gname,marks,"Easy",today)); con.commit()

# ---------- LOGIN / REGISTER ----------
if "user" not in st.session_state: st.session_state.user=None
if st.session_state.user is None:
    st.title("👵 Elder Care - Brain Games & Health")
    st.markdown("### Caring for Elders, With Love ❤️")
    tab_login, tab_reg = st.tabs(["Login", "Create Account"])
    with tab_login:
        u = st.text_input("Username", key="login_u"); p = st.text_input("Password", type="password", key="login_p")
        if st.button("Login", use_container_width=True):
            cur.execute("SELECT * FROM users WHERE username=? AND password=?", (u,p)); r=cur.fetchone()
            if r: st.session_state.user=r; st.rerun()
            else: st.error("Wrong Username / Password!")
    with tab_reg:
        name=st.text_input("Full Name"); un=st.text_input("Choose Username"); pw=st.text_input("Choose Password", type="password")
        role=st.selectbox("I am a", ["Elder","Caregiver"]); age=st.number_input("Age",1,120,65); phone=st.text_input("Phone"); emer=st.text_input("Emergency Contact")
        if st.button("Create My Account", use_container_width=True):
            if not name or not un or not pw: st.error("Fill Name, Username, Password!")
            else:
                code="ELD-"+un.upper()[:4]+"-"+str(random.randint(100,999))
                try:
                    cur.execute("INSERT INTO users VALUES(?,?,?,?,?,?,?,?)",(un,pw,name,role,age,phone,emer,code)); con.commit()
                    st.success(f"Account Created! Your Pairing Code: {code} - NOTE IT!")
                except: st.error("Username Already Taken! Try Another.")
    st.stop()

user = st.session_state.user
username, password, name, role, age, phone, emer, mycode = user
st.sidebar.title(f"Hi, {name} 👋"); st.sidebar.write(f"Role: {role} | Username: {username}")
if role=="Elder": st.sidebar.success(f"Your Pairing Code: {mycode}")
if st.sidebar.button("Logout"): st.session_state.user=None; st.rerun()

# ---------- ELDER ----------
if role=="Elder":
    elder = username
    st.title(f"Welcome {name} ❤️")
    t1,t2,t3,t4,t5,t6,t7 = st.tabs(["💊 Medicines","🎮 Games","❤️ Health","😊 Mood","📸 Memory","📞 SOS","🏆 Leaderboard"])
    # MEDICINES
    with t1:
        st.header("💊 My Medicines"); voice_box("Add your medicine here.")
        mn=st.text_input("Medicine Name"); mt=st.text_input("Time - e.g. 8 AM"); md=st.selectbox("Days",["Daily","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"])
        if st.button("Add Medicine"):
            cur.execute("INSERT INTO medicines VALUES(?,?,?,?)",(elder,mn,mt,md)); con.commit(); st.success("Medicine Added!")
        cur.execute("SELECT name,time,days FROM medicines WHERE elder=?",(elder,)); rows=cur.fetchall()
        if rows: st.dataframe(pd.DataFrame(rows,columns=["Medicine","Time","Days"]),use_container_width=True)
        else: st.info("No Medicines Yet. Add Above.")
        if st.button("I Took My Medicine Today 🎉"):
            st.balloons(); st.success("Great! Well Done!")
    # GAMES - ELDER ONLY PLAYS
    with t2:
        st.header("🎮 Brain Games - Play & Win!")
        cur.execute("SELECT COALESCE(SUM(marks),0), COUNT(*) FROM games WHERE elder=?",(elder,)); tot,cnt=cur.fetchone()
        c1,c2,c3=st.columns(3); c1.metric("⭐ Total Score",tot); c2.metric("🎮 Games Played",cnt); c3.metric("🏆 Stars",cnt)
        st.markdown(f"### Your Total Score: **{tot}** | Games Played: **{cnt}**")
        voice_box("Choose a game below. It opens right here, no scroll needed.")
        game=st.selectbox("Choose Game",["1. Memory Match","2. Snake Game","3. Tic-Tac-Toe","4. Word Scramble","5. Sudoku","6. Sequence Memory","7. Spot The Difference","8. Quiz","9. Missing Number","10. Number Matching","11. Word Matching","12. Mathematics"])
        if game.startswith("1."):
            st.subheader("1. Memory Match - Tap ? Cards!")
            if "mem_board" not in st.session_state or st.button("New Memory Game"):
                cards=["Apple","Apple","Banana","Banana","Grapes","Grapes","Mango","Mango"]; random.shuffle(cards)
                st.session_state.mem_board=cards; st.session_state.mem_flipped=[]; st.session_state.mem_matched=[]
            cols=st.columns(4)
            for i,card in enumerate(st.session_state.mem_board):
                if i in st.session_state.mem_matched: cols[i%4].button(f"{card} ✅",key=f"m{i}",disabled=True)
                elif i in st.session_state.mem_flipped: cols[i%4].button(card,key=f"m{i}",disabled=True)
                elif cols[i%4].button("?",key=f"m{i}"):
                    st.session_state.mem_flipped.append(i)
                    if len(st.session_state.mem_flipped)==2:
                        a,b=st.session_state.mem_flipped
                        if st.session_state.mem_board[a]==st.session_state.mem_board[b]: st.session_state.mem_matched.extend([a,b]); st.success("MATCH!")
                        else: st.error("Not Match!")
                        st.session_state.mem_flipped=[]
                    st.rerun()
            st.write(f"Matched: {len(st.session_state.mem_matched)//2} / 4")
            if len(st.session_state.mem_matched)==8:
                st.balloons(); st.success("YOU WON! +100")
                if st.button("Save 100"): save_game(elder,"Memory Match",100); st.rerun()
        if game.startswith("2."):
            st.subheader("2. Snake Game - Use Buttons!")
            if "snake_pos" not in st.session_state or st.button("Start New Snake"): st.session_state.snake_pos=12; st.session_state.snake_food=18; st.session_state.snake_score=0
            grid=["."]*25; grid[st.session_state.snake_food]="🍎"; grid[st.session_state.snake_pos]="🐍"
            for r in range(5):
                cols=st.columns(5)
                for c in range(5): cols[c].write(grid[r*5+c])
            st.write(f"Snake Score: {st.session_state.snake_score}")
            b1,b2,b3,b4=st.columns(4); moved=False
            if b1.button("⬆️ Up"):
                if st.session_state.snake_pos>=5: st.session_state.snake_pos-=5; moved=True
            if b2.button("⬇️ Down"):
                if st.session_state.snake_pos<20: st.session_state.snake_pos+=5; moved=True
            if b3.button("⬅️ Left"):
                if st.session_state.snake_pos%5!=0: st.session_state.snake_pos-=1; moved=True
            if b4.button("➡️ Right"):
                if st.session_state.snake_pos%5!=4: st.session_state.snake_pos+=1; moved=True
            if moved:
                if st.session_state.snake_pos==st.session_state.snake_food:
                    st.session_state.snake_score+=10; st.success("Yummy! +10"); st.session_state.snake_food=random.randint(0,24)
                    if st.session_state.snake_score>=30: st.balloons(); save_game(elder,"Snake Game",80); st.success("YOU WIN! Saved 80!")
                st.rerun()
            if st.button("Save Snake 80"): save_game(elder,"Snake Game",80); st.success("Saved!")
        if game.startswith("3."):
            st.subheader("3. Tic-Tac-Toe - You Are X")
            if "ttt" not in st.session_state or st.button("New Tic-Tac-Toe"): st.session_state.ttt=[""]*9; st.session_state.ttt_over=False
            for i in range(9):
                if st.columns(3)[i%3].button(st.session_state.ttt[i] or " ",key=f"ttt{i}"):
                    if st.session_state.ttt[i]=="" and not st.session_state.ttt_over:
                        st.session_state.ttt[i]="X"
                        empty=[j for j,v in enumerate(st.session_state.ttt) if v==""]
                        if empty: st.session_state.ttt[random.choice(empty)]="O"
                        st.rerun()
            w=[[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]]
            winner=[st.session_state.ttt[a] for a,b,c in w if st.session_state.ttt[a]!="" and st.session_state.ttt[a]==st.session_state.ttt[b]==st.session_state.ttt[c]]
            if winner: st.success(f"{winner[0]} WINS!"); st.session_state.ttt_over=True
            if winner and winner[0]=="X" and st.button("Save Win 100"): save_game(elder,"Tic-Tac-Toe",100); st.rerun()
        if game.startswith("4."):
            st.subheader("4. Word Scramble")
            if "scr_word" not in st.session_state or st.button("New Word"):
                word=random.choice(["APPLE","MANGO","BANANA","ORANGE","GRAPES"]); lst=list(word); random.shuffle(lst); st.session_state.scr_word=word; st.session_state.scr_mix="".join(lst)
            st.markdown(f"### Scrambled: **{' '.join(st.session_state.scr_mix)}**")
            ans=st.text_input("Type Correct Word")
            if st.button("Check Word"):
                if ans.strip().upper()==st.session_state.scr_word: st.success("CORRECT! +100"); st.balloons(); save_game(elder,"Word Scramble",100)
                else: st.error("Try Again!")
        if game.startswith("5."):
            st.subheader("5. Sudoku - Easy")
            st.write("Row 1: 1 | ? | 3 | 4  ->  ? = 2"); st.write("Row 2: 5 | 6 | ? | 8  ->  ? = 7")
            a=st.number_input("First Missing ?",0,9,0,key="sud1"); b=st.number_input("Second Missing ?",0,9,0,key="sud2")
            if st.button("Check Sudoku"):
                if a==2 and b==7: st.success("Solved! +100"); save_game(elder,"Sudoku",100)
                else: st.error("Try Again! Hint: 2 and 7")
        if game.startswith("6."):
            st.subheader("6. Sequence Memory")
            if "seq" not in st.session_state or st.button("New Sequence"):
                s=random.randint(2,5); step=random.randint(2,4); st.session_state.seq=[s+i*step for i in range(4)]; st.session_state.seq_ans=st.session_state.seq[-1]+step
            st.markdown(f"### {' - '.join(map(str,st.session_state.seq))} - ?")
            ans=st.number_input("Next Number?",0,100,0,key="seqans")
            if st.button("Check Sequence"):
                if ans==st.session_state.seq_ans: st.success("Perfect! +100"); save_game(elder,"Sequence Memory",100)
                else: st.error("Try Again!")
        if game.startswith("7."):
            st.subheader("7. Spot The Difference!"); st.markdown("### 🍎 🍎 🍎 🍏 🍎 🍎")
            pos=st.selectbox("Which Position is Different?",["Select","1","2","3","4","5","6"])
            if st.button("Check Difference"):
                if pos=="4": st.success("Found It! +100"); save_game(elder,"Spot Difference",100)
                else: st.error("Look Carefully! Hint: 4th is Green!")
        if game.startswith("8."):
            st.subheader("8. Quiz")
            q1=st.radio("1. Days in a week?",["5","7","10"],key="q1"); q2=st.radio("2. Sun Color?",["Yellow","Blue","Green"],key="q2"); q3=st.radio("3. 10+10 = ? ",["10","20","30"],key="q3")
            if st.button("Submit Quiz"):
                sc=(q1=="7")+(q2=="Yellow")+(q3=="20"); st.success(f"You Got {sc}/3!")
                if sc==3: save_game(elder,"Quiz",100); st.balloons()
        if game.startswith("9."):
            st.subheader("9. Missing Number"); st.write("10, 20, __, 40, 50")
            a=st.number_input("Missing?",0,100,0,key="missnum")
            if st.button("Check Missing"):
                if a==30: st.success("Correct! +100"); save_game(elder,"Missing Number",100)
                else: st.error("Try Again!")
        if game.startswith("10."):
            st.subheader("10. Number Matching")
            if "nm_x" not in st.session_state or st.button("New Numbers"): st.session_state.nm_x=random.randint(5,20); st.session_state.nm_y=random.randint(5,20)
            st.write(f"What is {st.session_state.nm_x} + {st.session_state.nm_y} = ?")
            a=st.number_input("Answer",0,100,0,key="nmans")
            if st.button("Check Number"):
                if a==st.session_state.nm_x+st.session_state.nm_y: st.success("Correct! +100"); save_game(elder,"Number Matching",100); del st.session_state.nm_x
                else: st.error("Try Again!")
        if game.startswith("11."):
            st.subheader("11. Word Matching"); st.write("SUN is to DAY, MOON is to ?")
            a=st.selectbox("Choose",["Select","NIGHT","MORNING"],key="wm")
            if st.button("Check Word Match"):
                if a=="NIGHT": st.success("Correct! +100"); save_game(elder,"Word Matching",100)
                else: st.error("Try Again!")
        if game.startswith("12."):
            st.subheader("12. Mathematics Race")
            if "math_x" not in st.session_state or st.button("New Math"): st.session_state.math_x=random.randint(10,30); st.session_state.math_y=random.randint(5,15)
            st.write(f"What is {st.session_state.math_x} + {st.session_state.math_y} = ?")
            a=st.number_input("Answer",0,100,0,key="mathans")
            if st.button("Check Maths"):
                if a==st.session_state.math_x+st.session_state.math_y: st.success("Math Genius! +100"); save_game(elder,"Mathematics",100); del st.session_state.math_x
                else: st.error("Try Again!")
        st.markdown("---"); st.subheader("My Scores")
        cur.execute("SELECT game,marks,date FROM games WHERE elder=? ORDER BY rowid DESC LIMIT 10",(elder,)); rows=cur.fetchall()
        if rows: st.dataframe(pd.DataFrame(rows,columns=["Game","Marks","Date"]),use_container_width=True)
    # HEALTH
    with t3:
        st.header("❤️ My Health"); voice_box("Add BP, Sugar, Weight.")
        bp=st.text_input("BP - e.g. 120/80"); sg=st.text_input("Sugar"); wt=st.text_input("Weight")
        if st.button("Save Health"):
            cur.execute("INSERT INTO health VALUES(?,?,?,?,?)",(elder,bp,sg,wt,today)); con.commit(); st.success("Health Saved!")
        cur.execute("SELECT bp,sugar,weight,date FROM health WHERE elder=? ORDER BY rowid DESC LIMIT 10",(elder,)); rows=cur.fetchall()
        if rows: st.dataframe(pd.DataFrame(rows,columns=["BP","Sugar","Weight","Date"]),use_container_width=True)
    # MOOD
    with t4:
        st.header("😊 How Are You Feeling?")
        mood=st.selectbox("My Mood",["😊 Happy","😐 Okay","😔 Sad","😡 Angry","😴 Tired"]); note=st.text_input("Note - What Happened?")
        if st.button("Save Mood"):
            cur.execute("INSERT INTO mood VALUES(?,?,?,?)",(elder,mood,note,today)); con.commit(); st.success("Mood Saved!"); st.balloons()
        cur.execute("SELECT mood,note,date FROM mood WHERE elder=? ORDER BY rowid DESC LIMIT 10",(elder,)); rows=cur.fetchall()
        if rows: st.dataframe(pd.DataFrame(rows,columns=["Mood","Note","Date"]),use_container_width=True)
    # MEMORY
    with t5:
        st.header("📸 My Memories")
        title=st.text_input("Memory Title"); note2=st.text_area("Memory Story")
        if st.button("Save Memory"):
            cur.execute("INSERT INTO memory VALUES(?,?,?,?)",(elder,title,note2,today)); con.commit(); st.success("Memory Saved!")
        cur.execute("SELECT title,note,date FROM memory WHERE elder=? ORDER BY rowid DESC",(elder,)); rows=cur.fetchall()
        for r in rows: st.info(f"**{r[0]}** ({r[2]}) - {r[1]}")
    # SOS
    with t6:
        st.header("📞 SOS - Emergency")
        st.error("If you need help, press below! Caregiver will see it!")
        if st.button("🚨 SEND SOS - I NEED HELP!", use_container_width=True):
            cur.execute("INSERT INTO sos VALUES(?,?,?)",(elder,"NEED HELP!",today)); con.commit(); st.success("SOS Sent! Help is Coming!"); st.balloons()
    # LEADERBOARD
    with t7:
        st.header("🏆 Leaderboard")
        cur.execute("SELECT elder, COALESCE(SUM(marks),0) as total FROM games GROUP BY elder ORDER BY total DESC"); rows=cur.fetchall()
        if rows: st.dataframe(pd.DataFrame(rows,columns=["Elder","Total Score"]),use_container_width=True)
        else: st.info("Play Games to Appear Here!")

# ---------- CAREGIVER - VIEW ONLY, CANNOT PLAY ----------
else:
    st.title(f"Caregiver Dashboard - {name} 👀")
    st.info("You can ONLY SEE. You CANNOT play games. Only Elders play.")
    code_in=st.text_input("Enter Elder Pairing Code to Connect - e.g. ELD-LAKS-123")
    if st.button("Connect Elder"):
        cur.execute("SELECT username,name FROM users WHERE pair_code=? AND role='Elder'",(code_in,)); r=cur.fetchone()
        if r:
            cur.execute("INSERT OR IGNORE INTO links VALUES(?,?)",(username,r[0])); con.commit(); st.success(f"Connected to {r[1]}!")
        else: st.error("Wrong Code! Ask Elder for Pairing Code.")
    cur.execute("SELECT elder FROM links WHERE caregiver=?",(username,)); linked=[x[0] for x in cur.fetchall()]
    if not linked: st.warning("No Elder Connected Yet. Enter Pairing Code Above."); st.stop()
    elder_sel=st.selectbox("Select Elder to Monitor",linked)
    cur.execute("SELECT name,age,phone,emergency FROM users WHERE username=?",(elder_sel,)); info=cur.fetchone()
    st.success(f"Monitoring: {info[0]} | Age: {info[1]} | Phone: {info[2]} | Emergency: {info[3]}")
    c1,c2,c3,c4=st.tabs(["👀 Overview","💊 Medicines - View","🎮 Game Scores - VIEW ONLY","📞 SOS Alerts"])
    with c1:
        cur.execute("SELECT COALESCE(SUM(marks),0), COUNT(*) FROM games WHERE elder=?",(elder_sel,)); tot,cnt=cur.fetchone()
        cc1,cc2=st.columns(2); cc1.metric("Elder Total Score",tot); cc2.metric("Games Played",cnt)
        cur.execute("SELECT mood,note,date FROM mood WHERE elder=? ORDER BY rowid DESC LIMIT 5",(elder_sel,)); rows=cur.fetchall()
        st.subheader("Recent Mood"); 
        if rows: st.dataframe(pd.DataFrame(rows,columns=["Mood","Note","Date"]),use_container_width=True)
        cur.execute("SELECT bp,sugar,weight,date FROM health WHERE elder=? ORDER BY rowid DESC LIMIT 5",(elder_sel,)); rows=cur.fetchall()
        st.subheader("Recent Health")
        if rows: st.dataframe(pd.DataFrame(rows,columns=["BP","Sugar","Weight","Date"]),use_container_width=True)
    with c2:
        cur.execute("SELECT name,time,days FROM medicines WHERE elder=?",(elder_sel,)); rows=cur.fetchall()
        if rows: st.dataframe(pd.DataFrame(rows,columns=["Medicine","Time","Days"]),use_container_width=True)
        else: st.info("No Medicines Added by Elder Yet.")
    with c3:
        st.subheader("🎮 Elder Game Scores - VIEW ONLY - You Cannot Play!")
        cur.execute("SELECT game,marks,date FROM games WHERE elder=? ORDER BY rowid DESC",(elder_sel,)); rows=cur.fetchall()
        if rows:
            df=pd.DataFrame(rows,columns=["Game","Marks","Date"]); st.dataframe(df,use_container_width=True); st.bar_chart(df.set_index("Game")["Marks"])
        else: st.info("Elder Has Not Played Yet.")
    with c4:
        cur.execute("SELECT msg,date FROM sos WHERE elder=? ORDER BY rowid DESC",(elder_sel,)); rows=cur.fetchall()
        if rows:
            for r in rows: st.error(f"🚨 SOS: {r[0]} on {r[1]}")
        else: st.success("No SOS. Elder is Safe ✅")
