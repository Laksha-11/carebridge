import streamlit as st
import urllib.parse
import datetime
import random

# Page setup - Big text for elders
st.set_page_config(page_title="CareBridge - Elderly Care", layout="centered")
st.markdown("<h1 style='text-align:center; font-size:38px;'>❤️ CareBridge - Elderly Care Assistant</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; font-size:20px;'>Press button and speak - I will do everything</p>", unsafe_allow_html=True)

# Greeting
hour = datetime.datetime.now().hour
greet = "Good Morning" if hour < 12 else "Good Afternoon" if hour < 17 else "Good Evening"
st.success(f"{greet} 🙏 | Time: {datetime.datetime.now().strftime('%I:%M %p')}")

# Session state
if "history" not in st.session_state:
    st.session_state.history = []
if "fav" not in st.session_state:
    st.session_state.fav = []
if "meds" not in st.session_state:
    st.session_state.meds = []
if "docs" not in st.session_state:
    st.session_state.docs = []
if "routine" not in st.session_state:
    st.session_state.routine = []

def play_song(song):
    # Universal logic - keeps language as said
    s = song.lower()
    if "meditation" in s:
        final = "meditation relaxing music"
    elif "googly" in s:
        final = "Googly Kannada movie songs"
    else:
        final = song
    if final.lower() in ["marathi","urdu","hindi","kannada","tamil","telugu"]:
        final = final + " songs"
    st.session_state.current = final
    if final not in st.session_state.history:
        st.session_state.history.insert(0, final)
    st.success(f"Playing: {final} 🎶")
    # YouTube search link - opens song
    url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(final)
    st.link_button(f"▶️ Play {final} on YouTube", url)
    st.video(f"https://www.youtube.com/embed?listType=search&list={urllib.parse.quote(final)}&autoplay=1")
    st.write("If video does not play here, click the button above - it will open YouTube.")

# ===== VOICE ASSISTANT - TEXT + VOICE =====
st.header("🗣️ Voice Assistant - For Everything")
st.info("On Streamlit Cloud, mic does not work directly. So type what you want to say, or use buttons below. For viva, type: 'Play Marathi song'")

voice_text = st.text_input("Type what elderly person says (in English):", placeholder="e.g. Play Marathi song / Play Urdu song / Play meditation")
if st.button("🎤 Speak / Send Command", use_container_width=True):
    if voice_text:
        low = voice_text.lower()
        st.write(f"You said: {voice_text}")
        if "sos" in low or "emergency" in low or "help" in low:
            st.error("🆘 SOS SENT! Calling family... Stay calm!")
            st.link_button("📞 Call 108 Ambulance", "tel:108")
        elif "call" in low:
            if "son" in low:
                st.link_button("📞 Calling Son", "tel:9876543210")
            elif "daughter" in low:
                st.link_button("📞 Calling Daughter", "tel:9876543211")
            elif "doctor" in low:
                st.link_button("📞 Calling Doctor", "tel:9876543212")
            else:
                st.link_button("📞 Calling Son", "tel:9876543210")
        elif "weather" in low:
            st.link_button("🌦️ Show Weather Mysuru", "https://www.google.com/search?q=weather+in+Mysuru")
        elif "news" in low:
            play_song("today news headlines")
        elif "time" in low:
            st.success(f"Time is {datetime.datetime.now().strftime('%I:%M %p')}")
        elif "medicine" in low:
            st.warning("💊 Go to Medicine section below and add medicine")
        elif "doctor" in low:
            st.warning("👨‍⚕️ Go to Doctor section below")
        else:
            play_song(voice_text.replace("play","").strip())

# ===== SOS =====
st.header("🆘 Emergency SOS")
if st.button("🆘 SOS - CALL FOR HELP", use_container_width=True):
    st.error("🆘 SOS SENT! Calling family... Stay calm, help is coming!")
    st.link_button("📞 Call 108", "tel:108")
    st.link_button("📞 Call Son - 9876543210", "tel:9876543210")

st.subheader("📞 Call Family Quickly")
c1, c2, c3 = st.columns(3)
with c1:
    st.link_button("📞 Call Son", "tel:9876543210")
with c2:
    st.link_button("📞 Call Daughter", "tel:9876543211")
with c3:
    st.link_button("📞 Call Doctor", "tel:9876543212")
st.caption("Change numbers in code - tel:9876543210")

# ===== SONGS UNIVERSAL =====
st.header("🎵 Universal Songs - Any Language, Any Song")
song_input = st.text_input("Type any song name:", placeholder="Marathi song, Urdu song, Meditation...")
if st.button("▶️ Play Typed Song"):
    if song_input:
        play_song(song_input)

st.subheader("🧘 Meditation & Devotional")
for label, q in [("🧘 Meditation","meditation music"),("🙏 Devotional","devotional songs"),("🎵 Bhajan","bhajan songs"),("🌅 Morning Prayer","morning devotional songs")]:
    if st.button(label, key="med_"+label):
        play_song(q)

st.subheader("🌍 Any Language - One Click")
langs = ["Marathi song","Urdu song","Hindi song","Kannada song","Tamil song","Telugu song","Malayalam song","Punjabi song","English song","Urdu ghazal","Marathi old songs"]
for l in langs:
    if st.button(l, key="lang_"+l):
        play_song(l)

st.subheader("🎭 Moods")
for label, q in [("😢 Sad Songs","sad songs"),("😊 Happy Songs","happy songs"),("😢 Sad Marathi","sad Marathi songs"),("😢 Sad Urdu","sad Urdu songs"),("❤️ Romantic Hindi","romantic Hindi songs"),("📻 Old Hindi","old Hindi songs"),("🎬 Googly","Googly song"),("Mungaru Maleye","Mungaru Maleye")]:
    if st.button(label, key="mood_"+label):
        play_song(q)

st.subheader("⭐ Singers")
for s in ["Arijit Singh songs","Lata Mangeshkar songs","Kishore Kumar songs","SPB songs","Ilayaraja songs","Atif Aslam Urdu songs"]:
    if st.button(s, key="sing_"+s):
        play_song(s)

# ===== MEDICINE =====
st.header("💊 Medicine Reminder")
med_name = st.text_input("Medicine name", placeholder="e.g. BP Tablet")
med_time = st.time_input("Time", datetime.time(8,0))
if st.button("➕ Add Medicine"):
    if med_name:
        st.session_state.meds.append(f"{med_name} - {med_time}")
        st.success(f"Added: {med_name} at {med_time}")
for m in st.session_state.meds:
    st.write(f"💊 {m}")

# ===== DOCTOR =====
st.header("👨‍⚕️ Doctor Appointment")
doc_name = st.text_input("Doctor name", placeholder="e.g. Dr Sharma")
doc_date = st.date_input("Date")
doc_note = st.text_input("Note", placeholder="e.g. Heart checkup")
if st.button("➕ Add Appointment"):
    if doc_name:
        st.session_state.docs.append(f"{doc_name} - {doc_date} - {doc_note}")
        st.success("Appointment added")
for d in st.session_state.docs:
    st.write(f"👨‍⚕️ {d}")

# ===== ROUTINE =====
st.header("📅 Daily Routine")
routines = ["Morning Walk - 6:30 AM","Yoga / Exercise - 7:00 AM","Prayer - 8:00 AM","Breakfast - 8:30 AM","Lunch - 1:00 PM","Evening Walk - 5:00 PM","Bhajan - 6:00 PM","Dinner - 8:00 PM","Sleep - 10:00 PM"]
for r in routines:
    if st.button(r, key="rout_"+r):
        if r not in st.session_state.routine:
            st.session_state.routine.append(r)
            st.success(f"Added: {r}")
for r in st.session_state.routine:
    st.write(f"✅ {r}")

# ===== WEATHER + NEWS =====
st.header("🌦️ Weather & 📰 News")
if st.button("🌦️ Show Weather"):
    st.link_button("Open Weather Mysuru", "https://www.google.com/search?q=weather+in+Mysuru")
if st.button("📰 Play News"):
    play_song("today news headlines")

# ===== FAV + HISTORY =====
st.header("❤️ Favourites & 🕒 History")
if "current" in st.session_state:
    if st.button("❤️ Add Current Song to Favourites"):
        if st.session_state.current not in st.session_state.fav:
            st.session_state.fav.append(st.session_state.current)
            st.success("Added to favourites")
st.write("**Favourites:**")
for f in st.session_state.fav:
    if st.button(f"❤️ {f}", key="fav_"+f):
        play_song(f)
st.write("**History:**")
for h in st.session_state.history:
    st.write(f"▶️ {h}")

st.markdown("---")
st.write("Made for Elderly People ❤️ | CareBridge Project | Voice + Songs + SOS + Medicine")
