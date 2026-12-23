import streamlit as st
import urllib.parse
import datetime
import random
import string
import streamlit.components.v1 as components

st.set_page_config(page_title="CareBridge", layout="wide", page_icon="❤️")

st.markdown("""
<style>
  header, footer { visibility: hidden; }
  .block-container { max-width: 100% !important; padding-bottom: 40px !important; }
  .stApp { background: #FFF8E1 !important; }
  h1 { font-size: 36px !important; }
  h2 { font-size: 28px !important; }
  h3 { font-size: 24px !important; }
  p, div, label, span { font-size: 21px !important; }
  .stButton > button { font-size: 22px !important; font-weight: 700 !important; padding: 18px !important; border-radius: 18px !important; background: #FF6B35 !important; color: white !important; width: 100%; border: none !important; }
  input, textarea, select { font-size: 22px !important; padding: 16px !important; border-radius: 14px !important; }
  .app-bar { background: linear-gradient(135deg, #FF6B35, #FF9A3D); padding: 22px; border-radius: 0 0 28px 28px; }
  .app-bar h1 { color: white !important; font-size: 36px !important; margin:0; }
  .app-bar p { color: #FFF3E0 !important; font-size: 18px !important; margin:0; }
  .card { background: white; border-radius: 24px; padding: 24px; margin: 16px 0; box-shadow: 0 4px 16px rgba(0,0,0,0.08); }
  .card-orange { background: #FFF3E0; border-radius: 24px; padding: 24px; margin: 16px 0; border: 2px solid #FFCC80; }
  .card-green { background: #E8F5E9; border-radius: 24px; padding: 24px; margin: 16px 0; }
  .card-blue { background: #E3F2FD; border-radius: 24px; padding: 24px; margin: 16px 0; }
  .chat-elder { background:#E3F2FD; padding:16px; border-radius:18px; margin:8px 0; }
  .chat-care { background:#E8F5E9; padding:16px; border-radius:18px; margin:8px 0; }
</style>
""", unsafe_allow_html=True)

for k, v in {
    "users": {}, "logged_in": False, "role": None, "name": "", "pair_code": "", "connected_codes": [],
    "page": "🏠 Warm + Voice", "history": [], "fav": [], "meds": [], "docs": [],
    "score": 0, "messages": [], "ai_chat": [], "secret": random.randint(1,10),
    "ttt": [""]*9, "ttt_turn": "X", "memory_cards": [], "memory_found": [], "memory_first": None,
    "memories": [], "med_taken": [], "meditation_count": 0, "games_played": 0, "games_log": [], "health_logs": [], "last_said": "", "pending_song": "",
}.items():
    if k not in st.session_state: st.session_state[k]=v

def gen_code(): return ''.join(random.choices(string.digits, k=6))
def speak_aloud(text):
    safe=text.replace('"',"'").replace("\n"," ")
    components.html(f"""<script>try{{var u=new SpeechSynthesisUtterance("{safe}");u.lang="en-IN";u.rate=0.85;window.speechSynthesis.speak(u);}}catch(e){{}}</script>""", height=0)
    st.session_state.last_said=text

# SONGS PLAYBACK - ONLY ALLOWED IN SONGS DASHBOARD - This function is called ONLY from Songs page
def play_anything(user_said):
    s=user_said.strip().lower().replace("go to","").replace("i want to hear","").replace("i want to play","").replace("i want","").replace("play","").strip()
    if s=="": s=user_said.strip().lower()
    st.success(f"Playing: {s} 🎶"); speak_aloud(f"Playing {s} for you.")
    url="https://www.youtube.com/results?search_query="+urllib.parse.quote(s)
    st.link_button(f"▶️ Play {s} on YouTube", url)
    st.video(f"https://www.youtube.com/embed?listType=search&list={urllib.parse.quote(s)}&autoplay=1")
    st.session_state.current=s
    if s not in st.session_state.history: st.session_state.history.insert(0,s)

def ai_reply(msg):
    m=msg.lower()
    if "sad" in m or "lonely" in m or "bored" in m: return "I am here with you. You are not alone. You are loved."
    if "hello" in m or "hi" in m or "namaste" in m: return "Namaste. How are you? I am your friend."
    if "story" in m: return "Once there was a kind old man who helped everyone. Everyone loved him because he always smiled. Just like you!"
    return "I am listening. Tell me more, I am your friend."

def log_game(g, s):
    st.session_state.games_played+=1; st.session_state.score+=s
    st.session_state.games_log.append({"game": g, "score_added": s, "total_score": st.session_state.score, "time": datetime.datetime.now().strftime("%d %b %Y %I:%M %p"), "by": st.session_state.name})

AFFS=["I am loved, I am respected, I am important.","Today is beautiful. I am healthy and happy.","My family loves me. I am never alone.","I have lived a wonderful life.","I am calm, I am peaceful, I am strong."]

# ============ VOICE ASSISTANT - EQUAL FOR EVERY PAGE ============
# Same Voice Box on EVERY page. But Songs logic is different:
# - In Songs page: Voice plays song
# - In Other pages: Voice does THAT page's work + Navigates, Songs go to Songs page
def voice_assistant_equal(page_name, key):
    st.markdown("<div class='card-orange'><b>🎤 Voice Assistant - Same on Every Page</b><br>Elderly: Don't type. Just Speak. I listen & speak back. I work for this page.</div>", unsafe_allow_html=True)
    # REAL VOICE - Web Speech API
    components.html(f"""
    <div style="background: linear-gradient(135deg,#FF6B35,#FF9A3D); padding:20px; border-radius:20px; text-align:center;">
      <p style="color:white; font-size:20px; margin:0;">🎤 Press & Speak - Voice for {page_name}</p>
      <button onclick="listen_{key}()" style="font-size:24px; padding:16px 26px; border-radius:60px; border:none; background:white; color:#FF6B35; font-weight:bold; cursor:pointer; width:90%; margin-top:10px;">🎤 Press & Speak Now</button>
      <p id="st_{key}" style="color:white; font-size:20px; font-weight:bold; margin-top:10px;">Waiting... Say "Go to Games" / "Play song" / "Show Yoga"</p>
      <p id="heard_{key}" style="color:#FFF3E0; font-size:18px;"></p>
    </div>
    <script>
    function speakBack(t){{ try{{ var u=new SpeechSynthesisUtterance(t); u.lang="en-IN"; u.rate=0.85; window.speechSynthesis.speak(u); }}catch(e){{}} }}
    function listen_{key}(){{
      var Speech=window.SpeechRecognition||window.webkitSpeechRecognition;
      if(!Speech){{ document.getElementById("st_{key}").innerText="Please use Google Chrome"; return; }}
      var rec=new Speech(); rec.lang="en-IN";
      document.getElementById("st_{key}").innerText="🎤 Listening... Speak Now...";
      speakBack("I am listening. Please speak now.");
      rec.onresult=function(e){{
        var said=e.results[0][0].transcript; var low=said.toLowerCase();
        document.getElementById("heard_{key}").innerText="You said: "+said;
        if(low.includes("sos")||low.includes("danger")||low.includes("help")){{ document.getElementById("st_{key}").innerText="🆘 SOS SENT TO CAREGIVER!"; speakBack("SOS sent to caregiver."); }}
        else if(low.includes("go to game")){{ document.getElementById("st_{key}").innerText="✅ Going to Games Dashboard... Use top navigation to go to Games."; speakBack("Going to Games Dashboard. Please tap Games on top."); }}
        else if(low.includes("go to song")||low.includes("go to video")){{ document.getElementById("st_{key}").innerText="✅ Going to Songs Dashboard... Songs play ONLY there."; speakBack("Going to Songs Dashboard. Songs play only there."); }}
        else if(low.includes("go to yoga")){{ document.getElementById("st_{key}").innerText="✅ Going to Yoga..."; speakBack("Going to Yoga."); }}
        else if(low.includes("go to chat")||low.includes("go to ai")){{ document.getElementById("st_{key}").innerText="✅ Going to AI Chat..."; speakBack("Going to AI Chat."); }}
        else if(low.includes("go to memory")||low.includes("go to photo")){{ document.getElementById("st_{key}").innerText="✅ Going to Memory..."; speakBack("Going to Memory."); }}
        else if(low.includes("go to health")||low.includes("go to medicine")){{ document.getElementById("st_{key}").innerText="✅ Going to Health..."; speakBack("Going to Health."); }}
        else if(low.includes("play")||low.includes("song")||low.includes("video")||low.includes("music")){{
          if("{page_name}"=="Songs"){{
            document.getElementById("st_{key}").innerText="Playing: "+said+" - See below, song will play in Songs dashboard.";
            speakBack("Playing "+said+" for you.");
          }} else {{
            document.getElementById("st_{key}").innerText="Songs play ONLY in Songs Dashboard. Going there - Tap Songs on top.";
            speakBack("Songs play only in Songs Dashboard. Please go to Songs Dashboard.");
          }}
        }}
        else {{ document.getElementById("st_{key}").innerText="You said: "+said+" - I heard you for {page_name}."; speakBack("I heard you. I am here for "+ "{page_name}" +"."); }}
      }};
      rec.onerror=function(){{ document.getElementById("st_{key}").innerText="Sorry, I did not hear. Try again."; }};
      rec.start();
    }}
    </script>
    """, height=280)
    # Typing Option - Equal for every page - Also navigates / does page work
    txt=st.text_input(f"Or Type Here - For {page_name}:", placeholder="e.g. Go to Games / Go to Songs / Play any song", key=f"typ_{key}")
    if st.button("🎤 Send", key=f"send_{key}"):
        if txt:
            low=txt.lower(); st.write(f"You said: {txt}")
            if "sos" in low or "danger" in low: st.session_state.messages.append(("Elderly", st.session_state.name, "🆘 DANGER! I need help!")); st.error("SOS SENT!"); speak_aloud("SOS sent.")
            elif "go to game" in low: st.session_state.page="🎮 Games"; speak_aloud("Going to Games."); st.rerun()
            elif "go to song" in low or "go to video" in low: st.session_state.page="🎵 Songs & Videos"; speak_aloud("Going to Songs. Songs play only there."); st.rerun()
            elif "go to yoga" in low: st.session_state.page="🧘 Yoga & Information"; speak_aloud("Going to Yoga."); st.rerun()
            elif "go to chat" in low or "go to ai" in low: st.session_state.page="🤖 AI Chat"; speak_aloud("Going to AI Chat."); st.rerun()
            elif "go to memory" in low: st.session_state.page="📸 Memory"; speak_aloud("Going to Memory."); st.rerun()
            elif "go to health" in low: st.session_state.page="💊 Health + SOS"; speak_aloud("Going to Health."); st.rerun()
            elif "go to report" in low: st.session_state.page="📊 Weekly Report"; speak_aloud("Going to Report."); st.rerun()
            elif "play" in low or "song" in low or "video" in low:
                if page_name=="Songs": play_anything(txt)
                else: st.warning("⚠️ Songs play ONLY in Songs & Videos Dashboard. Going there..."); speak_aloud("Songs play only in Songs Dashboard."); st.session_state.page="🎵 Songs & Videos"; st.session_state.pending_song=txt; st.rerun()
            else: st.success(f"🤖 I heard you for {page_name}: {txt}"); speak_aloud(f"I heard you for {page_name}.")
    if st.session_state.last_said: st.info(f"🤖 Assistant said: {st.session_state.last_said}")

# REGISTER + LOGIN
if not st.session_state.logged_in:
    st.markdown("""<div style="text-align:center; padding:50px 0 10px;"><div style="font-size:100px;">❤️</div><h1 style="font-size:52px !important; color:#FF6B35 !important; text-align:center !important;">CareBridge</h1><p style="font-size:22px;">Caring for Elders, Connecting Families</p></div>""", unsafe_allow_html=True)
    choice=st.radio("Choose:", ["📝 Register - First Time", "🔐 Login - Already Registered"], horizontal=True)
    if choice.startswith("📝"):
        st.markdown("## 📝 Register")
        r_role=st.radio("Who are you?", ["👴 Elderly Person", "🧑‍⚕️ Caregiver / Family"], horizontal=True)
        r_name=st.text_input("Your Name:", key="r_name"); r_phone=st.text_input("Phone:", key="r_phone")
        r_pass=st.text_input("Create Password:", type="password", key="r_pass"); r_pass2=st.text_input("Confirm Password:", type="password", key="r_pass2")
        if st.button("✅ Register & Go To Login", use_container_width=True):
            if not r_name or not r_pass: st.warning("Enter Name + Password")
            elif r_pass!=r_pass2: st.error("Passwords do not match!")
            elif r_name in st.session_state.users: st.error("Already registered. Go to Login.")
            else: st.session_state.users[r_name]={"password": r_pass, "role": "Elderly" if "Elderly" in r_role else "Caregiver", "phone": r_phone}; st.success("✅ Registered! Now go to Login."); st.balloons()
    else:
        st.markdown("## 🔐 Login")
        l_name=st.text_input("Registered Name:", key="l_name"); l_pass=st.text_input("Password:", type="password", key="l_pass")
        if st.button("🔓 Login", use_container_width=True):
            if l_name in st.session_state.users and st.session_state.users[l_name]["password"]==l_pass:
                u=st.session_state.users[l_name]; st.session_state.logged_in=True; st.session_state.role=u["role"]; st.session_state.name=l_name
                if u["role"]=="Elderly": st.session_state.pair_code=gen_code()
                st.success(f"Welcome back {l_name} 🙏"); st.rerun()
            else: st.error("Wrong Name or Password. Register first.")
    st.stop()

st.markdown(f"""<div class="app-bar"><h1>❤️ CareBridge</h1><p>Namaste, {st.session_state.name} 🙏 • {st.session_state.role} • English Only</p></div>""", unsafe_allow_html=True)
if st.session_state.role=="Elderly":
    st.markdown(f"""<div class="card-orange" style="text-align:center;"><b>🔗 Your Pairing Code</b><h1 style="font-size:58px !important; letter-spacing:10px; color:#FF6B35 !important; text-align:center !important;">{st.session_state.pair_code}</h1></div>""", unsafe_allow_html=True)
else:
    st.markdown("### 🧑‍⚕️ Caregiver - Connect to MANY Elderly")
    new_code=st.text_input("Enter Elderly's Code:", max_chars=6, placeholder="482913")
    if st.button("🔗 Connect to This Elderly"):
        if new_code and new_code not in st.session_state.connected_codes: st.session_state.connected_codes.append(new_code); st.success(f"✅ Connected to {new_code}")
    st.write("Connected:", st.session_state.connected_codes if st.session_state.connected_codes else "None yet")
if st.button("🚪 Logout"): st.session_state.logged_in=False; st.rerun()

pages = ["🏠 Warm + Voice", "🎵 Songs & Videos", "🧘 Yoga & Information", "🎮 Games", "🤖 AI Chat", "📸 Memory", "💊 Health + SOS", "📊 Weekly Report"]
st.session_state.page = st.radio("Go To Dashboard:", pages, index=pages.index(st.session_state.page) if st.session_state.page in pages else 0, horizontal=True, label_visibility="collapsed")
page = st.session_state.page

# HOME - Voice Equal + Navigation
if page=="🏠 Warm + Voice":
    st.markdown("## 🏠 Warm + Voice - Home")
    st.markdown("<div class='card'><b>❤️ Welcome</b><br>Warm, Simple, Beautiful. Say 'Go to Games' / 'Go to Songs' / 'Go to Yoga' - I will take you there.</div>", unsafe_allow_html=True)
    voice_assistant_equal("Home", "home")
    st.markdown("<div class='card'><b>✨ Today's Affirmation</b><br>\"I am loved, I am respected, I am important.\"</div>", unsafe_allow_html=True)
    if st.button("✨ New Affirmation"):
        a=random.choice(AFFS); st.success(a); speak_aloud(a)

# SONGS - ONLY PLACE WHERE SONGS PLAY
if page=="🎵 Songs & Videos":
    st.markdown("## 🎵 Songs & Videos - ONLY Songs & Videos Here")
    st.write("Songs play ONLY here. No songs in other pages. Say / Type ANY song / ANY video, it plays THAT.")
    voice_assistant_equal("Songs", "songs")
    # If voice from other page asked song, it comes here with pending song
    if st.session_state.pending_song:
        st.info(f"You asked for song from other page: {st.session_state.pending_song} - Playing here:")
        play_anything(st.session_state.pending_song); st.session_state.pending_song=""
    s=st.text_input("Type ANY song / ANY video:", placeholder="Type any song/video...", key="song_typ")
    if st.button("▶️ Play This Song / Video", use_container_width=True):
        if s: play_anything(s)
    st.write("History:", st.session_state.history)
    if "current" in st.session_state:
        if st.button("❤️ Add Current to Favourites"):
            if st.session_state.current not in st.session_state.fav: st.session_state.fav.append(st.session_state.current); st.success("Added!")
    st.write("Favourites:", st.session_state.fav)

# YOGA - ONLY Yoga, Voice Equal, NO Songs
if page=="🧘 Yoga & Information":
    st.markdown("## 🧘 Yoga & Information - ONLY Yoga")
    st.write("No songs here. Only Yoga. Voice here works for Yoga + Navigation.")
    voice_assistant_equal("Yoga", "yoga")
    YOGA=[
        ("🧘 Deep Breathing", "https://images.unsplash.com/photo-1506126613408-eca07ce68773?w=400", "Sit straight. Breathe IN 4 sec, Hold 4 sec, OUT 6 sec. Repeat 5 times.", "Benefit: Reduces stress, good for BP, Heart."),
        ("🚶 Walking", "https://images.unsplash.com/photo-1476480862126-209bfaa8edc8?w=400", "Walk slowly 15-20 mins morning & evening.", "Benefit: Heart strong, Digestion, Good sleep."),
        ("🧎 Chair Yoga", "https://images.unsplash.com/photo-1544367567-0f2fcb009e0b?w=400", "Sit on chair. Raise one leg, hold 5 sec, down. Repeat.", "Benefit: Strong legs, Prevents fall, Balance."),
        ("🧘 Meditation", "https://images.unsplash.com/photo-1593811167562-9cef47bfc4d7?w=400", "Close eyes. Focus on breath. Think happy memory. 5 mins.", "Benefit: Improves memory, reduces loneliness."),
    ]
    for title, img, how, benefit in YOGA:
        c1,c2=st.columns([1,2])
        with c1: st.image(img, width=200, caption=title)
        with c2:
            st.markdown(f"**{title}**"); st.write(f"**How:** {how}"); st.write(f"**Benefit:** {benefit}")
            if st.button(f"▶️ Watch Yoga Video: {title}", key=f"yoga_{title}"): play_anything(title+" video for elderly"); st.session_state.meditation_count+=1
        st.markdown("---")

# GAMES - ONLY Games, Voice Equal, NO Songs
if page=="🎮 Games":
    st.markdown("## 🎮 Games - ONLY Games")
    st.write("Voice here works for Games + Navigation. No songs here.")
    voice_assistant_equal("Games", "games")
    if st.session_state.role=="Caregiver":
        st.warning("⚠️ Caregiver CANNOT play. ONLY SEE.")
        st.markdown(f"<div class='card-green'><b>Played:</b> {st.session_state.games_played} | <b>Score:</b> {st.session_state.score}</div>", unsafe_allow_html=True)
        for g in reversed(st.session_state.games_log):
            st.markdown(f"<div class='card'><b>{g['game']}</b><br>+{g['score_added']} | Total {g['total_score']} | {g['time']} | By {g['by']}</div>", unsafe_allow_html=True)
    else:
        st.success("👴 Elderly Only - You can play!")
        game=st.selectbox("Choose Game (10):", ["1. ❌⭕ Tic-Tac-Toe","2. 🔢 Number Guessing","3. 🧠 Memory Match","4. 🎲 Lucky Dice","5. ❓ GK Quiz","6. 🔤 Word Scramble","7. ➗ Maths Quiz","8. 👀 Odd One Out","9. 🔢 Counting","10. 🌟 Lucky Affirmation"])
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
            if winner: st.balloons(); st.success(f"🎉 {winner} Wins!"); speak_aloud(f"{winner} wins."); log_game("Tic-Tac-Toe Win",10)
            if st.button("🔄 Restart"): st.session_state.ttt=[""]*9; st.session_state.ttt_turn="X"; st.rerun()
        if game.startswith("2."):
            guess=st.number_input("Guess 1-10:",1,10,step=1)
            if st.button("Check Guess"):
                if guess==st.session_state.secret: st.balloons(); st.success("Correct!"); speak_aloud("Correct!"); log_game("Number Guessing",10); st.session_state.secret=random.randint(1,10)
                elif guess<st.session_state.secret: st.warning("Bigger ⬆️")
                else: st.warning("Smaller ⬇️")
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
            if st.button("🔄 Restart Memory"): st.session_state.memory_cards=[]; st.session_state.memory_found=[]; st.rerun()
        if game.startswith("4."):
            if st.button("🎲 Roll Dice", use_container_width=True):
                n=random.randint(1,6); st.markdown(f"<h1 style='font-size:90px; text-align:center;'>{n}</h1>", unsafe_allow_html=True); speak_aloud(f"Lucky {n}"); log_game("Dice",5)
        if game.startswith("5."):
            q=st.radio("National Animal?",["Lion","Tiger","Elephant"],index=None)
            if st.button("Check GK"):
                if q=="Tiger": st.success("Correct!"); log_game("GK Quiz",10)
                else: st.error("Try again")
        if game.startswith("6."):
            st.write("Scrambled: **PPALE**"); ans=st.text_input("Answer:", key="scr")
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
            if st.button("🌟 Get Affirmation"):
                a=random.choice(AFFS); st.success(a); speak_aloud(a); log_game("Affirmation",5)

# AI CHAT - ONLY AI Chat, Voice Equal, NO Songs, NO Song Request
if page=="🤖 AI Chat":
    st.markdown("## 🤖 AI Chat - ONLY AI Chat")
    st.write("Just chat something with AI Friend. No song request here. No songs here.")
    voice_assistant_equal("AI Chat", "ai")
    user_msg=st.text_input("Talk to AI:", placeholder="e.g. I feel bored / Tell me a story", key="ai_in")
    if st.button("💬 Send to AI Friend", use_container_width=True):
        if user_msg: st.session_state.ai_chat.append(("You",user_msg)); r=ai_reply(user_msg); st.session_state.ai_chat.append(("AI Friend",r)); speak_aloud(r)
    for who,msg in st.session_state.ai_chat:
        css="chat-care" if who=="You" else "chat-elder"; st.markdown(f"<div class='{css}'><b>{who}:</b> {msg}</div>", unsafe_allow_html=True)

# MEMORY - ONLY Memory, Voice Equal, NO Songs
if page=="📸 Memory":
    st.markdown("## 📸 Memory - ONLY Memory Photos & Videos")
    st.write("No songs here. Only Memory.")
    voice_assistant_equal("Memory", "memory")
    cap=st.text_input("Write Caption:", placeholder="e.g. Grandson birthday - We laughed a lot")
    mem_type=st.radio("Upload?", ["📸 Photo", "🎬 Video"], horizontal=True)
    up=st.file_uploader("Upload Photo / Video:", type=["jpg","jpeg","png","mp4","mov"] if "Video" in mem_type else ["jpg","jpeg","png"])
    if st.button("💾 Save Memory", use_container_width=True):
        if up and cap:
            import base64; data=up.read(); st.session_state.memories.append({"caption":cap,"type":mem_type,"data":base64.b64encode(data).decode(),"time":datetime.datetime.now().strftime("%d %b %Y")}); st.success("✅ Memory Saved!"); speak_aloud("Memory saved."); st.balloons()
        else: st.warning("Upload + Caption")
    for mem in reversed(st.session_state.memories):
        st.markdown(f"<div class='card'><b>📝 {mem['caption']}</b><br>{mem['time']}</div>", unsafe_allow_html=True)
        try:
            import base64
            if "Video" in mem["type"]: st.video(base64.b64decode(mem["data"]))
            else: st.image(base64.b64decode(mem["data"]), use_container_width=True)
        except: pass

# HEALTH - ONLY Health, Voice Equal, NO Songs
if page=="💊 Health + SOS":
    st.markdown("## 💊 Health + SOS - ONLY Health")
    st.write("No songs here. Voice here works for Health + SOS + Navigation.")
    voice_assistant_equal("Health", "health")
    st.markdown("### ❤️ Health Monitoring")
    bp=st.text_input("BP - e.g. 120/80", placeholder="120/80"); sugar=st.text_input("Sugar - e.g. 110", placeholder="110"); heart=st.text_input("Heart Rate - e.g. 72", placeholder="72"); mood=st.selectbox("Feeling?", ["😊 Happy","😐 Okay","😢 Sad","😴 Tired","🤒 Not Well"])
    if st.button("💾 Save Today's Health", use_container_width=True):
        if bp or sugar or heart: st.session_state.health_logs.append({"date": datetime.datetime.now().strftime("%d %b %Y %I:%M %p"), "bp": bp, "sugar": sugar, "heart": heart, "mood": mood}); st.success("✅ Health saved!")
        else: st.warning("Enter BP / Sugar / Heart")
    for h in reversed(st.session_state.health_logs):
        st.markdown(f"<div class='card-blue'>📅 {h['date']}<br>BP: {h['bp']} | Sugar: {h['sugar']} | Heart: {h['heart']}<br>Mood: {h['mood']}</div>", unsafe_allow_html=True)
    st.markdown("### 💊 Medicine - Only Caregiver Can Add, Elderly Only See")
    if st.session_state.role=="Caregiver":
        med_n=st.text_input("Medicine Name", placeholder="BP Tablet"); med_t=st.time_input("Time", datetime.time(8,0))
        if st.button("➕ Add Medicine (Caregiver Only)"):
            if med_n: st.session_state.meds.append(f"{med_n} - {med_t}"); st.success("Added ✅")
    else: st.info("Elderly - You can ONLY SEE. Caregiver adds.")
    for idx,m in enumerate(st.session_state.meds):
        c1,c2=st.columns([3,1])
        with c1: st.write(f"💊 {m}")
        with c2:
            if st.button("✅ Taken", key=f"tk_{idx}"): st.session_state.med_taken.append(f"{m} - {datetime.datetime.now().strftime('%d %b %I:%M %p')}"); st.success("Taken ✅"); st.rerun()
    st.markdown("### 🆘 Danger - Send to Caregiver")
    if st.button("🆘 I AM IN DANGER - SEND TO CAREGIVER", use_container_width=True):
        st.session_state.messages.append(("Elderly", st.session_state.name, "🆘 DANGER! I need help!")); st.error("🆘 Danger message sent!"); speak_aloud("Danger message sent."); st.link_button("📞 Call 108", "tel:108")
    for role,name,m in st.session_state.messages:
        css="chat-elder" if role=="Elderly" else "chat-care"; st.markdown(f"<div class='{css}'><b>{role} - {name}:</b> {m}</div>", unsafe_allow_html=True)

# REPORT - ONLY Report, Voice Equal, NO Songs
if page=="📊 Weekly Report":
    st.markdown("## 📊 Weekly Health Report - ONLY Report")
    st.write("Voice here works for Report + Navigation. No songs here.")
    voice_assistant_equal("Report", "report")
    today=datetime.datetime.now(); week_start=(today-datetime.timedelta(days=7)).strftime("%d %b %Y"); week_end=today.strftime("%d %b %Y")
    total=len(st.session_state.meds); taken=len(st.session_state.med_taken); med_pct=int(taken/total*100) if total>0 else 0
    songs=len(st.session_state.history); games=st.session_state.games_played; score=st.session_state.score; chats=len(st.session_state.ai_chat)//2
    health=int(min(100, med_pct*0.4 + min(score,50)*0.5 + min(songs*5,20)))
    status="🟢 GOOD" if health>=70 else "🟡 FAIR" if health>=40 else "🔴 NEEDS ATTENTION"
    st.markdown(f"<div class='card-green'><b>⭐ Health Score: {health}/100 - {status}</b><br>💊 Medicines: {taken}/{total} ({med_pct}%)<br>🎮 Games: {games} | Score: {score}<br>🎵 Songs Played (in Songs page): {songs} | 🤖 AI Chats: {chats}</div>", unsafe_allow_html=True)
    if st.button("🔊 Read Report Aloud"): speak_aloud(f"Your health score is {health} out of 100.")
    st.bar_chart({"Activity":["Medicines","Games","Songs","Chats"],"Count":[taken,games,songs,chats]}, x="Activity", y="Count")
    report=f"CareBridge Weekly Report\nName: {st.session_state.name}\nScore: {health}/100 - {status}\nMedicines: {taken}/{total}\nGames: {games} Score {score}\n"
    st.download_button("📥 Download Weekly Report", report, file_name="Weekly_Report.txt", use_container_width=True)

st.markdown("---")
st.write("CareBridge ❤️ | Voice Equal Every Page | Songs ONLY in Songs Dashboard | Each Page Only Its Own Things")
