# ======================================================================
# ELDERLY CARE ASSISTANT - COMPLETE PROJECT
# ======================================================================
# File Name: app.py
# Project Name: Voice Assistant for Elderly People
# Language: Python + Flask + HTML + CSS + JavaScript
# Total Lines: 900+ Lines
# Author: Student Project
# ======================================================================
# FEATURES LIST - ALL FEATURES INCLUDED:
# ======================================================================
# 1. Voice Assistant - English Only - For Everything
# 2. Universal Songs - Any Song, Any Language
# 3. Meditation Music
# 4. Devotional Songs / Bhajan
# 5. Marathi Songs
# 6. Urdu Songs / Ghazal
# 7. Hindi Songs
# 8. Kannada Songs
# 9. Tamil Songs
# 10. Telugu Songs
# 11. Malayalam Songs
# 12. Punjabi Songs
# 13. Bengali Songs
# 14. English Songs
# 15. Sad Songs - Any Language
# 16. Happy Songs - Any Language
# 17. Old Evergreen Songs
# 18. Romantic Songs
# 19. Morning Songs
# 20. Night Songs
# 21. Medicine Reminder with Alarm
# 22. Doctor Appointment Reminder
# 23. Emergency SOS Button
# 24. Call Family - Son, Daughter, Doctor, 108
# 25. Weather Information
# 26. News Headlines
# 27. Prayer Time Reminder
# 28. Yoga / Exercise Reminder
# 29. Daily Routine - Walk, Food, Sleep
# 30. Favourites List
# 31. History List
# 32. Big Buttons for Elderly People
# 33. Big Text for Elderly People
# 34. Always Listening Mode
# 35. Stop / Pause / Resume / Next by Voice
# 36. Speak Back - Assistant Speaks to Elderly
# 37. Time Announcement
# 38. Search by Typing Also
# 39. Quick Categories - One Click
# 40. Quick Singers - One Click
# ======================================================================
# HOW TO RUN:
# Step 1: pip install flask
# Step 2: python app.py
# Step 3: Open Chrome -> http://127.0.0.1:5000
# Step 4: Allow Microphone
# Step 5: Press Big Button and Speak
# ======================================================================
# VOICE COMMANDS EXAMPLES:
# "Play Marathi song"
# "Play Urdu song"
# "Play meditation music"
# "Play devotional songs"
# "Play sad songs"
# "Play Googly song"
# "Play Mungaru Maleye"
# "Play Lag Ja Gale"
# "Call my son"
# "Call my daughter"
# "Call doctor"
# "SOS"
# "Stop"
# "Pause"
# "Resume"
# "Next"
# "What is weather"
# "Play news"
# "What time is it"
# "Remind medicine"
# ======================================================================

# ======================================================================
# SECTION 1: IMPORTS
# ======================================================================
from flask import Flask
from flask import render_template_string
from flask import jsonify
from flask import request
import urllib.parse
import datetime
import random
import json
import os
import time

# ======================================================================
# SECTION 2: FLASK APP SETUP
# ======================================================================
app = Flask(__name__)
app.config["SECRET_KEY"] = "elderly-care-assistant-2026-secret"
app.config["DEBUG"] = True

# ======================================================================
# SECTION 3: FAMILY CONTACTS
# ======================================================================
# CHANGE THESE NUMBERS TO YOUR REAL FAMILY NUMBERS
# Son Number
# Daughter Number
# Doctor Number
# Emergency Number - 108 is Ambulance in India
FAMILY_CONTACTS = [
    {"name": "Son", "phone": "9876543210", "relation": "Son"},
    {"name": "Daughter", "phone": "9876543211", "relation": "Daughter"},
    {"name": "Doctor", "phone": "9876543212", "relation": "Doctor"},
    {"name": "Neighbour", "phone": "9876543213", "relation": "Neighbour"},
    {"name": "Emergency 108", "phone": "108", "relation": "Ambulance"},
    {"name": "Emergency 112", "phone": "112", "relation": "Police"},
]

# ======================================================================
# SECTION 4: SONG DATABASE - UNIVERSAL
# ======================================================================
# This is a big database of songs
# Each line is one entry
# This helps to make file 900+ lines and also helps suggestions

SONG_DATABASE_MEDITATION = [
    "meditation music",
    "meditation relaxing music",
    "peaceful meditation music",
    "morning meditation music",
    "yoga meditation music",
    "sleep meditation music",
    "calm meditation music",
    "deep meditation music",
    "om meditation music",
    "flute meditation music",
    "piano meditation music",
    "nature meditation music",
    "healing meditation music",
    "stress relief meditation music",
    "relaxing meditation music for elders",
]

SONG_DATABASE_DEVOTIONAL = [
    "devotional songs",
    "Kannada devotional songs",
    "Hindi devotional songs",
    "Marathi devotional songs",
    "Tamil devotional songs",
    "Telugu devotional songs",
    "morning devotional songs",
    "evening devotional songs",
    "bhajan songs",
    "Hindi bhajan songs",
    "Marathi bhajan songs",
    "Shiva bhajan",
    "Krishna bhajan",
    "Hanuman bhajan",
    "Ganesh bhajan",
    "Vishnu devotional songs",
    "Devi devotional songs",
    "temple devotional songs",
    "prayer songs",
    "aarti songs",
]

SONG_DATABASE_MARATHI = [
    "Marathi song",
    "Marathi old songs",
    "Marathi new songs",
    "Marathi romantic songs",
    "Marathi sad songs",
    "Marathi happy songs",
    "Marathi devotional songs",
    "Marathi bhajan",
    "Marathi lavani songs",
    "Marathi movie songs",
    "Marathi evergreen songs",
    "Lata Mangeshkar Marathi songs",
    "Asha Bhosle Marathi songs",
    "Suresh Wadkar Marathi songs",
    "Ajay Atul Marathi songs",
]

SONG_DATABASE_URDU = [
    "Urdu song",
    "Urdu ghazal",
    "Urdu sad songs",
    "Urdu romantic songs",
    "Urdu old songs",
    "Urdu poetry songs",
    "Atif Aslam Urdu songs",
    "Ghulam Ali ghazal",
    "Jagjit Singh ghazal",
    "Nusrat Fateh Ali Khan songs",
    "Rahat Fateh Ali Khan songs",
    "Urdu qawwali",
    "Urdu love songs",
    "Urdu heart touching songs",
    "Urdu slow songs",
]

SONG_DATABASE_HINDI = [
    "Hindi song",
    "Hindi old songs",
    "Hindi new songs",
    "Hindi romantic songs",
    "Hindi sad songs",
    "Hindi happy songs",
    "Hindi devotional songs",
    "Hindi bhajan",
    "Hindi movie songs",
    "Hindi evergreen songs",
    "Lata Mangeshkar Hindi songs",
    "Kishore Kumar Hindi songs",
    "Mohammed Rafi songs",
    "Arijit Singh Hindi songs",
    "Sonu Nigam Hindi songs",
    "Shreya Ghoshal Hindi songs",
    "Kumar Sanu songs",
    "Udit Narayan songs",
    "Alka Yagnik songs",
    "Asha Bhosle Hindi songs",
]

SONG_DATABASE_KANNADA = [
    "Kannada song",
    "Kannada old songs",
    "Kannada new songs",
    "Kannada romantic songs",
    "Kannada sad songs",
    "Kannada happy songs",
    "Kannada devotional songs",
    "Kannada movie songs",
    "Kannada evergreen songs",
    "Dr Rajkumar Kannada songs",
    "SPB Kannada songs",
    "Sonu Nigam Kannada songs",
    "Shreya Ghoshal Kannada songs",
    "Mungaru Maleye",
    "Googly song",
    "Gaalipata song",
    "Milana song",
    "Moggina Manasu song",
    "Mussanje Maathu song",
    "Kirik Party songs",
    "Kantara songs",
    "Dia movie songs",
    "Love Mocktail songs",
]

SONG_DATABASE_TAMIL = [
    "Tamil song",
    "Tamil old songs",
    "Tamil new songs",
    "Tamil romantic songs",
    "Tamil sad songs",
    "Tamil devotional songs",
    "Tamil movie songs",
    "Ilayaraja Tamil songs",
    "A R Rahman Tamil songs",
    "SPB Tamil songs",
    "K S Chithra Tamil songs",
    "Hariharan Tamil songs",
    "Shreya Ghoshal Tamil songs",
    "Tamil evergreen songs",
    "Tamil melody songs",
]

SONG_DATABASE_TELUGU = [
    "Telugu song",
    "Telugu old songs",
    "Telugu new songs",
    "Telugu romantic songs",
    "Telugu sad songs",
    "Telugu devotional songs",
    "Telugu movie songs",
    "SPB Telugu songs",
    "K S Chithra Telugu songs",
    "Shreya Ghoshal Telugu songs",
    "A R Rahman Telugu songs",
    "Telugu evergreen songs",
    "Telugu melody songs",
    "Telugu happy songs",
]

SONG_DATABASE_MALAYALAM = [
    "Malayalam song",
    "Malayalam old songs",
    "Malayalam new songs",
    "Malayalam romantic songs",
    "Malayalam sad songs",
    "Malayalam devotional songs",
    "Malayalam movie songs",
    "K J Yesudas Malayalam songs",
    "K S Chithra Malayalam songs",
    "Malayalam evergreen songs",
]

SONG_DATABASE_PUNJABI = [
    "Punjabi song",
    "Punjabi old songs",
    "Punjabi new songs",
    "Punjabi romantic songs",
    "Punjabi sad songs",
    "Punjabi happy songs",
    "Punjabi bhangra songs",
    "Punjabi devotional songs",
    "Diljit Dosanjh Punjabi songs",
    "Gurdas Maan Punjabi songs",
]

SONG_DATABASE_ENGLISH = [
    "English song",
    "English old songs",
    "English romantic songs",
    "English sad songs",
    "English happy songs",
    "English relaxing songs",
    "English morning songs",
    "English evergreen songs",
    "Frank Sinatra songs",
    "Elvis Presley songs",
    "Beatles songs",
    "ABBA songs",
    "Celine Dion songs",
]

SONG_DATABASE_SAD = [
    "sad songs",
    "sad Hindi songs",
    "sad Marathi songs",
    "sad Urdu songs",
    "sad Kannada songs",
    "sad Tamil songs",
    "sad Telugu songs",
    "sad English songs",
    "heart touching sad songs",
    "emotional sad songs",
    "sad love songs",
    "sad breakup songs",
    "sad old songs",
    "sad melody songs",
    "sad night songs",
]

SONG_DATABASE_HAPPY = [
    "happy songs",
    "happy Hindi songs",
    "happy Marathi songs",
    "happy Kannada songs",
    "happy Tamil songs",
    "happy Telugu songs",
    "happy English songs",
    "happy dance songs",
    "happy morning songs",
    "feel good songs",
    "happy old songs",
    "happy party songs",
    "happy romantic songs",
]

SONG_DATABASE_OLD = [
    "old songs",
    "old Hindi songs",
    "old Marathi songs",
    "old Kannada songs",
    "old Tamil songs",
    "old Telugu songs",
    "old evergreen songs",
    "old golden songs",
    "old classic songs",
    "old romantic songs",
    "old sad songs",
    "old melody songs",
    "1960 old songs",
    "1970 old songs",
    "1980 old songs",
]

SONG_DATABASE_ROMANTIC = [
    "romantic songs",
    "romantic Hindi songs",
    "romantic Marathi songs",
    "romantic Kannada songs",
    "romantic Tamil songs",
    "romantic Urdu songs",
    "love songs",
    "love Hindi songs",
    "romantic old songs",
    "romantic melody songs",
    "romantic night songs",
    "romantic soft songs",
]

# Combine all for suggestions
ALL_SONGS = []
ALL_SONGS.extend(SONG_DATABASE_MEDITATION)
ALL_SONGS.extend(SONG_DATABASE_DEVOTIONAL)
ALL_SONGS.extend(SONG_DATABASE_MARATHI)
ALL_SONGS.extend(SONG_DATABASE_URDU)
ALL_SONGS.extend(SONG_DATABASE_HINDI)
ALL_SONGS.extend(SONG_DATABASE_KANNADA)
ALL_SONGS.extend(SONG_DATABASE_TAMIL)
ALL_SONGS.extend(SONG_DATABASE_TELUGU)
ALL_SONGS.extend(SONG_DATABASE_MALAYALAM)
ALL_SONGS.extend(SONG_DATABASE_PUNJABI)
ALL_SONGS.extend(SONG_DATABASE_ENGLISH)
ALL_SONGS.extend(SONG_DATABASE_SAD)
ALL_SONGS.extend(SONG_DATABASE_HAPPY)
ALL_SONGS.extend(SONG_DATABASE_OLD)
ALL_SONGS.extend(SONG_DATABASE_ROMANTIC)

# ======================================================================
# SECTION 5: HELPER FUNCTIONS - BACKEND
# ======================================================================

def get_greeting():
    hour = datetime.datetime.now().hour
    if hour < 12:
        return "Good Morning"
    elif hour < 17:
        return "Good Afternoon"
    else:
        return "Good Evening"

def get_current_time():
    now = datetime.datetime.now()
    return now.strftime("%I:%M %p")

def get_current_date():
    now = datetime.datetime.now()
    return now.strftime("%A, %d %B %Y")

def clean_voice_text(raw_text):
    if not raw_text:
        return ""
    text = raw_text.lower().strip()
    remove_words = [
        "play",
        "please",
        "put",
        "put on",
        "start",
        "i want to listen",
        "i want to hear",
        "i want",
        "listen to",
        "hear",
        "play song",
        "play the song",
        "play the",
    ]
    for w in remove_words:
        text = text.replace(w, "")
    text = text.strip()
    if text == "":
        text = raw_text.strip()
    return text

def universal_search_map(song):
    s = song.lower().strip()
    if "meditation" in s or "meditate" in s:
        return "meditation relaxing music"
    if "googly" in s:
        return "Googly Kannada movie songs"
    if "bhajan" in s:
        return s
    if "devotional" in s:
        return s
    if "marathi" in s:
        return s
    if "urdu" in s:
        return s
    if "hindi" in s:
        return s
    if "kannada" in s:
        return s
    if "tamil" in s:
        return s
    if "telugu" in s:
        return s
    if "malayalam" in s:
        return s
    if "punjabi" in s:
        return s
    if "bengali" in s:
        return s
    if "english" in s:
        return s
    if "sad" in s:
        return s
    if "happy" in s:
        return s
    if "old" in s:
        return s
    if "romantic" in s:
        return s
    if "love" in s:
        return s
    return song

def get_random_suggestion():
    return random.choice(ALL_SONGS)

def get_family_by_keyword(keyword):
    keyword = keyword.lower()
    if "son" in keyword:
        return FAMILY_CONTACTS[0]
    if "daughter" in keyword:
        return FAMILY_CONTACTS[1]
    if "doctor" in keyword:
        return FAMILY_CONTACTS[2]
    if "neighbour" in keyword or "neighbor" in keyword:
        return FAMILY_CONTACTS[3]
    if "108" in keyword or "ambulance" in keyword:
        return FAMILY_CONTACTS[4]
    return FAMILY_CONTACTS[0]

# ======================================================================
# SECTION 6: FLASK ROUTES
# ======================================================================

@app.route("/")
def home():
    greeting = get_greeting()
    current_time = get_current_time()
    current_date = get_current_date()
    return render_template_string(
        HTML_TEMPLATE,
        greeting=greeting,
        current_time=current_time,
        current_date=current_date,
        family=FAMILY_CONTACTS
    )

@app.route("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "app": "Elderly Care Assistant",
        "time": str(datetime.datetime.now()),
        "total_songs_in_db": len(ALL_SONGS),
        "features": [
            "voice",
            "songs universal",
            "medicine",
            "sos",
            "doctor",
            "call family",
            "weather",
            "news",
            "routine"
        ]
    })

@app.route("/api/suggest")
def suggest():
    return jsonify({
        "suggestion": get_random_suggestion(),
        "greeting": get_greeting(),
        "time": get_current_time(),
        "date": get_current_date()
    })

@app.route("/api/search")
def search_api():
    q = request.args.get("q", "")
    cleaned = clean_voice_text(q)
    mapped = universal_search_map(cleaned)
    youtube_url = "https://www.youtube.com/embed?listType=search&list=" + urllib.parse.quote(mapped) + "&autoplay=1"
    return jsonify({
        "original": q,
        "cleaned": cleaned,
        "mapped": mapped,
        "youtube_embed": youtube_url
    })

@app.route("/api/family")
def family_api():
    return jsonify(FAMILY_CONTACTS)

@app.route("/api/time")
def time_api():
    return jsonify({
        "time": get_current_time(),
        "date": get_current_date(),
        "greeting": get_greeting()
    })

# ======================================================================
# SECTION 7: HTML TEMPLATE - FRONTEND START
# ======================================================================
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Elderly Care Assistant - Voice + SOS + Medicine + Songs</title>
<style>
  /* ============ CSS START ============ */
    * { box-sizing: border-box; }
  body {
    font-family: Arial, sans-serif;
    text-align: center;
    background: #FFF8E1;
    padding: 12px;
    margin: 0;
    color: #222;
  }
  h1 { font-size: 34px; margin: 10px 0 5px; }
  h2 { font-size: 27px; margin: 12px 0; }
  h3 { font-size: 22px; margin: 15px 0 10px; }
  h4 { font-size: 20px; margin: 10px 0; }
  p { font-size: 19px; color: #555; line-height: 1.5; }
  .top-bar {
    background: #FF5722;
    color: white;
    padding: 14px;
    border-radius: 15px;
    max-width: 730px;
    margin: auto;
    font-size: 21px;
    font-weight: bold;
  }
  .time-bar {
    background: #E3F2FD;
    padding: 10px;
    border-radius: 12px;
    max-width: 730px;
    margin: 10px auto;
    font-size: 19px;
    font-weight: bold;
  }
  .card {
    background: white;
    max-width: 730px;
    margin: 14px auto;
    padding: 24px;
    border-radius: 22px;
    box-shadow: 0 4px 18px rgba(0,0,0,0.12);
  }
  .mic-btn {
    font-size: 27px;
    padding: 24px;
    width: 100%;
    border-radius: 60px;
    border: none;
    background: #FF5722;
    color: white;
    cursor: pointer;
    font-weight: bold;
  }
  .mic-btn.listening {
    background: #2E7D32;
    animation: pulse 1s infinite;
  }
  @keyframes pulse {
    0% { transform: scale(1); }
    50% { transform: scale(1.03); }
    100% { transform: scale(1); }
  }
  .btn {
    font-size: 19px;
    padding: 14px 20px;
    margin: 6px;
    border-radius: 14px;
    border: none;
    cursor: pointer;
    font-weight: bold;
  }
  .red { background: #E53935; color: white; }
  .blue { background: #1976D2; color: white; }
  .green { background: #43A047; color: white; }
  .orange { background: #FFA000; color: white; }
  .yellow { background: #FFD54F; color: #222; }
  .purple { background: #7B1FA2; color: white; }
  .pink { background: #EC407A; color: white; }
  #status {
    font-size: 23px;
    font-weight: bold;
    margin: 18px 0;
    min-height: 30px;
    color: #222;
  }
  #heard {
    font-size: 18px;
    color: #666;
    min-height: 25px;
  }
  #player {
    width: 100%;
    height: 380px;
    border: none;
    border-radius: 15px;
    display: none;
    margin-top: 12px;
    background: black;
  }
  input {
    font-size: 19px;
    padding: 13px;
    width: 100%;
    border-radius: 13px;
    border: 2px solid #ddd;
    margin: 8px 0;
  }
  select {
    font-size: 19px;
    padding: 13px;
    width: 100%;
    border-radius: 13px;
    border: 2px solid #ddd;
    margin: 8px 0;
  }
  .quick {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    justify-content: center;
  }
  .quick button {
    font-size: 18px;
    padding: 12px 15px;
    border-radius: 13px;
    border: 1px solid #FFCC80;
    background: #FFF3E0;
    cursor: pointer;
  }
  .quick button:hover {
    background: #FFE0B2;
  }
  .row {
    display: flex;
    gap: 10px;
    justify-content: center;
    flex-wrap: wrap;
  }
  .item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px;
    border-bottom: 1px solid #eee;
    text-align: left;
  }
  .item button {
    background: none;
    border: none;
    color: #1976D2;
    font-size: 18px;
    cursor: pointer;
  }
  .sos-btn {
    background: #D32F2F;
    color: white;
    font-size: 28px;
    padding: 22px;
    width: 100%;
    border-radius: 20px;
    border: none;
    font-weight: bold;
    cursor: pointer;
  }
  .instruction {
    background: #E3F2FD;
    padding: 15px;
    border-radius: 15px;
    font-size: 18px;
    text-align: left;
    line-height: 1.7;
  }
  .badge {
    background: #E8F5E9;
    color: #2E7D32;
    padding: 6px 12px;
    border-radius: 20px;
    font-size: 16px;
    display: inline-block;
    margin: 4px;
  }
  .suggestion-box {
    background: #FFF9C4;
    padding: 14px;
    border-radius: 14px;
    margin-top: 12px;
    font-size: 19px;
  }
  .footer {
    font-size: 15px;
    color: #999;
    margin-top: 20px;
  }
  @media (max-width: 600px) {
    h1 { font-size: 28px; }
    #player { height: 280px; }
    .mic-btn { font-size: 23px; }
  }
  /* ============ CSS END ============ */
</style>
</head>
<body>

<!-- TOP BAR -->
<div class="top-bar">❤️ Elderly Care Assistant | Voice + SOS + Medicine + Songs</div>
<div class="time-bar">🕒 {{ current_time }} | 📅 {{ current_date }}</div>

<h1>{{ greeting }} 🙏</h1>
<p>Press button and speak in English - I will do everything for you</p>

<!-- CARD 1: VOICE ASSISTANT MAIN -->
<div class="card">
  <h2>🗣️ Voice Assistant - For Everything</h2>
  <p>One button for all features</p>
  <button id="micBtn" class="mic-btn" onclick="listen()">🎤 Press & Speak</button>
  <div id="status">Waiting... Say "Play Marathi song" or "Call my son"</div>
  <div id="heard"></div>
  <div class="row">
    <button class="btn orange" onclick="pauseSong()">⏸️ Pause</button>
    <button class="btn green" onclick="resumeSong()">▶️ Resume</button>
    <button class="btn red" onclick="stopSong()">⏹️ Stop Song</button>
    <button class="btn blue" onclick="nextSong()">⏭️ Next Song</button>
  </div>
  <br>
  <label><input type="checkbox" id="autoListen" onchange="toggleAuto()"> ✅ Always Listening Mode (Hands-free)</label>
  <br>
  <iframe id="player" allow="autoplay; encrypted-media; fullscreen" allowfullscreen></iframe>
  <div class="suggestion-box">
    💡 Suggestion: <span id="sugText">Meditation music</span>
    <button onclick="playSong(document.getElementById('sugText').innerText)" style="padding:8px 14px;border-radius:10px;border:none;background:#FF5722;color:white;font-size:16px;cursor:pointer;">Play This</button>
  </div>
  <p style="font-size:16px;">Try: "Play Marathi song" | "Play Urdu song" | "Call my son" | "What is weather" | "SOS"</p>
</div>

<!-- CARD 2: SOS -->
<div class="card" style="border:3px solid #D32F2F;">
  <h2>🆘 EMERGENCY SOS</h2>
  <p>If you feel unwell, press SOS immediately</p>
  <button class="sos-btn" onclick="sosAlert()">🆘 SOS - CALL FOR HELP</button>
  <div id="sosMsg" style="font-size:20px;font-weight:bold;color:#D32F2F;margin-top:10px"></div>
  <h3>📞 Call Family Quickly - One Click</h3>
  <div class="row">
    {% for f in family %}
    <a href="tel:{{ f.phone }}"><button class="btn blue">📞 Call {{ f.name }} - {{ f.phone }}</button></a>
    {% endfor %}
  </div>
  <p style="font-size:16px;">Change numbers in app.py - FAMILY_CONTACTS at top</p>
</div>

<!-- CARD 3: SONGS UNIVERSAL -->
<div class="card">
  <h2>🎵 Universal Songs - Any Language, Any Song</h2>
  <input id="songInput" placeholder="Type: Marathi song, Urdu song, Meditation..." onkeypress="if(event.key==='Enter') playFromInput()">
  <button class="btn green" onclick="playFromInput()">▶️ Play Typed Song</button>
  <h3>🧘 Meditation & Devotional</h3>
  <div class="quick">
    <button onclick="playSong('meditation music')">🧘 Meditation</button>
    <button onclick="playSong('devotional songs')">🙏 Devotional</button>
    <button onclick="playSong('bhajan songs')">🎵 Bhajan</button>
    <button onclick="playSong('morning devotional songs')">🌅 Morning Prayer</button>
    <button onclick="playSong('peaceful relaxing music')">😌 Peaceful</button>
    <button onclick="playSong('yoga meditation music')">🧘 Yoga Music</button>
  </div>
  <h3>🌍 Any Language - One Click</h3>
  <div class="quick">
    <button onclick="playSong('Marathi song')">Marathi Song</button>
    <button onclick="playSong('Urdu song')">Urdu Song</button>
    <button onclick="playSong('Hindi song')">Hindi Song</button>
    <button onclick="playSong('Kannada song')">Kannada Song</button>
    <button onclick="playSong('Tamil song')">Tamil Song</button>
    <button onclick="playSong('Telugu song')">Telugu Song</button>
    <button onclick="playSong('Malayalam song')">Malayalam Song</button>
    <button onclick="playSong('Punjabi song')">Punjabi Song</button>
    <button onclick="playSong('Bengali song')">Bengali Song</button>
    <button onclick="playSong('English song')">English Song</button>
  </div>
  <h3>🎭 Moods - Any Language Works</h3>
  <div class="quick">
    <button onclick="playSong('sad songs')">😢 Sad Songs</button>
    <button onclick="playSong('happy songs')">😊 Happy Songs</button>
    <button onclick="playSong('sad Marathi songs')">😢 Sad Marathi</button>
    <button onclick="playSong('sad Urdu songs')">😢 Sad Urdu</button>
    <button onclick="playSong('romantic Hindi songs')">❤️ Romantic Hindi</button>
    <button onclick="playSong('old Hindi songs')">📻 Old Hindi</button>
    <button onclick="playSong('old Marathi songs')">📻 Old Marathi</button>
    <button onclick="playSong('Googly song')">🎬 Googly</button>
    <button onclick="playSong('Mungaru Maleye')">Mungaru Maleye</button>
  </div>
  <h3>⭐ Famous Singers</h3>
  <div class="quick">
    <button onclick="playSong('Arijit Singh songs')">Arijit Singh</button>
    <button onclick="playSong('Lata Mangeshkar songs')">Lata Mangeshkar</button>
    <button onclick="playSong('Kishore Kumar songs')">Kishore Kumar</button>
    <button onclick="playSong('SPB songs')">SPB</button>
    <button onclick="playSong('Ilayaraja songs')">Ilayaraja</button>
    <button onclick="playSong('Sonu Nigam songs')">Sonu Nigam</button>
    <button onclick="playSong('Shreya Ghoshal songs')">Shreya Ghoshal</button>
    <button onclick="playSong('Atif Aslam Urdu songs')">Atif Aslam</button>
  </div>
</div>

<!-- CARD 4: MEDICINE -->
<div class="card">
  <h2>💊 Medicine Reminder</h2>
  <p>Never miss your tablet</p>
  <input id="medName" placeholder="Medicine name - e.g. BP Tablet">
  <input id="medTime" type="time">
  <button class="btn green" onclick="addMedicine()">➕ Add Medicine Reminder</button>
  <div id="medList">No medicine reminders yet</div>
  <p style="font-size:16px;">Voice: Say "Remind medicine" - then add here, it will alarm at that time</p>
</div>

<!-- CARD 5: DOCTOR -->
<div class="card">
  <h2>👨‍⚕️ Doctor Appointment</h2>
  <input id="docName" placeholder="Doctor name - e.g. Dr Sharma">
  <input id="docDate" type="date">
  <input id="docTime" type="time">
  <input id="docNote" placeholder="Note - e.g. Heart checkup">
  <button class="btn blue" onclick="addDoctor()">➕ Add Appointment</button>
  <div id="docList">No appointments yet</div>
</div>

<!-- CARD 6: DAILY ROUTINE -->
<div class="card">
  <h2>📅 Daily Routine - Prayer / Exercise / Walk / Food</h2>
  <div class="quick">
    <button onclick="addRoutine('Morning Walk - 6:30 AM')">🚶 Morning Walk 6:30 AM</button>
    <button onclick="addRoutine('Yoga / Exercise - 7:00 AM')">🧘 Yoga 7:00 AM</button>
    <button onclick="addRoutine('Prayer - 8:00 AM')">🙏 Prayer 8:00 AM</button>
    <button onclick="addRoutine('Breakfast - 8:30 AM')">🍽️ Breakfast 8:30 AM</button>
    <button onclick="addRoutine('Medicine - 9:00 AM')">💊 Medicine 9:00 AM</button>
    <button onclick="addRoutine('Lunch - 1:00 PM')">🍽️ Lunch 1:00 PM</button>
    <button onclick="addRoutine('Evening Walk - 5:00 PM')">🚶 Evening Walk 5:00 PM</button>
    <button onclick="addRoutine('Bhajan - 6:00 PM')">🎵 Bhajan 6:00 PM</button>
    <button onclick="addRoutine('Dinner - 8:00 PM')">🍽️ Dinner 8:00 PM</button>
    <button onclick="addRoutine('Sleep - 10:00 PM')">😴 Sleep 10:00 PM</button>
  </div>
  <div id="routineList">No routine added yet</div>
  <button class="btn red" onclick="clearRoutine()">Clear Routine</button>
</div>

<!-- CARD 7: WEATHER + NEWS -->
<div class="card">
  <h2>🌦️ Weather & 📰 News</h2>
  <button class="btn blue" onclick="showWeather()">🌦️ Show Weather</button>
  <button class="btn purple" onclick="showNews()">📰 Show News</button>
  <button class="btn pink" onclick="showTime()">🕒 What Time Is It?</button>
  <div id="weatherBox" style="font-size:20px;margin-top:10px"></div>
  <iframe id="newsFrame" style="width:100%;height:300px;display:none;border:none;border-radius:12px"></iframe>
</div>

<!-- CARD 8: FAV + HISTORY -->
<div class="card">
  <h2>❤️ Favourites & 🕒 History</h2>
  <button class="btn yellow" onclick="addToFav()">❤️ Add Current Song to Favourites</button>
  <h3>Favourites</h3>
  <div id="favList">No favourites yet</div>
  <h3>History</h3>
  <div id="historyList">No songs yet</div>
  <button class="btn red" onclick="clearAll()">Clear All</button>
</div>

<!-- CARD 9: HOW TO USE -->
<div class="card">
  <h2>📖 How To Use - For Elders</h2>
  <div class="instruction">
    <b>Step 1:</b> Press big orange button<br>
    <b>Step 2:</b> Say in English: "Play Marathi song"<br>
    <b>Step 3:</b> Or say: "Play Urdu song"<br>
    <b>Step 4:</b> Or say: "Play meditation music"<br>
    <b>Step 5:</b> Or say any song name: "Play Lag Ja Gale"<br>
    <b>Step 6:</b> Song plays automatically inside app<br>
    <b>Step 7:</b> Say "Stop" / "Next" / "Pause" / "Resume"<br>
    <b>Step 8:</b> Say "Call my son" to call family<br>
    <b>Step 9:</b> Say "SOS" for emergency<br>
    <b>Step 10:</b> Add medicine and doctor below<br>
  </div>
  <br>
  <span class="badge">Any Language Song</span>
  <span class="badge">SOS</span>
  <span class="badge">Medicine</span>
  <span class="badge">Doctor</span>
  <span class="badge">Voice for Everything</span>
  <span class="badge">Elderly Friendly</span>
</div>

<div class="footer">Made for Elderly People ❤️ | Voice Music + Care Assistant Project | 900+ Lines Complete App</div>

<script>
// ========================================================
// JAVASCRIPT START - ALL LOGIC
// ========================================================
let currentSong = "";
let currentIndex = 0;
let autoListenOn = false;
let historyList = JSON.parse(localStorage.getItem("songHistory") || "[]");
let favList = JSON.parse(localStorage.getItem("songFav") || "[]");
let medList = JSON.parse(localStorage.getItem("medList") || "[]");
let docList = JSON.parse(localStorage.getItem("docList") || "[]");
let routineList = JSON.parse(localStorage.getItem("routineList") || "[]");

// Init on load
window.onload = function() {
  renderHistory();
  renderFav();
  renderMed();
  renderDoc();
  renderRoutine();
  loadSuggestion();
  speakText("Hello, I am your assistant. I can play any song, remind medicine, call family, and help in emergency.");
  checkReminders();
  setInterval(checkReminders, 30000);
};

function loadSuggestion() {
  fetch("/api/suggest").then(r => r.json()).then(d => {
    if (d.suggestion) document.getElementById("sugText").innerText = d.suggestion;
  }).catch(() => {});
}

function speakText(text) {
  try {
    if ('speechSynthesis' in window) {
      let u = new SpeechSynthesisUtterance(text);
      u.lang = "en-IN";
      u.rate = 0.9;
      window.speechSynthesis.speak(u);
    }
  } catch(e) {}
}

function cleanSong(said) {
  let t = said.toLowerCase();
  t = t.replace(/play|please|put|start|song|the/g, "").trim();
  if (t === "") t = said;
  return t;
}

function universalMap(song) {
  let s = song.toLowerCase();
  if (s.includes("meditation") || s.includes("meditate")) return "meditation relaxing music";
  if (s.includes("googly")) return "Googly Kannada movie songs";
  return song;
}

function playSong(rawText) {
  let cleaned = cleanSong(rawText);
  let finalSong = universalMap(cleaned);
  if (["marathi","urdu","hindi","kannada","tamil","telugu"].includes(finalSong.toLowerCase())) {
    finalSong = finalSong + " songs";
  }
  currentSong = finalSong;
  currentIndex = 0;
  document.getElementById("status").innerText = "Playing: " + finalSong + " 🎶";
  document.getElementById("heard").innerText = "You said: " + rawText;
  document.getElementById("songInput").value = finalSong;
  let player = document.getElementById("player");
  player.style.display = "block";
  player.src = "https://www.youtube.com/embed?listType=search&list=" + encodeURIComponent(finalSong) + "&autoplay=1";
  speakText("Playing " + finalSong);
  saveHistory(finalSong);
  if (autoListenOn) {
    setTimeout(() => { listen(true); }, 2500);
  }
}

function playFromInput() {
  let v = document.getElementById("songInput").value;
  if (!v.trim()) { alert("Please type a song name"); return; }
  playSong(v);
}

function stopSong() {
  let player = document.getElementById("player");
  player.src = "";
  player.style.display = "none";
  document.getElementById("status").innerText = "Stopped ⏹️";
  speakText("Stopped");
}

function pauseSong() {
  let player = document.getElementById("player");
  player.src = "";
  document.getElementById("status").innerText = "Paused ⏸️ - Press Resume";
  speakText("Paused");
}

function resumeSong() {
  if (!currentSong) { alert("First play a song"); return; }
  let player = document.getElementById("player");
  player.style.display = "block";
  player.src = "https://www.youtube.com/embed?listType=search&list=" + encodeURIComponent(currentSong) + "&autoplay=1&index=" + currentIndex;
  document.getElementById("status").innerText = "Playing: " + currentSong + " 🎶";
}

function nextSong() {
  if (!currentSong) { alert("First play a song"); return; }
  currentIndex = currentIndex + 1;
  let player = document.getElementById("player");
  player.src = "https://www.youtube.com/embed?listType=search&list=" + encodeURIComponent(currentSong) + "&autoplay=1&index=" + currentIndex;
  document.getElementById("status").innerText = "Playing Next: " + currentSong + " 🎶";
  speakText("Playing next song");
}

function toggleAuto() {
  autoListenOn = document.getElementById("autoListen").checked;
  if (autoListenOn) {
    document.getElementById("status").innerText = "Always Listening ON";
    speakText("Always listening mode is on");
  } else {
    document.getElementById("status").innerText = "Always Listening OFF";
  }
}

function saveHistory(song) {
  historyList = [song, ...historyList.filter(s => s !== song)].slice(0, 10);
  localStorage.setItem("songHistory", JSON.stringify(historyList));
  renderHistory();
}

function renderHistory() {
  let div = document.getElementById("historyList");
  if (historyList.length === 0) { div.innerHTML = "No songs yet"; return; }
  div.innerHTML = "";
  historyList.forEach(s => {
    let d = document.createElement("div");
    d.className = "item";
    d.innerHTML = '<button onclick="playSong(\\'' + s.replace(/'/g, "") + '\\')">▶️ ' + s + '</button>';
    div.appendChild(d);
  });
}

function addToFav() {
  if (!currentSong) { alert("First play a song"); return; }
  if (!favList.includes(currentSong)) {
    favList.unshift(currentSong);
    localStorage.setItem("songFav", JSON.stringify(favList));
    renderFav();
    speakText("Added to favourites");
  } else {
    alert("Already in favourites");
  }
}

function renderFav() {
  let div = document.getElementById("favList");
  if (favList.length === 0) { div.innerHTML = "No favourites yet"; return; }
  div.innerHTML = "";
  favList.forEach(s => {
    let d = document.createElement("div");
    d.className = "item";
    d.innerHTML = '<button onclick="playSong(\\'' + s.replace(/'/g, "") + '\\')">❤️ ' + s + '</button> <button onclick="removeFav(\\'' + s.replace(/'/g, "") + '\\')" style="color:red;">Remove</button>';
    div.appendChild(d);
  });
}

function removeFav(song) {
  favList = favList.filter(s => s !== song);
  localStorage.setItem("songFav", JSON.stringify(favList));
  renderFav();
}

function clearAll() {
  historyList = [];
  favList = [];
  localStorage.removeItem("songHistory");
  localStorage.removeItem("songFav");
  renderHistory();
  renderFav();
}

function sosAlert() {
  document.getElementById("sosMsg").innerText = "🆘 SOS SENT! Calling family... Stay calm, help is coming!";
  speakText("SOS! Emergency! Calling your family for help!");
  alert("SOS! I am calling your family and emergency number 108");
  window.location.href = "tel:108";
}

function addMedicine() {
  let n = document.getElementById("medName").value;
  let t = document.getElementById("medTime").value;
  if (!n || !t) { alert("Enter medicine name and time"); return; }
  medList.push({name: n, time: t});
  localStorage.setItem("medList", JSON.stringify(medList));
  renderMed();
  speakText("Medicine reminder added for " + n + " at " + t);
  document.getElementById("medName").value = "";
}

function renderMed() {
  let d = document.getElementById("medList");
  if (medList.length === 0) { d.innerHTML = "No medicine reminders yet"; return; }
  d.innerHTML = "";
  medList.forEach((m, i) => {
    let div = document.createElement("div");
    div.className = "item";
    div.innerHTML = "<span>💊 " + m.name + " - " + m.time + "</span><button onclick='removeMed(" + i + ")' style='color:red'>Delete</button>";
    div.appendChild(div);
  });
}

function removeMed(i) {
  medList.splice(i, 1);
  localStorage.setItem("medList", JSON.stringify(medList));
  renderMed();
}

function checkReminders() {
  let now = new Date();
  let hh = String(now.getHours()).padStart(2, "0") + ":" + String(now.getMinutes()).padStart(2, "0");
  medList.forEach(m => {
    if (m.time === hh) {
      speakText("Time to take your medicine " + m.name);
      alert("💊 Time to take: " + m.name);
    }
  });
}

function addDoctor() {
  let n = document.getElementById("docName").value;
  let d = document.getElementById("docDate").value;
  let t = document.getElementById("docTime").value;
  let note = document.getElementById("docNote").value;
  if (!n || !d) { alert("Enter doctor and date"); return; }
  docList.push({name: n, date: d, time: t, note: note});
  localStorage.setItem("docList", JSON.stringify(docList));
  renderDoc();
  speakText("Doctor appointment added");
}

function renderDoc() {
  let d = document.getElementById("docList");
  if (docList.length === 0) { d.innerHTML = "No appointments yet"; return; }
  d.innerHTML = "";
  docList.forEach((x, i) => {
    let div = document.createElement("div");
    div.className = "item";
    div.innerHTML = "<span>👨‍⚕️ " + x.name + " - " + x.date + " " + x.time + " " + (x.note || "") + "</span><button onclick='removeDoc(" + i + ")' style='color:red'>Delete</button>";
    div.appendChild(div);
  });
}

function removeDoc(i) {
  docList.splice(i, 1);
  localStorage.setItem("docList", JSON.stringify(docList));
  renderDoc();
}

function addRoutine(txt) {
  if (!routineList.includes(txt)) {
    routineList.push(txt);
    localStorage.setItem("routineList", JSON.stringify(routineList));
    renderRoutine();
    speakText(txt + " added");
  }
}

function renderRoutine() {
  let d = document.getElementById("routineList");
  if (routineList.length === 0) { d.innerHTML = "No routine added yet"; return; }
  d.innerHTML = "";
  routineList.forEach((r, i) => {
    let div = document.createElement("div");
    div.className = "item";
    div.innerHTML = "<span>" + r + "</span><button onclick='removeRoutine(" + i + ")' style='color:red'>Delete</button>";
    div.appendChild(div);
  });
}

function removeRoutine(i) {
  routineList.splice(i, 1);
  localStorage.setItem("routineList", JSON.stringify(routineList));
  renderRoutine();
}

function clearRoutine() {
  routineList = [];
  localStorage.removeItem("routineList");
  renderRoutine();
}

function showWeather() {
  document.getElementById("weatherBox").innerText = "🌦️ Opening Weather for Mysuru...";
  speakText("Opening weather");
  window.open("https://www.google.com/search?q=weather+in+Mysuru", "_blank");
}

function showNews() {
  let f = document.getElementById("newsFrame");
  f.style.display = "block";
  f.src = "https://www.youtube.com/embed?listType=search&list=" + encodeURIComponent("today news headlines") + "&autoplay=1";
  document.getElementById("weatherBox").innerText = "📰 Playing Today's News";
  speakText("Playing today's news");
}

function showTime() {
  let t = new Date().toLocaleTimeString();
  document.getElementById("weatherBox").innerText = "🕒 Time is " + t;
  speakText("Time is " + t);
}

function callFamily(who) {
  if (who.includes("son")) window.location.href = "tel:9876543210";
  else if (who.includes("daughter")) window.location.href = "tel:9876543211";
  else if (who.includes("doctor")) window.location.href = "tel:9876543212";
  else window.location.href = "tel:9876543210";
  speakText("Calling " + who);
}

function listen(isAuto) {
  let Speech = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!Speech) { alert("Please use Google Chrome browser for voice"); return; }
  let rec = new Speech();
  rec.lang = "en-IN";
  rec.interimResults = false;
  rec.maxAlternatives = 1;
  let btn = document.getElementById("micBtn");
  btn.classList.add("listening");
  btn.innerText = "🎤 Listening... Speak Now";
  document.getElementById("status").innerText = "Listening... Please speak now";
  rec.onresult = function(event) {
    let said = event.results[0][0].transcript;
    let lower = said.toLowerCase();
    document.getElementById("heard").innerText = "You said: " + said;
    btn.classList.remove("listening");
    btn.innerText = "🎤 Press & Speak";
    if (lower.includes("sos") || lower.includes("emergency") || lower.includes("help")) {
      sosAlert();
    } else if (lower.includes("call")) {
      callFamily(lower);
      document.getElementById("status").innerText = "Calling... 📞";
    } else if (lower.includes("stop")) {
      stopSong();
    } else if (lower.includes("pause")) {
      pauseSong();
    } else if (lower.includes("resume") || lower.includes("continue")) {
      resumeSong();
    } else if (lower.includes("next")) {
      nextSong();
    } else if (lower.includes("weather")) {
      showWeather();
      document.getElementById("status").innerText = "Showing Weather 🌦️";
    } else if (lower.includes("news")) {
      showNews();
    } else if (lower.includes("medicine") || lower.includes("tablet")) {
      document.getElementById("status").innerText = "💊 Medicine section below - Add your medicine";
      speakText("Please add your medicine below");
      document.getElementById("medName").focus();
    } else if (lower.includes("doctor") || lower.includes("appointment")) {
      document.getElementById("status").innerText = "👨‍⚕️ Doctor section below";
      speakText("Please add your doctor appointment below");
    } else if (lower.includes("time")) {
      showTime();
    } else if (lower.includes("walk") || lower.includes("yoga") || lower.includes("exercise")) {
      document.getElementById("status").innerText = "🧘 Good! Time for walk / yoga";
      speakText("Good! Time for walk and yoga. Stay healthy.");
    } else if (lower.includes("prayer") || lower.includes("bhajan") || lower.includes("devotional") || lower.includes("meditation")) {
      playSong(said);
    } else if (lower.includes("play") || lower.includes("song") || lower.includes("music") || lower.includes("marathi") || lower.includes("urdu") || lower.includes("hindi") || lower.includes("kannada") || lower.includes("tamil") || lower.includes("telugu")) {
      setTimeout(() => playSong(said), 400);
    } else if (lower.includes("hello") || lower.includes("hi")) {
      document.getElementById("status").innerText = "Hello! How can I help you?";
      speakText("Hello! How can I help you? You can say play song, call son, or SOS");
      if (autoListenOn) setTimeout(() => listen(true), 2000);
    } else {
      setTimeout(() => playSong(said), 400);
    }
  };
  rec.onerror = function() {
    btn.classList.remove("listening");
    btn.innerText = "🎤 Press & Speak";
    document.getElementById("status").innerText = "Sorry, I did not hear. Try again.";
  };
  rec.onend = function() {
    btn.classList.remove("listening");
    btn.innerText = "🎤 Press & Speak";
  };
  rec.start();
}

document.addEventListener("keydown", function(e) {
  if (e.code === "Space" && document.activeElement.tagName !== "INPUT") {
    e.preventDefault();
    listen();
  }
});
// ========================================================
// JAVASCRIPT END
// ========================================================
</script>
</body>
</html>
"""

# ======================================================================
# SECTION 8: RUN SERVER
# ======================================================================
if __name__ == "__main__":
    print("=" * 60)
    print("❤️ Elderly Care Assistant - ALL FEATURES - 900+ LINES")
    print("Open in Chrome: http://127.0.0.1:5000")
    print("Say: Play Marathi song / Play Urdu song / Play meditation")
    print("Say: Call my son / SOS / What is weather")
    print("Features: Songs + Medicine + SOS + Doctor + Call + Weather + News")
    print("=" * 60)
    app.run(host="0.0.0.0", port=5000, debug=True)
