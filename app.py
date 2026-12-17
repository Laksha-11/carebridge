# ============================================================
# CareBridge - Elderly Companion & Wellness Check-in App
# Python + Streamlit + SQLite3 + Pandas
# OLD (Kept): Login, 12 Games, Health, Mood, Memory, SOS, Leaderboard, Caregiver View-Only
# NEW:
# 1. AI Companion Chatbot | 2. Daily Wellness Score /100 | 3. Memory Lane Photo Gallery
# 4. Inactivity Alert | 5. Large Text Accessibility Mode | 6. Weekly Analytics + Download Report
# 7. Medicine Rule: CAREGIVER ADDS, ELDER ONLY SEES + TAKES
# + ATTRACTIVE DESIGN: Gradient, Cards, Big Buttons
# ============================================================
import streamlit as st
import sqlite3, random, datetime, pandas as pd, io

st.set_page_config(page_title="CareBridge - Elder Companion", page_icon="💖", layout="wide")

# ---------- 5. LARGE TEXT MODE + ATTRACTIVE CSS ----------
if "large_mode" not in st.session_state: st.session_state.large_mode=False
large = st.sidebar.toggle("🔍 LARGE TEXT MODE - Big Letters", value=st.session_state.large_mode)
st.session_state.large_mode = large
FONT = "26px" if large else "18px"
TITLE = "48px" if large else "36px"
BTN = "24px" if large else "18px"

st.markdown(f"""
<style>
.stApp {{ background: linear-gradient(180deg,#FFF7ED 0%, #FFE4E6 45%, #DBEAFE 100%); font-size:{FONT}; }}
h1 {{ font-size:{TITLE} !important; color:#BE123C !important; text-align:center; font-weight:800; }}
h2,h3 {{ color:#9F1239 !important; }}
.stButton>button {{ background:linear-gradient(90deg,#F43F5E,#FB923C); color:white !important; border-radius:20px !important; padding:14px 22px !important; font-size:{BTN} !important; font-weight:700 !important; border:none; box-shadow:0 4px 14px rgba(0,0,0,0.15); }}
.stButton>button:hover {{ transform:scale(1.03); }}
div[data-testid="stTabs"] button {{ font-size:{BTN} !important; font-weight:700 !important; background:white; border-radius:15px !important; padding:10px 14px !important; }}
.metric-card {{ background:white; padding:18px; border-radius:20px; box-shadow:0 4px 20px rgba(0,0,0,0.08); text-align:center; }}
.welcome {{ background:linear-gradient(90deg,#F43F5E,#F97316,#FACC15); color:white; padding:22px; border-radius:22px; text-align:center; font-size:{TITLE}; font-weight:800; }}
.med-card {{ background:white; padding:18px; border-radius:20px; margin-bottom:12px; border-left:6px solid #F43F5E; }}
</style>
""", unsafe_allow_html=True)

# ---------- DATABASE ----------
con = sqlite3.connect("carebridge_v3.db", check_same_thread=False)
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
con.commit()
today = str(datetime.date.today()); now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

def save_game(elder,gname,marks):
    cur.execute("INSERT INTO games(elder,game,marks,level,date) VALUES(?,?,?,?,?)",(elder,gname,marks,"Easy",today)); con.commit()
def do_checkin(elder):
    cur.execute("INSERT OR REPLACE INTO checkins(elder,last_checkin,date) VALUES(?,?,?)",(elder,now_str,today)); con.commit()
def voice_box(t): st.info(f"🔊 {t}")

# ---------- LOGIN / REGISTER ----------
if "user" not in st.session_state: st.session_state.user=None
if st.session_state.user is None:
    st.markdown('<div class="welcome">💖 CareBridge<br><span style="font-size:20px">Your Elderly Companion & Wellness Friend</span></div>', unsafe_allow_html=True)
    st.markdown("### 🌸 Caring for Elders, With Love • Play • Talk • Stay Healthy • Stay Connected")
    c1,c2,c3=st.columns(3)
    c1.markdown('<div class="metric-card">🎮<br><b>12 Brain Games</b><br>Play & Win Stars</div>', unsafe_allow_html=True)
    c2.markdown('<div class="metric-card">🤖<br><b>AI Friend</b><br>Talk Anytime</div>', unsafe_allow_html=True)
    c3.markdown('<div class="metric-card">💖<br><b>Wellness Score</b><br>Daily Health /100</div>', unsafe_allow_html=True)
    tab_login, tab_reg = st.tabs(["🔐 Login", "✨ Create Account"])
    with tab_login:
        u=st.text_input("Username"); p=st.text_input("Password", type="password")
        if st.button("Login", use_container_width=True):
            cur.execute("SELECT * FROM users WHERE username=? AND password=?",(u,p)); r=cur.fetchone()
            if r: st.session_state.user=r; st.rerun()
            else: st.error("Wrong Username / Password!")
    with tab_reg:
        name=st.text_input("Full Name"); un=st.text_input("Choose Username"); pw=st.text_input("Choose Password", type="password")
        role=st.selectbox("I am a",["Elder","Caregiver"]); age=st.number_input("Age",1,120,65); phone=st.text_input("Phone"); emer=st.text_input("Emergency Contact")
        if st.button("Create My Account", use_container_width=True):
            if not name or not un or not pw: st.error("Fill Name, Username, Password!")
            else:
                code="ELD-"+un.upper()[:4]+"-"+str(random.randint(100,999))
                try: cur.execute("INSERT INTO users VALUES(?,?,?,?,?,?,?,?)",(un,pw,name,role,age,phone,emer,code)); con.commit(); st.success(f"Account Created! Your Pairing Code: {code} - NOTE IT!")
                except: st.error("Username Already Taken!")
    st.stop()

user=st.session_state.user
username,password,name,role,age,phone,emer,mycode=user
st.sidebar.title(f"Hi, {name} 👋"); st.sidebar.write(f"Role: {role}")
if role=="Elder": st.sidebar.success(f"Your Pairing Code: {mycode}")
if st.sidebar.button("Logout"): st.session_state.user=None; st.rerun()

# ---------- ELDER ----------
if role=="Elder":
    elder=username
    do_checkin(elder)
    st.markdown(f'<div class="welcome">Welcome {name} ❤️<br><span style="font-size:20px">Today is a Beautiful Day!</span></div>', unsafe_allow_html=True)
    cur.execute("SELECT score FROM wellness WHERE elder=? AND date=?",(elder,today)); wr=cur.fetchone()
    wscore = wr[0] if wr else 0
    st.markdown(f"### 💖 Today's Wellness Score: **{wscore} / 100**")
    st.progress(wscore/100)
    if wscore>=80: st.success("Amazing! You are doing Great Today! 🌟")
    elif wscore>=40: st.info("Good Start! Drink water & take medicine to reach 100!")
    else: st.warning("Let's Start Today! Take Medicine + Drink Water + Play a Game!")

    t1,t2,t3,t4,t5,t6,t7,t8,t9 = st.tabs(["💊 Medicines","🎮 Games","💖 Wellness Score","🤖 AI Friend","❤️ Health","😊 Mood","📸 Memory Lane","📞 SOS","📊 Weekly Report"])

    # ===== 1. MEDICINES - ELDER VIEW ONLY, CANNOT ADD! =====
    with t1:
        st.header("💊 My Medicines - Added By My Caregiver")
        st.info("👩‍⚕️ Your Caregiver added these medicines for you. You only need to take them on time!")
        cur.execute("SELECT name,time,days FROM medicines WHERE elder=?",(elder,)); rows=cur.fetchall()
        if rows:
            for med_name, med_time, med_days in rows:
                st.markdown(f'<div class="med-card"><h3>💊 {med_name}</h3><p style="font-size:20px;">⏰ Time: <b>{med_time}</b> &nbsp; | &nbsp; 📅 {med_days}</p></div>', unsafe_allow_html=True)
            st.markdown("---")
            st.subheader("Did You Take Your Medicine?")
            if st.button("✅ YES, I Took My Medicine Today 🎉", use_container_width=True):
                st.balloons(); st.success("Great! Well Done! Your Caregiver will be Happy! ❤️")
        else:
            st.warning("No Medicines Added Yet. Please Ask Your Caregiver to Add!")

    # ===== 2. GAMES - ELDER ONLY PLAYS, ALL 12 =====
    with t2:
        st.header("🎮 Brain Games - Play & Win!")
        cur.execute("SELECT COALESCE(SUM(marks),0), COUNT(*) FROM games WHERE elder=?",(elder,)); tot,cnt=cur.fetchone()
        c1,c2,c3=st.columns(3); c1.metric("⭐ Total Score",tot); c2.metric("🎮 Games Played",cnt); c3.metric("🏆 Stars",cnt)
        st.markdown(f"### Your Total Score: **{tot}** | Games Played: **{cnt}**")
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
            st.subheader("2. Snake Game")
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
            st.write("Row 1: 1 | ? | 3 | 4 -> ? = 2"); st.write("Row 2: 5 | 6 | ? | 8 -> ? = 7")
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
                else: st.error("Hint: 4th is Green!")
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

    with t3: # NEW - DAILY WELLNESS SCORE
        st.header("💖 Daily Wellness Score - Out of 100")
        st.write("Medicine (25) + Water (25) + Mood (25) + Activity (25) = 100")
        med_done=st.checkbox("✅ I Took My Medicine Today (25 Points)")
        water=st.slider("💧 How Many Glasses of Water Today?",0,8,0)
        mood_sel=st.selectbox("😊 How Are You Feeling Today?",["😊 Happy (25)","😐 Okay (15)","😔 Sad (5)","😴 Tired (10)"])
        activity=st.selectbox("🚶 Did You Walk / Exercise Today?",["Yes - Walked 30 mins (25)","Yes - Light Walk (15)","No Walk (0)"])
        mood_pts={"😊 Happy (25)":25,"😐 Okay (15)":15,"😔 Sad (5)":5,"😴 Tired (10)":10}[mood_sel]
        act_pts={"Yes - Walked 30 mins (25)":25,"Yes - Light Walk (15)":15,"No Walk (0)":0}[activity]
        med_pts=25 if med_done else 0; water_pts=int((water/8)*25)
        total=med_pts+water_pts+mood_pts+act_pts
        st.markdown(f"### Your Score Today: **{total} / 100**"); st.progress(total/100)
        c1,c2,c3,c4=st.columns(4); c1.metric("💊 Medicine",med_pts); c2.metric("💧 Water",water_pts); c3.metric("😊 Mood",mood_pts); c4.metric("🚶 Activity",act_pts)
        if st.button("💾 Save Today's Wellness Score"):
            cur.execute("INSERT INTO wellness VALUES(?,?,?,?,?,?,?)",(elder,today,med_pts,water,mood_pts,act_pts,total))
            cur.execute("INSERT INTO mood VALUES(?,?,?,?)",(elder,mood_sel,"Wellness Check-in",today)); con.commit(); do_checkin(elder)
            st.success(f"Saved! Your Wellness Score is {total}/100!"); st.balloons()
        cur.execute("SELECT date,medicine_done,water,mood_score,activity,score FROM wellness WHERE elder=? ORDER BY date DESC LIMIT 7",(elder,)); rows=cur.fetchall()
        if rows:
            df=pd.DataFrame(rows,columns=["Date","Medicine","Water","Mood","Activity","Score"]); st.dataframe(df,use_container_width=True); st.bar_chart(df.set_index("Date")["Score"])

    with t4: # NEW - AI COMPANION CHATBOT
        st.header("🤖 AI Friend - Talk To Me!")
        st.write("I am your friendly companion. Tell me how you feel, ask me anything!")
        cur.execute("SELECT role,msg FROM chat WHERE elder=? ORDER BY rowid ASC LIMIT 20",(elder,)); history=cur.fetchall()
        for r,msg in history:
            if r=="user": st.markdown(f"**🧑 You:** {msg}")
            else: st.markdown(f"**🤖 AI Friend:** {msg}")
        user_msg=st.text_input("Type Here - e.g. I feel lonely / Suggest exercise / Tell me a joke", key="ai_in")
        if st.button("Send to AI Friend 💬"):
            if user_msg.strip()=="": st.warning("Please type something!")
            else:
                cur.execute("INSERT INTO chat VALUES(?,?,?,?)",(elder,"user",user_msg,today)); con.commit()
                low=user_msg.lower()
                if any(w in low for w in ["lonely","sad","alone","cry","depress"]): reply="I am here for you, my dear friend. You are not alone. I am always with you. Let's take 3 deep breaths together. In... Out... Would you like to listen to a happy memory or play a game? You are loved. ❤️"
                elif any(w in low for w in ["exercise","walk","yoga","activity"]): reply="Great idea! Let's do gentle exercise: 1. Walk in your garden for 10 mins, 2. Stretch your arms up 5 times, 3. Drink 1 glass of water. Do slowly, don't rush. You are doing wonderful! 🚶"
                elif any(w in low for w in ["medicine","tablet","pill"]): reply="Please remember to take your medicine on time. Check your Medicines tab for today's time. If you already took it, great! Mark it as done. Your health is precious. 💊"
                elif any(w in low for w in ["joke","funny","laugh"]): reply="Here's a joke for you: Why did the tomato blush? Because it saw the salad dressing! 😂 You have a beautiful smile, keep smiling!"
                elif any(w in low for w in ["hello","hi","namaste","good morning"]): reply=f"Hello {name}! So happy to see you! How are you feeling today? Did you drink water? Tell me about your day! 🌸"
                elif any(w in low for w in ["food","eat","hungry"]): reply="Eat something healthy today - Dal, Rice, Fruits, and lots of water. Avoid too much sugar. Your body needs love too! 🍎"
                elif any(w in low for w in ["sleep","tired"]): reply="Rest is important. Try to sleep early, drink warm milk, and keep your room calm. You did a lot today. Sleep well, my friend. 😴"
                else: reply=f"Thank you for sharing that with me, {name}. I hear you. You are strong and wonderful. Would you like to: 1. Play a Brain Game? 2. See your Memories? 3. Do a Wellness Check? I am always here for you. 💖"
                cur.execute("INSERT INTO chat VALUES(?,?,?,?)",(elder,"ai",reply,today)); con.commit(); st.rerun()
        q1,q2,q3=st.columns(3)
        if q1.button("💬 I Feel Lonely"): cur.execute("INSERT INTO chat VALUES(?,?,?,?)",(elder,"user","I feel lonely",today)); cur.execute("INSERT INTO chat VALUES(?,?,?,?)",(elder,"ai","I am here for you. You are never alone. Let's play a game together or see your happy memories! ❤️",today)); con.commit(); st.rerun()
        if q2.button("🏃 Suggest Exercise"): cur.execute("INSERT INTO chat VALUES(?,?,?,?)",(elder,"user","Suggest exercise",today)); cur.execute("INSERT INTO chat VALUES(?,?,?,?)",(elder,"ai","Let's walk 10 mins, stretch arms 5 times, and drink water. Slow and happy! 🚶",today)); con.commit(); st.rerun()
        if q3.button("😂 Tell Joke"): cur.execute("INSERT INTO chat VALUES(?,?,?,?)",(elder,"user","Tell me a joke",today)); cur.execute("INSERT INTO chat VALUES(?,?,?,?)",(elder,"ai","Why did the banana go to the doctor? Because it wasn't peeling well! 😂",today)); con.commit(); st.rerun()

    with t5: # OLD - Health
        st.header("❤️ My Health"); bp=st.text_input("BP - e.g. 120/80"); sg=st.text_input("Sugar"); wt=st.text_input("Weight")
        if st.button("Save Health"):
            cur.execute("INSERT INTO health VALUES(?,?,?,?,?)",(elder,bp,sg,wt,today)); con.commit(); st.success("Health Saved!")
        cur.execute("SELECT bp,sugar,weight,date FROM health WHERE elder=? ORDER BY rowid DESC LIMIT 10",(elder,)); rows=cur.fetchall()
        if rows: st.dataframe(pd.DataFrame(rows,columns=["BP","Sugar","Weight","Date"]),use_container_width=True)

    with t6: # OLD - Mood
        st.header("😊 How Are You Feeling?")
        mood=st.selectbox("My Mood",["😊 Happy","😐 Okay","😔 Sad","😡 Angry","😴 Tired"]); note=st.text_input("Note - What Happened?")
        if st.button("Save Mood"):
            cur.execute("INSERT INTO mood VALUES(?,?,?,?)",(elder,mood,note,today)); con.commit(); st.success("Mood Saved!"); st.balloons()
        cur.execute("SELECT mood,note,date FROM mood WHERE elder=? ORDER BY rowid DESC LIMIT 10",(elder,)); rows=cur.fetchall()
        if rows: st.dataframe(pd.DataFrame(rows,columns=["Mood","Note","Date"]),use_container_width=True)

    with t7: # NEW - MEMORY LANE PHOTO GALLERY
        st.header("📸 Memory Lane - Your Beautiful Memories")
        st.write("Upload family photos, save with title & story, revisit anytime!")
        up=st.file_uploader("📷 Upload Family Photo", type=["jpg","png","jpeg"])
        ptitle=st.text_input("Memory Title - e.g. My Wedding"); pdesc=st.text_area("Memory Story")
        if st.button("💾 Save This Memory"):
            if up is None: st.error("Please Upload a Photo First!")
            else:
                img_bytes=up.read(); cur.execute("INSERT INTO photos VALUES(?,?,?,?,?)",(elder,ptitle,pdesc,img_bytes,today)); con.commit(); st.success("Memory Saved in Gallery! ❤️"); st.balloons()
        cur.execute("SELECT title,desc,photo,date FROM photos WHERE elder=? ORDER BY rowid DESC",(elder,)); prows=cur.fetchall()
        if prows:
            st.subheader(f"🖼️ Your Gallery - {len(prows)} Memories")
            for title,desc,blob,date in prows:
                st.markdown(f"### 💖 {title} - {date}")
                try: st.image(io.BytesIO(blob), width=400)
                except: st.write("Photo")
                st.write(desc); st.markdown("---")
        else: st.info("No Photos Yet. Upload your first family photo above!")

    with t8: # OLD - SOS
        st.header("📞 SOS - Emergency"); st.error("If you need help, press below! Caregiver will see it!")
        if st.button("🚨 SEND SOS - I NEED HELP!", use_container_width=True):
            cur.execute("INSERT INTO sos VALUES(?,?,?)",(elder,"NEED HELP!",today)); con.commit(); st.success("SOS Sent! Help is Coming!"); st.balloons()

    with t9: # NEW - WEEKLY REPORT + Leaderboard
        st.header("📊 Weekly Wellness Report")
        cur.execute("SELECT date,score FROM wellness WHERE elder=? ORDER BY date DESC LIMIT 7",(elder,)); wrows=cur.fetchall()
        cur.execute("SELECT mood,note,date FROM mood WHERE elder=? ORDER BY rowid DESC LIMIT 7",(elder,)); mrows=cur.fetchall()
        cur.execute("SELECT game,marks,date FROM games WHERE elder=? ORDER BY rowid DESC LIMIT 10",(elder,)); grows=cur.fetchall()
        if wrows:
            wdf=pd.DataFrame(wrows,columns=["Date","Wellness Score"]); st.dataframe(wdf,use_container_width=True); st.bar_chart(wdf.set_index("Date")["Wellness Score"]); st.line_chart(wdf.set_index("Date")["Wellness Score"])
            st.write(f"Average Wellness This Week: **{wdf['Wellness Score'].mean():.1f} / 100**")
        else: st.info("No Wellness Data Yet. Fill Wellness Score tab today!")
        if mrows: st.subheader("😊 Mood History"); st.dataframe(pd.DataFrame(mrows,columns=["Mood","Note","Date"]),use_container_width=True)
        if grows: st.subheader("🎮 Game History"); st.dataframe(pd.DataFrame(grows,columns=["Game","Marks","Date"]),use_container_width=True)
        if wrows or mrows or grows:
            report = f"CareBridge Weekly Report for {name}\nDate: {today}\n\nWellness:\n{pd.DataFrame(wrows).to_string() if wrows else 'No Data'}\n\nMood:\n{pd.DataFrame(mrows).to_string() if mrows else 'No Data'}\n\nGames:\n{pd.DataFrame(grows).to_string() if grows else 'No Data'}"
            st.download_button("📥 Download Weekly Report", data=report, file_name=f"CareBridge_Weekly_{elder}.txt", mime="text/plain")
        st.markdown("---"); st.header("🏆 Leaderboard")
        cur.execute("SELECT elder, COALESCE(SUM(marks),0) as total FROM games GROUP BY elder ORDER BY total DESC"); rows=cur.fetchall()
        if rows: st.dataframe(pd.DataFrame(rows,columns=["Elder","Total Score"]),use_container_width=True)

# ---------- CAREGIVER - VIEW ONLY + ADDS MEDICINE ----------
else:
    st.markdown(f'<div class="welcome">Caregiver Dashboard - {name} 👀<br><span style="font-size:20px">You Can Only SEE Games. Only YOU Add Medicines!</span></div>', unsafe_allow_html=True)
    code_in=st.text_input("Enter Elder Pairing Code to Connect")
    if st.button("Connect Elder"):
        cur.execute("SELECT username,name FROM users WHERE pair_code=? AND role='Elder'",(code_in,)); r=cur.fetchone()
        if r: cur.execute("INSERT OR IGNORE INTO links VALUES(?,?)",(username,r[0])); con.commit(); st.success(f"Connected to {r[1]}!")
        else: st.error("Wrong Code!")
    cur.execute("SELECT elder FROM links WHERE caregiver=?",(username,)); linked=[x[0] for x in cur.fetchall()]
    if not linked: st.warning("No Elder Connected Yet."); st.stop()
    elder_sel=st.selectbox("Select Elder to Monitor",linked)
    cur.execute("SELECT name,age,phone,emergency FROM users WHERE username=?",(elder_sel,)); info=cur.fetchone()
    st.success(f"Monitoring: {info[0]} | Age: {info[1]} | Phone: {info[2]} | Emergency: {info[3]}")
    # INACTIVITY ALERT
    cur.execute("SELECT last_checkin FROM checkins WHERE elder=?",(elder_sel,)); ck=cur.fetchone()
    if ck:
        last=ck[0]
        try:
            last_dt=datetime.datetime.strptime(last,"%Y-%m-%d %H:%M"); diff=(datetime.datetime.now()-last_dt).total_seconds()/3600
            if diff>24: st.error(f"🚨 INACTIVITY ALERT! Elder last active: {last} - More than 24 hours ago! Please CALL them!")
            elif diff>6: st.warning(f"⚠️ Elder last active {last} - {diff:.1f} hours ago. Check in soon.")
            else: st.success(f"✅ Elder Active Recently: {last} - All Good!")
        except: st.info(f"Last Check-in: {last}")
    else: st.error("🚨 INACTIVITY ALERT! Elder has NEVER checked in! Please Call!")
    c1,c2,c3,c4,c5=st.tabs(["👀 Overview","💊 Medicines - YOU ADD","🎮 Game Scores - VIEW ONLY","📞 SOS + Inactivity","📊 Weekly Report"])
    with c1:
        cur.execute("SELECT COALESCE(SUM(marks),0), COUNT(*) FROM games WHERE elder=?",(elder_sel,)); tot,cnt=cur.fetchone()
        cur.execute("SELECT score FROM wellness WHERE elder=? ORDER BY date DESC LIMIT 1",(elder_sel,)); ws=cur.fetchone()
        cc1,cc2,cc3=st.columns(3); cc1.metric("Elder Total Game Score",tot); cc2.metric("Games Played",cnt); cc3.metric("Latest Wellness /100",ws[0] if ws else 0)
        if ws: st.progress(ws[0]/100)
        cur.execute("SELECT mood,note,date FROM mood WHERE elder=? ORDER BY rowid DESC LIMIT 5",(elder_sel,)); rows=cur.fetchall()
        st.subheader("Recent Mood")
        if rows: st.dataframe(pd.DataFrame(rows,columns=["Mood","Note","Date"]),use_container_width=True)
        cur.execute("SELECT bp,sugar,weight,date FROM health WHERE elder=? ORDER BY rowid DESC LIMIT 5",(elder_sel,)); rows=cur.fetchall()
        st.subheader("Recent Health")
        if rows: st.dataframe(pd.DataFrame(rows,columns=["BP","Sugar","Weight","Date"]),use_container_width=True)
    with c2: # CAREGIVER ADDS MEDICINE - ELDER CANNOT!
        st.header("💊 Add Medicine For Elder")
        st.info("You are the Caregiver. Only YOU can add medicines here. Elder can only see them!")
        mn=st.text_input("Medicine Name - e.g. Paracetamol")
        mt=st.text_input("Time - e.g. 8 AM / After Lunch")
        md=st.selectbox("Days",["Daily","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"])
        if st.button("➕ Add Medicine For Elder", use_container_width=True):
            if mn.strip()=="": st.error("Please Type Medicine Name!")
            else:
                cur.execute("INSERT INTO medicines VALUES(?,?,?,?)",(elder_sel,mn,mt,md)); con.commit(); st.success(f"Added {mn} for {elder_sel}! Elder can now see it! ✅"); st.rerun()
        st.markdown("---"); st.subheader("Current Medicines - You Added")
        cur.execute("SELECT name,time,days FROM medicines WHERE elder=?",(elder_sel,)); rows=cur.fetchall()
        if rows:
            for i,(mname,mtime,mdays) in enumerate(rows):
                col1,col2=st.columns([4,1])
                col1.write(f"💊 **{mname}** - ⏰ {mtime} - 📅 {mdays}")
                if col2.button("🗑️ Delete", key=f"delmed{i}"):
                    cur.execute("DELETE FROM medicines WHERE elder=? AND name=? AND time=?",(elder_sel,mname,mtime)); con.commit(); st.success("Deleted!"); st.rerun()
        else: st.info("No Medicines Yet. Add Above!")
    with c3:
        st.subheader("🎮 Elder Game Scores - VIEW ONLY - You Cannot Play!")
        cur.execute("SELECT game,marks,date FROM games WHERE elder=? ORDER BY rowid DESC",(elder_sel,)); rows=cur.fetchall()
        if rows:
            df=pd.DataFrame(rows,columns=["Game","Marks","Date"]); st.dataframe(df,use_container_width=True); st.bar_chart(df.set_index("Game")["Marks"])
        else: st.info("Elder Has Not Played Yet.")
    with c4:
        st.subheader("📞 SOS Alerts")
        cur.execute("SELECT msg,date FROM sos WHERE elder=? ORDER BY rowid DESC",(elder_sel,)); rows=cur.fetchall()
        if rows:
            for r in rows: st.error(f"🚨 SOS: {r[0]} on {r[1]}")
        else: st.success("No SOS. Elder is Safe ✅")
        st.subheader("📸 Elder Memories - View Only")
        cur.execute("SELECT title,desc,photo,date FROM photos WHERE elder=? ORDER BY rowid DESC LIMIT 5",(elder_sel,)); prows=cur.fetchall()
        for title,desc,blob,date in prows:
            st.markdown(f"**{title}** - {date}")
            try: st.image(io.BytesIO(blob), width=300)
            except: pass
            st.write(desc)
    with c5:
        st.subheader("📊 Elder Weekly Report")
        cur.execute("SELECT date,score FROM wellness WHERE elder=? ORDER BY date DESC LIMIT 7",(elder_sel,)); wrows=cur.fetchall()
        if wrows:
            wdf=pd.DataFrame(wrows,columns=["Date","Wellness Score"]); st.dataframe(wdf,use_container_width=True); st.bar_chart(wdf.set_index("Date")["Wellness Score"])
            report=f"CareBridge Weekly Report for {elder_sel}\n{wdf.to_string()}\nCaregiver: {name}"
            st.download_button("📥 Download Elder Weekly Report", data=report, file_name=f"CareBridge_Weekly_{elder_sel}.txt", mime="text/plain")
        else: st.info("No Wellness Data Yet.")
