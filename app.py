import streamlit as st
import urllib.parse
import datetime
import random
import string
import streamlit.components.v1 as components

st.set_page_config(page_title="CareBridge", layout="centered", page_icon="❤️")

# OFFICIAL APP LOOK - Phone frame, Big Fonts, Warm
st.markdown("""
<style>
  header, footer { visibility: hidden; }
  .block-container { padding-top: 0px !important; padding-bottom: 90px !important; max-width: 430px !important; margin: auto !important; }
  .stApp { background: #F2F2F7 !important; }
  h1 { font-size: 30px !important; color:#1C1C1E !important; text-align:left !important; }
  h2 { font-size: 24px !important; color:#1C1C1E !important; }
  h3 { font-size: 20px !important; }
  p, div, label, span { font-size: 19px !important; line-height: 1.5 !important; }
  .stButton > button { font-size: 20px !important; font-weight: 600 !important; padding: 16px !important; border-radius: 16px !important; background: #FF6B35 !important; color: white !important; border: none !important; width: 100%; }
  input, textarea, select { font-size: 20px !important; padding: 14px !important; border-radius: 14px !important; border: 2px solid #E5E5EA !important; background: #F2F2F7 !important; }
  .app-bar { background: linear-gradient(135deg, #FF6B35, #FF9A3D); padding: 18px 20px; border-radius: 0 0 22px 22px; }
  .app-bar h1 { color: white !important; font-size: 28px !important; text-align:left !important; margin:0; }
  .app-bar p { color: #FFF3E0 !important; font-size: 15px !important; margin:0; }
  .app-card { background: white; border-radius: 20px; padding: 18px; margin: 12px 0; box-shadow: 0 2px 12px rgba(0,0,0,0.08); }
  .app-card-orange { background: linear-gradient(135deg, #FFF3E0, #FFE0B2); border-radius: 20px; padding: 18px; margin: 12px 0; }
  .app-card-green { background: linear-gradient(135deg, #E8F5E9, #C8E6C9); border-radius: 20px; padding: 18px; margin: 12px 0; }
  .app-card-blue { background: linear-gradient(135deg, #E3F2FD, #BBDEFB); border-radius: 20px; padding: 18px; margin: 12px 0; }
  .app-card-purple { background: linear-gradient(135deg, #F3E5F5, #E1BEE7); border-radius: 20px; padding: 18px; margin: 12px 0; }
  .fab { position: fixed; bottom: 85px; left: 50%; transform: translateX(-50%); width: 72px; height: 72px; background: linear-gradient(135deg, #FF6B35, #FF3D00); border-radius: 50%; display:flex; align-items:center; justify-content:center; font-size: 34px !important; box-shadow: 0 8px 20px rgba(255,61,0,0.4); z-index: 1000; }
  .bottom-nav { position: fixed; bottom: 0; left: 50%; transform: translateX(-50%); width: 430px; max-width: 100%; background: white; display:flex; justify-content:space-around; padding: 12px 0 18px 0; border-top: 1px solid #E5E5EA; z-index: 999; }
  .chat-elder { background:#E3F2FD; padding:14px; border-radius:18px; margin:8px 0; }
  .chat-care { background:#E8F5E9; padding:14px; border-radius:18px; margin:8px 0; }
</style>
""", unsafe_allow_html=True)

for k, v in {
    "logged_in": False, "role": None, "name": "", "pair_code": "", "connected": False,
    "history": [], "fav": [], "meds": [], "docs": [], "routine": [],
    "score": 0, "messages": [], "ai_chat": [], "secret": random.randint(1,10),
    "ttt": [""]*9, "ttt_turn": "X", "memory_cards": [], "memory_found": [], "memory_first": None,
    "song_requests": [], "sent_songs": [], "memories": [],
    "med_taken": [], "mood_log": [], "meditation_count": 0,
    "games_played": 0, "games_log": [],  # Caregiver sees this log
    "health_logs": [], "last_said": "",
}.items():
    if k not in st.session_state: st.session_state[k] = v

def gen_code(): return ''.join(random.choices(string.digits, k=6))
def speak_aloud(text):
    safe=text.replace('"',"'").replace("\n"," ")
    components.html(f"""<script>try{{var u=new SpeechSynthesisUtterance("{safe}");u.lang="en-IN";u.rate=0.85;window.speechSynthesis.speak(u);}}catch(e){{}}</script>""", height=0)
    st.session_state.last_said=text

def play_song(song):
    raw=song.strip(); s=raw.lower().replace("go to","").replace("i want to hear","").replace("i want to play","").replace("i want","").replace("play","").strip()
    if s=="": s=raw.lower()
    # NEW: If says "meditation video" / "devotion video" -> Go to that VIDEO
    if "video" in s:
        st.success(f"🎬 Opening Video: {s}"); speak_aloud(f"Opening {s} for you.")
        url="https://www.youtube.com/results?search_query="+urllib.parse.quote(s); st.link_button(f"▶️ Watch {s} on YouTube", url); st.video(f"https://www.youtube.com/embed?listType=search&list={urllib.parse.quote(s)}&autoplay=1")
    elif s in ["sad songs","happy songs","old songs","devotional songs","bhajan songs","meditation music","romantic songs","marathi song","urdu song","hindi song","kannada song"]:
        st.success(f"🎶 Playing Category: {s}"); speak_aloud(f"Playing {s}.")
        url="https://www.youtube.com/results?search_query="+urllib.parse.quote(s); st.link_button(f"▶️ Play {s}", url); st.video(f"https://www.youtube.com/embed?listType=search&list={urllib.parse.quote(s)}&autoplay=1")
    else:
        st.success(f"🎶 Playing Exact Song: {s}"); speak_aloud(f"Playing {s} for you.")
        url="https://www.youtube.com/results?search_query="+urllib.parse.quote(s+" official song"); st.link_button(f"▶️ Play Exact Song: {s}", url); st.video(f"https://www.youtube.com/embed?listType=search&list={urllib.parse.quote(s)}&autoplay=1")
    st.session_state.current=s
    if s not in st.session_state.history: st.session_state.history.insert(0,s)

def ai_reply(msg):
    m=msg.lower()
    if "sad" in m or "lonely" in m or "bored" in m: return "I am here with you. You are not alone. You are loved. Let's listen to a peaceful song."
    if "song" in m: return "Tell me which song. Say, I want to hear Googly movie song."
    if "hello" in m or "hi" in m or "namaste" in m: return "Namaste. How are you? Song, game, meditation or story?"
    if "story" in m: return "Once there was a kind old man who helped everyone. Everyone loved him because he always smiled. Just like you!"
    return "I am listening. Tell me more."

def voice_box(key):
    st.markdown("<div class='app-card-orange'><b>🎤 Voice Assistant</b><br>Elderly: Don't type. Just Speak. I listen & speak back.</div>", unsafe_allow_html=True)
    audio=st.audio_input("🎤 Press & Speak", key=f"aud_{key}")
    if audio:
        st.success("✅ I heard you!"); st.audio(audio)
        conf=st.text_input("What did you say? Type to confirm:", placeholder="e.g. Go to meditation video", key=f"conf_{key}")
        if st.button("▶️ Do What I Said", key=f"do_{key}"):
            if conf: handle_cmd(conf)
    txt=st.text_input("Or Type Here:", placeholder="e.g. Go to meditation video / Play Googly song", key=f"typ_{key}")
    if st.button("🎤 Send", key=f"send_{key}"):
        if txt: handle_cmd(txt)
    if st.session_state.last_said: st.info(f"🤖 Assistant said: {st.session_state.last_said}")

def handle_cmd(cmd):
    low=cmd.lower(); st.write(f"👂 You said: **{cmd}**")
    if "sos" in low or "emergency" in low or "danger" in low or "help" in low:
        st.error("🆘 DANGER MESSAGE SENT TO CAREGIVER!"); speak_aloud("Danger message sent to caregiver. Help is coming.")
        st.session_state.messages.append(("Elderly", st.session_state.name, "🆘 DANGER! I need help! Please come / call me!"))
        st.link_button("📞 Call 108", "tel:108")
    elif "call" in low: st.success("📞 Calling family..."); speak_aloud("Calling family."); st.link_button("📞 Calling Family", "tel:9876543210")
    elif "weather" in low: st.link_button("🌦️ Weather", "https://www.google.com/search?q=weather+in+Mysuru")
    elif "news" in low: play_song("today news headlines")
    elif "time" in low: t=datetime.datetime.now().strftime("%I:%M %p"); st.success(f"Time is {t}"); speak_aloud(f"Time is {t}")
    elif "bored" in low or "sad" in low or "story" in low: r=ai_reply(cmd); st.success(f"🤖 {r}"); speak_aloud(r)
    else: play_song(cmd)

def log_game(game_name, score_add):
    # Log for Caregiver to SEE - with time
    st.session_state.games_played+=1
    st.session_state.score+=score_add
    st.session_state.games_log.append({"game": game_name, "score_added": score_add, "total_score": st.session_state.score, "time": datetime.datetime.now().strftime("%d %b %Y %I:%M %p"), "by": st.session_state.name})

# LOGIN - SAME OFFICIAL APP LOOK
if not st.session_state.logged_in:
    st.markdown("""<div style="text-align:center; padding: 40px 0 10px 0;"><div style="font-size:90px;">❤️</div><h1 style="font-size:44px !important; color:#FF6B35 !important; text-align:center !important;">CareBridge</h1><p style="font-size:20px !important; color:#8E8E93 !important;">Caring for Elders, Connecting Families</p></div>""", unsafe_allow_html=True)
    st.markdown("<div class='app-card'><b>👋 Welcome Back!</b><br>Login to continue. Big words, Big buttons, Voice everywhere.</div>", unsafe_allow_html=True)
    role=st.radio("Who are you?", ["👴 Elderly Person", "🧑‍⚕️ Caregiver / Family"], horizontal=True)
    name=st.text_input("Your Name", placeholder="e.g. Ramesh Uncle")
    phone=st.text_input("Phone Number", placeholder="9876543210")
    st.info("🎤 Cannot type? Speak your name below.")
    aud=st.audio_input("🎤 Speak Your Name", key="login_aud")
    if aud: st.success("✅ Voice heard!")
    if role=="👴 Elderly Person":
        if st.button("✨ Login as Elderly & Get My Code", use_container_width=True):
            if name: st.session_state.logged_in=True; st.session_state.role="Elderly"; st.session_state.name=name; st.session_state.pair_code=gen_code(); speak_aloud(f"Welcome {name}"); st.rerun()
            else: st.warning("Enter name")
    else:
        code=st.text_input("Enter Elderly's 6-Digit Code", max_chars=6, placeholder="123456")
        if st.button("🔗 Connect & Login as Caregiver", use_container_width=True):
            if name and code: st.session_state.logged_in=True; st.session_state.role="Caregiver"; st.session_state.name=name; st.session_state.pair_code=code; st.session_state.connected=True; st.rerun()
            else: st.warning("Enter name + code")
    st.stop()

# TOP APP BAR
st.markdown(f"""<div class="app-bar"><div><h1>❤️ CareBridge</h1><p>Namaste, {st.session_state.name} 🙏 • {st.session_state.role}</p></div><div style="font-size:36px;">👴</div></div>""", unsafe_allow_html=True)
if st.session_state.role=="Elderly":
    st.markdown(f"""<div class="app-card-orange" style="text-align:center;"><b>🔗 Your Pairing Code</b><h1 style="font-size:52px !important; letter-spacing:10px; color:#FF6B35 !important; text-align:center !important;">{st.session_state.pair_code}</h1></div>""", unsafe_allow_html=True)
else:
    st.success(f"✅ Connected Code: {st.session_state.pair_code}")

nav=st.radio("NAV", ["🏠 Home", "🎵 Songs & Videos", "🧘 Yoga & Meditation", "🎮 Games", "💬 Chat", "👤 Profile"], horizontal=True, label_visibility="collapsed")
st.markdown("<div class='fab'>🎤</div>", unsafe_allow_html=True)

# HOME
if nav=="🏠 Home":
    st.markdown(f"## 👋 Good Morning, {st.session_state.name.split()[0]}")
    st.markdown("<p>How are you today? I'm here to help ❤️</p>", unsafe_allow_html=True)
    st.markdown("<div class='app-card'><b>🎤 Voice Assistant - Always Here</b></div>", unsafe_allow_html=True)
    voice_box("home")
    st.markdown("### ⚡ Quick Actions")
    c1,c2=st.columns(2)
    with c1:
        if st.button("🎵 Songs"): st.session_state.page="songs"; st.rerun()
    with c2:
        if st.button("🎮 Games"): st.session_state.page="games"; st.rerun()
    c3,c4=st.columns(2)
    with c3:
        if st.button("🧘 Meditation"): play_song("meditation video")
    with c4:
        if st.button("🆘 SOS - Danger"): 
            st.session_state.messages.append(("Elderly", st.session_state.name, "🆘 DANGER! I need help!")); st.error("🆘 Danger message sent to Caregiver!"); speak_aloud("Danger message sent to caregiver.")
    st.markdown("<div class='app-card-purple'><b>✨ Today's Affirmation</b><br>\"I am loved, I am respected, I am important.\"</div>", unsafe_allow_html=True)
    if st.button("✨ New Affirmation"):
        a=random.choice(["I am loved.","Today is beautiful.","My family loves me.","I am calm and strong."]); st.success(a); speak_aloud(a)
    st.markdown(f"<div class='app-card-green'><b>📊 This Week</b><br>🎮 Score: {st.session_state.score} | 🎵 Songs: {len(st.session_state.history)} | 💬 Chats: {len(st.session_state.messages)}</div>", unsafe_allow_html=True)
    st.markdown("### 📸 Your Happy Memories")
    if not st.session_state.memories: st.write("No memories yet. Go to Profile to add.")
    else:
        for mem in reversed(st.session_state.memories[-2:]):
            st.markdown(f"<div class='app-card'><b>📝 {mem['caption']}</b></div>", unsafe_allow_html=True)
            try:
                import base64; 
                if mem.get("is_video"): st.video(base64.b64decode(mem["data"]))
                else: st.image(base64.b64decode(mem["data"]), use_container_width=True)
            except: pass

# SONGS & VIDEOS - NEW: Go to meditation video / devotion video
if nav=="🎵 Songs & Videos":
    st.markdown("## 🎵 Music & 🎬 Videos")
    st.markdown("<p>Say: 'Go to meditation video' / 'Go to devotion video' / 'I want to hear Googly movie song' - It will go to that video.</p>", unsafe_allow_html=True)
    voice_box("songs")
    st.markdown("### 🎬 Videos - One Tap")
    for label, q in [("🧘 Go to Meditation Video","meditation video"),("🙏 Go to Devotion Video","devotion video"),("🎵 Go to Bhajan Video","bhajan video"),("🧘 Go to Yoga Video","yoga for elderly video"),("📰 Go to News Video","today news video")]:
        if st.button(label, key=f"vid_{label}"): play_song(q)
    st.markdown("### 🎵 Songs - Specific Song Plays That Song Only")
    for label in ["Googly movie song","Mungaru Maleye","Lag Ja Gale","Meditation music","Devotional songs","Sad songs","Happy songs","Marathi song","Urdu song"]:
        if st.button(f"▶️ {label}", key=f"s_{label}"): play_song(label)
    st.write("History:", st.session_state.history)

# YOGA & MEDITATION - NEW: Image + How + YouTube Link + Benefit
if nav=="🧘 Yoga & Meditation":
    st.markdown("## 🧘 Yoga & Meditation - With Images")
    st.markdown("<p>Each yoga has Image + How to do + YouTube Link + Benefit. Image attracts elderly to do it.</p>", unsafe_allow_html=True)
    voice_box("yoga")
    YOGA=[
        ("🧘 Deep Breathing - Pranayama", "https://images.unsplash.com/photo-1506126613408-eca07ce68773?w=800", "Sit straight. Breathe IN 4 sec, Hold 4 sec, OUT 6 sec. Repeat 5 times.", "Benefit: Reduces stress, good for BP, Heart, Calm mind, Better sleep.", "deep breathing pranayama for elderly video"),
        ("🚶 Walking Exercise", "https://images.unsplash.com/photo-1476480862126-209bfaa8edc8?w=800", "Walk slowly 15-20 mins morning & evening. Use stick if needed. Drink water.", "Benefit: Heart strong, Digestion good, Good sleep, Joints active.", "walking exercise for elderly video"),
        ("🧎 Chair Yoga - Leg Raise", "https://images.unsplash.com/photo-1544367567-0f2fcb009e0b?w=800", "Sit on chair. Raise one leg straight, hold 5 sec, down. Repeat other leg 5 times.", "Benefit: Strong legs, Prevents fall, Improves balance, Good for knees.", "chair yoga for elderly video"),
        ("🙏 Neck & Shoulder Yoga", "https://images.unsplash.com/photo-1545205597-3d9d02c29597?w=800", "Slowly rotate neck left-right 5 times. Rotate shoulders 5 times. Very slowly.", "Benefit: Removes neck pain, stiffness, improves blood flow to brain.", "neck shoulder yoga for elderly video"),
        ("🧘 Meditation - 5 Mins", "https://images.unsplash.com/photo-1593811167562-9cef47bfc4d7?w=800", "Close eyes. Focus on breath. Think of happy memory. Sit calm 5 mins daily.", "Benefit: Improves memory, reduces loneliness, gives peace, good sleep.", "meditation video for elderly"),
    ]
    for title, img, how, benefit, yt in YOGA:
        st.markdown(f"<div class='app-card'><h3>{title}</h3></div>", unsafe_allow_html=True)
        st.image(img, use_container_width=True, caption=title)
        st.write(f"**📖 How to do / Directions:** {how}")
        st.write(f"**💪 Benefit / What you get:** {benefit}")
        if st.button(f"▶️ Watch YouTube Video: {title}", key=f"yoga_{title}"):
            play_song(yt); st.session_state.meditation_count+=1
        st.markdown("---")
    if st.button("🫁 Breathing Exercise - Do Now"):
        st.success("🌬️ Breathe IN... 1..2..3..4.. Now Breathe OUT... You are calm."); speak_aloud("Breathe in slowly, breathe out slowly. You are calm."); st.session_state.meditation_count+=1

# GAMES - RULE: ONLY ELDERLY CAN PLAY, CAREGIVER ONLY SEES
if nav=="🎮 Games":
    st.markdown("## 🎮 Games - For Elderly Mindset")
    st.markdown("<p>Games help Elderly: Enjoy + Knowledge + Improve Memory. Calm, simple, no stress.</p>", unsafe_allow_html=True)
    if st.session_state.role=="Caregiver":
        st.warning("⚠️ Caregiver cannot play games. You can ONLY SEE how Elderly played. This is for Elderly only.")
        st.markdown("### 👀 Caregiver View - Elderly Games Report")
        st.markdown(f"<div class='app-card-green'><b>Games Played:</b> {st.session_state.games_played} times<br><b>Total Score:</b> {st.session_state.score} ⭐</div>", unsafe_allow_html=True)
        if not st.session_state.games_log: st.info("Elderly has not played games yet.")
        for g in reversed(st.session_state.games_log):
            st.markdown(f"<div class='app-card'><b>🎮 {g['game']}</b><br>Score Added: +{g['score_added']} | Total Score: {g['total_score']}<br>Played by: {g['by']} | Time: {g['time']}</div>", unsafe_allow_html=True)
        st.info("Caregiver: You can see How much played, How many times, How much scored, At what time.")
    else:
        st.success("👴 Elderly Only - You can play! Caregiver will see your score.")
        voice_box("games")
        game=st.selectbox("Choose Game (Mindset Friendly):", ["1. ❌⭕ Tic-Tac-Toe - Logic","2. 🔢 Number Guessing - Memory","3. 🧠 Memory Match - Memory Improve","4. 🎲 Lucky Dice - Fun","5. ❓ GK Quiz - Knowledge","6. 🔤 Word Scramble - Brain","7. ➗ Maths Quiz - Brain","8. 👀 Odd One Out - Focus","9. 🔢 Counting - Memory","10. 🌟 Lucky Affirmation - Happy"])
        if game.startswith("1."):
            st.write(f"Turn: {st.session_state.ttt_turn}")
            cols=st.columns(3)
            for i in range(9):
                with cols[i%3]:
                    label=st.session_state.ttt[i] if st.session_state.ttt[i] else f"{i+1}"
                    if st.button(label, key=f"ttt_{i}"):
                        if st.session_state.ttt[i]=="": st.session_state.ttt[i]=st.session_state.ttt_turn; st.session_state.ttt_turn="O" if st.session_state.ttt_turn=="X" else "X"; log_game("Tic-Tac-Toe", 2); st.rerun()
            b=st.session_state.ttt; wins=[(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]; winner=None
            for a,c,d in wins:
                if b[a]!="" and b[a]==b[c]==b[d]: winner=b[a]
            if winner: st.balloons(); st.success(f"🎉 {winner} Wins!"); speak_aloud(f"{winner} wins."); log_game("Tic-Tac-Toe Win", 10)
            if st.button("🔄 Restart"): st.session_state.ttt=[""]*9; st.session_state.ttt_turn="X"; st.rerun()
        if game.startswith("2."):
            guess=st.number_input("Guess 1-10:",1,10,step=1)
            if st.button("Check Guess"):
                if guess==st.session_state.secret: st.balloons(); st.success("Correct!"); speak_aloud("Correct! Brilliant."); log_game("Number Guessing", 10); st.session_state.secret=random.randint(1,10)
                elif guess<st.session_state.secret: st.warning("Try BIGGER ⬆️"); log_game("Number Guessing Try", 1)
                else: st.warning("Try SMALLER ⬇️"); log_game("Number Guessing Try", 1)
            st.write(f"Your Score: {st.session_state.score} ⭐ | Played: {st.session_state.games_played} times")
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
                            if st.session_state.memory_cards[st.session_state.memory_first]==card: st.session_state.memory_found.extend([st.session_state.memory_first,i]); st.success("Pair Found!"); log_game("Memory Match", 10)
                            else: st.warning("Not match"); log_game("Memory Match Try", 1)
                            st.session_state.memory_first=None
                        st.rerun()
            if st.button("🔄 Restart Memory"): st.session_state.memory_cards=[]; st.session_state.memory_found=[]; st.rerun()
        if game.startswith("4."):
            if st.button("🎲 Roll Dice", use_container_width=True):
                n=random.randint(1,6); st.markdown(f"<h1 style='font-size:90px; text-align:center;'>{n}</h1>", unsafe_allow_html=True); speak_aloud(f"Lucky number {n}"); log_game("Lucky Dice", 5)
        if game.startswith("5."):
            q=st.radio("National Animal?",["Lion","Tiger","Elephant"],index=None)
            if st.button("Check GK"):
                if q=="Tiger": st.success("Correct!"); log_game("GK Quiz", 10)
                else: st.error("Try again"); log_game("GK Quiz Try", 1)
        if game.startswith("6."):
            st.write("Scrambled: **PPALE**"); ans=st.text_input("Your answer:", key="scr")
            if st.button("Check Word"):
                if ans.upper()=="APPLE": st.success("Correct! APPLE"); log_game("Word Scramble", 10)
                else: st.error("Try again")
        if game.startswith("7."):
            a=random.randint(1,10); b=random.randint(1,10); st.write(f"{a} + {b} = ?")
            ans2=st.number_input("Answer:", step=1, key="math")
            if st.button("Check Maths"):
                if ans2==a+b: st.success("Correct!"); log_game("Maths Quiz", 10)
                else: st.error("Try again")
        if game.startswith("8."):
            o=st.radio("Odd One:",["Apple","Banana","Car","Mango"],index=None)
            if st.button("Check Odd"):
                if o=="Car": st.success("Correct!"); log_game("Odd One Out", 10)
                else: st.error("Try again")
        if game.startswith("9."):
            st.write("Count: 🍎🍎🍎"); c=st.number_input("How many?",1,10,step=1, key="cnt")
            if st.button("Check Count"):
                if c==3: st.success("Correct! 3"); log_game("Counting", 10)
                else: st.error("Count again")
        if game.startswith("10."):
            if st.button("🌟 Get Affirmation"):
                a=random.choice(["I am loved.","I am happy.","I am strong."]); st.success(a); speak_aloud(a); log_game("Lucky Affirmation", 5)

# CHAT - AI + FAMILY + SONG REQUEST + DANGER MESSAGE
if nav=="💬 Chat":
    st.markdown("## 💬 Chat - Family + AI + Song Request")
    voice_box("chat")
    st.markdown("### 🤖 AI Friend - Talk When Bored")
    user_msg=st.text_input("Talk to AI:", placeholder="e.g. I feel bored", key="ai_in")
    if st.button("💬 Send to AI"):
        if user_msg: st.session_state.ai_chat.append(("You",user_msg)); r=ai_reply(user_msg); st.session_state.ai_chat.append(("AI",r)); speak_aloud(r)
    for who,msg in st.session_state.ai_chat:
        css="chat-care" if who=="You" else "chat-elder"; st.markdown(f"<div class='{css}'><b>{who}:</b> {msg}</div>", unsafe_allow_html=True)
    st.markdown("### 💬 Family Chat - Caregiver ↔ Elderly")
    for q in ["How are you? ❤️","Did you take medicine? 💊","I love you ❤️"]:
        if st.button(q, key="q_"+q): st.session_state.messages.append((st.session_state.role, st.session_state.name, q)); st.rerun()
    msg=st.text_input("Type message:", key="chat_msg")
    if st.button("📩 Send Message", use_container_width=True):
        if msg: st.session_state.messages.append((st.session_state.role, st.session_state.name, msg)); st.rerun()
    for role,name,m in st.session_state.messages:
        css="chat-elder" if role=="Elderly" else "chat-care"; st.markdown(f"<div class='{css}'><b>{role} - {name}:</b> {m}</div>", unsafe_allow_html=True)
    st.markdown("### 🆘 Danger - Send Message to Caregiver")
    st.write("If elderly in danger, press this - Caregiver will see message immediately.")
    if st.button("🆘 I AM IN DANGER - SEND TO CAREGIVER", use_container_width=True):
        st.session_state.messages.append(("Elderly", st.session_state.name, "🆘 DANGER! I need help! Please come / call me immediately!")); st.error("🆘 Danger message sent to Caregiver!"); speak_aloud("Danger message sent to caregiver."); st.link_button("📞 Call 108", "tel:108")
    st.markdown("### 🎵❤️ Song Request - Through Songs")
    if st.session_state.role=="Elderly":
        req=st.text_input("Request song:", placeholder="e.g. I want to hear Googly movie song", key="req")
        if st.button("📩 Send Request to Caregiver"):
            if req:
                clean=req.replace("i want to hear","").replace("i want","").replace("play","").strip()
                st.session_state.song_requests.append({"elderly":st.session_state.name,"song":clean,"status":"Pending","time":datetime.datetime.now().strftime("%I:%M %p")}); st.success(f"Sent: {clean}"); speak_aloud(f"Request sent for {clean}")
    if st.session_state.role=="Caregiver":
        for idx,r in enumerate(st.session_state.song_requests):
            st.markdown(f"<div class='app-card-orange'><b>{r['elderly']}:</b> I want to hear {r['song']} | {r['status']}</div>", unsafe_allow_html=True)
            if r["status"]=="Pending":
                if st.button(f"🎵 Send '{r['song']}' ❤️", key=f"send_{idx}"):
                    st.session_state.song_requests[idx]["status"]="Sent ✅"; st.session_state.sent_songs.append({"song":r["song"],"sent_by":st.session_state.name,"time":datetime.datetime.now().strftime("%I:%M %p")}); st.success("Sent!"); st.rerun()
    st.markdown("### 📥 Songs Sent")
    for s in st.session_state.sent_songs:
        st.markdown(f"<div class='app-card-green'><b>Caregiver sent:</b> {s['song']}</div>", unsafe_allow_html=True)
        if st.button(f"▶️ Play: {s['song']}", key=f"ps_{s['song']}_{s['time']}"): play_song(s["song"])

# PROFILE - MEMORY + HEALTH MONITORING + MEDICINE (RULE) + WEEKLY REPORT
if nav=="👤 Profile":
    st.markdown("## 👤 My Profile")
    st.markdown(f"<div class='app-card' style='text-align:center;'><div style='font-size:70px;'>👴</div><b>{st.session_state.name}</b><br>{st.session_state.role} | Code: {st.session_state.pair_code}</div>", unsafe_allow_html=True)
    voice_box("profile")

    st.markdown("### 📸 Memory Photos & Videos - Long Time Storage")
    st.write("Elderly can upload Videos + Photos. Stored for long time. Access anytime, remember happy moments ❤️")
    cap=st.text_input("Write Caption Above Photo/Video:", placeholder="e.g. Grandson birthday - We laughed a lot")
    mem_type=st.radio("What are you uploading?", ["📸 Photo", "🎬 Video"], horizontal=True)
    up=st.file_uploader("Upload Photo / Video:", type=["jpg","jpeg","png","mp4","mov"] if "Video" in mem_type else ["jpg","jpeg","png"])
    if st.button("💾 Save This Memory", use_container_width=True):
        if up and cap:
            import base64; data=up.read(); st.session_state.memories.append({"caption":cap,"type":mem_type,"data":base64.b64encode(data).decode(),"time":datetime.datetime.now().strftime("%d %b %Y %I:%M %p")}); st.success("✅ Memory Saved for Long Time!"); speak_aloud("Memory saved."); st.balloons()
        else: st.warning("Upload + Write caption")
    st.markdown("### 🖼️ Your Memory Gallery")
    if not st.session_state.memories: st.info("No memories yet. Add first family photo/video above.")
    for mem in reversed(st.session_state.memories):
        st.markdown(f"<div class='app-card'><b>📝 {mem['caption']}</b><br>{mem['time']} | {mem['type']}</div>", unsafe_allow_html=True)
        try:
            import base64
            if "Video" in mem["type"]: st.video(base64.b64decode(mem["data"]))
            else: st.image(base64.b64decode(mem["data"]), use_container_width=True)
        except: pass
        if st.button(f"❤️ This Makes Me Happy", key=f"happy_{mem['time']}_{mem['caption'][:5]}"): st.balloons(); st.success("Happy memory ❤️")

    st.markdown("### ❤️ Health Monitoring System")
    st.write("Elderly: Enter daily health. Caregiver: See health.")
    bp=st.text_input("BP - e.g. 120/80", placeholder="120/80")
    sugar=st.text_input("Sugar - e.g. 110", placeholder="110")
    heart=st.text_input("Heart Rate - e.g. 72", placeholder="72")
    mood=st.selectbox("How are you feeling today?", ["😊 Happy","😐 Okay","😢 Sad","😴 Tired","🤒 Not Well"])
    if st.button("💾 Save Today's Health", use_container_width=True):
        if bp or sugar or heart:
            st.session_state.health_logs.append({"date": datetime.datetime.now().strftime("%d %b %Y %I:%M %p"), "bp": bp, "sugar": sugar, "heart": heart, "mood": mood, "by": st.session_state.name})
            st.success("✅ Health saved! Caregiver can see."); speak_aloud("Health saved.")
        else: st.warning("Enter at least BP / Sugar / Heart")
    st.markdown("### 📋 Health History - Caregiver Can See")
    for h in reversed(st.session_state.health_logs):
        st.markdown(f"<div class='app-card-blue'>📅 {h['date']}<br>BP: {h['bp']} | Sugar: {h['sugar']} | Heart: {h['heart']}<br>Mood: {h['mood']} | By: {h['by']}</div>", unsafe_allow_html=True)

    st.markdown("### 💊 Medicine - RULE: Only Caregiver Can Add, Elderly Can Only See")
    if st.session_state.role=="Caregiver":
        st.success("🧑‍⚕️ You are Caregiver - You CAN add medicine.")
        med_n=st.text_input("Medicine Name", placeholder="BP Tablet")
        med_t=st.time_input("Time", datetime.time(8,0))
        if st.button("➕ Add Medicine (Caregiver Only)"):
            if med_n: st.session_state.meds.append(f"{med_n} - {med_t}"); st.success("Medicine added by Caregiver ✅")
    else:
        st.info("👴 You are Elderly - You can ONLY SEE medicines. Caregiver adds for you.")
    for idx,m in enumerate(st.session_state.meds):
        c1,c2=st.columns([3,1])
        with c1: st.write(f"💊 {m}")
        with c2:
            if st.button("✅ Taken", key=f"tk_{idx}"): st.session_state.med_taken.append(f"{m} - {datetime.datetime.now().strftime('%d %b %I:%M %p')}"); st.success("Taken ✅"); st.rerun()
    st.write("Taken Log:", st.session_state.med_taken)

    st.markdown("### 📊 Weekly Health Report - At Last")
    total=len(st.session_state.meds); taken=len(st.session_state.med_taken); med_pct=int(taken/total*100) if total>0 else 0
    songs=len(st.session_state.history); games=st.session_state.games_played; score=st.session_state.score; chats=len(st.session_state.messages)
    health=int(min(100, med_pct*0.4 + min(score,50)*0.5 + min(songs*5,20)))
    status="🟢 GOOD" if health>=70 else "🟡 FAIR" if health>=40 else "🔴 NEEDS ATTENTION"
    st.markdown(f"<div class='app-card-green'><b>⭐ Health Score: {health}/100 - {status}</b><br>💊 Medicines: {taken}/{total} ({med_pct}%)<br>🎮 Games: {games} | Score: {score}<br>🎵 Songs: {songs} | 💬 Chats: {chats}<br>❤️ Health Logs: {len(st.session_state.health_logs)}</div>", unsafe_allow_html=True)
    if st.button("🔊 Read Report Aloud"): speak_aloud(f"Your health score is {health} out of 100. {status}.")
    st.bar_chart({"Activity":["Medicines","Games","Songs","Chats"],"Count":[taken,games,songs,chats]}, x="Activity", y="Count")
    report=f"CareBridge Weekly Report\nName: {st.session_state.name}\nScore: {health}/100 - {status}\nMedicines: {taken}/{total}\nGames: {games} Score {score}\nSongs: {songs}\nHealth Logs: {st.session_state.health_logs}\n"
    st.download_button("📥 Download Weekly Report", report, file_name="Weekly_Report.txt", use_container_width=True)
    if st.button("🆘 SOS - CALL FOR HELP", use_container_width=True):
        st.session_state.messages.append(("Elderly", st.session_state.name, "🆘 DANGER! I need help!")); st.error("SOS SENT to Caregiver!"); speak_aloud("SOS sent to caregiver."); st.link_button("📞 Call 108", "tel:108")
    if st.button("🚪 Logout"): st.session_state.logged_in=False; st.rerun()

st.markdown("""<div class="bottom-nav"><div><b>🏠</b>Home</div><div><b>🎵</b>Songs</div><div><b>🧘</b>Yoga</div><div><b>🎮</b>Games</div><div><b>💬</b>Chat</div><div><b>👤</b>Profile</div></div>""", unsafe_allow_html=True)
