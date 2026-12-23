import streamlit as st
import urllib.parse
import datetime
import random
import string
import streamlit.components.v1 as components

st.set_page_config(page_title="CareBridge", layout="wide", page_icon="❤️")

# LONG SCREEN + OFFICIAL APP LOOK + BIG FONTS + WARM
st.markdown("""
<style>
  header, footer { visibility: hidden; }
  .block-container { padding-top: 0px !important; padding-bottom: 100px !important; max-width: 100% !important; min-height: 100vh !important; }
  .stApp { background: #FFF8E1 !important; }
  h1 { font-size: 36px !important; color:#1C1C1E !important; }
  h2 { font-size: 28px !important; }
  h3 { font-size: 24px !important; }
  p, div, label, span { font-size: 21px !important; line-height: 1.6 !important; }
  .stButton > button { font-size: 22px !important; font-weight: 700 !important; padding: 18px !important; border-radius: 18px !important; background: #FF6B35 !important; color: white !important; border: none !important; width: 100%; }
  input, textarea, select { font-size: 22px !important; padding: 16px !important; border-radius: 14px !important; border: 2px solid #E5E5EA !important; background: white !important; }
  .app-bar { background: linear-gradient(135deg, #FF6B35, #FF9A3D); padding: 22px; border-radius: 0 0 28px 28px; width: 100%; }
  .app-bar h1 { color: white !important; font-size: 36px !important; margin:0; }
  .app-bar p { color: #FFF3E0 !important; font-size: 18px !important; margin:0; }
  .card { background: white; border-radius: 24px; padding: 24px; margin: 16px 0; box-shadow: 0 4px 16px rgba(0,0,0,0.08); width: 100%; }
  .card-orange { background: linear-gradient(135deg, #FFF3E0, #FFE0B2); border-radius: 24px; padding: 24px; margin: 16px 0; width: 100%; }
  .card-green { background: linear-gradient(135deg, #E8F5E9, #C8E6C9); border-radius: 24px; padding: 24px; margin: 16px 0; width: 100%; }
  .card-blue { background: linear-gradient(135deg, #E3F2FD, #BBDEFB); border-radius: 24px; padding: 24px; margin: 16px 0; width: 100%; }
  .card-purple { background: linear-gradient(135deg, #F3E5F5, #E1BEE7); border-radius: 24px; padding: 24px; margin: 16px 0; width: 100%; }
  .chat-elder { background:#E3F2FD; padding:16px; border-radius:18px; margin:8px 0; }
  .chat-care { background:#E8F5E9; padding:16px; border-radius:18px; margin:8px 0; }
</style>
""", unsafe_allow_html=True)

for k, v in {
    "users": {}, "logged_in": False, "role": None, "name": "", "pair_code": "", "connected_codes": [],
    "history": [], "fav": [], "meds": [], "docs": [], "score": 0, "messages": [], "ai_chat": [],
    "secret": random.randint(1,10), "ttt": [""]*9, "ttt_turn": "X",
    "memory_cards": [], "memory_found": [], "memory_first": None,
    "song_requests": [], "sent_songs": [], "memories": [],
    "med_taken": [], "meditation_count": 0, "games_played": 0, "games_log": [], "health_logs": [], "last_said": "",
}.items():
    if k not in st.session_state: st.session_state[k]=v

def gen_code(): return ''.join(random.choices(string.digits, k=6))
def speak_aloud(text):
    safe=text.replace('"',"'").replace("\n"," ")
    components.html(f"""<script>try{{var u=new SpeechSynthesisUtterance("{safe}");u.lang="en-IN";u.rate=0.85;window.speechSynthesis.speak(u);}}catch(e){{}}</script>""", height=0)
    st.session_state.last_said=text

# GENERIC PLAY - NO FIXED SONGS - Any song / any video user says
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
    if "sad" in m or "lonely" in m or "bored" in m: return "I am here with you. You are not alone. You are loved. Let's listen to a peaceful song."
    if "song" in m or "video" in m: return "Tell me any song or any video name, I will play that for you."
    if "hello" in m or "hi" in m or "namaste" in m: return "Namaste. How are you? Song, game, meditation or story?"
    if "story" in m: return "Once there was a kind old man who helped everyone. Everyone loved him because he always smiled. Just like you!"
    return "I am listening. Tell me more."

# REAL VOICE ASSISTANT - Web Speech API - Listens + Speaks Back + Plays
def real_voice(key):
    components.html(f"""
    <div style="background: linear-gradient(135deg,#FF6B35,#FF9A3D); padding:24px; border-radius:22px; text-align:center;">
      <h2 style="color:white; font-size:28px;">🎤 REAL Voice Assistant</h2>
      <p style="color:white; font-size:20px;">Elderly: Don't type. Just Speak. I listen & speak back.</p>
      <button id="mic_{key}" onclick="listen_{key}()" style="font-size:26px; padding:20px 30px; border-radius:60px; border:none; background:white; color:#FF6B35; font-weight:bold; cursor:pointer; width:90%;">🎤 Press & Speak Now</button>
      <p id="st_{key}" style="color:white; font-size:22px; font-weight:bold; margin-top:12px;">Waiting... Press & Say "Play any song"</p>
      <p id="heard_{key}" style="color:#FFF3E0; font-size:20px;"></p>
      <div id="pl_{key}"></div>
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
        var song=said.replace(/play/gi,"").replace(/please/gi,"").replace(/i want to hear/gi,"").replace(/i want/gi,"").trim(); if(song=="") song=said;
        if(low.includes("sos")||low.includes("danger")||low.includes("help")||low.includes("emergency")){{ document.getElementById("st_{key}").innerText="🆘 SOS SENT TO CAREGIVER!"; speakBack("SOS. Danger message sent to caregiver."); return; }}
        if(low.includes("call")){{ document.getElementById("st_{key}").innerText="📞 Calling Family..."; speakBack("Calling family."); window.location.href="tel:9876543210"; return; }}
        speakBack("Playing "+song+" for you.");
        var url="https://www.youtube.com/results?search_query="+encodeURIComponent(song);
        document.getElementById("st_{key}").innerText="Playing: "+song;
        document.getElementById("pl_{key}").innerHTML='<a href="'+url+'" target="_blank" style="display:block; background:white; color:#FF6B35; font-size:22px; font-weight:bold; padding:16px; border-radius:15px; margin-top:12px; text-decoration:none;">▶️ Play '+song+' on YouTube</a><iframe width="100%" height="360" style="border-radius:15px; margin-top:12px;" src="https://www.youtube.com/embed?listType=search&list='+encodeURIComponent(song)+'&autoplay=1" allow="autoplay; encrypted-media" allowfullscreen></iframe>';
      }};
      rec.onerror=function(){{ document.getElementById("st_{key}").innerText="Sorry, I did not hear. Try again."; speakBack("Sorry, I did not hear. Please try again."); }};
      rec.start();
    }}
    </script>
    """, height=620)

def voice_box_typing(key):
    st.write("**✍️ Typing Option Also (If Voice Fails):**")
    txt=st.text_input("Type ANY song / ANY video / ANY command:", placeholder="Type any song/video/command", key=f"typ_{key}")
    if st.button("🎤 Send", key=f"send_{key}"):
        if txt: handle_cmd(txt)
    if st.session_state.last_said: st.info(f"🤖 Assistant said: {st.session_state.last_said}")

def handle_cmd(cmd):
    low=cmd.lower(); st.write(f"👂 You said: **{cmd}**")
    if "sos" in low or "emergency" in low or "danger" in low or "help" in low:
        st.error("🆘 DANGER MESSAGE SENT TO CAREGIVER!"); speak_aloud("Danger message sent."); st.session_state.messages.append(("Elderly", st.session_state.name, "🆘 DANGER! I need help!")); st.link_button("📞 Call 108", "tel:108")
    elif "call" in low: st.success("📞 Calling family..."); speak_aloud("Calling family."); st.link_button("📞 Calling Family", "tel:9876543210")
    elif "weather" in low: st.link_button("🌦️ Weather", "https://www.google.com/search?q=weather+in+Mysuru")
    elif "news" in low: play_anything("today news video")
    elif "time" in low: t=datetime.datetime.now().strftime("%I:%M %p"); st.success(f"Time is {t}"); speak_aloud(f"Time is {t}")
    elif "bored" in low or "sad" in low or "story" in low: r=ai_reply(cmd); st.success(f"🤖 {r}"); speak_aloud(r)
    else: play_anything(cmd)

def log_game(g, s):
    st.session_state.games_played+=1; st.session_state.score+=s
    st.session_state.games_log.append({"game": g, "score_added": s, "total_score": st.session_state.score, "time": datetime.datetime.now().strftime("%d %b %Y %I:%M %p"), "by": st.session_state.name})

AFFS=["I am loved, I am respected, I am important.","Today is beautiful. I am healthy and happy.","My family loves me. I am never alone.","I have lived a wonderful life. My stories matter.","I am calm, I am peaceful, I am strong.","My experience is my wisdom.","I deserve rest, happiness and care.","I am grateful for my family, my home, my life.","Age is just a number. My heart is young.","I am healthy. My body is healing every day."]

# REGISTER + LOGIN
if not st.session_state.logged_in:
    st.markdown("""<div style="text-align:center; padding:50px 0 10px;"><div style="font-size:100px;">❤️</div><h1 style="font-size:52px !important; color:#FF6B35 !important; text-align:center !important;">CareBridge</h1><p style="font-size:22px;">Caring for Elders, Connecting Families</p><p>✨ Warm • Simple • Voice First • Long Screen ✨</p></div>""", unsafe_allow_html=True)
    choice=st.radio("Choose:", ["📝 Register - First Time", "🔐 Login - Already Registered"], horizontal=True)
    if choice.startswith("📝"):
        st.markdown("## 📝 Register - Create Account")
        st.info("First time? Register here. Then Login anytime with Name + Password, even after many days.")
        r_role=st.radio("Who are you?", ["👴 Elderly Person", "🧑‍⚕️ Caregiver / Family"], horizontal=True)
        r_name=st.text_input("Your Name:", placeholder="e.g. Ramesh Uncle", key="r_name")
        r_phone=st.text_input("Phone:", placeholder="9876543210", key="r_phone")
        r_pass=st.text_input("Create Password:", type="password", key="r_pass")
        r_pass2=st.text_input("Confirm Password:", type="password", key="r_pass2")
        if st.button("✅ Register & Go To Login", use_container_width=True):
            if not r_name or not r_pass: st.warning("Enter Name + Password")
            elif r_pass!=r_pass2: st.error("Passwords do not match!")
            elif r_name in st.session_state.users: st.error("Already registered. Go to Login.")
            else: st.session_state.users[r_name]={"password": r_pass, "role": "Elderly" if "Elderly" in r_role else "Caregiver", "phone": r_phone}; st.success(f"✅ Registered {r_name}! Now go to Login."); st.balloons()
    else:
        st.markdown("## 🔐 Login - Welcome Back")
        st.info("Login with Name + Password. Helps open app quickly any day.")
        l_name=st.text_input("Registered Name:", key="l_name"); l_pass=st.text_input("Password:", type="password", key="l_pass")
        if st.button("🔓 Login", use_container_width=True):
            if l_name in st.session_state.users and st.session_state.users[l_name]["password"]==l_pass:
                u=st.session_state.users[l_name]; st.session_state.logged_in=True; st.session_state.role=u["role"]; st.session_state.name=l_name
                if u["role"]=="Elderly": st.session_state.pair_code=gen_code()
                st.success(f"Welcome back {l_name} 🙏"); st.rerun()
            else: st.error("Wrong Name or Password. If not registered, go to Register first.")
    st.stop()

# DASHBOARD
st.markdown(f"""<div class="app-bar"><h1>❤️ CareBridge</h1><p>Namaste, {st.session_state.name} 🙏 • {st.session_state.role} • English Only</p></div>""", unsafe_allow_html=True)
if st.session_state.role=="Elderly":
    st.markdown(f"""<div class="card-orange" style="text-align:center;"><b>🔗 Your Pairing Code</b><h1 style="font-size:62px !important; letter-spacing:12px; color:#FF6B35 !important; text-align:center !important;">{st.session_state.pair_code}</h1><p>Share with Caregiver. One Caregiver can connect to MANY elderly.</p></div>""", unsafe_allow_html=True)
    if st.button("🔄 New Code"): st.session_state.pair_code=gen_code(); st.rerun()
else:
    st.markdown("### 🧑‍⚕️ Caregiver - Connect to MANY Elderly")
    new_code=st.text_input("Enter Elderly's 6-Digit Code:", max_chars=6, placeholder="482913")
    if st.button("🔗 Connect to This Elderly"):
        if new_code and new_code not in st.session_state.connected_codes: st.session_state.connected_codes.append(new_code); st.success(f"✅ Connected to {new_code}")
    st.write("Connected Elderly Codes:", st.session_state.connected_codes if st.session_state.connected_codes else "None yet")
if st.button("🚪 Logout"): st.session_state.logged_in=False; st.rerun()

tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(["🏠 Home + Voice", "🎵 Songs & Videos", "🧘 Yoga + Affirmations", "🎮 Games (10)", "💬 Chat + AI + Song Request", "📸 Memory + Health", "📊 Weekly Report"])

with tab1:
    st.markdown(f"## 👋 Good Morning, {st.session_state.name.split()[0]}")
    st.write("How are you today? I'm here to help ❤️")
    st.info("MUST USE GOOGLE CHROME + ALLOW MIC for Real Voice. Press button, say any song, it plays inside app.")
    real_voice("home"); voice_box_typing("home")
    c1,c2=st.columns(2)
    with c1:
        if st.button("🧘 Meditation Video"): play_anything("meditation video")
    with c2:
        if st.button("🆘 SOS - Danger"):
            st.session_state.messages.append(("Elderly", st.session_state.name, "🆘 DANGER! I need help!")); st.error("🆘 Danger message sent to Caregiver!"); speak_aloud("Danger message sent.")
    st.markdown("<div class='card'><b>✨ Today's Affirmation</b><br>\"I am loved, I am respected, I am important.\"</div>", unsafe_allow_html=True)
    if st.button("✨ New Affirmation"):
        a=random.choice(AFFS); st.success(a); speak_aloud(a)

with tab2:
    st.markdown("## 🎵 Songs & Videos - ANY Song, ANY Video")
    st.write("No fixed songs. You say ANY song / ANY video, I play THAT. That's it.")
    real_voice("songs"); voice_box_typing("songs")
    s=st.text_input("Type ANY song / ANY video:", placeholder="Type any song/video...", key="generic_song")
    if st.button("▶️ Play This Song / Video", use_container_width=True):
        if s: play_anything(s)
    st.write("History:", st.session_state.history)
    if "current" in st.session_state:
        if st.button("❤️ Add Current to Favourites"):
            if st.session_state.current not in st.session_state.fav: st.session_state.fav.append(st.session_state.current); st.success("Added!")
    st.write("Favourites:", st.session_state.fav)

with tab3:
    st.markdown("## 🧘 Yoga, Meditation & ✨ Affirmations")
    real_voice("yoga"); voice_box_typing("yoga")
    st.markdown("### ✨ Affirmations - Many, Meaningful for Elderly Age - Hear Frequently")
    if st.button("✨ Show & SPEAK New Affirmation", use_container_width=True):
        a=random.choice(AFFS); st.markdown(f"<h2 style='text-align:center; color:#6A1B9A;'>\"{a}\"</h2>", unsafe_allow_html=True); speak_aloud(a)
    for i,a in enumerate(AFFS,1): st.write(f"{i}. {a}")
    st.markdown("### 🧘 Yoga - Image + How To Do + YouTube Link + Benefit")
    st.write("Why important at elderly stage? Keeps body active, mind sharp, heart healthy, good sleep, prevents fall.")
    YOGA=[
        ("🧘 Deep Breathing - Pranayama", "https://images.unsplash.com/photo-1506126613408-eca07ce68773?w=1000", "Sit straight. Breathe IN 4 sec, Hold 4 sec, OUT 6 sec. Repeat 5 times.", "Benefit: Reduces stress, good for BP, Heart, Calm mind, Better sleep."),
        ("🚶 Walking Exercise", "https://images.unsplash.com/photo-1476480862126-209bfaa8edc8?w=1000", "Walk slowly 15-20 mins morning & evening. Drink water.", "Benefit: Heart strong, Digestion, Good sleep, Joints active."),
        ("🧎 Chair Yoga - Leg Raise", "https://images.unsplash.com/photo-1544367567-0f2fcb009e0b?w=1000", "Sit on chair. Raise one leg, hold 5 sec, down. Repeat other leg.", "Benefit: Strong legs, Prevents fall, Balance, Good for knees."),
        ("🙏 Neck & Shoulder Yoga", "https://images.unsplash.com/photo-1545205597-3d9d02c29597?w=1000", "Rotate neck slowly 5 times, shoulders 5 times. Very slowly.", "Benefit: Removes neck pain, stiffness, improves blood flow to brain."),
        ("🧘 Meditation - 5 Mins", "https://images.unsplash.com/photo-1593811167562-9cef47bfc4d7?w=1000", "Close eyes. Focus on breath. Think happy memory. Sit calm 5 mins.", "Benefit: Improves memory, reduces loneliness, peace, good sleep."),
    ]
    for title, img, how, benefit in YOGA:
        st.markdown(f"<div class='card'><h3>{title}</h3></div>", unsafe_allow_html=True)
        st.image(img, use_container_width=True, caption=title)
        st.write(f"**📖 How to do / Directions:** {how}")
        st.write(f"**💪 Benefit:** {benefit}")
        if st.button(f"▶️ Watch YouTube Video: {title}", key=f"yoga_{title}"): play_anything(title+" video for elderly"); st.session_state.meditation_count+=1

with tab4:
    st.markdown("## 🎮 Games - 10 Games - Enjoy + Knowledge + Memory")
    st.write("Games help Elderly: Enjoy + Knowledge + Improve Memory. Calm, simple.")
    if st.session_state.role=="Caregiver":
        st.warning("⚠️ Caregiver CANNOT play. You can ONLY SEE.")
        st.markdown(f"<div class='card-green'><b>Games Played:</b> {st.session_state.games_played} times<br><b>Total Score:</b> {st.session_state.score} ⭐</div>", unsafe_allow_html=True)
        for g in reversed(st.session_state.games_log):
            st.markdown(f"<div class='card'><b>🎮 {g['game']}</b><br>Score +{g['score_added']} | Total {g['total_score']}<br>Played by {g['by']} | Time {g['time']}</div>", unsafe_allow_html=True)
    else:
        st.success("👴 Elderly Only - You can play! Caregiver will see your score.")
        real_voice("games"); voice_box_typing("games")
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
                elif guess<st.session_state.secret: st.warning("Bigger ⬆️"); log_game("Number Guessing Try",1)
                else: st.warning("Smaller ⬇️"); log_game("Number Guessing Try",1)
            st.write(f"Score: {st.session_state.score}")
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
                            else: st.warning("Not match"); log_game("Memory Match Try",1)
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

with tab5:
    st.markdown("## 💬 Chat + AI Friend + Song Request + Danger")
    real_voice("chat"); voice_box_typing("chat")
    st.markdown("### 🤖 AI Friend - Talk When Bored / Lonely")
    user_msg=st.text_input("Talk to AI:", placeholder="e.g. I feel bored / Tell me a story", key="ai_in")
    if st.button("💬 Send to AI Friend"):
        if user_msg: st.session_state.ai_chat.append(("You",user_msg)); r=ai_reply(user_msg); st.session_state.ai_chat.append(("AI Friend",r)); speak_aloud(r)
    for who,msg in st.session_state.ai_chat:
        css="chat-care" if who=="You" else "chat-elder"; st.markdown(f"<div class='{css}'><b>{who}:</b> {msg}</div>", unsafe_allow_html=True)
    st.markdown("### 💬 Family Chat - Caregiver ↔ Elderly")
    for q in ["How are you? ❤️","Did you take medicine? 💊","I love you ❤️","Time for food 🍽️"]:
        if st.button(q, key="q_"+q): st.session_state.messages.append((st.session_state.role, st.session_state.name, q)); st.rerun()
    msg=st.text_input("Type message:", key="chat_msg")
    if st.button("📩 Send Message", use_container_width=True):
        if msg: st.session_state.messages.append((st.session_state.role, st.session_state.name, msg)); st.rerun()
    for role,name,m in st.session_state.messages:
        css="chat-elder" if role=="Elderly" else "chat-care"; st.markdown(f"<div class='{css}'><b>{role} - {name}:</b> {m}</div>", unsafe_allow_html=True)
    st.markdown("### 🆘 Danger - Send Message to Caregiver")
    if st.button("🆘 I AM IN DANGER - SEND TO CAREGIVER", use_container_width=True):
        st.session_state.messages.append(("Elderly", st.session_state.name, "🆘 DANGER! I need help!")); st.error("🆘 Danger message sent to Caregiver!"); speak_aloud("Danger message sent."); st.link_button("📞 Call 108", "tel:108")
    st.markdown("### 🎵❤️ Song Request - Communication Through Songs")
    if st.session_state.role=="Elderly":
        req=st.text_input("Request ANY song/video:", placeholder="Type any song/video you want", key="req")
        if st.button("📩 Send Request to Caregiver"):
            if req: st.session_state.song_requests.append({"elderly":st.session_state.name,"song":req,"status":"Pending","time":datetime.datetime.now().strftime("%I:%M %p")}); st.success(f"Sent: {req}"); speak_aloud(f"Request sent for {req}")
    if st.session_state.role=="Caregiver":
        for idx,r in enumerate(st.session_state.song_requests):
            st.markdown(f"<div class='card-orange'><b>{r['elderly']}:</b> I want {r['song']} | {r['status']}</div>", unsafe_allow_html=True)
            if r["status"]=="Pending":
                if st.button(f"🎵 Send '{r['song']}' ❤️", key=f"send_{idx}"):
                    st.session_state.song_requests[idx]["status"]="Sent ✅"; st.session_state.sent_songs.append({"song":r["song"],"sent_by":st.session_state.name,"time":datetime.datetime.now().strftime("%I:%M %p")}); st.success("Sent!"); st.rerun()
    st.markdown("### 📥 Songs Sent - Inbox")
    for s in st.session_state.sent_songs:
        st.markdown(f"<div class='card-green'><b>Caregiver sent:</b> {s['song']}</div>", unsafe_allow_html=True)
        if st.button(f"▶️ Play: {s['song']}", key=f"ps_{s['song']}_{s['time']}"): play_anything(s["song"])

with tab6:
    st.markdown("## 👤 Memory + Health Monitoring + Medicine")
    real_voice("profile"); voice_box_typing("profile")
    st.markdown("### 📸 Memory Photos & Videos - Long Time Storage")
    st.write("Elderly uploads Photo/Video + Caption. Stored long time. If forget, see photo + caption, remember & happy ❤️")
    cap=st.text_input("Write Caption Above Photo/Video:", placeholder="e.g. Grandson birthday - We laughed a lot")
    mem_type=st.radio("Upload?", ["📸 Photo", "🎬 Video"], horizontal=True)
    up=st.file_uploader("Upload Photo / Video:", type=["jpg","jpeg","png","mp4","mov"] if "Video" in mem_type else ["jpg","jpeg","png"])
    if st.button("💾 Save Memory", use_container_width=True):
        if up and cap:
            import base64; data=up.read(); st.session_state.memories.append({"caption":cap,"type":mem_type,"data":base64.b64encode(data).decode(),"time":datetime.datetime.now().strftime("%d %b %Y %I:%M %p")}); st.success("✅ Memory Saved Long Time!"); speak_aloud("Memory saved."); st.balloons()
        else: st.warning("Upload + Caption")
    for mem in reversed(st.session_state.memories):
        st.markdown(f"<div class='card'><b>📝 {mem['caption']}</b><br>{mem['time']} | {mem['type']}</div>", unsafe_allow_html=True)
        try:
            import base64
            if "Video" in mem["type"]: st.video(base64.b64decode(mem["data"]))
            else: st.image(base64.b64decode(mem["data"]), use_container_width=True)
        except: pass
    st.markdown("### ❤️ Health Monitoring System")
    bp=st.text_input("BP - e.g. 120/80", placeholder="120/80"); sugar=st.text_input("Sugar - e.g. 110", placeholder="110"); heart=st.text_input("Heart Rate - e.g. 72", placeholder="72"); mood=st.selectbox("Feeling?", ["😊 Happy","😐 Okay","😢 Sad","😴 Tired","🤒 Not Well"])
    if st.button("💾 Save Today's Health", use_container_width=True):
        if bp or sugar or heart: st.session_state.health_logs.append({"date": datetime.datetime.now().strftime("%d %b %Y %I:%M %p"), "bp": bp, "sugar": sugar, "heart": heart, "mood": mood, "by": st.session_state.name}); st.success("✅ Health saved! Caregiver can see."); speak_aloud("Health saved.")
        else: st.warning("Enter BP / Sugar / Heart")
    for h in reversed(st.session_state.health_logs):
        st.markdown(f"<div class='card-blue'>📅 {h['date']}<br>BP: {h['bp']} | Sugar: {h['sugar']} | Heart: {h['heart']}<br>Mood: {h['mood']}</div>", unsafe_allow_html=True)
    st.markdown("### 💊 Medicine - Only Caregiver Can Add, Elderly Only See")
    if st.session_state.role=="Caregiver":
        st.success("🧑‍⚕️ You are Caregiver - You CAN add.")
        med_n=st.text_input("Medicine Name", placeholder="BP Tablet"); med_t=st.time_input("Time", datetime.time(8,0))
        if st.button("➕ Add Medicine (Caregiver Only)"):
            if med_n: st.session_state.meds.append(f"{med_n} - {med_t}"); st.success("Added by Caregiver ✅")
    else: st.info("👴 Elderly - You can ONLY SEE. Caregiver adds for you.")
    for idx,m in enumerate(st.session_state.meds):
        c1,c2=st.columns([3,1])
        with c1: st.write(f"💊 {m}")
        with c2:
            if st.button("✅ Taken", key=f"tk_{idx}"): st.session_state.med_taken.append(f"{m} - {datetime.datetime.now().strftime('%d %b %I:%M %p')}"); st.success("Taken ✅"); st.rerun()
    st.write("Taken Log:", st.session_state.med_taken)
    if st.button("🆘 SOS - CALL FOR HELP", use_container_width=True):
        st.session_state.messages.append(("Elderly", st.session_state.name, "🆘 DANGER! I need help!")); st.error("SOS SENT!"); speak_aloud("SOS sent."); st.link_button("📞 Call 108", "tel:108")

with tab7:
    st.markdown("## 📊 Weekly Health Report - At Last")
    real_voice("report"); voice_box_typing("report")
    today=datetime.datetime.now(); week_start=(today-datetime.timedelta(days=7)).strftime("%d %b %Y"); week_end=today.strftime("%d %b %Y")
    st.markdown(f"<div class='card'><b>CareBridge Weekly Report</b><br>Elderly: {st.session_state.name} | Week: {week_start} to {week_end}</div>", unsafe_allow_html=True)
    total=len(st.session_state.meds); taken=len(st.session_state.med_taken); med_pct=int(taken/total*100) if total>0 else 0
    songs=len(st.session_state.history); games=st.session_state.games_played; score=st.session_state.score; chats=len(st.session_state.messages); medc=st.session_state.meditation_count
    health=int(min(100, med_pct*0.4 + min(score,50)*0.5 + min(songs*5,20) + min(medc*5,15)))
    status="🟢 GOOD" if health>=70 else "🟡 FAIR" if health>=40 else "🔴 NEEDS ATTENTION"
    st.markdown(f"<div class='card-green'><b>⭐ Health Score: {health}/100 - {status}</b><br>💊 Medicines: {taken}/{total} ({med_pct}%)<br>🎮 Games: {games} | Score: {score}<br>🎵 Played: {songs} | 💬 Chats: {chats}<br>🧘 Meditation: {medc}<br>❤️ Health Logs: {len(st.session_state.health_logs)}</div>", unsafe_allow_html=True)
    if st.button("🔊 Read Report Aloud"): speak_aloud(f"Your health score is {health} out of 100. {status}.")
    st.bar_chart({"Activity":["Medicines","Games","Songs","Chats"],"Count":[taken,games,songs,chats]}, x="Activity", y="Count")
    report=f"CareBridge Weekly Report\nName: {st.session_state.name}\nWeek: {week_start} to {week_end}\nScore: {health}/100 - {status}\nMedicines: {taken}/{total}\nGames: {games} Score {score}\nPlayed: {songs}\nHealth Logs: {st.session_state.health_logs}\n"
    st.download_button("📥 Download Weekly Report", report, file_name="Weekly_Report.txt", use_container_width=True)
    if st.button("🔄 Reset Weekly Data"): st.session_state.med_taken=[]; st.session_state.meditation_count=0; st.session_state.games_played=0; st.success("New week started"); st.rerun()

st.markdown("---")
st.write("CareBridge ❤️ | Single app.py | All Features | Long Screen | Big Fonts | Real Voice")
