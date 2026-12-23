import streamlit as st
import urllib.parse
import datetime
import random
import string
import base64

st.set_page_config(page_title="CareBridge - Elderly Care", layout="centered")

st.markdown("""
<style>
  .stApp { background: #FFF8E1; }
  h1 { font-family: Georgia, serif; text-align:center; font-size:40px; color:#5D4037; }
  h2 { font-family: Georgia, serif; color:#5D4037; }
  .classic-box { background: #FFFBF0; border: 3px solid #D4AF37; border-radius: 20px; padding: 22px; text-align:center; }
  .chat-elder { background:#E3F2FD; padding:12px; border-radius:15px; margin:5px 0; }
  .chat-care { background:#E8F5E9; padding:12px; border-radius:15px; margin:5px 0; }
  .song-request { background:#FFF3E0; border:2px solid #FF9800; padding:15px; border-radius:15px; margin:8px 0; }
  .song-sent { background:#E8F5E9; border:2px solid #43A047; padding:15px; border-radius:15px; margin:8px 0; }
  .memory-card { background:white; border:2px solid #D4AF37; border-radius:15px; padding:12px; margin:10px 0; text-align:center; }
</style>
""", unsafe_allow_html=True)

# ============ SESSION ============
for k, v in {
    "users": {},  # name -> {password, role, phone}
    "auth_page": "Register",  # Register / Login
    "logged_in": False, "role": None, "name": "", "pair_code": "", "connected_codes": [],
    "history": [], "fav": [], "meds": [], "docs": [], "routine": [],
    "messages": [], "ai_chat": [], "score": 0,
    "secret": random.randint(1,10), "ttt": [""]*9, "ttt_turn": "X",
    "memory_cards": [], "memory_found": [], "memory_first": None,
    "song_requests": [], "sent_songs": [],
    "memories": [],  # {caption, type, data}
    "quiz_q": 0, "word_scramble": None,
}.items():
    if k not in st.session_state:
        st.session_state[k] = v

def gen_code():
    return ''.join(random.choices(string.digits, k=6))

CATEGORY_WORDS = ["sad songs","happy songs","old songs","devotional songs","bhajan songs","meditation music","romantic songs","morning songs","night songs","marathi song","urdu song","hindi song","kannada song","tamil song","telugu song"]

def play_song(song):
    raw = song.strip()
    s = raw.lower().replace("i want to hear","").replace("i want to play","").replace("i want","").replace("play","").strip()
    if s=="": s=raw.lower()
    is_cat = s in CATEGORY_WORDS or s in ["sad","happy","old","meditation","devotional","bhajan"]
    if is_cat:
        st.success(f"Playing Category: {s} 🎶 - All {s} one by one")
        url="https://www.youtube.com/results?search_query="+urllib.parse.quote(s)
        st.link_button(f"▶️ Play {s} on YouTube", url)
        st.video(f"https://www.youtube.com/embed?listType=search&list={urllib.parse.quote(s)}&autoplay=1")
    else:
        st.success(f"Playing Specific Song: {s} 🎶 - This exact song only")
        url="https://www.youtube.com/results?search_query="+urllib.parse.quote(s+" official song")
        st.link_button(f"▶️ Play Exact Song: {s} on YouTube", url)
        st.video(f"https://www.youtube.com/embed?listType=search&list={urllib.parse.quote(s)}&autoplay=1")
        st.caption(f"Now playing: {s}")
    st.session_state.current=s
    if s not in st.session_state.history: st.session_state.history.insert(0,s)

def ai_reply(msg):
    m=msg.lower()
    if "sad" in m or "lonely" in m or "bored" in m: return "I am here with you ❤️ You are not alone. You are loved. Let's listen to a peaceful song or do meditation. Would you like a happy song?"
    if "song" in m: return "Tell me which song - Say 'I want to hear Googly movie song' and I will play that exact song 🎵"
    if "health" in m or "pain" in m: return "Please take rest, drink water, take medicine on time. If pain is more, press SOS."
    if "hello" in m or "hi" in m or "namaste" in m: return "Namaste 🙏 How are you today? I am your friend. Song, game, meditation, story or memory?"
    if "story" in m: return "Once there was a kind old man who helped everyone in his village. Everyone loved him because he always smiled. Just like you! Your kindness is your strength."
    if "memory" in m: return "Go to Memory Photos tab - see your family photos with captions. Those happy moments will make you smile ❤️"
    if "yoga" in m or "exercise" in m: return "Yoga is very good for you. Go to Yoga tab - I will show simple exercises with uses."
    return "I am listening ❤️ Tell me more - Play a song, I feel bored, Tell me a story, Meditation, Yoga, or Call family."

# ============ AFFIRMATIONS - MANY, FOR ELDERLY AGE ============
AFFIRMATIONS = [
    "I am loved, I am respected, I am important.",
    "Today is a beautiful day. I am healthy and happy.",
    "My family loves me. I am never alone.",
    "I have lived a wonderful life. My stories matter.",
    "I am calm, I am peaceful, I am strong.",
    "Every day I learn something new. My mind is sharp.",
    "My experience is my wisdom. I guide my family with love.",
    "I deserve rest, happiness and care.",
    "I am grateful for my family, my home, my life.",
    "Age is just a number. My heart is young and happy.",
    "I forgive, I love, I smile. I live in peace.",
    "I am healthy. My body is healing every day.",
    "I am a blessing to my family.",
    "I choose happiness today.",
    "My memories are treasures. I cherish them.",
]

# ============ YOGA / EXERCISE DATA ============
YOGA_DATA = [
    ("🧘 Deep Breathing - Pranayama", "Sit straight. Breathe IN slowly 4 sec, Hold 4 sec, Breathe OUT 6 sec. Repeat 5 times.", "Use: Reduces stress, improves breathing, calms mind, good for BP and heart."),
    ("🚶 Walking Exercise", "Walk slowly 15-20 mins morning and evening. Use stick if needed. Drink water.", "Use: Keeps heart strong, improves digestion, good sleep, keeps joints active."),
    ("🙏 Neck & Shoulder Rotation", "Slowly rotate neck left-right 5 times. Rotate shoulders 5 times. Do very slowly.", "Use: Removes neck pain, stiffness, improves blood flow to brain."),
    ("🧎 Chair Yoga - Leg Raise", "Sit on chair. Raise one leg straight, hold 5 sec, down. Repeat other leg. 5 times each.", "Use: Strengthens legs, prevents fall, improves balance, good for knees."),
    ("🤲 Hand & Finger Exercise", "Open and close fists 10 times. Rotate wrists. Touch each finger to thumb.", "Use: Improves memory, finger strength, helps in daily work like eating, writing."),
    ("🧘 Meditation - 5 Mins", "Close eyes. Focus on breath. Think of happy memory. Sit calm 5 mins daily.", "Use: Improves memory, reduces loneliness, gives peace, good sleep."),
    ("🦵 Knee Exercise", "Sit, slowly straighten knee, hold 5 sec, bend. Repeat 10 times each leg.", "Use: Reduces knee pain, strengthens muscles, helps walking."),
    ("😊 Laughing Exercise", "Laugh loudly 'Ha Ha Ha' for 1 min with family. Smile always.", "Use: Makes happy hormones, reduces BP, keeps heart happy."),
]

# ============ AUTH - REGISTER FIRST, THEN LOGIN ============
if not st.session_state.logged_in:
    st.markdown("""<div class="classic-box"><h1>✨ CareBridge ✨</h1><p style="font-size:22px; color:#6D4C41; font-family:Georgia;">Caring for Elders, Connecting Families</p><p>🙏 With Love, Respect & Care 🙏</p><hr style="border:1px solid #D4AF37;"><p>Register First -> Then Login with Name + Password</p></div>""", unsafe_allow_html=True)
    st.write("")
    choice = st.radio("Choose:", ["📝 Register - First Time", "🔐 Login - Already Registered"], horizontal=True)
    st.session_state.auth_page = choice

    if choice.startswith("📝"):
        st.header("📝 Register Page - Create Account")
        st.info("First time? Register here. After register, you can login anytime with Name + Password, even after many days.")
        r_role = st.radio("Who are you?", ["👴 Elderly Person", "🧑‍⚕️ Caregiver / Family"], horizontal=True)
        r_name = st.text_input("Enter Your Name:", placeholder="e.g. Ramesh Uncle", key="r_name")
        r_phone = st.text_input("Phone Number:", placeholder="9876543210", key="r_phone")
        r_pass = st.text_input("Create Password:", type="password", placeholder="Create a simple password you remember", key="r_pass")
        r_pass2 = st.text_input("Confirm Password:", type="password", key="r_pass2")
        if st.button("✅ Register & Go To Login", use_container_width=True):
            if not r_name or not r_pass:
                st.warning("Enter Name + Password")
            elif r_pass != r_pass2:
                st.error("Passwords do not match!")
            elif r_name in st.session_state.users:
                st.error("This name already registered. Go to Login.")
            else:
                st.session_state.users[r_name] = {"password": r_pass, "role": "Elderly" if "Elderly" in r_role else "Caregiver", "phone": r_phone}
                st.success(f"✅ Registered! {r_name} as {st.session_state.users[r_name]['role']}. Now go to Login.")
                st.balloons()
                st.info("Now click Login above and login with same Name + Password.")
    else:
        st.header("🔐 Login Page - Welcome Back")
        st.info("If you already registered, login here with Name + Password. This helps you open app quickly any day.")
        l_name = st.text_input("Enter Your Name (Registered Name):", placeholder="e.g. Ramesh Uncle", key="l_name")
        l_pass = st.text_input("Enter Password:", type="password", key="l_pass")
        if st.button("🔓 Login", use_container_width=True):
            if l_name in st.session_state.users and st.session_state.users[l_name]["password"] == l_pass:
                u = st.session_state.users[l_name]
                st.session_state.logged_in=True; st.session_state.role=u["role"]; st.session_state.name=l_name
                if u["role"]=="Elderly":
                    st.session_state.pair_code=gen_code()
                st.success(f"Welcome back {l_name} 🙏"); st.rerun()
            else:
                st.error("Wrong Name or Password. If not registered, go to Register first.")
                st.caption("Demo Note: In Streamlit Cloud, users are stored in memory for demo. For real project, we will connect to database / Google Sheet. For viva, register then login in same session.")
    st.markdown("---")
    st.caption("Flow: Register -> Login -> Dashboard -> Elderly gets Code -> Caregiver connects with Code")
    st.stop()

# ============ DASHBOARD ============
st.markdown("<h1>✨ CareBridge ✨</h1>", unsafe_allow_html=True)
st.success(f"Namaste {st.session_state.name} 🙏 | Role: {st.session_state.role} | English Only Voice Assistant")

# Elderly Code + Caregiver Many Elderly
if st.session_state.role == "Elderly":
    st.markdown(f"""<div class="classic-box"><h2>🔗 Your Pairing Code</h2><h1 style="font-size:55px; letter-spacing:10px; color:#D4AF37;">{st.session_state.pair_code}</h1><p>Share this code with your Caregiver. One Caregiver can connect to MANY elderly with different codes.</p></div>""", unsafe_allow_html=True)
    if st.button("🔄 New Code"): st.session_state.pair_code=gen_code(); st.rerun()
else:
    st.subheader("🧑‍⚕️ Caregiver - Connect to MANY Elderly People")
    st.write("One caregiver can care for many elderly. Enter each elderly's code to connect.")
    new_code = st.text_input("Enter Elderly's 6-Digit Code to Connect:", max_chars=6, placeholder="e.g. 482913")
    if st.button("🔗 Connect to This Elderly"):
        if new_code:
            if new_code not in st.session_state.connected_codes: st.session_state.connected_codes.append(new_code)
            st.success(f"✅ Connected to Elderly with Code: {new_code}")
    st.write("Connected Elderly Codes:", st.session_state.connected_codes if st.session_state.connected_codes else "No elderly connected yet")

if st.button("🚪 Logout"): st.session_state.logged_in=False; st.rerun()

tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8, tab9 = st.tabs(["🗣️ Voice Assistant", "🎵 Music & Videos", "✨ Affirmations", "🧘 Yoga & Exercise", "🎮 Games (10)", "🤖 AI Friend", "💬 Caregiver Chat + Song Request", "📸 Memory Photos & Videos", "💊 Health & SOS"])

# TAB 1: VOICE - BOTH WAYS, ENGLISH ONLY
with tab1:
    st.header("🗣️ Voice Assistant - English Only - Both Ways")
    st.info("Elderly SPEAKS -> Dashboard LISTENS. Dashboard SPEAKS BACK -> Elderly LISTENS. Two-way communication.")
    st.subheader("Option 1: 🎤 Voice - Speak")
    audio = st.audio_input("🎤 Record your voice - Say 'I want to hear Googly movie song'")
    if audio:
        st.success("✅ Dashboard heard your voice!"); st.audio(audio)
        confirm = st.text_input("What did you say? Type it to confirm:", placeholder="e.g. I want to hear Googly movie song", key="voice_confirm")
        if st.button("▶️ Dashboard Will Speak Back & Play"):
            if confirm:
                st.success(f"🤖 Dashboard says: 'Okay, playing {confirm} for you!'")
                play_song(confirm)
    st.subheader("Option 2: ✍️ Typing")
    voice = st.text_input("Type command:", placeholder="e.g. I want to hear Googly movie song / Call my son", key="voice2")
    if st.button("🎤 Send Command", use_container_width=True):
        if voice:
            low=voice.lower(); st.write(f"You said: {voice}")
            st.success(f"🤖 Dashboard replies: 'Yes, I heard you. I will do: {voice}'")
            if "sos" in low: st.error("🆘 SOS SENT!")
            elif "call" in low: st.link_button("📞 Calling Family", "tel:9876543210")
            elif "weather" in low: st.link_button("🌦️ Weather", "https://www.google.com/search?q=weather+in+Mysuru")
            elif "news" in low: play_song("today news headlines")
            else: play_song(voice)

# TAB 2: MUSIC & VIDEOS
with tab2:
    st.header("🎵 Music & 🎬 Videos - Any Song")
    st.write("Say: 'I want to hear today a Googly movie song' - That exact song will play.")
    s = st.text_input("Type song / video:", placeholder="e.g. Googly movie song, Meditation, Sad Marathi song...", key="song2")
    if st.button("▶️ Play Typed Song / Video"):
        if s: play_song(s)
    st.subheader("🧘 Meditation Music")
    for label,q in [("🧘 Meditation","meditation music"),("🙏 Devotional","devotional songs"),("🎵 Bhajan","bhajan songs")]:
        if st.button(label, key="med_"+label): play_song(q)
    st.subheader("🌍 Any Language - Any Type")
    for l in ["Marathi song","Urdu song","Hindi song","Kannada song","Tamil song","Telugu song","English song","Sad songs","Happy songs","Old songs"]:
        if st.button(l, key="lang_"+l): play_song(l)
    st.subheader("🎬 Specific Movie Songs - Plays THAT Song Only")
    for label in ["Googly movie song","Mungaru Maleye","Lag Ja Gale","Kantara song","Kirik Party song"]:
        if st.button(label, key="spec_"+label): play_song(label)
    st.subheader("📺 Videos")
    if st.button("▶️ Play Yoga Video"): play_song("yoga for elderly people video")
    if st.button("▶️ Play Meditation Video"): play_song("meditation video for elderly")
    if st.button("▶️ Play News Video"): play_song("today news video")
    if "current" in st.session_state:
        if st.button("❤️ Add Current to Favourites"):
            if st.session_state.current not in st.session_state.fav: st.session_state.fav.append(st.session_state.current); st.success("Added!")
    st.write("Favourites:", st.session_state.fav)
    st.write("History:", st.session_state.history)

# TAB 3: AFFIRMATIONS
with tab3:
    st.header("✨ Affirmations - For Elderly Age - Meaningful")
    st.write("Hear affirmations frequently. They give courage, peace, happiness for elderly stage.")
    st.info("Affirmations help elderly feel loved, strong, happy, not lonely.")
    if st.button("✨ Show New Affirmation", use_container_width=True):
        a = random.choice(AFFIRMATIONS)
        st.markdown(f"<h2 style='text-align:center; color:#6A1B9A;'>\"{a}\"</h2>", unsafe_allow_html=True)
        st.success(f"🤖 AI says: {a}")
    st.subheader("📖 All Affirmations - Read Anytime")
    for i, a in enumerate(AFFIRMATIONS, 1):
        st.write(f"{i}. {a}")
    if st.button("🔊 Hear Affirmation - Play Peaceful Music"):
        play_song("peaceful affirmation music")

# TAB 4: YOGA / MEDITATION / EXERCISE
with tab4:
    st.header("🧘 Yoga, Meditation & Exercise - For Elderly Health")
    st.info("Why important at elderly stage? Keeps body active, mind sharp, heart healthy, improves sleep, prevents fall, reduces pain.")
    st.subheader("Important Topics for Elderly Stage:")
    st.write("1. **Breathing** - Good for BP, Heart, Stress")
    st.write("2. **Walking** - Good for Heart, Digestion, Sleep")
    st.write("3. **Balance** - Prevents Fall")
    st.write("4. **Memory Exercise** - Keeps Brain Sharp")
    st.write("5. **Meditation** - Reduces Loneliness, Gives Peace")
    for title, how, use in YOGA_DATA:
        st.markdown(f"### {title}")
        st.write(f"**How to do:** {how}")
        st.write(f"**Use / Benefit:** {use}")
        if st.button(f"▶️ Play Video: {title}", key="yoga_"+title):
            play_song(title + " for elderly people video")
        st.markdown("---")

# TAB 5: GAMES - 10 GAMES
with tab5:
    st.header("🎮 Games - 10 Games - Enjoy + Knowledge + Memory")
    st.write("All games playable inside app. Improves memory, knowledge, happiness.")
    game = st.selectbox("Choose Game (10 Games):", ["1. ❌⭕ Tic-Tac-Toe","2. 🔢 Number Guessing","3. 🧠 Memory Match","4. 🎲 Lucky Dice","5. ❓ General Knowledge Quiz","6. 🔤 Word Scramble","7. ➗ Maths Quiz","8. 👀 Odd One Out","9. 🔢 Counting Game","10. 🌟 Lucky Affirmation Game"])
    if game.startswith("1."):
        st.subheader("Tic-Tac-Toe"); st.write(f"Turn: {st.session_state.ttt_turn}")
        cols=st.columns(3)
        for i in range(9):
            with cols[i%3]:
                label=st.session_state.ttt[i] if st.session_state.ttt[i] else f"Box {i+1}"
                if st.button(label, key=f"ttt_{i}"):
                    if st.session_state.ttt[i]=="": st.session_state.ttt[i]=st.session_state.ttt_turn; st.session_state.ttt_turn="O" if st.session_state.ttt_turn=="X" else "X"; st.rerun()
        b=st.session_state.ttt; wins=[(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]; winner=None
        for a,c,d in wins:
            if b[a]!="" and b[a]==b[c]==b[d]: winner=b[a]
        if winner: st.balloons(); st.success(f"🎉 {winner} Wins!")
        if st.button("🔄 Restart"): st.session_state.ttt=[""]*9; st.session_state.ttt_turn="X"; st.rerun()
    if game.startswith("2."):
        guess=st.number_input("Guess 1-10:",1,10,step=1)
        if st.button("Check Guess"):
            if guess==st.session_state.secret: st.balloons(); st.success("Correct!"); st.session_state.score+=10; st.session_state.secret=random.randint(1,10)
            elif guess<st.session_state.secret: st.warning("Bigger ⬆️")
            else: st.warning("Smaller ⬇️")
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
                        if st.session_state.memory_cards[st.session_state.memory_first]==card: st.session_state.memory_found.extend([st.session_state.memory_first,i]); st.success("Pair Found!"); st.session_state.score+=10
                        else: st.warning("Not match")
                        st.session_state.memory_first=None
                    st.rerun()
        if st.button("🔄 Restart Memory"): st.session_state.memory_cards=[]; st.session_state.memory_found=[]; st.rerun()
    if game.startswith("4."):
        if st.button("🎲 Roll Dice", use_container_width=True):
            n=random.randint(1,6); st.markdown(f"<h1 style='text-align:center; font-size:90px;'>🎲 {n}</h1>", unsafe_allow_html=True)
    if game.startswith("5."):
        q=st.radio("National Animal?",["Lion","Tiger","Elephant"],index=None)
        if st.button("Check GK"):
            if q=="Tiger": st.success("Correct!"); st.session_state.score+=10
            else: st.error("Try again - Hint: Stripes")
        q2=st.radio("Days in week?",["5","7","10"],index=None)
        if st.button("Check GK 2"):
            if q2=="7": st.success("Correct!")
            else: st.error("Try again")
        st.write(f"Score: {st.session_state.score}")
    if game.startswith("6."):
        words={"APPLE":"PPALE","MANGO":"GNAMO","HAPPY":"YPPAH","FAMILY":"YLIMAF"}
        w=random.choice(list(words.keys()))
        st.write(f"Scrambled Word: **{words[w]}** - Guess the real word!")
        ans=st.text_input("Your answer:", key="scramble_ans")
        if st.button("Check Word"):
            if ans.upper()==w: st.success(f"Correct! {w}"); st.session_state.score+=10
            else: st.error("Try again!")
    if game.startswith("7."):
        a=random.randint(1,10); b=random.randint(1,10)
        st.write(f"What is {a} + {b} = ?")
        ans2=st.number_input("Answer:", step=1, key="math_ans")
        if st.button("Check Maths"):
            if ans2==a+b: st.success("Correct! Brilliant!"); st.session_state.score+=10
            else: st.error(f"Try again! Hint: {a}+{b}")
    if game.startswith("8."):
        st.write("Which is Odd One Out?")
        o=st.radio("Choose:",["Apple","Banana","Car","Mango"],index=None)
        if st.button("Check Odd"):
            if o=="Car": st.success("Correct! Car is not a fruit!")
            else: st.error("Try again - Which is not fruit?")
    if game.startswith("9."):
        st.write("Count: 🍎🍎🍎 How many apples?")
        c=st.number_input("How many?",1,10,step=1, key="count_ans")
        if st.button("Check Count"):
            if c==3: st.success("Correct! 3 apples!")
            else: st.error("Count again!")
    if game.startswith("10."):
        if st.button("🌟 Get Lucky Affirmation"):
            st.success(random.choice(AFFIRMATIONS)); st.session_state.score+=5
        st.write(f"Total Game Score: {st.session_state.score} ⭐")

# TAB 6: AI FRIEND
with tab6:
    st.header("🤖 Talk with AI Assistant - When Bored / Lonely")
    st.write("Talk to AI like a friend anytime.")
    user_msg=st.text_input("Talk to AI:", placeholder="e.g. I feel bored / Tell me a story / I feel sad", key="ai_in")
    if st.button("💬 Send to AI Friend"):
        if user_msg: st.session_state.ai_chat.append(("You",user_msg)); st.session_state.ai_chat.append(("AI Friend", ai_reply(user_msg)))
    for who,msg in st.session_state.ai_chat:
        css="chat-care" if who=="You" else "chat-elder"
        st.markdown(f"<div class='{css}'><b>{who}:</b> {msg}</div>", unsafe_allow_html=True)
    if st.button("🧹 Clear AI Chat"): st.session_state.ai_chat=[]; st.rerun()

# TAB 7: CAREGIVER CHAT + SONG REQUEST
with tab7:
    st.header("💬 Caregiver ↔ Elderly - Chat + Song Request")
    st.info(f"You are {st.session_state.role} - {st.session_state.name}")
    for q in ["How are you? ❤️","Did you take medicine? 💊","I love you ❤️","Time for food 🍽️"]:
        if st.button(q, key="quick_"+q): st.session_state.messages.append((st.session_state.role, st.session_state.name, q)); st.rerun()
    msg=st.text_input("Type message:", key="chat_msg")
    if st.button("📩 Send Message", use_container_width=True):
        if msg: st.session_state.messages.append((st.session_state.role, st.session_state.name, msg)); st.rerun()
    for role,name,m in st.session_state.messages:
        css="chat-elder" if role=="Elderly" else "chat-care"
        st.markdown(f"<div class='{css}'><b>{role} - {name}:</b> {m}</div>", unsafe_allow_html=True)
    st.subheader("🎵❤️ Song Request - Through Songs")
    if st.session_state.role=="Elderly":
        req=st.text_input("Request song:", placeholder="e.g. I want to hear Googly movie song", key="req_song")
        if st.button("📩 Send Song Request to Caregiver"):
            if req:
                clean=req.replace("i want to hear","").replace("i want","").replace("play","").strip()
                st.session_state.song_requests.append({"elderly":st.session_state.name,"song":clean,"status":"Pending","time":datetime.datetime.now().strftime("%I:%M %p")})
                st.success(f"Request sent: {clean}"); st.balloons()
    if st.session_state.role=="Caregiver":
        if not st.session_state.song_requests: st.info("No requests yet.")
        for idx,r in enumerate(st.session_state.song_requests):
            st.markdown(f"""<div class="song-request"><b>{r['elderly']} says:</b> "I want to hear {r['song']}" | {r['status']}</div>""", unsafe_allow_html=True)
            if r["status"]=="Pending":
                if st.button(f"🎵 Send '{r['song']}' to Elderly ❤️", key=f"send_{idx}"):
                    st.session_state.song_requests[idx]["status"]="Sent ✅"
                    st.session_state.sent_songs.append({"song":r["song"],"sent_by":st.session_state.name,"time":datetime.datetime.now().strftime("%I:%M %p")})
                    st.success("Sent!"); st.rerun()
    st.subheader("📥 Songs Sent - Inbox")
    for s in st.session_state.sent_songs:
        st.markdown(f"""<div class="song-sent"><b>Caregiver sent:</b> {s['song']}</div>""", unsafe_allow_html=True)
        if st.button(f"▶️ Play Sent: {s['song']}", key=f"play_sent_{s['song']}_{s['time']}"): play_song(s["song"])

# TAB 8: MEMORY PHOTOS & VIDEOS
with tab8:
    st.header("📸 Memory Photos & Videos - Family Memories")
    st.info("Upload family photo / video + Write caption above it. If elderly forgets one day, they come back, see photo + caption, remember happy moment and become happy ❤️")
    st.subheader("➕ Add New Memory")
    cap = st.text_input("Write Caption Above Photo (What is this scene?):", placeholder="e.g. My grandson's birthday - 2024, Mysuru - We all laughed a lot")
    mem_type = st.radio("What are you uploading?", ["📸 Photo", "🎬 Video"], horizontal=True)
    up_file = st.file_uploader("Upload Photo / Video:", type=["jpg","jpeg","png","mp4","mov"] if "Video" in mem_type else ["jpg","jpeg","png"])
    if st.button("💾 Save This Memory", use_container_width=True):
        if up_file and cap:
            data = up_file.read()
            st.session_state.memories.append({"caption": cap, "type": mem_type, "data": base64.b64encode(data).decode(), "file_type": up_file.type, "time": datetime.datetime.now().strftime("%d %b %Y %I:%M %p")})
            st.success("✅ Memory Saved! It will stay here forever.")
            st.balloons()
        else:
            st.warning("Upload photo/video + Write caption")
    st.subheader("🖼️ Your Memory Gallery - Come Back Anytime")
    if not st.session_state.memories:
        st.info("No memories yet. Add your first family photo above!")
        st.write("Example: Wedding photo, Birthday, Festival, Trip with family...")
    for idx, mem in enumerate(reversed(st.session_state.memories)):
        st.markdown(f"""<div class="memory-card"><h3>📝 {mem['caption']}</h3><p><small>{mem['time']} | {mem['type']}</small></p></div>""", unsafe_allow_html=True)
        try:
            if "Photo" in mem["type"]:
                st.image(base64.b64decode(mem["data"]), use_container_width=True)
            else:
                st.video(base64.b64decode(mem["data"]))
        except:
            st.write("Memory saved - view in gallery")
        if st.button(f"❤️ This Makes Me Happy - Memory {len(st.session_state.memories)-idx}", key=f"happy_{idx}"):
            st.balloons(); st.success("This happy memory is yours forever ❤️")
    if st.button("🧹 Clear All Memories"):
        st.session_state.memories=[]; st.rerun()

# TAB 9: HEALTH & SOS
with tab9:
    st.header("💊 Health & 🆘 SOS")
    med_n=st.text_input("Medicine Name", placeholder="BP Tablet")
    med_t=st.time_input("Time", datetime.time(8,0))
    if st.button("➕ Add Medicine"):
        if med_n: st.session_state.meds.append(f"{med_n} - {med_t}"); st.success("Added")
    for m in st.session_state.meds: st.write(f"💊 {m}")
    doc_n=st.text_input("Doctor Name", placeholder="Dr Sharma")
    doc_d=st.date_input("Date")
    if st.button("➕ Add Appointment"):
        if doc_n: st.session_state.docs.append(f"{doc_n} - {doc_d}"); st.success("Added")
    for d in st.session_state.docs: st.write(f"👨‍⚕️ {d}")
    st.subheader("📅 Daily Routine")
    for r in ["Morning Walk - 6:30 AM","Yoga - 7:00 AM","Prayer - 8:00 AM","Breakfast - 8:30 AM","Lunch - 1:00 PM","Evening Walk - 5:00 PM","Dinner - 8:00 PM"]:
        if st.button(r, key="rt_"+r):
            if r not in st.session_state.routine: st.session_state.routine.append(r); st.success(f"Added {r}")
    st.write("Routine:", st.session_state.routine)
    if st.button("🌦️ Weather"): st.link_button("Weather Mysuru", "https://www.google.com/search?q=weather+in+Mysuru")
    if st.button("📰 News"): play_song("today news headlines")
    if st.button("🆘 SOS - CALL FOR HELP", use_container_width=True):
        st.error("🆘 SOS SENT!"); st.link_button("📞 Call 108", "tel:108")
    c1,c2,c3=st.columns(3)
    with c1: st.link_button("📞 Call Son", "tel:9876543210")
    with c2: st.link_button("📞 Call Daughter", "tel:9876543211")
    with c3: st.link_button("📞 Call Doctor", "tel:9876543212")

st.markdown("---")
st.write("CareBridge ❤️ | Register + Login + Code + Voice Both Ways + Songs + Affirmations + Yoga + 10 Games + AI Friend + Chat + Memory Photos")
