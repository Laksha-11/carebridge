import streamlit as st
import urllib.parse
import datetime
import random
import string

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
</style>
""", unsafe_allow_html=True)

# Session
for k, v in {
    "logged_in": False, "role": None, "name": "", "pair_code": "", "connected": False,
    "history": [], "fav": [], "meds": [], "docs": [], "routine": [],
    "lang": "English", "score": 0, "messages": [], "ai_chat": [],
    "secret": random.randint(1,10), "ttt": [""]*9, "ttt_turn": "X",
    "memory_cards": [], "memory_found": [], "memory_first": None,
    # NEW: Song Request System - Communication through Songs
    "song_requests": [],  # list of {elderly_name, song, status, time, sent_by}
    "sent_songs": [],     # songs caregiver sent to elderly
}.items():
    if k not in st.session_state:
        st.session_state[k] = v

def gen_code():
    return ''.join(random.choices(string.digits, k=6))

def play_song(song):
    s = song.lower()
    final = "meditation relaxing music" if "meditation" in s else "Googly Kannada movie songs" if "googly" in s else song
    if final.lower() in ["marathi","urdu","hindi","kannada","tamil","telugu"]:
        final += " songs"
    st.session_state.current = final
    if final not in st.session_state.history:
        st.session_state.history.insert(0, final)
    st.success(f"Playing: {final} 🎶")
    url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(final)
    st.link_button(f"▶️ Play {final} on YouTube", url)

def ai_reply(msg):
    m = msg.lower()
    if "sad" in m or "lonely" in m or "bored" in m or "alone" in m:
        return "I am here with you ❤️ You are not alone. Let's listen to a peaceful song or do meditation together."
    if "song" in m:
        return "Great! Tell me which song - Marathi, Urdu, Hindi, Kannada, Meditation? Say 'Play Googly song' and I will play it 🎵"
    if "health" in m or "pain" in m:
        return "Please take rest, drink water, take medicine on time. If pain is more, press SOS."
    if "hello" in m or "hi" in m or "namaste" in m:
        return "Namaste 🙏 How are you? You can talk to me anytime when bored. Song, game, meditation or story?"
    if "story" in m:
        return "Once there was a kind old man who helped everyone in his village. Everyone loved him because he always smiled. Just like you!"
    return "I am listening ❤️ Tell me more. You can say - Play a song, I feel bored, Tell me a story, Meditation, or Call my family."

GREET = {"English":"Welcome","Kannada":"Suswagata","Hindi":"Namaste","Marathi":"Namaskar","Urdu":"Assalamu Alaikum","Tamil":"Vanakkam","Telugu":"Namaskaram"}

# ================= LOGIN - CLASSICAL =================
if not st.session_state.logged_in:
    st.markdown("""
    <div class="classic-box">
      <h1>✨ CareBridge ✨</h1>
      <p style="font-size:22px; color:#6D4C41; font-family:Georgia;">Caring for Elders, Connecting Families</p>
      <p>🙏 With Love, Respect & Care 🙏</p>
      <hr style="border:1px solid #D4AF37;">
      <p>Elderly & Caregiver Connect Through Songs ❤️🎵</p>
    </div>
    """, unsafe_allow_html=True)
    st.write("")
    st.session_state.lang = st.selectbox("🌍 Choose Language:", ["English","Kannada","Hindi","Marathi","Urdu","Tamil","Telugu"])
    st.write(f"**{GREET[st.session_state.lang]}!** Please Login")
    role = st.radio("Who are you?", ["👴 Elderly Person", "🧑‍⚕️ Caregiver / Family"], horizontal=True)
    name = st.text_input("Your Name:", placeholder="e.g. Ramesh Uncle")
    phone = st.text_input("Phone Number:", placeholder="9876543210")
    if role == "👴 Elderly Person":
        st.info("Elderly gets a 6-digit CODE. Share it with Caregiver to connect.")
        if st.button("✨ Login as Elderly & Get My Code", use_container_width=True):
            if name:
                st.session_state.logged_in=True; st.session_state.role="Elderly"; st.session_state.name=name; st.session_state.pair_code=gen_code(); st.rerun()
            else: st.warning("Enter name")
    else:
        st.info("Caregiver must enter Elderly's 6-digit CODE to connect.")
        code = st.text_input("Enter Elderly's 6-Digit Code:", max_chars=6, placeholder="123456")
        if st.button("🔗 Connect & Login as Caregiver", use_container_width=True):
            if name and code:
                st.session_state.logged_in=True; st.session_state.role="Caregiver"; st.session_state.name=name; st.session_state.pair_code=code; st.session_state.connected=True; st.rerun()
            else: st.warning("Enter name + code")
    st.stop()

# ================= DASHBOARD =================
st.markdown("<h1>✨ CareBridge ✨</h1>", unsafe_allow_html=True)
st.success(f"Namaste {st.session_state.name} 🙏 | Role: {st.session_state.role} | Language: {st.session_state.lang}")
if st.session_state.role == "Elderly":
    st.markdown(f"""<div class="classic-box"><h2>🔗 Your Pairing Code</h2><h1 style="font-size:55px; letter-spacing:10px; color:#D4AF37;">{st.session_state.pair_code}</h1><p>Share this with Caregiver.</p></div>""", unsafe_allow_html=True)
    if st.button("🔄 New Code"):
        st.session_state.pair_code=gen_code(); st.rerun()
else:
    st.success(f"✅ Connected to Elderly with Code: {st.session_state.pair_code}")
if st.button("🚪 Logout"):
    st.session_state.logged_in=False; st.rerun()
st.session_state.lang = st.selectbox("🌍 Change Language:", ["English","Kannada","Hindi","Marathi","Urdu","Tamil","Telugu"], index=["English","Kannada","Hindi","Marathi","Urdu","Tamil","Telugu"].index(st.session_state.lang))

tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs(["🗣️ Voice Assistant", "🎵 Songs", "🎮 Games", "🧘 Meditation & AI Friend", "💬 Caregiver Chat", "🎵❤️ Song Request - Talk Through Songs", "💊 Health & SOS", "📅 Routine"])

# TAB 1: VOICE - 2 OPTIONS
with tab1:
    st.header("🗣️ Voice Assistant - 2 Options")
    st.info("Option 1 = VOICE (Mic) | Option 2 = TYPING")
    st.subheader("Option 1: 🎤 Voice - Speak Now")
    audio = st.audio_input("🎤 Record your voice here - Say 'I want to play Googly song'")
    if audio:
        st.success("✅ Voice received!")
        st.audio(audio)
        confirm = st.text_input("What did you say? Type it to play:", placeholder="e.g. I want to play Googly song", key="voice_confirm")
        if st.button("▶️ Play What I Said (Voice)"):
            if confirm: play_song(confirm.replace("i want to play","").replace("play","").strip())
    st.subheader("Option 2: ✍️ Typing")
    voice = st.text_input("Type command:", placeholder="e.g. Play Googly song / Play Marathi song / Call my son", key="voice2")
    if st.button("🎤 Send Command", use_container_width=True):
        if voice:
            low=voice.lower(); st.write(f"You said: {voice}")
            if "sos" in low: st.error("🆘 SOS SENT!")
            elif "call" in low: st.link_button("📞 Calling Family", "tel:9876543210")
            elif "weather" in low: st.link_button("🌦️ Weather", "https://www.google.com/search?q=weather+in+Mysuru")
            elif "news" in low: play_song("today news headlines")
            elif "time" in low: st.success(f"Time: {datetime.datetime.now().strftime('%I:%M %p')}")
            else: play_song(voice.replace("i want to play","").replace("play","").strip())

# TAB 2: SONGS
with tab2:
    st.header("🎵 Universal Songs")
    s = st.text_input("Type any song:", placeholder="Marathi, Urdu, Meditation...", key="song2")
    if st.button("▶️ Play Typed Song"):
        if s: play_song(s)
    st.subheader("🧘 Meditation & Devotional")
    for label,q in [("🧘 Meditation","meditation music"),("🙏 Devotional","devotional songs"),("🎵 Bhajan","bhajan songs")]:
        if st.button(label, key="med_"+label): play_song(q)
    st.subheader("🌍 Any Language")
    for l in ["Marathi song","Urdu song","Hindi song","Kannada song","Tamil song","Telugu song","English song","Urdu ghazal"]:
        if st.button(l, key="lang_"+l): play_song(l)
    for label in ["Sad songs","Happy songs","Googly song","Mungaru Maleye","Arijit Singh songs","Lata Mangeshkar songs"]:
        if st.button(label, key="mood_"+label): play_song(label)
    if "current" in st.session_state:
        if st.button("❤️ Add Current to Favourites"):
            if st.session_state.current not in st.session_state.fav: st.session_state.fav.append(st.session_state.current); st.success("Added!")
    st.write("Favourites:", st.session_state.fav)
    st.write("History:", st.session_state.history)

# TAB 3: GAMES - PLAYABLE
with tab3:
    st.header("🎮 Games - Really Playable, Visible Here")
    game = st.radio("Choose Game:", ["❌⭕ Tic-Tac-Toe", "🔢 Number Guessing", "🧠 Memory Match", "🎲 Lucky Dice"])
    if game.startswith("❌"):
        st.subheader("Tic-Tac-Toe - Tap a box!")
        st.write(f"Turn: {st.session_state.ttt_turn}")
        cols = st.columns(3)
        for i in range(9):
            with cols[i % 3]:
                label = st.session_state.ttt[i] if st.session_state.ttt[i] else f"Box {i+1}"
                if st.button(label, key=f"ttt_{i}"):
                    if st.session_state.ttt[i]=="":
                        st.session_state.ttt[i]=st.session_state.ttt_turn
                        st.session_state.ttt_turn="O" if st.session_state.ttt_turn=="X" else "X"
                        st.rerun()
        b=st.session_state.ttt; wins=[(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]; winner=None
        for a,c,d in wins:
            if b[a]!="" and b[a]==b[c]==b[d]: winner=b[a]
        if winner: st.balloons(); st.success(f"🎉 {winner} Wins!")
        if st.button("🔄 Restart Tic-Tac-Toe"):
            st.session_state.ttt=[""]*9; st.session_state.ttt_turn="X"; st.rerun()
    if game.startswith("🔢"):
        guess = st.number_input("Guess 1 to 10:", 1, 10, step=1, key="guess_num")
        if st.button("Check Guess"):
            if guess==st.session_state.secret: st.balloons(); st.success(f"Correct! {st.session_state.secret}"); st.session_state.score+=10; st.session_state.secret=random.randint(1,10)
            elif guess < st.session_state.secret: st.warning("Try BIGGER ⬆️")
            else: st.warning("Try SMALLER ⬇️")
        st.write(f"Score: {st.session_state.score} ⭐")
    if game.startswith("🧠"):
        if not st.session_state.memory_cards:
            cards=["🍎","🍎","🍌","🍌","🍇","🍇","⭐","⭐"]; random.shuffle(cards); st.session_state.memory_cards=cards
        cols=st.columns(4)
        for i, card in enumerate(st.session_state.memory_cards):
            with cols[i % 4]:
                show=card if i in st.session_state.memory_found or i==st.session_state.memory_first else "❓"
                if st.button(show, key=f"mem_{i}"):
                    if st.session_state.memory_first is None: st.session_state.memory_first=i
                    elif st.session_state.memory_first!=i:
                        if st.session_state.memory_cards[st.session_state.memory_first]==card: st.session_state.memory_found.extend([st.session_state.memory_first,i]); st.success("✅ Pair Found!"); st.session_state.score+=10
                        else: st.warning("Not match")
                        st.session_state.memory_first=None
                    st.rerun()
        st.write(f"Found: {len(st.session_state.memory_found)//2}/4 pairs")
        if st.button("🔄 Restart Memory"):
            st.session_state.memory_cards=[]; st.session_state.memory_found=[]; st.session_state.memory_first=None; st.rerun()
    if game.startswith("🎲"):
        if st.button("🎲 Roll Dice", use_container_width=True):
            n=random.randint(1,6); st.markdown(f"<h1 style='text-align:center; font-size:90px;'>🎲 {n}</h1>", unsafe_allow_html=True)

# TAB 4: MEDITATION + AI FRIEND
with tab4:
    st.header("🧘 Meditation, Affirmations & AI Friend")
    if st.button("▶️ Start Meditation Music"): play_song("meditation relaxing music")
    if st.button("🫁 Breathing Exercise"):
        st.success("🌬️ Breathe IN... 1..2..3..4.. Now Breathe OUT... You are calm, safe, loved.")
    affs=["I am loved, I am respected, I am important.","Today is beautiful. I am healthy and happy.","My family loves me. I am never alone.","I have lived a wonderful life. My stories matter.","I am calm, I am peaceful, I am strong."]
    if st.button("✨ Show New Affirmation"):
        st.markdown(f"<h2 style='text-align:center; color:#6A1B9A;'>\"{random.choice(affs)}\"</h2>", unsafe_allow_html=True)
    st.subheader("🤖 Talk with AI Friend - When Bored / Lonely")
    user_msg = st.text_input("Talk to AI:", placeholder="e.g. I feel bored / I feel sad / Tell me a story", key="ai_in")
    if st.button("💬 Send to AI Friend"):
        if user_msg:
            st.session_state.ai_chat.append(("You", user_msg)); st.session_state.ai_chat.append(("AI Friend", ai_reply(user_msg)))
    for who, msg in st.session_state.ai_chat:
        css="chat-care" if who=="You" else "chat-elder"
        st.markdown(f"<div class='{css}'><b>{who}:</b> {msg}</div>", unsafe_allow_html=True)
    if st.button("🧹 Clear AI Chat"): st.session_state.ai_chat=[]; st.rerun()

# TAB 5: CAREGIVER CHAT
with tab5:
    st.header("💬 Caregiver ↔ Elderly Chat")
    st.info(f"You are: {st.session_state.role} - {st.session_state.name} | Code: {st.session_state.pair_code}")
    for q in ["How are you? ❤️","Did you take medicine? 💊","I love you ❤️","Time for food 🍽️","I am feeling good 😊"]:
        if st.button(q, key="quick_"+q):
            st.session_state.messages.append((st.session_state.role, st.session_state.name, q)); st.rerun()
    msg = st.text_input("Type message:", placeholder="Type message...", key="chat_msg")
    if st.button("📩 Send Message", use_container_width=True):
        if msg: st.session_state.messages.append((st.session_state.role, st.session_state.name, msg)); st.rerun()
    for role, name, m in st.session_state.messages:
        css="chat-elder" if role=="Elderly" else "chat-care"
        st.markdown(f"<div class='{css}'><b>{role} - {name}:</b> {m}</div>", unsafe_allow_html=True)
    if st.button("🧹 Clear Chat"): st.session_state.messages=[]; st.rerun()

# TAB 6: NEW - SONG REQUEST - COMMUNICATION THROUGH SONGS ⭐⭐
with tab6:
    st.header("🎵❤️ Song Request - Talk Through Songs")
    st.info("This is the MAIN feature Ma'am said: Elderly asks for song -> Caregiver sends song -> Elderly plays it. Communication through songs!")

    # ---- ELDERLY SIDE: REQUEST SONG ----
    if st.session_state.role == "Elderly":
        st.subheader("👴 Elderly: Request a Song from Caregiver")
        st.write("Tell caregiver which song you want to hear. Caregiver will send it to you.")
        # Voice option
        audio2 = st.audio_input("🎤 Voice: Record 'I want to hear Googly song'", key="req_audio")
        if audio2:
            st.success("✅ Voice recorded! Now type same song below to send request.")
            st.audio(audio2)
        req_song = st.text_input("Type song you want:", placeholder="e.g. I want to hear Googly song / Marathi song / Meditation", key="req_song")
        if st.button("📩 Send Song Request to Caregiver", use_container_width=True):
            if req_song:
                clean = req_song.replace("i want to hear","").replace("i want","").replace("play","").strip()
                st.session_state.song_requests.append({
                    "elderly": st.session_state.name,
                    "song": clean,
                    "original": req_song,
                    "status": "Pending - Waiting for Caregiver",
                    "time": datetime.datetime.now().strftime("%I:%M %p")
                })
                st.success(f"✅ Request sent to Caregiver: '{clean}' - Caregiver will send this song soon!")
                st.balloons()
            else:
                st.warning("Type song name first")

    # ---- CAREGIVER SIDE: SEE REQUESTS & SEND ----
    if st.session_state.role == "Caregiver":
        st.subheader("🧑‍⚕️ Caregiver: Elderly Song Requests")
        st.write("Elderly is asking for songs. Send them with love ❤️")
        if not st.session_state.song_requests:
            st.info("No song requests yet. Wait for Elderly to request. Or send a song yourself below.")
        for idx, r in enumerate(st.session_state.song_requests):
            st.markdown(f"""<div class="song-request"><b>👴 {r['elderly']} says:</b> "I want to hear {r['song']}"<br><small>Original: {r['original']} | Time: {r['time']} | Status: {r['status']}</small></div>""", unsafe_allow_html=True)
            if r["status"].startswith("Pending"):
                if st.button(f"🎵 Send '{r['song']}' to Elderly ❤️", key=f"send_{idx}"):
                    st.session_state.song_requests[idx]["status"] = "Sent by Caregiver ✅"
                    st.session_state.sent_songs.append({"song": r["song"], "sent_by": st.session_state.name, "time": datetime.datetime.now().strftime("%I:%M %p")})
                    st.success(f"✅ You sent '{r['song']}' to Elderly!")
                    st.balloons()
                    st.rerun()
            else:
                st.success(f"✅ Already sent: {r['song']}")

        st.subheader("🎁 Caregiver: Send a Surprise Song (Without Request)")
        surprise = st.text_input("Send any song to Elderly:", placeholder="e.g. Sad Marathi song / Meditation / Happy song", key="surprise_song")
        if st.button("🎁 Send Surprise Song to Elderly"):
            if surprise:
                st.session_state.sent_songs.append({"song": surprise, "sent_by": st.session_state.name, "time": datetime.datetime.now().strftime("%I:%M %p")})
                st.success(f"✅ Surprise song '{surprise}' sent to Elderly!")
                st.balloons()

    # ---- BOTH SEE: SENT SONGS INBOX ----
    st.subheader("📥 Songs Sent by Caregiver - Elderly Inbox")
    if not st.session_state.sent_songs:
        st.info("No songs sent yet. Elderly request a song, Caregiver will send it here.")
    for s in st.session_state.sent_songs:
        st.markdown(f"""<div class="song-sent"><b>🎵 Caregiver {s['sent_by']} sent you:</b> {s['song']}<br><small>Time: {s['time']}</small></div>""", unsafe_allow_html=True)
        if st.button(f"▶️ Play Sent Song: {s['song']}", key=f"play_sent_{s['song']}_{s['time']}"):
            play_song(s["song"])

    if st.button("🧹 Clear Song Requests"):
        st.session_state.song_requests=[]; st.session_state.sent_songs=[]; st.rerun()

# TAB 7: HEALTH & SOS
with tab7:
    st.header("💊 Health & 🆘 SOS")
    med_n = st.text_input("Medicine Name", placeholder="BP Tablet")
    med_t = st.time_input("Time", datetime.time(8,0))
    if st.button("➕ Add Medicine"):
        if med_n: st.session_state.meds.append(f"{med_n} - {med_t}"); st.success("Added")
    for m in st.session_state.meds: st.write(f"💊 {m}")
    doc_n = st.text_input("Doctor Name", placeholder="Dr Sharma")
    doc_d = st.date_input("Date")
    doc_note = st.text_input("Note", placeholder="Heart checkup")
    if st.button("➕ Add Appointment"):
        if doc_n: st.session_state.docs.append(f"{doc_n} - {doc_d} - {doc_note}"); st.success("Added")
    for d in st.session_state.docs: st.write(f"👨‍⚕️ {d}")
    if st.button("🆘 SOS - CALL FOR HELP", use_container_width=True):
        st.error("🆘 SOS SENT!"); st.link_button("📞 Call 108", "tel:108")
    c1,c2,c3 = st.columns(3)
    with c1: st.link_button("📞 Call Son", "tel:9876543210")
    with c2: st.link_button("📞 Call Daughter", "tel:9876543211")
    with c3: st.link_button("📞 Call Doctor", "tel:9876543212")

# TAB 8: ROUTINE
with tab8:
    st.header("📅 Routine, Weather, News")
    for r in ["Morning Walk - 6:30 AM","Yoga - 7:00 AM","Prayer - 8:00 AM","Breakfast - 8:30 AM","Lunch - 1:00 PM","Evening Walk - 5:00 PM","Bhajan - 6:00 PM","Dinner - 8:00 PM","Sleep - 10:00 PM"]:
        if st.button(r, key="rt_"+r):
            if r not in st.session_state.routine: st.session_state.routine.append(r); st.success(f"Added {r}")
    st.write("Routine:", st.session_state.routine)
    if st.button("🌦️ Weather"): st.link_button("Weather Mysuru", "https://www.google.com/search?q=weather+in+Mysuru")
    if st.button("📰 News"): play_song("today news headlines")

st.markdown("---")
st.write("CareBridge ❤️ | Login + Code + Voice (Mic + Typing) + Songs + Games + Meditation + AI Friend + Chat + Song Request Through Songs")
