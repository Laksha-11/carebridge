import streamlit as st
import urllib.parse
import datetime
import random
import string
import streamlit.components.v1 as components

st.set_page_config(page_title="CareBridge - Warm Elderly Care", layout="centered")

# ============================================================
# 1. CREATIVE WARM DESIGN - BIG FONTS FOR ELDERLY
# Warm cream + gold + soft orange + big Georgia font
# Everything 22px+, buttons huge, no small text
# ============================================================
st.markdown("""
<style>
  .stApp { background: linear-gradient(180deg, #FFF3E0 0%, #FFE0B2 30%, #FFF8E1 100%); }
  h1 { font-family: Georgia, serif !important; font-size: 48px !important; color: #4E342E !important; text-align:center; line-height:1.2; }
  h2 { font-family: Georgia, serif !important; font-size: 36px !important; color: #5D4037 !important; }
  h3 { font-family: Georgia, serif !important; font-size: 28px !important; color: #6D4C41 !important; }
  p, div, label, span { font-size: 22px !important; line-height: 1.6 !important; color: #3E2723 !important; }
  .stButton > button { font-size: 24px !important; font-weight: bold !important; padding: 18px 20px !important; border-radius: 18px !important; background: #FF7043 !important; color: white !important; border: 3px solid #D84315 !important; width: 100%; }
  .stButton > button:hover { background: #E64A19 !important; }
  input, textarea, select { font-size: 24px !important; padding: 16px !important; border-radius: 15px !important; border: 3px solid #FFCC80 !important; }
  .classic-box { background: #FFFBF0; border: 4px solid #D4AF37; border-radius: 25px; padding: 28px; text-align:center; box-shadow: 0 8px 25px rgba(0,0,0,0.12); }
  .warm-card { background: white; border: 3px solid #FFCC80; border-radius: 22px; padding: 24px; margin: 14px 0; box-shadow: 0 4px 15px rgba(0,0,0,0.08); }
  .voice-bar { background: linear-gradient(90deg, #FF7043, #FFA726); border-radius: 22px; padding: 22px; text-align:center; color:white !important; }
  .voice-bar p, .voice-bar div, .voice-bar span { color:white !important; font-size:24px !important; font-weight:bold; }
  .chat-elder { background:#E3F2FD; padding:16px; border-radius:18px; margin:8px 0; font-size:22px !important; }
  .chat-care { background:#E8F5E9; padding:16px; border-radius:18px; margin:8px 0; font-size:22px !important; }
  .song-box { background:#FFF3E0; border:3px solid #FF9800; padding:18px; border-radius:18px; margin:10px 0; font-size:22px !important; }
  .stTabs [data-baseweb="tab"] { font-size: 22px !important; font-weight: bold !important; padding: 14px 18px !important; }
</style>
""", unsafe_allow_html=True)

# Session
for k, v in {
    "logged_in": False, "role": None, "name": "", "pair_code": "", "connected": False,
    "history": [], "fav": [], "meds": [], "docs": [], "routine": [],
    "lang": "English", "score": 0, "messages": [], "ai_chat": [],
    "secret": random.randint(1,10), "ttt": [""]*9, "ttt_turn": "X",
    "memory_cards": [], "memory_found": [], "memory_first": None,
    "song_requests": [], "sent_songs": [], "memories": [],
    "med_taken": [], "mood_log": [], "meditation_count": 0, "games_played": 0,
    "last_assistant_said": "",
}.items():
    if k not in st.session_state:
        st.session_state[k] = v

def gen_code():
    return ''.join(random.choices(string.digits, k=6))

# ============================================================
# VOICE ASSISTANT - SPEAKS BACK ALOUD (So elderly who cannot read can HEAR)
# Uses browser speech - assistant READS aloud what it says
# ============================================================
def speak_aloud(text):
    # This makes dashboard SPEAK - elderly can hear, no need to read
    safe = text.replace('"', "'").replace("\n", " ")
    components.html(f"""
    <script>
      try {{
        var u = new SpeechSynthesisUtterance("{safe}");
        u.lang = "en-IN"; u.rate = 0.85; u.volume = 1;
        window.speechSynthesis.speak(u);
      }} catch(e) {{}}
    </script>
    """, height=0)
    st.session_state.last_assistant_said = text

def play_song(song):
    raw = song.strip(); s = raw.lower().replace("i want to hear","").replace("i want to play","").replace("i want","").replace("play","").strip()
    if s=="": s=raw.lower()
    CATS = ["sad songs","happy songs","old songs","devotional songs","bhajan songs","meditation music","romantic songs","morning songs","night songs","marathi song","urdu song","hindi song","kannada song","tamil song","telugu song"]
    is_cat = s in CATS or s in ["sad","happy","old","meditation","devotional","bhajan"]
    if is_cat:
        st.success(f"🎶 Playing Category: {s} - All {s} one by one")
        speak_aloud(f"Playing {s} for you. Enjoy.")
        url="https://www.youtube.com/results?search_query="+urllib.parse.quote(s)
        st.link_button(f"▶️ Play {s} on YouTube", url)
        st.video(f"https://www.youtube.com/embed?listType=search&list={urllib.parse.quote(s)}&autoplay=1")
    else:
        st.success(f"🎶 Playing Specific Song: {s} - This exact song only")
        speak_aloud(f"Playing {s} for you. This is your song.")
        url="https://www.youtube.com/results?search_query="+urllib.parse.quote(s+" official song")
        st.link_button(f"▶️ Play Exact Song: {s} on YouTube", url)
        st.video(f"https://www.youtube.com/embed?listType=search&list={urllib.parse.quote(s)}&autoplay=1")
    st.session_state.current=s
    if s not in st.session_state.history: st.session_state.history.insert(0,s)

def ai_reply(msg):
    m=msg.lower()
    if "sad" in m or "lonely" in m or "bored" in m: return "I am here with you. You are not alone. You are loved. Let's listen to a peaceful song."
    if "song" in m: return "Tell me which song. Say, I want to hear Googly movie song, and I will play that exact song."
    if "hello" in m or "hi" in m or "namaste" in m: return "Namaste. How are you today? I am your friend. Song, game, meditation or story?"
    if "story" in m: return "Once there was a kind old man who helped everyone. Everyone loved him because he always smiled. Just like you!"
    return "I am listening. Tell me more. Play a song, I feel bored, Tell me a story, Meditation."

# ============================================================
# GLOBAL VOICE ASSISTANT - SHOWS ON EVERY PAGE - ELDERLY CANNOT TYPE SO THIS IS MAIN
# ============================================================
def voice_assistant_box(key_suffix=""):
    st.markdown("""<div class="voice-bar">🎤 VOICE ASSISTANT - SPEAK HERE - I WILL LISTEN & SPEAK BACK<br>Elderly: You Don't Need To Type. Just Speak.</div>""", unsafe_allow_html=True)
    st.write("**Option 1 - 🎤 VOICE (Main for Elderly):** Press Record, Speak, I will listen.")
    audio = st.audio_input(f"🎤 Press & Speak - Say 'I want to hear Googly movie song'", key=f"audio_{key_suffix}")
    if audio:
        st.success("✅ I heard your voice! Now tell me what you said in typing below, I will do it.")
        st.audio(audio)
        confirm = st.text_input("What did you say? Type here to confirm:", placeholder="e.g. I want to hear Googly movie song", key=f"confirm_{key_suffix}")
        if st.button("▶️ Do What I Said (Voice)", key=f"do_voice_{key_suffix}"):
            if confirm: handle_command(confirm)
    st.write("**Option 2 - ✍️ TYPING (If you want to type):**")
    txt = st.text_input("Type here if you want to type:", placeholder="e.g. Play Googly movie song / Call my son / I feel bored", key=f"type_{key_suffix}")
    if st.button("🎤 Send Command", key=f"send_{key_suffix}"):
        if txt: handle_command(txt)
    if st.session_state.last_assistant_said:
        st.info(f"🤖 Assistant just said (You can HEAR it also): {st.session_state.last_assistant_said}")

def handle_command(cmd):
    low = cmd.lower()
    st.write(f"👂 You said: **{cmd}**")
    if "sos" in low or "emergency" in low or "help" in low:
        st.error("🆘 SOS SENT! Calling family!"); speak_aloud("SOS. Calling your family for help. Stay calm."); st.link_button("📞 Call 108", "tel:108")
    elif "call" in low:
        st.success("📞 Calling your family..."); speak_aloud("Calling your family now."); st.link_button("📞 Calling Family", "tel:9876543210")
    elif "weather" in low:
        st.success("🌦️ Showing weather"); speak_aloud("Showing weather for you."); st.link_button("🌦️ Weather", "https://www.google.com/search?q=weather+in+Mysuru")
    elif "news" in low: play_song("today news headlines")
    elif "time" in low:
        t=datetime.datetime.now().strftime("%I:%M %p"); st.success(f"🕒 Time is {t}"); speak_aloud(f"Time is {t}")
    elif "medicine" in low:
        st.warning("💊 Go to Health tab, I will remind medicine."); speak_aloud("Go to Health tab for medicine.")
    elif "meditation" in low or "bhajan" in low or "devotional" in low or "prayer" in low:
        play_song(cmd)
    elif "bored" in low or "sad" in low or "lonely" in low or "story" in low:
        r=ai_reply(cmd); st.success(f"🤖 AI Friend says: {r}"); speak_aloud(r)
    else:
        # Default = Song - because most commands are songs
        play_song(cmd)

# ============ LOGIN - CLASSICAL WARM - BIG FONTS ============
if not st.session_state.logged_in:
    st.markdown("""<div class="classic-box"><h1>✨ CareBridge ✨</h1><p style="font-size:26px;">Caring for Elders, Connecting Families</p><p style="font-size:24px;">🙏 With Love, Respect & Care 🙏</p><hr style="border:2px solid #D4AF37;"><p style="font-size:24px;">A Warm, Simple, Beautiful App for Elderly People ❤️</p><p style="font-size:20px;">Big Words | Big Buttons | Voice Assistant Everywhere | No Typing Needed</p></div>""", unsafe_allow_html=True)
    st.write("")
    st.markdown("### 🌍 Language: English Only - Voice Assistant in English")
    st.write("**Welcome! Please Login** - Big and Simple")
    role = st.radio("Who are you?", ["👴 Elderly Person", "🧑‍⚕️ Caregiver / Family"], horizontal=True)
    name = st.text_input("Enter Your Name:", placeholder="e.g. Ramesh Uncle")
    phone = st.text_input("Phone Number:", placeholder="9876543210")
    # Voice on Login also - Elderly cannot type, so they can speak name
    st.info("🎤 Elderly cannot type? Speak your name using Voice below, then type same name above.")
    audio_login = st.audio_input("🎤 Speak Your Name Here (Voice)", key="login_audio")
    if audio_login: st.success("✅ Voice heard! Now type your name above.")
    if role == "👴 Elderly Person":
        st.info("Elderly will get a 6-digit CODE. Share it with Caregiver.")
        if st.button("✨ Login as Elderly & Get My Code", use_container_width=True):
            if name: st.session_state.logged_in=True; st.session_state.role="Elderly"; st.session_state.name=name; st.session_state.pair_code=gen_code(); speak_aloud(f"Welcome {name}. Your code is {st.session_state.pair_code}"); st.rerun()
            else: st.warning("Please enter your name - You can speak and then type")
    else:
        st.info("Caregiver must enter Elderly's 6-digit CODE.")
        code = st.text_input("Enter Elderly's 6-Digit Code:", max_chars=6, placeholder="123456")
        if st.button("🔗 Connect & Login as Caregiver", use_container_width=True):
            if name and code: st.session_state.logged_in=True; st.session_state.role="Caregiver"; st.session_state.name=name; st.session_state.pair_code=code; st.session_state.connected=True; st.rerun()
            else: st.warning("Enter name + code")
    st.stop()

# ============ DASHBOARD ============
st.markdown("<h1>✨ CareBridge ✨</h1>", unsafe_allow_html=True)
st.markdown(f"<div class='classic-box'><p style='font-size:26px;'>Namaste {st.session_state.name} 🙏</p><p>Role: {st.session_state.role} | Language: English Only</p></div>", unsafe_allow_html=True)
if st.session_state.role == "Elderly":
    st.markdown(f"""<div class="classic-box"><h2>🔗 Your Pairing Code</h2><h1 style="font-size:70px; letter-spacing:12px; color:#D4AF37;">{st.session_state.pair_code}</h1><p>Share this code with your Caregiver.</p></div>""", unsafe_allow_html=True)
    if st.button("🔄 New Code"): st.session_state.pair_code=gen_code(); st.rerun()
else:
    st.success(f"✅ Connected to Elderly with Code: {st.session_state.pair_code}")
if st.button("🚪 Logout"): st.session_state.logged_in=False; st.rerun()

# GLOBAL VOICE - ALWAYS VISIBLE ON TOP OF DASHBOARD - EVERY PAGE CAN SEE IT
st.markdown("---")
st.markdown("## 🎤 Main Voice Assistant - Always Here On Top - Use From Any Page")
voice_assistant_box("global")

tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8, tab9 = st.tabs(["🎵 Music & Videos", "✨ Affirmations", "🧘 Yoga & Exercise", "🎮 Games", "🤖 AI Friend", "💬 Caregiver Chat + Song Request", "📸 Memory Photos", "💊 Health & SOS", "📊 Weekly Report"])

# TAB 1: MUSIC - VOICE ALSO HERE
with tab1:
    st.header("🎵 Music & Videos - Say Any Song")
    st.markdown("<div class='warm-card'>🎤 <b>Voice is here also!</b> You don't need to type. Speak below, I will play.</div>", unsafe_allow_html=True)
    voice_assistant_box("music")
    st.subheader("Quick Songs - One Tap - Big Buttons")
    for label in ["Googly movie song","Mungaru Maleye","Lag Ja Gale","Meditation music","Devotional songs","Bhajan songs","Sad songs","Happy songs","Marathi song","Urdu song"]:
        if st.button(f"▶️ {label}", key=f"song_{label}"):
            play_song(label); speak_aloud(f"Playing {label}")
    if "current" in st.session_state:
        if st.button("❤️ Add Current to Favourites"):
            if st.session_state.current not in st.session_state.fav: st.session_state.fav.append(st.session_state.current); st.success("Added!")
    st.write("Favourites:", st.session_state.fav); st.write("History:", st.session_state.history)

# TAB 2: AFFIRMATIONS - VOICE ALSO HERE
with tab2:
    st.header("✨ Affirmations - For Elderly Age")
    st.markdown("<div class='warm-card'>🎤 <b>Voice is here also!</b> Say 'I want affirmation' - I will speak affirmation aloud for you.</div>", unsafe_allow_html=True)
    voice_assistant_box("aff")
    AFFS=["I am loved, I am respected, I am important.","Today is beautiful. I am healthy and happy.","My family loves me. I am never alone.","I have lived a wonderful life. My stories matter.","I am calm, I am peaceful, I am strong.","My experience is my wisdom.","I deserve rest, happiness and care.","I am grateful for my family, my home, my life.","Age is just a number. My heart is young.","I am healthy. My body is healing every day."]
    if st.button("✨ Show & SPEAK New Affirmation", use_container_width=True):
        a=random.choice(AFFS); st.markdown(f"<h2 style='text-align:center; color:#6A1B9A;'>\"{a}\"</h2>", unsafe_allow_html=True); speak_aloud(a); st.success(f"🤖 I said: {a}")
    st.subheader("All Affirmations - Big & Clear")
    for i,a in enumerate(AFFS,1): st.write(f"{i}. {a}")

# TAB 3: YOGA
with tab3:
    st.header("🧘 Yoga, Meditation & Exercise")
    st.markdown("<div class='warm-card'>🎤 <b>Voice is here also!</b> Say 'Show yoga' - I will speak and show.</div>", unsafe_allow_html=True)
    voice_assistant_box("yoga")
    YOGA=[("🧘 Deep Breathing","Sit straight. Breathe IN 4 sec, Hold 4 sec, OUT 6 sec. Repeat 5 times.","Use: Reduces stress, good for BP, Heart, Calm mind."),("🚶 Walking","Walk slowly 15-20 mins morning & evening.","Use: Heart strong, Digestion, Good sleep."),("🙏 Neck & Shoulder","Rotate neck slowly 5 times, shoulders 5 times.","Use: Removes neck pain, improves blood flow."),("🧎 Chair Yoga","Sit, raise one leg, hold 5 sec, down. Repeat.","Use: Strong legs, Prevents fall, Good balance."),("🧘 Meditation 5 Mins","Close eyes, focus on breath, think happy memory.","Use: Improves memory, reduces loneliness, peace.")]
    for title,how,use in YOGA:
        st.markdown(f"<div class='warm-card'><h3>{title}</h3><p><b>How to do:</b> {how}</p><p><b>Use:</b> {use}</p></div>", unsafe_allow_html=True)
        if st.button(f"▶️ Play Video: {title}", key=f"yoga_{title}"): play_song(title+" for elderly video")

# TAB 4: GAMES - VOICE ALSO HERE
with tab4:
    st.header("🎮 Games - 10 Games - Playable & Visible")
    st.markdown("<div class='warm-card'>🎤 <b>Voice is here also!</b> Say 'Play game' - I will open game for you.</div>", unsafe_allow_html=True)
    voice_assistant_box("games")
    game = st.selectbox("Choose Game (10 Games):", ["1. ❌⭕ Tic-Tac-Toe","2. 🔢 Number Guessing","3. 🧠 Memory Match","4. 🎲 Lucky Dice","5. ❓ GK Quiz","6. 🔤 Word Scramble","7. ➗ Maths Quiz","8. 👀 Odd One Out","9. 🔢 Counting","10. 🌟 Lucky Affirmation"])
    if game.startswith("1."):
        st.subheader("Tic-Tac-Toe - Tap a box!"); st.write(f"Turn: {st.session_state.ttt_turn}")
        cols=st.columns(3)
        for i in range(9):
            with cols[i%3]:
                label=st.session_state.ttt[i] if st.session_state.ttt[i] else f"Box {i+1}"
                if st.button(label, key=f"ttt_{i}"):
                    if st.session_state.ttt[i]=="": st.session_state.ttt[i]=st.session_state.ttt_turn; st.session_state.ttt_turn="O" if st.session_state.ttt_turn=="X" else "X"; st.session_state.games_played+=1; st.rerun()
        b=st.session_state.ttt; wins=[(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]; winner=None
        for a,c,d in wins:
            if b[a]!="" and b[a]==b[c]==b[d]: winner=b[a]
        if winner: st.balloons(); st.success(f"🎉 {winner} Wins!"); speak_aloud(f"{winner} wins. Congratulations.")
        if st.button("🔄 Restart Tic-Tac-Toe"): st.session_state.ttt=[""]*9; st.session_state.ttt_turn="X"; st.rerun()
    if game.startswith("2."):
        guess=st.number_input("Guess 1-10:",1,10,step=1)
        if st.button("Check Guess"):
            st.session_state.games_played+=1
            if guess==st.session_state.secret: st.balloons(); st.success("Correct!"); speak_aloud("Correct! You are brilliant."); st.session_state.score+=10; st.session_state.secret=random.randint(1,10)
            elif guess<st.session_state.secret: st.warning("Try BIGGER ⬆️"); speak_aloud("Try bigger number.")
            else: st.warning("Try SMALLER ⬇️"); speak_aloud("Try smaller number.")
        st.write(f"Score: {st.session_state.score} ⭐")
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
                        if st.session_state.memory_cards[st.session_state.memory_first]==card: st.session_state.memory_found.extend([st.session_state.memory_first,i]); st.success("Pair Found!"); st.session_state.score+=10
                        else: st.warning("Not match")
                        st.session_state.memory_first=None
                    st.rerun()
        if st.button("🔄 Restart Memory"): st.session_state.memory_cards=[]; st.session_state.memory_found=[]; st.rerun()
    if game.startswith("4."):
        if st.button("🎲 Roll Dice", use_container_width=True):
            n=random.randint(1,6); st.markdown(f"<h1 style='font-size:90px;'>🎲 {n}</h1>", unsafe_allow_html=True); speak_aloud(f"Your lucky number is {n}")
    if game.startswith("5."):
        q=st.radio("National Animal?",["Lion","Tiger","Elephant"],index=None)
        if st.button("Check GK"):
            if q=="Tiger": st.success("Correct!"); speak_aloud("Correct! Tiger is national animal."); st.session_state.score+=10
            else: st.error("Try again")
    if game.startswith("6."):
        st.write("Scrambled: **PPALE** - What is real word?")
        ans=st.text_input("Your answer:", key="scr_ans")
        if st.button("Check Word"):
            if ans.upper()=="APPLE": st.success("Correct! APPLE"); speak_aloud("Correct! Apple.")
            else: st.error("Try again!")
    if game.startswith("7."):
        a=random.randint(1,10); b=random.randint(1,10); st.write(f"What is {a} + {b} = ?")
        ans2=st.number_input("Answer:", step=1, key="math_ans")
        if st.button("Check Maths"):
            if ans2==a+b: st.success("Correct!"); speak_aloud("Correct! Brilliant.")
            else: st.error("Try again!")
    if game.startswith("8."):
        o=st.radio("Odd One Out:",["Apple","Banana","Car","Mango"],index=None)
        if st.button("Check Odd"):
            if o=="Car": st.success("Correct! Car is not fruit!")
            else: st.error("Try again")
    if game.startswith("9."):
        st.write("Count: 🍎🍎🍎 How many?")
        c=st.number_input("How many?",1,10,step=1, key="count_ans")
        if st.button("Check Count"):
            if c==3: st.success("Correct! 3 apples!")
            else: st.error("Count again!")
    if game.startswith("10."):
        if st.button("🌟 Get Lucky Affirmation"):
            a=random.choice(["I am loved.","I am happy.","I am strong."]); st.success(a); speak_aloud(a)

# TAB 5: AI FRIEND - VOICE ALSO HERE
with tab5:
    st.header("🤖 Talk with AI Friend - When Bored")
    st.markdown("<div class='warm-card'>🎤 <b>Voice is here also!</b> Speak to AI, AI will speak back aloud.</div>", unsafe_allow_html=True)
    voice_assistant_box("ai")
    user_msg=st.text_input("Talk to AI (or use Voice above):", placeholder="e.g. I feel bored", key="ai_in")
    if st.button("💬 Send to AI Friend"):
        if user_msg: st.session_state.ai_chat.append(("You",user_msg)); r=ai_reply(user_msg); st.session_state.ai_chat.append(("AI Friend",r)); speak_aloud(r)
    for who,msg in st.session_state.ai_chat:
        css="chat-care" if who=="You" else "chat-elder"
        st.markdown(f"<div class='{css}'><b>{who}:</b> {msg}</div>", unsafe_allow_html=True)

# TAB 6: CHAT + SONG REQUEST - VOICE ALSO HERE
with tab6:
    st.header("💬 Caregiver Chat + Song Request - Through Songs")
    st.markdown("<div class='warm-card'>🎤 <b>Voice is here also!</b> Elderly speaks song request, Caregiver hears it.</div>", unsafe_allow_html=True)
    voice_assistant_box("chat")
    for q in ["How are you? ❤️","Did you take medicine? 💊","I love you ❤️","Time for food 🍽️"]:
        if st.button(q, key="quick_"+q): st.session_state.messages.append((st.session_state.role, st.session_state.name, q)); st.rerun()
    msg=st.text_input("Type message (or use Voice above):", key="chat_msg")
    if st.button("📩 Send Message", use_container_width=True):
        if msg: st.session_state.messages.append((st.session_state.role, st.session_state.name, msg)); speak_aloud("Message sent."); st.rerun()
    for role,name,m in st.session_state.messages:
        css="chat-elder" if role=="Elderly" else "chat-care"
        st.markdown(f"<div class='{css}'><b>{role} - {name}:</b> {m}</div>", unsafe_allow_html=True)
    st.subheader("🎵❤️ Song Request")
    if st.session_state.role=="Elderly":
        req=st.text_input("Request song (or use Voice above):", placeholder="e.g. I want to hear Googly movie song", key="req_song")
        if st.button("📩 Send Song Request to Caregiver"):
            if req:
                clean=req.replace("i want to hear","").replace("i want","").replace("play","").strip()
                st.session_state.song_requests.append({"elderly":st.session_state.name,"song":clean,"status":"Pending","time":datetime.datetime.now().strftime("%I:%M %p")})
                st.success(f"Request sent: {clean}"); speak_aloud(f"Request sent to caregiver for {clean}"); st.balloons()
    if st.session_state.role=="Caregiver":
        for idx,r in enumerate(st.session_state.song_requests):
            st.markdown(f"""<div class="song-box"><b>{r['elderly']} says:</b> "I want to hear {r['song']}" | {r['status']}</div>""", unsafe_allow_html=True)
            if r["status"]=="Pending":
                if st.button(f"🎵 Send '{r['song']}' to Elderly ❤️", key=f"send_{idx}"):
                    st.session_state.song_requests[idx]["status"]="Sent ✅"; st.session_state.sent_songs.append({"song":r["song"],"sent_by":st.session_state.name,"time":datetime.datetime.now().strftime("%I:%M %p")}); st.success("Sent!"); st.rerun()
    st.subheader("📥 Songs Sent - Inbox")
    for s in st.session_state.sent_songs:
        st.markdown(f"""<div class="song-box"><b>Caregiver sent:</b> {s['song']}</div>""", unsafe_allow_html=True)
        if st.button(f"▶️ Play Sent: {s['song']}", key=f"play_sent_{s['song']}_{s['time']}"): play_song(s["song"])

# TAB 7: MEMORY PHOTOS - VOICE ALSO HERE
with tab7:
    st.header("📸 Memory Photos & Videos")
    st.markdown("<div class='warm-card'>🎤 <b>Voice is here also!</b> Say 'Show my memories' - I will speak and show.</div>", unsafe_allow_html=True)
    voice_assistant_box("memory")
    st.write("Upload family photo + Write caption. If you forget, come back, see photo + caption, remember & become happy ❤️")
    cap=st.text_input("Write Caption Above Photo:", placeholder="e.g. My grandson's birthday - We all laughed a lot")
    up=st.file_uploader("Upload Photo:", type=["jpg","jpeg","png"])
    if st.button("💾 Save This Memory", use_container_width=True):
        if up and cap:
            import base64; data=up.read(); st.session_state.memories.append({"caption":cap,"data":base64.b64encode(data).decode(),"time":datetime.datetime.now().strftime("%d %b %Y")}); st.success("✅ Memory Saved!"); speak_aloud("Memory saved. I will keep it for you."); st.balloons()
        else: st.warning("Upload photo + Write caption")
    for mem in reversed(st.session_state.memories):
        st.markdown(f"<div class='warm-card'><h3>📝 {mem['caption']}</h3><p>{mem['time']}</p></div>", unsafe_allow_html=True)
        try:
            import base64; st.image(base64.b64decode(mem["data"]), use_container_width=True)
        except: pass

# TAB 8: HEALTH & SOS - VOICE ALSO HERE
with tab8:
    st.header("💊 Health & 🆘 SOS")
    st.markdown("<div class='warm-card'>🎤 <b>Voice is here also!</b> Say 'SOS' or 'Medicine' - I will listen.</div>", unsafe_allow_html=True)
    voice_assistant_box("health")
    med_n=st.text_input("Medicine Name", placeholder="BP Tablet")
    med_t=st.time_input("Time", datetime.time(8,0))
    if st.button("➕ Add Medicine"):
        if med_n: st.session_state.meds.append(f"{med_n} - {med_t}"); st.success("Added"); speak_aloud(f"Medicine {med_n} added.")
    for idx,m in enumerate(st.session_state.meds):
        c1,c2=st.columns([3,1])
        with c1: st.write(f"💊 {m}")
        with c2:
            if st.button("✅ Taken", key=f"taken_{idx}"): st.session_state.med_taken.append(f"{m} - {datetime.datetime.now().strftime('%d %b %I:%M %p')}"); st.success("Marked Taken ✅"); speak_aloud("Medicine taken. Good.")
    doc_n=st.text_input("Doctor Name", placeholder="Dr Sharma")
    doc_d=st.date_input("Date")
    if st.button("➕ Add Appointment"):
        if doc_n: st.session_state.docs.append(f"{doc_n} - {doc_d}"); st.success("Added")
    for d in st.session_state.docs: st.write(f"👨‍⚕️ {d}")
    if st.button("🆘 SOS - CALL FOR HELP", use_container_width=True):
        st.error("🆘 SOS SENT!"); speak_aloud("SOS. Calling family for help."); st.link_button("📞 Call 108", "tel:108")
    c1,c2,c3=st.columns(3)
    with c1: st.link_button("📞 Call Son", "tel:9876543210")
    with c2: st.link_button("📞 Call Daughter", "tel:9876543211")
    with c3: st.link_button("📞 Call Doctor", "tel:9876543212")

# TAB 9: WEEKLY REPORT - VOICE ALSO HERE
with tab9:
    st.header("📊 Weekly Health Report")
    st.markdown("<div class='warm-card'>🎤 <b>Voice is here also!</b> Say 'Show weekly report' - I will read report aloud.</div>", unsafe_allow_html=True)
    voice_assistant_box("report")
    today=datetime.datetime.now(); week_start=(today-datetime.timedelta(days=7)).strftime("%d %b %Y"); week_end=today.strftime("%d %b %Y")
    st.markdown(f"<div class='classic-box'><h2>📋 Weekly Report</h2><p>Elderly: {st.session_state.name} | Week: {week_start} to {week_end}</p></div>", unsafe_allow_html=True)
    total_meds=len(st.session_state.meds); taken=len(st.session_state.med_taken); med_pct=int(taken/total_meds*100) if total_meds>0 else 0
    songs=len(st.session_state.history); games=st.session_state.games_played; score=st.session_state.score; chats=len(st.session_state.messages); medc=st.session_state.meditation_count
    health=int(min(100, med_pct*0.4 + min(score,50)*0.5 + min(songs*5,20) + min(medc*5,15)))
    status="🟢 GOOD - Active & Healthy" if health>=70 else "🟡 FAIR - Needs more care" if health>=40 else "🔴 NEEDS ATTENTION"
    st.markdown(f"<div class='warm-card'><h3>⭐ Health Score: {health} / 100</h3><p><b>{status}</b></p><p>💊 Medicines: {taken}/{total_meds} ({med_pct}%)</p><p>🎮 Games: {games} times | Score: {score}</p><p>🎵 Songs: {songs}</p><p>🧘 Meditation: {medc} times</p><p>💬 Chats: {chats}</p></div>", unsafe_allow_html=True)
    if st.button("🔊 Read Report Aloud"):
        speak_aloud(f"Your weekly health score is {health} out of 100. {status}. You took {taken} medicines, played {games} games, listened to {songs} songs.")
    st.bar_chart({"Activity":["Medicines","Games","Songs","Meditation","Chats"],"Count":[taken,games,songs,medc,chats]}, x="Activity", y="Count")
    report=f"CareBridge Weekly Report\nElderly: {st.session_state.name}\nWeek: {week_start} to {week_end}\nScore: {health}/100 - {status}\nMedicines: {taken}/{total_meds}\nGames: {games} Score {score}\nSongs: {songs}\nMeditation: {medc}\nChats: {chats}\n"
    st.download_button("📥 Download Weekly Report", report, file_name="Weekly_Report.txt", use_container_width=True)

st.markdown("---")
st.write("CareBridge ❤️ | Warm Creative Design | Big Fonts | Voice Assistant Everywhere | English Only")
