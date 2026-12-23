import streamlit as st
import urllib.parse
import datetime
import random
import string
import streamlit.components.v1 as components

st.set_page_config(page_title="CareBridge", layout="wide", page_icon="❤️")

# URL Auto Navigation
_q = st.query_params
if "page" in _q:
    _m = {"Home":"Home","Songs":"Songs & Videos","Yoga":"Yoga & Information","Games":"Games","AI":"AI Chat","Memory":"Memory","Health":"Health + SOS","Report":"Weekly Report"}
    if _q["page"] in _m: st.session_state["page"] = _m[_q["page"]]
if "song" in _q: st.session_state["pending_song"] = _q["song"]

st.markdown("""
<style>
  header, footer { visibility: hidden; }
  .block-container { max-width: 1100px !important; margin: auto !important; padding: 18px 24px 40px 24px !important; }
  .stApp { background: #F5F7FA !important; }
  h1 { font-size: 30px !important; color: #0F2A44 !important; font-weight: 700 !important; }
  h2 { font-size: 24px !important; color: #0F2A44 !important; }
  p, div, label, span { font-size: 17px !important; line-height: 1.6 !important; color: #334155 !important; }
  .stButton > button { font-size: 17px !important; font-weight: 600 !important; padding: 13px 18px !important; border-radius: 10px !important; background: #0F2A44 !important; color: white !important; width: 100%; border: none !important; }
  input, textarea, select { font-size: 17px !important; padding: 12px !important; border-radius: 10px !important; border: 1px solid #CBD5E1 !important; background: white !important; }
  .card { background: white; border: 1px solid #E2E8F0; border-radius: 16px; padding: 22px; margin: 14px 0; }
  .card-soft { background: #EFF6FF; border: 1px solid #DBEAFE; border-radius: 16px; padding: 22px; margin: 14px 0; }
  .card-green { background: #F0FDF4; border: 1px solid #DCFCE7; border-radius: 16px; padding: 22px; margin: 14px 0; }
  .card-blue { background: #E3F2FD; border: 1px solid #BBDEFB; border-radius: 16px; padding: 22px; margin: 14px 0; }
  [data-testid="stSidebar"] { background: #0F2A44 !important; }
  [data-testid="stSidebar"] p, [data-testid="stSidebar"] div, [data-testid="stSidebar"] label, [data-testid="stSidebar"] span { color: white !important; }
  .chat-elder { background:#EFF6FF; padding:14px; border-radius:12px; margin:8px 0; }
  .chat-care { background:#F0FDF4; padding:14px; border-radius:12px; margin:8px 0; }
</style>
""", unsafe_allow_html=True)

for k, v in {
    "users": {}, "logged_in": False, "role": None, "name": "", "pair_code": "", "connected_codes": [],
    "page": "Home", "history": [], "fav": [], "meds": [], "docs": [],
    "score": 0, "messages": [], "ai_chat": [], "secret": random.randint(1,10),
    "ttt": [""]*9, "ttt_turn": "X", "memory_cards": [], "memory_found": [], "memory_first": None,
    "memories": [], "med_taken": [], "meditation_count": 0, "games_played": 0, "games_log": [], "health_logs": [], "last_said": "", "pending_song": "", "last_video_link": "",
}.items():
    if k not in st.session_state: st.session_state[k]=v

if "page" in _q:
    _m2 = {"Home":"Home","Songs":"Songs & Videos","Yoga":"Yoga & Information","Games":"Games","AI":"AI Chat","Memory":"Memory","Health":"Health + SOS","Report":"Weekly Report"}
    if _q["page"] in _m2: st.session_state.page = _m2[_q["page"]]

def gen_code(): return ''.join(random.choices(string.digits, k=6))
def speak_aloud(text):
    safe=text.replace('"',"'").replace("\n"," ")
    components.html(f"""<script>try{{var u=new SpeechSynthesisUtterance("{safe}");u.lang="en-IN";u.rate=0.85;window.speechSynthesis.speak(u);}}catch(e){{}}</script>""", height=0)
    st.session_state.last_said=text

# ===== UNIVERSAL PLAY - FOR ALL - Song / Video / Devotional / Meditation / Exercise =====
# If person says "Play this song" / "Play devotional song" / "Play meditation video" / "Play exercise video"
# It will PLAY + SEND VIDEO LINK - For ALL
def play_anything(user_said):
    s=user_said.strip().lower().replace("go to","").replace("i want to hear","").replace("i want to play","").replace("i want","").replace("play","").replace("send","").replace("please","").strip()
    if s=="": s=user_said.strip().lower()
    # Build YouTube Search Link - This is the Video Link to Send
    video_link = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(s)
    st.session_state.last_video_link = video_link
    st.success(f"Now Playing: {s} 🎶")
    speak_aloud(f"Playing {s} for you.")
    # 1. PLAY - Video Player Inside App
    st.video(f"https://www.youtube.com/embed?listType=search&list={urllib.parse.quote(s)}&autoplay=1")
    # 2. SEND VIDEO LINK - Copy / Share Link
    st.markdown(f"<div class='card-green'><b>🔗 Video Link - Send to Anyone:</b><br>{video_link}<br><small>Copy this link and send to Family / Caregiver on WhatsApp</small></div>", unsafe_allow_html=True)
    st.link_button(f"▶ Open {s} on YouTube", video_link)
    st.code(video_link, language="text")
    if st.button(f"📩 Send This Video Link to Caregiver / Family"):
        st.session_state.messages.append(("Elderly", st.session_state.name, f"🎵 I am listening to: {s} - Video Link: {video_link}"))
        st.success("✅ Video Link Sent to Caregiver / Family Chat!")
        speak_aloud("Video link sent to caregiver.")
    st.session_state.current=s
    if s not in st.session_state.history: st.session_state.history.insert(0,s)

def ai_reply(msg):
    m=msg.lower()
    if "sad" in m or "lonely" in m or "bored" in m: return "I am here with you. You are not alone. You are loved."
    if "hello" in m or "hi" in m or "namaste" in m: return "Namaste. How are you? I am your friend."
    if "story" in m: return "Once there was a kind old man who helped everyone. Everyone loved him because he always smiled. Just like you!"
    return "I am listening. Tell me more."

def log_game(g, s):
    st.session_state.games_played+=1; st.session_state.score+=s
    st.session_state.games_log.append({"game": g, "score_added": s, "total_score": st.session_state.score, "time": datetime.datetime.now().strftime("%d %b %Y %I:%M %p"), "by": st.session_state.name})

AFFS=["I am loved, I am respected, I am important.","Today is beautiful. I am healthy and happy.","My family loves me. I am never alone.","I have lived a wonderful life.","I am calm, I am peaceful, I am strong."]

# ===== VOICE - EQUAL EVERY PAGE - UNIVERSAL PLAY FOR ALL =====
def voice_equal(page_name, key):
    st.markdown("<div class='card-soft'><b>🎤 Voice Assistant - Same on Every Page</b><br>Say: 'Play this song' / 'Play devotional song' / 'Play meditation video' / 'Play exercise video' / 'Go to Games' - I will play + send link + open dashboard.</div>", unsafe_allow_html=True)
    components.html(f"""
    <div style="background:#0F2A44; padding:20px; border-radius:14px; text-align:center;">
      <p style="color:white; font-size:18px;">Voice - For {page_name}</p>
      <button onclick="listen_{key}()" style="font-size:19px; padding:14px 26px; border-radius:40px; border:none; background:white; color:#0F2A44; font-weight:700; cursor:pointer; width:85%;">🎤 Press & Speak Now</button>
      <p id="st_{key}" style="color:#E2E8F0; font-size:16px; margin-top:10px;">Waiting... Say "Play this song" / "Play devotional song" / "Play meditation video"</p>
      <p id="heard_{key}" style="color:#BFDBFE; font-size:15px;"></p>
      <div id="pl_{key}"></div>
    </div>
    <script>
    function speakBack(t){{ try{{ var u=new SpeechSynthesisUtterance(t); u.lang="en-IN"; u.rate=0.85; window.speechSynthesis.speak(u); }}catch(e){{}} }}
    function goTo(p, song){{ var b=window.location.pathname; if(song){{ window.location.href=b+"?page="+p+"&song="+encodeURIComponent(song); }} else {{ window.location.href=b+"?page="+p; }} }}
    function listen_{key}(){{
      var Speech=window.SpeechRecognition||window.webkitSpeechRecognition;
      if(!Speech){{ document.getElementById("st_{key}").innerText="Please use Google Chrome"; return; }}
      var rec=new Speech(); rec.lang="en-IN";
      document.getElementById("st_{key}").innerText="Listening... Speak now...";
      speakBack("I am listening. Please speak now.");
      rec.onresult=function(e){{
        var said=e.results[0][0].transcript; var low=said.toLowerCase();
        document.getElementById("heard_{key}").innerText="You said: "+said;
        // UNIVERSAL PLAY - FOR ALL: song / devotional / meditation / exercise / any video
        if(low.includes("sos")||low.includes("danger")||low.includes("help")){{ document.getElementById("st_{key}").innerText="SOS sent!"; speakBack("SOS sent to caregiver."); }}
        else if(low.includes("go to game")||low.includes("games dashboard")){{ document.getElementById("st_{key}").innerText="Opening Games Dashboard..."; speakBack("Opening Games Dashboard."); setTimeout(function(){{ goTo("Games"); }}, 1000); }}
        else if(low.includes("go to yoga")){{ document.getElementById("st_{key}").innerText="Opening Yoga..."; speakBack("Opening Yoga."); setTimeout(function(){{ goTo("Yoga"); }}, 1000); }}
        else if(low.includes("go to chat")||low.includes("go to ai")){{ document.getElementById("st_{key}").innerText="Opening AI Chat..."; speakBack("Opening AI Chat."); setTimeout(function(){{ goTo("AI"); }}, 1000); }}
        else if(low.includes("go to memory")){{ document.getElementById("st_{key}").innerText="Opening Memory..."; speakBack("Opening Memory."); setTimeout(function(){{ goTo("Memory"); }}, 1000); }}
        else if(low.includes("go to health")){{ document.getElementById("st_{key}").innerText="Opening Health..."; speakBack("Opening Health."); setTimeout(function(){{ goTo("Health"); }}, 1000); }}
        else if(low.includes("go to report")){{ document.getElementById("st_{key}").innerText="Opening Report..."; speakBack("Opening Report."); setTimeout(function(){{ goTo("Report"); }}, 1000); }}
        else if(low.includes("go to home")||low.includes("go to warm")){{ document.getElementById("st_{key}").innerText="Opening Home..."; speakBack("Opening Home."); setTimeout(function(){{ goTo("Home"); }}, 1000); }}
        // PLAY FOR ALL - This covers: Play this song, Play devotional song, Play meditation video, Play exercise video, Play any song/video
        else if(low.includes("play")||low.includes("song")||low.includes("video")||low.includes("music")||low.includes("devotional")||low.includes("bhajan")||low.includes("meditation")||low.includes("exercise")||low.includes("yoga")){{
          var song=said.replace(/play/gi,"").replace(/please/gi,"").replace(/send/gi,"").replace(/i want to hear/gi,"").replace(/i want/gi,"").trim(); if(song=="") song=said;
          // If exercise / yoga video -> Go to Yoga page + Play, else Go to Songs page + Play
          if(low.includes("exercise")||low.includes("yoga")){{
            document.getElementById("st_{key}").innerText="Playing Exercise/Yoga Video: "+song+" - Opening Yoga + Playing";
            speakBack("Playing "+song+" for you.");
            var link="https://www.youtube.com/results?search_query="+encodeURIComponent(song);
            document.getElementById("pl_{key}").innerHTML='<a href="'+link+'" target="_blank" style="display:block; background:white; color:#0F2A44; font-size:18px; font-weight:bold; padding:14px; border-radius:12px; margin-top:10px; text-decoration:none;">▶ Play '+song+' - Video Link</a><iframe width="100%" height="300" style="border-radius:12px; margin-top:10px;" src="https://www.youtube.com/embed?listType=search&list='+encodeURIComponent(song)+'&autoplay=1" allow="autoplay; encrypted-media" allowfullscreen></iframe><p style="color:white; font-size:14px; word-break:break-all;">Link: '+link+'</p>';
            setTimeout(function(){{ goTo("Yoga", song); }}, 2500);
          }} else {{
            document.getElementById("st_{key}").innerText="Playing: "+song+" - Opening Songs + Playing + Sending Link";
            speakBack("Playing "+song+" for you.");
            var link2="https://www.youtube.com/results?search_query="+encodeURIComponent(song);
            document.getElementById("pl_{key}").innerHTML='<a href="'+link2+'" target="_blank" style="display:block; background:white; color:#0F2A44; font-size:18px; font-weight:bold; padding:14px; border-radius:12px; margin-top:10px; text-decoration:none;">▶ Play '+song+' - Video Link</a><iframe width="100%" height="300" style="border-radius:12px; margin-top:10px;" src="https://www.youtube.com/embed?listType=search&list='+encodeURIComponent(song)+'&autoplay=1" allow="autoplay; encrypted-media" allowfullscreen></iframe><p style="color:white; font-size:14px; word-break:break-all;">Link: '+link2+'</p>';
            setTimeout(function(){{ goTo("Songs", song); }}, 2500);
          }}
        }}
        else {{ document.getElementById("st_{key}").innerText="You said: "+said; speakBack("I heard you."); }}
      }};
      rec.onerror=function(){{ document.getElementById("st_{key}").innerText="Sorry, I did not hear. Try again."; }};
      rec.start();
    }}
    </script>
    """, height=430)
    txt=st.text_input(f"Or type here - For {page_name}:", placeholder="e.g. Play this song / Play devotional song / Play meditation video / Play exercise video / Go to Games", key=f"typ_{key}")
    if st.button("Send", key=f"send_{key}"):
        if txt:
            low=txt.lower()
            if "game" in low: st.session_state.page="Games"; speak_aloud("Opening Games Dashboard."); st.rerun()
            elif "yoga" in low and "play" not in low: st.session_state.page="Yoga & Information"; speak_aloud("Opening Yoga."); st.rerun()
            elif "chat" in low or "ai" in low: st.session_state.page="AI Chat"; speak_aloud("Opening AI Chat."); st.rerun()
            elif "memory" in low: st.session_state.page="Memory"; speak_aloud("Opening Memory."); st.rerun()
            elif "health" in low: st.session_state.page="Health + SOS"; speak_aloud("Opening Health."); st.rerun()
            elif "report" in low: st.session_state.page="Weekly Report"; speak_aloud("Opening Report."); st.rerun()
            elif "home" in low: st.session_state.page="Home"; speak_aloud("Opening Home."); st.rerun()
            elif "sos" in low: st.session_state.messages.append(("Elderly", st.session_state.name, "SOS - I need help!")); st.error("SOS SENT!"); speak_aloud("SOS sent.")
            # UNIVERSAL PLAY - Typing also: Play any song / devotional / meditation / exercise
            elif "play" in low or "song" in low or "video" in low or "devotional" in low or "meditation" in low or "exercise" in low:
                if "exercise" in low or "yoga" in low:
                    st.session_state.page="Yoga & Information"; st.session_state.pending_song=txt; speak_aloud("Opening Yoga and playing."); st.rerun()
                else:
                    st.session_state.page="Songs & Videos"; st.session_state.pending_song=txt; speak_aloud("Opening Songs and playing."); st.rerun()
            else: st.success(f"I heard you: {txt}"); speak_aloud("I heard you.")
    if st.session_state.last_said: st.caption(f"Assistant said: {st.session_state.last_said}")

# REGISTER + LOGIN - FORMAL
if not st.session_state.logged_in:
    st.markdown("<div style='text-align:center; padding:40px 0 10px;'><div style='font-size:64px;'>❤️</div><h1 style='text-align:center;'>CareBridge</h1><p style='text-align:center; color:#64748B;'>Caring for Elders, Connecting Families</p></div>", unsafe_allow_html=True)
    choice=st.radio("Choose:", ["Register - First Time", "Login - Already Registered"], horizontal=True)
    if choice.startswith("Register"):
        st.markdown("### Register")
        r_role=st.radio("Who are you?", ["Elderly Person", "Caregiver / Family"], horizontal=True)
        r_name=st.text_input("Your Name", key="r_name"); r_phone=st.text_input("Phone", key="r_phone")
        r_pass=st.text_input("Create Password", type="password", key="r_pass"); r_pass2=st.text_input("Confirm Password", type="password", key="r_pass2")
        if st.button("Register & Go to Login", use_container_width=True):
            if not r_name or not r_pass: st.warning("Enter Name + Password")
            elif r_pass!=r_pass2: st.error("Passwords do not match")
            elif r_name in st.session_state.users: st.error("Already registered. Go to Login.")
            else: st.session_state.users[r_name]={"password": r_pass, "role": "Elderly" if "Elderly" in r_role else "Caregiver", "phone": r_phone}; st.success("Registered! Now go to Login."); st.balloons()
    else:
        st.markdown("### Login")
        l_name=st.text_input("Registered Name", key="l_name"); l_pass=st.text_input("Password", type="password", key="l_pass")
        if st.button("Login", use_container_width=True):
            if l_name in st.session_state.users and st.session_state.users[l_name]["password"]==l_pass:
                u=st.session_state.users[l_name]; st.session_state.logged_in=True; st.session_state.role=u["role"]; st.session_state.name=l_name
                if u["role"]=="Elderly": st.session_state.pair_code=gen_code()
                st.success(f"Welcome back {l_name}"); st.rerun()
            else: st.error("Wrong Name or Password. Register first.")
    st.stop()

col1, col2 = st.columns([3,1])
with col1: st.markdown(f"<div><h1>CareBridge</h1><p style='color:#64748B; margin:0;'>Namaste, {st.session_state.name} • {st.session_state.role}</p></div>", unsafe_allow_html=True)
with col2:
    if st.button("Logout", key="logout_top"): st.session_state.logged_in=False; st.rerun()
if st.session_state.role=="Elderly":
    st.markdown(f"""<div class="card" style="text-align:center;"><div style="font-size:14px; color:#64748B;">YOUR PAIRING CODE</div><div style="font-size:44px; font-weight:700; letter-spacing:10px; color:#0F2A44;">{st.session_state.pair_code}</div></div>""", unsafe_allow_html=True)
else:
    st.markdown("#### Caregiver - Connect to Elderly")
    new_code=st.text_input("Enter Elderly's Code", max_chars=6, placeholder="e.g. 142803")
    if st.button("Connect to This Elderly"):
        if new_code and new_code not in st.session_state.connected_codes: st.session_state.connected_codes.append(new_code); st.success(f"Connected to {new_code}")
    st.write("Connected:", st.session_state.connected_codes if st.session_state.connected_codes else "None yet")

with st.sidebar:
    st.markdown("### CareBridge")
    st.caption("Elderly Care • Voice First")
    st.markdown("---")
    if st.button("🏠 Home - Warm + Voice", use_container_width=True): st.session_state.page="Home"; st.rerun()
    if st.button("🎵 Songs & Videos", use_container_width=True): st.session_state.page="Songs & Videos"; st.rerun()
    if st.button("🧘 Yoga & Information", use_container_width=True): st.session_state.page="Yoga & Information"; st.rerun()
    if st.button("🎮 Games", use_container_width=True): st.session_state.page="Games"; st.rerun()
    if st.button("🤖 AI Chat", use_container_width=True): st.session_state.page="AI Chat"; st.rerun()
    if st.button("📸 Memory", use_container_width=True): st.session_state.page="Memory"; st.rerun()
    if st.button("💊 Health + SOS", use_container_width=True): st.session_state.page="Health + SOS"; st.rerun()
    if st.button("📊 Weekly Report", use_container_width=True): st.session_state.page="Weekly Report"; st.rerun()
    st.markdown("---")
    st.caption(f"Logged in: {st.session_state.name} • {st.session_state.role}")
    if st.button("Logout", key="logout_side"): st.session_state.logged_in=False; st.rerun()

page = st.session_state.page

if page=="Home":
    st.markdown("## Warm + Voice - Home")
    st.markdown("<div class='card'><b>Welcome</b><br>Say <b>'Play this song'</b> - Plays song + Sends link. Say <b>'Play devotional song'</b> - Plays devotional. Say <b>'Play meditation video'</b> - Plays meditation. Say <b>'Play exercise video'</b> - Plays exercise. Say <b>'Go to Games Dashboard'</b> - Opens Games.</div>", unsafe_allow_html=True)
    voice_equal("Home", "home")
    st.markdown("<div class='card'><b>Today's Affirmation</b><br>\"I am loved, I am respected, I am important.\"</div>", unsafe_allow_html=True)
    if st.button("New Affirmation"):
        a=random.choice(AFFS); st.success(a); speak_aloud(a)

if page=="Songs & Videos":
    st.markdown("## Songs & Videos")
    st.write("Songs play ONLY here. For ALL: Any song, devotional song, meditation video - Say / Type, it plays + sends link.")
    voice_equal("Songs", "songs")
    if st.session_state.pending_song:
        st.info(f"You asked: {st.session_state.pending_song} - Playing + Sending Link:")
        play_anything(st.session_state.pending_song); st.session_state.pending_song=""
    s=st.text_input("Type ANY song / ANY video / Devotional / Meditation:", placeholder="e.g. Play devotional song / Play meditation video...", key="song_typ")
    if st.button("Play This Song / Video + Send Link", use_container_width=True):
        if s: play_anything(s)
    st.write("History:", st.session_state.history)
    if st.session_state.last_video_link: st.write("Last Video Link:", st.session_state.last_video_link)

if page=="Yoga & Information":
    st.markdown("## Yoga & Information")
    st.write("Only Yoga here. Say 'Play exercise video' / 'Play yoga video' - It will play + send link here.")
    voice_equal("Yoga", "yoga")
    if st.session_state.pending_song:
        st.info(f"You asked: {st.session_state.pending_song} - Playing Exercise / Yoga Video:")
        play_anything(st.session_state.pending_song); st.session_state.pending_song=""
    YOGA=[("Deep Breathing", "https://images.unsplash.com/photo-1506126613408-eca07ce68773?w=400", "Sit straight. Breathe IN 4 sec, Hold 4 sec, OUT 6 sec.", "Benefit: Reduces stress, good for BP, Heart."),("Walking", "https://images.unsplash.com/photo-1476480862126-209bfaa8edc8?w=400", "Walk slowly 15-20 mins morning & evening.", "Benefit: Heart strong, Digestion, Good sleep."),("Chair Yoga", "https://images.unsplash.com/photo-1544367567-0f2fcb009e0b?w=400", "Sit on chair. Raise one leg, hold 5 sec, down.", "Benefit: Strong legs, Prevents fall, Balance.")]
    for title, img, how, benefit in YOGA:
        c1,c2=st.columns([1,2])
        with c1: st.image(img, width=180, caption=title)
        with c2: st.markdown(f"**{title}**"); st.write(f"How: {how}"); st.write(f"{benefit}")
        if st.button(f"Play Exercise Video: {title}", key=f"yoga_{title}"): play_anything(title+" exercise video for elderly")
        st.markdown("---")
    st.markdown("### Quick Play - For ALL")
    ex=st.text_input("Type ANY exercise / meditation / yoga video:", placeholder="e.g. Play meditation video / Play exercise video", key="ex_typ")
    if st.button("Play Exercise / Meditation Video + Send Link"):
        if ex: play_anything(ex)

if page=="Games":
    st.markdown("## Games")
    voice_equal("Games", "games")
    if st.session_state.role=="Caregiver":
        st.warning("Caregiver cannot play. Only see.")
        for g in reversed(st.session_state.games_log):
            st.markdown(f"<div class='card'><b>{g['game']}</b><br>+{g['score_added']} | Total {g['total_score']} | {g['time']}</div>", unsafe_allow_html=True)
    else:
        st.success("Elderly Only - You can play!")
        game=st.selectbox("Choose Game (10):", ["1. Tic-Tac-Toe","2. Number Guessing","3. Memory Match","4. Lucky Dice","5. GK Quiz","6. Word Scramble","7. Maths Quiz","8. Odd One Out","9. Counting","10. Lucky Affirmation"])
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
            if winner: st.balloons(); st.success(f"{winner} Wins!"); speak_aloud(f"{winner} wins."); log_game("Tic-Tac-Toe Win",10)
            if st.button("Restart"): st.session_state.ttt=[""]*9; st.session_state.ttt_turn="X"; st.rerun()
        if game.startswith("2."):
            guess=st.number_input("Guess 1-10:",1,10,step=1)
            if st.button("Check Guess"):
                if guess==st.session_state.secret: st.balloons(); st.success("Correct!"); log_game("Number Guessing",10); st.session_state.secret=random.randint(1,10)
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
            if st.button("Roll Dice", use_container_width=True):
                n=random.randint(1,6); st.markdown(f"<h1 style='font-size:80px; text-align:center;'>{n}</h1>", unsafe_allow_html=True); speak_aloud(f"Lucky {n}"); log_game("Dice",5)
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
                a=random.choice(AFFS); st.success(a); speak_aloud(a); log_game("Affirmation",5)

if page=="AI Chat":
    st.markdown("## AI Chat - Only AI Chat")
    voice_equal("AI Chat", "ai")
    user_msg=st.text_input("Talk to AI:", placeholder="e.g. I feel bored", key="ai_in")
    if st.button("Send to AI Friend", use_container_width=True):
        if user_msg: st.session_state.ai_chat.append(("You",user_msg)); r=ai_reply(user_msg); st.session_state.ai_chat.append(("AI Friend",r)); speak_aloud(r)
    for who,msg in st.session_state.ai_chat:
        css="chat-care" if who=="You" else "chat-elder"; st.markdown(f"<div class='{css}'><b>{who}:</b> {msg}</div>", unsafe_allow_html=True)

if page=="Memory":
    st.markdown("## Memory - Photos & Videos")
    voice_equal("Memory", "memory")
    cap=st.text_input("Write Caption:", placeholder="e.g. Grandson birthday")
    mem_type=st.radio("Upload?", ["Photo", "Video"], horizontal=True)
    up=st.file_uploader("Upload Photo / Video:", type=["jpg","jpeg","png","mp4","mov"] if "Video" in mem_type else ["jpg","jpeg","png"])
    if st.button("Save Memory", use_container_width=True):
        if up and cap:
            import base64; data=up.read(); st.session_state.memories.append({"caption":cap,"type":mem_type,"data":base64.b64encode(data).decode(),"time":datetime.datetime.now().strftime("%d %b %Y")}); st.success("Memory Saved!"); speak_aloud("Memory saved."); st.balloons()
        else: st.warning("Upload + Caption")
    for mem in reversed(st.session_state.memories):
        st.markdown(f"<div class='card'><b>{mem['caption']}</b><br>{mem['time']}</div>", unsafe_allow_html=True)
        try:
            import base64
            if "Video" in mem["type"]: st.video(base64.b64decode(mem["data"]))
            else: st.image(base64.b64decode(mem["data"]), use_container_width=True)
        except: pass

if page=="Health + SOS":
    st.markdown("## Health + SOS")
    voice_equal("Health", "health")
    bp=st.text_input("BP - e.g. 120/80", placeholder="120/80"); sugar=st.text_input("Sugar - e.g. 110", placeholder="110"); heart=st.text_input("Heart Rate - e.g. 72", placeholder="72"); mood=st.selectbox("Feeling?", ["Happy","Okay","Sad","Tired","Not Well"])
    if st.button("Save Today's Health", use_container_width=True):
        if bp or sugar or heart: st.session_state.health_logs.append({"date": datetime.datetime.now().strftime("%d %b %Y %I:%M %p"), "bp": bp, "sugar": sugar, "heart": heart, "mood": mood}); st.success("Health saved!")
        else: st.warning("Enter BP / Sugar / Heart")
    for h in reversed(st.session_state.health_logs):
        st.markdown(f"<div class='card-blue'>📅 {h['date']}<br>BP: {h['bp']} | Sugar: {h['sugar']} | Heart: {h['heart']}<br>Mood: {h['mood']}</div>", unsafe_allow_html=True)
    st.markdown("### Medicine - Only Caregiver Can Add, Elderly Only See")
    if st.session_state.role=="Caregiver":
        med_n=st.text_input("Medicine Name", placeholder="BP Tablet"); med_t=st.time_input("Time", datetime.time(8,0))
        if st.button("Add Medicine (Caregiver Only)"):
            if med_n: st.session_state.meds.append(f"{med_n} - {med_t}"); st.success("Added")
    else: st.info("Elderly - You can ONLY SEE. Caregiver adds.")
    for idx,m in enumerate(st.session_state.meds):
        c1,c2=st.columns([3,1])
        with c1: st.write(f"💊 {m}")
        with c2:
            if st.button("Taken", key=f"tk_{idx}"): st.session_state.med_taken.append(f"{m} - {datetime.datetime.now().strftime('%d %b %I:%M %p')}"); st.success("Taken"); st.rerun()
    if st.button("I AM IN DANGER - SEND TO CAREGIVER", use_container_width=True):
        st.session_state.messages.append(("Elderly", st.session_state.name, "DANGER! I need help!")); st.error("Danger message sent!"); speak_aloud("Danger message sent."); st.link_button("Call 108", "tel:108")
    for role,name,m in st.session_state.messages:
        css="chat-elder" if role=="Elderly" else "chat-care"; st.markdown(f"<div class='{css}'><b>{role} - {name}:</b> {m}</div>", unsafe_allow_html=True)

if page=="Weekly Report":
    st.markdown("## Weekly Health Report")
    voice_equal("Report", "report")
    today=datetime.datetime.now(); week_start=(today-datetime.timedelta(days=7)).strftime("%d %b %Y"); week_end=today.strftime("%d %b %Y")
    total=len(st.session_state.meds); taken=len(st.session_state.med_taken); med_pct=int(taken/total*100) if total>0 else 0
    songs=len(st.session_state.history); games=st.session_state.games_played; score=st.session_state.score
    health=int(min(100, med_pct*0.4 + min(score,50)*0.5 + min(songs*5,20)))
    status="GOOD" if health>=70 else "FAIR" if health>=40 else "NEEDS ATTENTION"
    st.markdown(f"<div class='card-green'><b>Health Score: {health}/100 - {status}</b><br>Medicines: {taken}/{total} ({med_pct}%)<br>Games: {games} | Score: {score}<br>Songs Played: {songs}</div>", unsafe_allow_html=True)
    if st.button("Read Report Aloud"): speak_aloud(f"Your health score is {health} out of 100.")
    st.bar_chart({"Activity":["Medicines","Games","Songs"],"Count":[taken,games,songs]}, x="Activity", y="Count")
    report=f"CareBridge Weekly Report\nName: {st.session_state.name}\nScore: {health}/100 - {status}\nMedicines: {taken}/{total}\nGames: {games} Score {score}\n"
    st.download_button("Download Weekly Report", report, file_name="Weekly_Report.txt", use_container_width=True)

st.markdown("---")
st.caption("CareBridge • Voice Equal Every Page • Universal Play For ALL: Song / Devotional / Meditation / Exercise + Video Link")
