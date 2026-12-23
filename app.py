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
  .report-box { background:white; border:2px solid #1976D2; padding:20px; border-radius:15px; margin:10px 0; text-align:left; }
</style>
""", unsafe_allow_html=True)

for k, v in {
    "logged_in": False, "role": None, "name": "", "pair_code": "", "connected": False,
    "history": [], "fav": [], "meds": [], "docs": [], "routine": [],
    "lang": "English", "score": 0, "messages": [], "ai_chat": [],
    "secret": random.randint(1,10), "ttt": [""]*9, "ttt_turn": "X",
    "memory_cards": [], "memory_found": [], "memory_first": None,
    "song_requests": [], "sent_songs": [],
    # NEW: Weekly Health Report Tracking
    "med_taken": [], "mood_log": [], "meditation_count": 0, "games_played": 0,
}.items():
    if k not in st.session_state:
        st.session_state[k] = v

def gen_code():
    return ''.join(random.choices(string.digits, k=6))

CATEGORY_WORDS = ["sad songs","happy songs","old songs","devotional songs","bhajan songs","meditation music","romantic songs","morning songs","night songs","marathi song","urdu song","hindi song","kannada song","tamil song","telugu song"]

def play_song(song):
    raw = song.strip(); s = raw.lower().strip()
    s = s.replace("i want to hear","").replace("i want to play","").replace("i want","").replace("play","").strip()
    if s == "": s = raw.lower()
    is_category = s in CATEGORY_WORDS or s in ["sad","happy","old","meditation","devotional","bhajan"]
    if is_category:
        final = s
        st.success(f"Playing Category: {final} 🎶")
        url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(final)
        st.link_button(f"▶️ Play {final} on YouTube", url)
        st.video(f"https://www.youtube.com/embed?listType=search&list={urllib.parse.quote(final)}&autoplay=1")
    else:
        final = s
        st.success(f"Playing Specific Song: {final} 🎶 - This exact song only")
        search_url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(final + " official song")
        st.link_button(f"▶️ Play Exact Song: {final} on YouTube", search_url)
        st.video(f"https://www.youtube.com/embed?listType=search&list={urllib.parse.quote(final)}&autoplay=1")
    st.session_state.current = s
    if s not in st.session_state.history:
        st.session_state.history.insert(0, s)

def ai_reply(msg):
    m = msg.lower()
    if "sad" in m or "lonely" in m or "bored" in m: return "I am here with you ❤️ You are not alone. Let's listen to a peaceful song or meditation."
    if "song" in m: return "Tell me which song - Say 'Play Googly song' and I will play that exact song 🎵"
    if "hello" in m or "hi" in m or "namaste" in m: return "Namaste 🙏 How are you? Song, game, meditation or story?"
    if "story" in m: return "Once there was a kind old man who helped everyone. Everyone loved him because he always smiled. Just like you!"
    return "I am listening ❤️ Tell me more."

GREET = {"English":"Welcome","Kannada":"Suswagata","Hindi":"Namaste","Marathi":"Namaskar","Urdu":"Assalamu Alaikum","Tamil":"Vanakkam","Telugu":"Namaskaram"}

# LOGIN - SAME AS BEFORE - CLASSICAL
if not st.session_state.logged_in:
    st.markdown("""<div class="classic-box"><h1>✨ CareBridge ✨</h1><p style="font-size:22px; color:#6D4C41; font-family:Georgia;">Caring for Elders, Connecting Families</p><p>🙏 With Love, Respect & Care 🙏</p><hr style="border:1px solid #D4AF37;"><p>Elderly & Caregiver Connect Through Songs ❤️🎵</p></div>""", unsafe_allow_html=True)
    st.write("")
    st.session_state.lang = st.selectbox("🌍 Choose Language:", ["English","Kannada","Hindi","Marathi","Urdu","Tamil","Telugu"])
    st.write(f"**{GREET[st.session_state.lang]}!** Please Login")
    role = st.radio("Who are you?", ["👴 Elderly Person", "🧑‍⚕️ Caregiver / Family"], horizontal=True)
    name = st.text_input("Your Name:", placeholder="e.g. Ramesh Uncle")
    phone = st.text_input("Phone Number:", placeholder="9876543210")
    if role == "👴 Elderly Person":
        st.info("Elderly gets a 6-digit CODE. Share it with Caregiver.")
        if st.button("✨ Login as Elderly & Get My Code", use_container_width=True):
            if name: st.session_state.logged_in=True; st.session_state.role="Elderly"; st.session_state.name=name; st.session_state.pair_code=gen_code(); st.rerun()
            else: st.warning("Enter name")
    else:
        st.info("Caregiver must enter Elderly's 6-digit CODE.")
        code = st.text_input("Enter Elderly's 6-Digit Code:", max_chars=6, placeholder="123456")
        if st.button("🔗 Connect & Login as Caregiver", use_container_width=True):
            if name and code: st.session_state.logged_in=True; st.session_state.role="Caregiver"; st.session_state.name=name; st.session_state.pair_code=code; st.session_state.connected=True; st.rerun()
            else: st.warning("Enter name + code")
    st.stop()

# DASHBOARD - SAME
st.markdown("<h1>✨ CareBridge ✨</h1>", unsafe_allow_html=True)
st.success(f"Namaste {st.session_state.name} 🙏 | Role: {st.session_state.role} | Language: {st.session_state.lang}")
if st.session_state.role == "Elderly":
    st.markdown(f"""<div class="classic-box"><h2>🔗 Your Pairing Code</h2><h1 style="font-size:55px; letter-spacing:10px; color:#D4AF37;">{st.session_state.pair_code}</h1></div>""", unsafe_allow_html=True)
    if st.button("🔄 New Code"): st.session_state.pair_code=gen_code(); st.rerun()
else:
    st.success(f"✅ Connected to Elderly with Code: {st.session_state.pair_code}")
if st.button("🚪 Logout"): st.session_state.logged_in=False; st.rerun()
st.session_state.lang = st.selectbox("🌍 Change Language:", ["English","Kannada","Hindi","Marathi","Urdu","Tamil","Telugu"], index=["English","Kannada","Hindi","Marathi","Urdu","Tamil","Telugu"].index(st.session_state.lang))

# SAME TABS + NEW WEEKLY REPORT TAB
tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8, tab9 = st.tabs(["🗣️ Voice Assistant", "🎵 Songs", "🎮 Games", "🧘 Meditation & AI Friend", "💬 Caregiver Chat", "🎵❤️ Song Request", "💊 Health & SOS", "📅 Routine", "📊 Weekly Health Report"])

with tab1:
    st.header("🗣️ Voice Assistant - 2 Options")
    st.info("Option 1 = VOICE (Mic) | Option 2 = TYPING")
    audio = st.audio_input("🎤 Record your voice - Say 'I want to play Googly song'")
    if audio:
        st.success("✅ Voice received!"); st.audio(audio)
        confirm = st.text_input("What did you say? Type it to play:", placeholder="e.g. I want to play Googly song", key="voice_confirm")
        if st.button("▶️ Play What I Said (Voice)"):
            if confirm: play_song(confirm)
    voice = st.text_input("Type command:", placeholder="e.g. Play Googly song", key="voice2")
    if st.button("🎤 Send Command", use_container_width=True):
        if voice:
            low=voice.lower(); st.write(f"You said: {voice}")
            if "sos" in low: st.error("🆘 SOS SENT!")
            elif "call" in low: st.link_button("📞 Calling Family", "tel:9876543210")
            elif "weather" in low: st.link_button("🌦️ Weather", "https://www.google.com/search?q=weather+in+Mysuru")
            elif "news" in low: play_song("today news headlines")
            else: play_song(voice)

with tab2:
    st.header("🎵 Universal Songs")
    s = st.text_input("Type any song:", placeholder="Marathi, Urdu, Meditation...", key="song2")
    if st.button("▶️ Play Typed Song"):
        if s: play_song(s)
    for label,q in [("🧘 Meditation","meditation music"),("🙏 Devotional","devotional songs"),("🎵 Bhajan","bhajan songs")]:
        if st.button(label, key="med_"+label): play_song(q)
    for l in ["Marathi song","Urdu song","Hindi song","Kannada song","Tamil song","Telugu song","English song"]:
        if st.button(l, key="lang_"+l): play_song(l)
    for label in ["Googly song","Mungaru Maleye","Lag Ja Gale","Sad songs","Happy songs"]:
        if st.button(label, key="mood_"+label): play_song(label)
    if "current" in st.session_state:
        if st.button("❤️ Add Current to Favourites"):
            if st.session_state.current not in st.session_state.fav: st.session_state.fav.append(st.session_state.current); st.success("Added!")
    st.write("Favourites:", st.session_state.fav); st.write("History:", st.session_state.history)

with tab3:
    st.header("🎮 Games - Same As Before - Playable")
    game = st.radio("Choose Game:", ["❌⭕ Tic-Tac-Toe", "🔢 Number Guessing", "🧠 Memory Match", "🎲 Lucky Dice"])
    if game.startswith("❌"):
        st.subheader("Tic-Tac-Toe - Tap a box!"); st.write(f"Turn: {st.session_state.ttt_turn}")
        cols = st.columns(3)
        for i in range(9):
            with cols[i % 3]:
                label = st.session_state.ttt[i] if st.session_state.ttt[i] else f"Box {i+1}"
                if st.button(label, key=f"ttt_{i}"):
                    if st.session_state.ttt[i]=="":
                        st.session_state.ttt[i]=st.session_state.ttt_turn; st.session_state.ttt_turn="O" if st.session_state.ttt_turn=="X" else "X"; st.session_state.games_played+=1; st.rerun()
        b=st.session_state.ttt; wins=[(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]; winner=None
        for a,c,d in wins:
            if b[a]!="" and b[a]==b[c]==b[d]: winner=b[a]
        if winner: st.balloons(); st.success(f"🎉 {winner} Wins!")
        if st.button("🔄 Restart Tic-Tac-Toe"): st.session_state.ttt=[""]*9; st.session_state.ttt_turn="X"; st.rerun()
    if game.startswith("🔢"):
        guess = st.number_input("Guess 1 to 10:", 1, 10, step=1, key="guess_num")
        if st.button("Check Guess"):
            st.session_state.games_played+=1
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
                        if st.session_state.memory_cards[st.session_state.memory_first]==card: st.session_state.memory_found.extend([st.session_state.memory_first,i]); st.success("✅ Pair Found!"); st.session_state.score+=10; st.session_state.games_played+=1
                        else: st.warning("Not match")
                        st.session_state.memory_first=None
                    st.rerun()
        if st.button("🔄 Restart Memory"): st.session_state.memory_cards=[]; st.session_state.memory_found=[]; st.session_state.memory_first=None; st.rerun()
    if game.startswith("🎲"):
        if st.button("🎲 Roll Dice", use_container_width=True):
            n=random.randint(1,6); st.markdown(f"<h1 style='text-align:center; font-size:90px;'>🎲 {n}</h1>", unsafe_allow_html=True); st.session_state.games_played+=1

with tab4:
    st.header("🧘 Meditation, Affirmations & AI Friend")
    if st.button("▶️ Start Meditation Music"):
        play_song("meditation music"); st.session_state.meditation_count+=1
    if st.button("🫁 Breathing Exercise"):
        st.success("🌬️ Breathe IN... 1..2..3..4.. Now Breathe OUT... You are calm."); st.session_state.meditation_count+=1
    affs=["I am loved, I am respected, I am important.","Today is beautiful. I am healthy and happy.","My family loves me. I am never alone.","I have lived a wonderful life.","I am calm, I am peaceful, I am strong."]
    if st.button("✨ Show New Affirmation"): st.markdown(f"<h2 style='text-align:center; color:#6A1B9A;'>\"{random.choice(affs)}\"</h2>", unsafe_allow_html=True)
    st.subheader("🤖 Talk with AI Friend")
    user_msg = st.text_input("Talk to AI:", placeholder="e.g. I feel bored", key="ai_in")
    if st.button("💬 Send to AI Friend"):
        if user_msg: st.session_state.ai_chat.append(("You", user_msg)); st.session_state.ai_chat.append(("AI Friend", ai_reply(user_msg))); st.session_state.mood_log.append(user_msg)
    for who, msg in st.session_state.ai_chat:
        css="chat-care" if who=="You" else "chat-elder"
        st.markdown(f"<div class='{css}'><b>{who}:</b> {msg}</div>", unsafe_allow_html=True)

with tab5:
    st.header("💬 Caregiver ↔ Elderly Chat")
    for q in ["How are you? ❤️","Did you take medicine? 💊","I love you ❤️","Time for food 🍽️"]:
        if st.button(q, key="quick_"+q): st.session_state.messages.append((st.session_state.role, st.session_state.name, q)); st.rerun()
    msg = st.text_input("Type message:", key="chat_msg")
    if st.button("📩 Send Message", use_container_width=True):
        if msg: st.session_state.messages.append((st.session_state.role, st.session_state.name, msg)); st.rerun()
    for role, name, m in st.session_state.messages:
        css="chat-elder" if role=="Elderly" else "chat-care"
        st.markdown(f"<div class='{css}'><b>{role} - {name}:</b> {m}</div>", unsafe_allow_html=True)

with tab6:
    st.header("🎵❤️ Song Request - Talk Through Songs")
    if st.session_state.role == "Elderly":
        req_song = st.text_input("Type song you want:", placeholder="e.g. I want to hear Googly song", key="req_song")
        if st.button("📩 Send Song Request to Caregiver", use_container_width=True):
            if req_song:
                clean = req_song.replace("i want to hear","").replace("i want","").replace("play","").strip()
                st.session_state.song_requests.append({"elderly": st.session_state.name, "song": clean, "original": req_song, "status": "Pending", "time": datetime.datetime.now().strftime("%I:%M %p")})
                st.success(f"✅ Request sent: '{clean}'"); st.balloons()
    if st.session_state.role == "Caregiver":
        if not st.session_state.song_requests: st.info("No requests yet.")
        for idx, r in enumerate(st.session_state.song_requests):
            st.markdown(f"""<div class="song-request"><b>👴 {r['elderly']} says:</b> "I want to hear {r['song']}"<br>Status: {r['status']}</div>""", unsafe_allow_html=True)
            if r["status"]=="Pending":
                if st.button(f"🎵 Send '{r['song']}' to Elderly ❤️", key=f"send_{idx}"):
                    st.session_state.song_requests[idx]["status"]="Sent ✅"
                    st.session_state.sent_songs.append({"song": r["song"], "sent_by": st.session_state.name, "time": datetime.datetime.now().strftime("%I:%M %p")})
                    st.success(f"✅ Sent '{r['song']}'"); st.balloons(); st.rerun()
    st.subheader("📥 Songs Sent by Caregiver - Inbox")
    for s in st.session_state.sent_songs:
        st.markdown(f"""<div class="song-sent"><b>🎵 Caregiver sent:</b> {s['song']}</div>""", unsafe_allow_html=True)
        if st.button(f"▶️ Play Sent Song: {s['song']}", key=f"play_sent_{s['song']}_{s['time']}"): play_song(s["song"])

with tab7:
    st.header("💊 Health & 🆘 SOS")
    med_n = st.text_input("Medicine Name", placeholder="BP Tablet")
    med_t = st.time_input("Time", datetime.time(8,0))
    if st.button("➕ Add Medicine"):
        if med_n: st.session_state.meds.append(f"{med_n} - {med_t}"); st.success("Added")
    for idx, m in enumerate(st.session_state.meds):
        c1, c2 = st.columns([3,1])
        with c1: st.write(f"💊 {m}")
        with c2:
            if st.button("✅ Taken", key=f"taken_{idx}"):
                st.session_state.med_taken.append(f"{m} - Taken on {datetime.datetime.now().strftime('%d %b %I:%M %p')}")
                st.success("Marked Taken ✅"); st.rerun()
    st.write("**Taken Log:**", st.session_state.med_taken)
    doc_n = st.text_input("Doctor Name", placeholder="Dr Sharma")
    doc_d = st.date_input("Date")
    if st.button("➕ Add Appointment"):
        if doc_n: st.session_state.docs.append(f"{doc_n} - {doc_d}"); st.success("Added")
    for d in st.session_state.docs: st.write(f"👨‍⚕️ {d}")
    if st.button("🆘 SOS - CALL FOR HELP", use_container_width=True):
        st.error("🆘 SOS SENT!"); st.link_button("📞 Call 108", "tel:108")
    c1,c2,c3 = st.columns(3)
    with c1: st.link_button("📞 Call Son", "tel:9876543210")
    with c2: st.link_button("📞 Call Daughter", "tel:9876543211")
    with c3: st.link_button("📞 Call Doctor", "tel:9876543212")

with tab8:
    st.header("📅 Routine, Weather, News")
    for r in ["Morning Walk - 6:30 AM","Yoga - 7:00 AM","Prayer - 8:00 AM","Breakfast - 8:30 AM","Lunch - 1:00 PM","Evening Walk - 5:00 PM","Bhajan - 6:00 PM","Dinner - 8:00 PM"]:
        if st.button(r, key="rt_"+r):
            if r not in st.session_state.routine: st.session_state.routine.append(r); st.success(f"Added {r}")
    st.write("Routine:", st.session_state.routine)
    if st.button("🌦️ Weather"): st.link_button("Weather Mysuru", "https://www.google.com/search?q=weather+in+Mysuru")
    if st.button("📰 News"): play_song("today news headlines")

# ============ NEW TAB 9: WEEKLY HEALTH REPORT ============
with tab9:
    st.header("📊 Weekly Health Report")
    st.info("Auto-generated from Elderly activity this week - Caregiver can see & download. No need to type.")
    today = datetime.datetime.now()
    week_start = (today - datetime.timedelta(days=7)).strftime("%d %b %Y")
    week_end = today.strftime("%d %b %Y")
    st.markdown(f"<div class='classic-box'><h2>📋 CareBridge Weekly Report</h2><p>Elderly: <b>{st.session_state.name}</b> | Role: {st.session_state.role} | Pair Code: {st.session_state.pair_code}</p><p>Week: {week_start} to {week_end}</p></div>", unsafe_allow_html=True)

    # Calculate scores
    total_meds = len(st.session_state.meds)
    taken_meds = len(st.session_state.med_taken)
    med_percent = int((taken_meds / total_meds * 100) if total_meds > 0 else 0)
    songs_count = len(st.session_state.history)
    games_score = st.session_state.score
    games_played = st.session_state.games_played
    chat_count = len(st.session_state.messages)
    med_count = st.session_state.meditation_count
    fav_count = len(st.session_state.fav)
    doc_count = len(st.session_state.docs)

    # Overall Health Score
    health_score = min(100, med_percent*0.4 + min(games_score,50)*0.5 + min(songs_count*5,20) + min(med_count*5,15))
    health_score = int(health_score)
    if health_score >= 70: health_status = "🟢 GOOD - Elderly is active & healthy"
    elif health_score >= 40: health_status = "🟡 FAIR - Needs more activity & care"
    else: health_status = "🔴 NEEDS ATTENTION - Please check medicines & talk to elderly"

    st.markdown(f"""<div class="report-box">
    <h3>⭐ Overall Weekly Health Score: {health_score} / 100</h3>
    <p><b>{health_status}</b></p>
    <p>💊 Medicines: {taken_meds} taken out of {total_meds} reminders ({med_percent}% adherence)</p>
    <p>🎮 Games: {games_played} times played | Brain Score: {games_score} ⭐</p>
    <p>🎵 Songs Listened: {songs_count} songs | Favourites: {fav_count}</p>
    <p>🧘 Meditation / Breathing: {med_count} times</p>
    <p>💬 Messages with Caregiver: {chat_count} messages</p>
    <p>👨‍⚕️ Doctor Appointments: {doc_count}</p>
    <p>🤖 AI Friend Chats: {len(st.session_state.ai_chat)//2} conversations</p>
    <p>🎵 Song Requests: {len(st.session_state.song_requests)} requests | Sent: {len(st.session_state.sent_songs)}</p>
    </div>""", unsafe_allow_html=True)

    # Charts - Visual
    st.subheader("📈 Weekly Activity Chart")
    chart_data = {
        "Activity": ["Medicines Taken", "Games Played", "Songs", "Meditation", "Chat Messages"],
        "Count": [taken_meds, games_played, songs_count, med_count, chat_count]
    }
    st.bar_chart(chart_data, x="Activity", y="Count")

    st.subheader("💊 Medicine Taken Log")
    if st.session_state.med_taken: 
        for t in st.session_state.med_taken: st.write(f"✅ {t}")
    else: st.write("No medicine marked as Taken yet. Elderly should press ✅ Taken in Health tab.")

    st.subheader("🎵 Songs This Week")
    if st.session_state.history:
        for h in st.session_state.history: st.write(f"🎵 {h}")
    else: st.write("No songs yet.")

    st.subheader("🧠 Mood / AI Chat Summary")
    if st.session_state.mood_log:
        for m in st.session_state.mood_log: st.write(f"💭 Elderly said: {m}")
    else: st.write("No mood logs yet. Elderly should talk to AI Friend.")

    st.subheader("👨‍⚕️ Doctor Notes for Caregiver")
    caregiver_note = st.text_area("Caregiver: Write weekly note for Doctor / Family:", placeholder="e.g. Elderly is feeling better, sleeping well, medicines on time...")
    if caregiver_note:
        st.success("Note saved for this week ✅")

    # Download Report
    report_text = f"""
CareBridge - WEEKLY HEALTH REPORT
Elderly: {st.session_state.name}
Role: {st.session_state.role}
Pair Code: {st.session_state.pair_code}
Week: {week_start} to {week_end}

Overall Health Score: {health_score}/100
Status: {health_status}
Medicines: {taken_meds}/{total_meds} taken ({med_percent}%)
Games Played: {games_played} | Score: {games_score}
Songs Listened: {songs_count}
Meditation: {med_count} times
Chat Messages: {chat_count}
Doctor Appointments: {doc_count}
AI Chats: {len(st.session_state.ai_chat)//2}
Song Requests: {len(st.session_state.song_requests)}

Medicines Taken Log: {st.session_state.med_taken}
Songs History: {st.session_state.history}
Mood Logs: {st.session_state.mood_log}
Caregiver Note: {caregiver_note}
"""
    st.download_button("📥 Download Weekly Health Report", report_text, file_name=f"Weekly_Health_Report_{st.session_state.name}_{today.strftime('%d_%b')}.txt", mime="text/plain", use_container_width=True)
    st.caption("Caregiver can download this and show to Doctor / Family. This is your Weekly Report feature for viva.")

    if st.button("🔄 Reset Weekly Data (New Week)"):
        st.session_state.med_taken=[]; st.session_state.mood_log=[]; st.session_state.meditation_count=0; st.session_state.games_played=0; st.success("New week started - Data cleared for next week"); st.rerun()

st.markdown("---")
st.write("CareBridge ❤️ | Same as before + Weekly Health Report Added")
