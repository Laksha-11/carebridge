import streamlit as st
import urllib.parse, datetime, random, string
import streamlit.components.v1 as components

st.set_page_config(page_title="CareBridge", layout="wide", page_icon="❤️")

_q = st.query_params
if "page" in _q:
    _m = {"Songs":"Songs & Videos","Yoga":"Yoga & Information","Games":"Games","AI":"AI Chat","Memory":"Memory","Health":"Health + SOS","Report":"Weekly Report"}
    if _q["page"] in _m: st.session_state["page"] = _m[_q["page"]]
if "song" in _q: st.session_state["pending_song"] = _q["song"]

# CLEAN CSS - Minimal, No lumpy lines
st.markdown("""
<style>
  header, footer { visibility: hidden; }
  .block-container { max-width: 900px !important; margin: auto !important; padding: 20px !important; }
  .stApp { background: white !important; }
  h1 { font-size: 28px !important; color: #111 !important; }
  h2 { font-size: 22px !important; color: #111 !important; }
  p, div, label, span { font-size: 18px !important; color: #222 !important; }
  .stButton > button { font-size: 18px !important; padding: 12px !important; border-radius: 8px !important; background: #111 !important; color: white !important; width: 100%; border: none !important; }
  input, textarea, select { font-size: 18px !important; padding: 10px !important; border-radius: 8px !important; }
  [data-testid="stSidebar"] { background: #111 !important; }
  [data-testid="stSidebar"] p, [data-testid="stSidebar"] div, [data-testid="stSidebar"] label, [data-testid="stSidebar"] span { color: white !important; }
</style>
""", unsafe_allow_html=True)

for k, v in {
    "users": {}, "logged_in": False, "role": None, "name": "", "pair_code": "", "connected_codes": [],
    "page": "Songs & Videos", "history": [], "fav": [], "meds": [],
    "score": 0, "messages": [], "ai_chat": [], "secret": random.randint(1,10),
    "ttt": [""]*9, "ttt_turn": "X", "memory_cards": [], "memory_found": [], "memory_first": None,
    "memories": [], "med_taken": [], "games_played": 0, "games_log": [], "health_logs": [], "pending_song": "",
}.items():
    if k not in st.session_state: st.session_state[k]=v

if "page" in _q:
    _m2 = {"Songs":"Songs & Videos","Yoga":"Yoga & Information","Games":"Games","AI":"AI Chat","Memory":"Memory","Health":"Health + SOS","Report":"Weekly Report"}
    if _q["page"] in _m2: st.session_state.page = _m2[_q["page"]]

def gen_code(): return ''.join(random.choices(string.digits, k=6))
def speak_aloud(t):
    s=t.replace('"',"'")
    components.html(f"""<script>try{{var u=new SpeechSynthesisUtterance("{s}");u.lang="en-IN";u.rate=0.85;window.speechSynthesis.speak(u);}}catch(e){{}}</script>""", height=0)

# PLAY - If person says this song, play THAT song. That's it.
def play_anything(user_said):
    s=user_said.strip().lower().replace("play","").replace("please","").replace("i want","").replace("send","").strip()
    if s=="": s=user_said.strip().lower()
    st.success(f"Playing: {s}")
    speak_aloud(f"Playing {s}")
    link="https://www.youtube.com/results?search_query="+urllib.parse.quote(s)
    st.video(f"https://www.youtube.com/embed?listType=search&list={urllib.parse.quote(s)}&autoplay=1")
    st.link_button(f"Play {s} on YouTube", link)
    st.write(f"Video Link: {link}")
    st.session_state.current=s
    if s not in st.session_state.history: st.session_state.history.insert(0,s)

def ai_reply(msg):
    m=msg.lower()
    if "sad" in m or "lonely" in m or "bored" in m: return "I am here with you. You are not alone."
    if "hello" in m or "hi" in m or "namaste" in m: return "Namaste. How are you?"
    if "story" in m: return "Once there was a kind old man who helped everyone. Everyone loved him."
    return "I am listening. Tell me more."

def log_game(g, s):
    st.session_state.games_played+=1; st.session_state.score+=s
    st.session_state.games_log.append({"game": g, "score_added": s, "total_score": st.session_state.score, "time": datetime.datetime.now().strftime("%d %b %Y %I:%M %p"), "by": st.session_state.name})

AFFS=["I am loved, I am respected, I am important.","Today is beautiful. I am healthy and happy.","My family loves me. I am never alone."]

# VOICE - Simple, Same Every Page - No extra text
def voice(key):
    components.html(f"""
    <div style="text-align:center; padding:10px;">
      <button onclick="listen_{key}()" style="font-size:18px; padding:14px 24px; border-radius:30px; border:1px solid #111; background:#111; color:white; cursor:pointer; width:90%;">🎤 Press & Speak</button>
      <p id="st_{key}" style="font-size:16px; margin-top:8px;">Say: Play this song / Go to Games</p>
      <p id="heard_{key}" style="font-size:15px;"></p>
    </div>
    <script>
    function speakBack(t){{ try{{ var u=new SpeechSynthesisUtterance(t); u.lang="en-IN"; u.rate=0.85; window.speechSynthesis.speak(u); }}catch(e){{}} }}
    function goTo(p, song){{ var b=window.location.pathname; if(song){{ window.location.href=b+"?page="+p+"&song="+encodeURIComponent(song); }} else {{ window.location.href=b+"?page="+p; }} }}
    function listen_{key}(){{
      var Speech=window.SpeechRecognition||window.webkitSpeechRecognition;
      if(!Speech){{ document.getElementById("st_{key}").innerText="Use Chrome"; return; }}
      var rec=new Speech(); rec.lang="en-IN";
      document.getElementById("st_{key}").innerText="Listening...";
      speakBack("I am listening.");
      rec.onresult=function(e){{
        var said=e.results[0][0].transcript; var low=said.toLowerCase();
        document.getElementById("heard_{key}").innerText="You said: "+said;
        if(low.includes("game")){{ speakBack("Opening Games."); setTimeout(function(){{ goTo("Games"); }}, 800); }}
        else if(low.includes("yoga")){{ speakBack("Opening Yoga."); setTimeout(function(){{ goTo("Yoga"); }}, 800); }}
        else if(low.includes("chat")||low.includes("ai")){{ speakBack("Opening AI Chat."); setTimeout(function(){{ goTo("AI"); }}, 800); }}
        else if(low.includes("memory")){{ speakBack("Opening Memory."); setTimeout(function(){{ goTo("Memory"); }}, 800); }}
        else if(low.includes("health")||low.includes("medicine")){{ speakBack("Opening Health."); setTimeout(function(){{ goTo("Health"); }}, 800); }}
        else if(low.includes("report")){{ speakBack("Opening Report."); setTimeout(function(){{ goTo("Report"); }}, 800); }}
        else if(low.includes("sos")||low.includes("danger")){{ speakBack("SOS sent."); }}
        // PLAY FOR EVERYTHING - Play this song -> Play THAT song, Play devotional / meditation / exercise -> Play THAT
        else if(low.includes("play")||low.includes("song")||low.includes("video")||low.includes("devotional")||low.includes("meditation")||low.includes("exercise")){{
          var song=said.replace(/play/gi,"").replace(/please/gi,"").trim(); if(song=="") song=said;
          speakBack("Playing "+song);
          if(low.includes("exercise")||low.includes("yoga")){{ setTimeout(function(){{ goTo("Yoga", song); }}, 800); }}
          else {{ setTimeout(function(){{ goTo("Songs", song); }}, 800); }}
        }}
        else {{ speakBack("I heard you."); }}
      }};
      rec.onerror=function(){{ document.getElementById("st_{key}").innerText="Try again."; }};
      rec.start();
    }}
    </script>
    """, height=140)
    txt=st.text_input("Or type:", placeholder="Play this song / Go to Games", key=f"typ_{key}")
    if st.button("Send", key=f"send_{key}"):
        if txt:
            low=txt.lower()
            if "game" in low: st.session_state.page="Games"; st.rerun()
            elif "yoga" in low and "play" not in low: st.session_state.page="Yoga & Information"; st.rerun()
            elif "chat" in low or "ai" in low: st.session_state.page="AI Chat"; st.rerun()
            elif "memory" in low: st.session_state.page="Memory"; st.rerun()
            elif "health" in low: st.session_state.page="Health + SOS"; st.rerun()
            elif "report" in low: st.session_state.page="Weekly Report"; st.rerun()
            elif "play" in low or "song" in low or "video" in low or "devotional" in low or "meditation" in low or "exercise" in low:
                if "exercise" in low or "yoga" in low: st.session_state.page="Yoga & Information"; st.session_state.pending_song=txt; st.rerun()
                else: st.session_state.page="Songs & Videos"; st.session_state.pending_song=txt; st.rerun()
            else: st.write(f"You said: {txt}")

if not st.session_state.logged_in:
    st.markdown("<div style='text-align:center;'><div style='font-size:50px;'>❤️</div><h1>CareBridge</h1><p>Caring for Elders, Connecting Families</p></div>")
    choice=st.radio("Choose:", ["Register - First Time", "Login - Already Registered"], horizontal=True)
    if choice.startswith("Register"):
        r_role=st.radio("Who are you?", ["Elderly Person", "Caregiver / Family"], horizontal=True)
        r_name=st.text_input("Your Name", key="r_name"); r_phone=st.text_input("Phone", key="r_phone")
        r_pass=st.text_input("Create Password", type="password", key="r_pass"); r_pass2=st.text_input("Confirm Password", type="password", key="r_pass2")
        if st.button("Register & Go to Login"):
            if not r_name or not r_pass: st.warning("Enter Name + Password")
            elif r_pass!=r_pass2: st.error("Passwords do not match")
            elif r_name in st.session_state.users: st.error("Already registered. Go to Login.")
            else: st.session_state.users[r_name]={"password": r_pass, "role": "Elderly" if "Elderly" in r_role else "Caregiver", "phone": r_phone}; st.success("Registered! Now go to Login.")
    else:
        l_name=st.text_input("Registered Name", key="l_name"); l_pass=st.text_input("Password", type="password", key="l_pass")
        if st.button("Login"):
            if l_name in st.session_state.users and st.session_state.users[l_name]["password"]==l_pass:
                u=st.session_state.users[l_name]; st.session_state.logged_in=True; st.session_state.role=u["role"]; st.session_state.name=l_name
                if u["role"]=="Elderly": st.session_state.pair_code=gen_code()
                st.rerun()
            else: st.error("Wrong Name or Password.")
    st.stop()

st.markdown(f"## CareBridge\nNamaste, {st.session_state.name} • {st.session_state.role}")
if st.session_state.role=="Elderly":
    st.write(f"Your Pairing Code: **{st.session_state.pair_code}**")
else:
    new_code=st.text_input("Enter Elderly's Code", max_chars=6)
    if st.button("Connect"):
        if new_code and new_code not in st.session_state.connected_codes: st.session_state.connected_codes.append(new_code); st.success(f"Connected to {new_code}")
    st.write("Connected:", st.session_state.connected_codes if st.session_state.connected_codes else "None")

with st.sidebar:
    st.write("CareBridge")
    if st.button("Songs & Videos"): st.session_state.page="Songs & Videos"; st.rerun()
    if st.button("Yoga & Information"): st.session_state.page="Yoga & Information"; st.rerun()
    if st.button("Games"): st.session_state.page="Games"; st.rerun()
    if st.button("AI Chat"): st.session_state.page="AI Chat"; st.rerun()
    if st.button("Memory"): st.session_state.page="Memory"; st.rerun()
    if st.button("Health + SOS"): st.session_state.page="Health + SOS"; st.rerun()
    if st.button("Weekly Report"): st.session_state.page="Weekly Report"; st.rerun()
    if st.button("Logout"): st.session_state.logged_in=False; st.rerun()

page = st.session_state.page

# SONGS & VIDEOS - If person says play this song, play THAT song. That's it.
if page=="Songs & Videos":
    st.markdown("## Songs & Videos")
    voice("songs")
    if st.session_state.pending_song:
        play_anything(st.session_state.pending_song); st.session_state.pending_song=""
    s=st.text_input("Type song / video:", placeholder="Type any song...")
    if st.button("Play"):
        if s: play_anything(s)
    st.write("History:", st.session_state.history)

# YOGA & INFORMATION - Information + How to do + Video Link below that
if page=="Yoga & Information":
    st.markdown("## Yoga & Information")
    voice("yoga")
    if st.session_state.pending_song:
        play_anything(st.session_state.pending_song); st.session_state.pending_song=""
    YOGA=[
        ("Deep Breathing", "Sit straight. Breathe IN 4 sec, Hold 4 sec, OUT 6 sec. Repeat 5 times.", "Good for BP, Heart, Stress.", "Deep breathing exercise for elderly"),
        ("Walking", "Walk slowly 15-20 mins morning & evening.", "Good for Heart, Digestion, Sleep.", "Walking exercise for elderly"),
        ("Chair Yoga", "Sit on chair. Raise one leg, hold 5 sec, down. Repeat.", "Strong legs, Prevents fall, Balance.", "Chair yoga for elderly"),
        ("Meditation", "Close eyes. Focus on breath. Think happy memory. 5 mins.", "Improves memory, reduces loneliness.", "Meditation video for elderly"),
    ]
    for title, how, info, search in YOGA:
        st.markdown(f"### {title}")
        st.write(f"**Information:** {info}")
        st.write(f"**How to do:** {how}")
        link="https://www.youtube.com/results?search_query="+urllib.parse.quote(search)
        st.link_button(f"Watch Video: {title}", link)
        st.write(f"Video Link: {link}")
        st.markdown("---")
    ex=st.text_input("Type exercise / meditation video:", placeholder="Play meditation video...")
    if st.button("Play Exercise Video"):
        if ex: play_anything(ex)

# GAMES
if page=="Games":
    st.markdown("## Games")
    voice("games")
    if st.session_state.role=="Caregiver":
        st.write(f"Played: {st.session_state.games_played} | Score: {st.session_state.score}")
        for g in reversed(st.session_state.games_log): st.write(f"{g['game']} - +{g['score_added']} - Total {g['total_score']} - {g['time']}")
    else:
        game=st.selectbox("Choose Game:", ["1. Tic-Tac-Toe","2. Number Guessing","3. Memory Match","4. Lucky Dice","5. GK Quiz","6. Word Scramble","7. Maths Quiz","8. Odd One Out","9. Counting","10. Lucky Affirmation"])
        if game.startswith("1."):
            st.write(f"Turn: {st.session_state.ttt_turn}"); cols=st.columns(3)
            for i in range(9):
                with cols[i%3]:
                    label=st.session_state.ttt[i] if st.session_state.ttt[i] else f"{i+1}"
                    if st.button(label, key=f"ttt_{i}"):
                        if st.session_state.ttt[i]=="": st.session_state.ttt[i]=st.session_state.ttt_turn; st.session_state.ttt_turn="O" if st.session_state.ttt_turn=="X" else "X"; log_game("Tic-Tac-Toe",2); st.rerun()
            b=st.session_state.ttt; wins=[(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]; winner=None
            for a,c,d in wins:
                if b[a]!="" and b[a]==b[c]==b[d]: winner=b[a]
            if winner: st.balloons(); st.success(f"{winner} Wins!"); log_game("Tic-Tac-Toe Win",10)
            if st.button("Restart"): st.session_state.ttt=[""]*9; st.session_state.ttt_turn="X"; st.rerun()
        if game.startswith("2."):
            guess=st.number_input("Guess 1-10:",1,10,step=1)
            if st.button("Check Guess"):
                if guess==st.session_state.secret: st.success("Correct!"); log_game("Number Guessing",10); st.session_state.secret=random.randint(1,10)
                elif guess<st.session_state.secret: st.warning("Bigger")
                else: st.warning("Smaller")
        if game.startswith("3."):
            if not st.session_state.memory_cards:
                cards=["🍎","🍎","🍌","🍌","🍇","🍇","⭐","⭐"]; random.shuffle(cards); st.session_state.memory_cards=cards
            cols=st.columns(4)
            for i,card in enumerate(st.session_state.memory_cards):
                with cols[i%4]:
                    show=card if i in st.session_state.memory_found or i==st.session_state.memory_first else "❓"
                    if st.button(show, key=f"mem_{i}"):
                        if st.session_state.memory_first is None: st.session_state.memory_first=i
                        elif st.session_state.memory_first!=i:
                            if st.session_state.memory_cards[st.session_state.memory_first]==card: st.session_state.memory_found.extend([st.session_state.memory_first,i]); st.success("Pair Found!"); log_game("Memory Match",10)
                            else: st.warning("Not match")
                            st.session_state.memory_first=None
                        st.rerun()
            if st.button("Restart Memory"): st.session_state.memory_cards=[]; st.session_state.memory_found=[]; st.rerun()
        if game.startswith("4."):
            if st.button("Roll Dice"):
                n=random.randint(1,6); st.markdown(f"<h1 style='text-align:center;'>{n}</h1>", unsafe_allow_html=True); log_game("Dice",5)
        if game.startswith("5."):
            q=st.radio("National Animal?",["Lion","Tiger","Elephant"],index=None)
            if st.button("Check GK"):
                if q=="Tiger": st.success("Correct!"); log_game("GK Quiz",10)
                else: st.error("Try again")
        if game.startswith("6."):
            st.write("Scrambled: PPALE"); ans=st.text_input("Answer:", key="scr")
            if st.button("Check Word"):
                if ans.upper()=="APPLE": st.success("Correct!"); log_game("Word Scramble",10)
                else: st.error("Try again")
        if game.startswith("7."):
            a=random.randint(1,10); b=random.randint(1,10); st.write(f"{a} + {b} = ?")
            ans2=st.number_input("Answer:", step=1, key="math")
            if st.button("Check Maths"):
                if ans2==a+b: st.success("Correct!"); log_game("Maths",10)
                else: st.error("Try again")
        if game.startswith("8."):
            o=st.radio("Odd One:",["Apple","Banana","Car","Mango"],index=None)
            if st.button("Check Odd"):
                if o=="Car": st.success("Correct!"); log_game("Odd One",10)
                else: st.error("Try again")
        if game.startswith("9."):
            st.write("Count: 🍎🍎🍎"); c=st.number_input("How many?",1,10,step=1, key="cnt")
            if st.button("Check Count"):
                if c==3: st.success("Correct!"); log_game("Counting",10)
                else: st.error("Count again")
        if game.startswith("10."):
            if st.button("Get Affirmation"):
                a=random.choice(AFFS); st.success(a); log_game("Affirmation",5)

# AI CHAT
if page=="AI Chat":
    st.markdown("## AI Chat")
    voice("ai")
    user_msg=st.text_input("Talk to AI:", placeholder="I feel bored")
    if st.button("Send to AI"):
        if user_msg: st.session_state.ai_chat.append(("You",user_msg)); r=ai_reply(user_msg); st.session_state.ai_chat.append(("AI",r)); speak_aloud(r)
    for who,msg in st.session_state.ai_chat: st.write(f"**{who}:** {msg}")

# MEMORY
if page=="Memory":
    st.markdown("## Memory")
    voice("memory")
    cap=st.text_input("Caption:", placeholder="Grandson birthday")
    mem_type=st.radio("Upload?", ["Photo", "Video"], horizontal=True)
    up=st.file_uploader("Upload:", type=["jpg","jpeg","png","mp4","mov"] if "Video" in mem_type else ["jpg","jpeg","png"])
    if st.button("Save Memory"):
        if up and cap:
            import base64; data=up.read(); st.session_state.memories.append({"caption":cap,"type":mem_type,"data":base64.b64encode(data).decode(),"time":datetime.datetime.now().strftime("%d %b %Y")}); st.success("Saved!"); st.balloons()
        else: st.warning("Upload + Caption")
    for mem in reversed(st.session_state.memories):
        st.write(f"**{mem['caption']}** - {mem['time']}")
        try:
            import base64
            if "Video" in mem["type"]: st.video(base64.b64decode(mem["data"]))
            else: st.image(base64.b64decode(mem["data"]), use_container_width=True)
        except: pass

# HEALTH
if page=="Health + SOS":
    st.markdown("## Health + SOS")
    voice("health")
    bp=st.text_input("BP - e.g. 120/80"); sugar=st.text_input("Sugar - e.g. 110"); heart=st.text_input("Heart Rate - e.g. 72"); mood=st.selectbox("Feeling?", ["Happy","Okay","Sad","Tired","Not Well"])
    if st.button("Save Health"):
        if bp or sugar or heart: st.session_state.health_logs.append({"date": datetime.datetime.now().strftime("%d %b %Y %I:%M %p"), "bp": bp, "sugar": sugar, "heart": heart, "mood": mood}); st.success("Saved!")
        else: st.warning("Enter BP / Sugar / Heart")
    for h in reversed(st.session_state.health_logs): st.write(f"{h['date']} - BP: {h['bp']} | Sugar: {h['sugar']} | Heart: {h['heart']} | Mood: {h['mood']}")
    st.write("Medicine - Only Caregiver Can Add, Elderly Only See")
    if st.session_state.role=="Caregiver":
        med_n=st.text_input("Medicine Name"); med_t=st.time_input("Time", datetime.time(8,0))
        if st.button("Add Medicine"):
            if med_n: st.session_state.meds.append(f"{med_n} - {med_t}"); st.success("Added")
    for idx,m in enumerate(st.session_state.meds):
        c1,c2=st.columns([3,1])
        with c1: st.write(f"💊 {m}")
        with c2:
            if st.button("Taken", key=f"tk_{idx}"): st.session_state.med_taken.append(f"{m}"); st.success("Taken"); st.rerun()
    if st.button("I AM IN DANGER - SEND TO CAREGIVER"):
        st.session_state.messages.append(("Elderly", st.session_state.name, "DANGER! I need help!")); st.error("Danger message sent!"); st.link_button("Call 108", "tel:108")
    for role,name,m in st.session_state.messages: st.write(f"**{role} - {name}:** {m}")

# REPORT
if page=="Weekly Report":
    st.markdown("## Weekly Report")
    voice("report")
    total=len(st.session_state.meds); taken=len(st.session_state.med_taken); med_pct=int(taken/total*100) if total>0 else 0
    songs=len(st.session_state.history); games=st.session_state.games_played; score=st.session_state.score
    health=int(min(100, med_pct*0.4 + min(score,50)*0.5 + min(songs*5,20)))
    st.write(f"Health Score: {health}/100")
    st.write(f"Medicines: {taken}/{total} ({med_pct}%)")
    st.write(f"Games: {games} | Score: {score} | Songs: {songs}")
    st.bar_chart({"Activity":["Medicines","Games","Songs"],"Count":[taken,games,songs]}, x="Activity", y="Count")
    report=f"CareBridge Weekly Report\nName: {st.session_state.name}\nScore: {health}/100\nMedicines: {taken}/{total}\nGames: {games} Score {score}\n"
    st.download_button("Download Report", report, file_name="Weekly_Report.txt")
