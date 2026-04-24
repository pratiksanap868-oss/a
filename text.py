# ==========================================================
# GOD MODE SAGE / JARVIS AI - FINAL ALL IN ONE FILE
# Voice + Typing + Code Generator + Music + Live Facts
# Open Any Website + Device Control + Market AI
# Python / HTML / JS / Java / SQL Code by Voice or Type
# ==========================================================

# INSTALL:
# pip install streamlit pyttsx3 SpeechRecognition pyautogui requests
# pip install pandas numpy yfinance pandas-ta finta vectorbt plotly
# pip install ollama psutil

# INSTALL OLLAMA:
# https://ollama.com/download
# then run:
# ollama run llama3

# RUN:
# streamlit run sage.py

# ==========================================================
# IMPORTS
# ==========================================================
import streamlit as st
import pyttsx3
import speech_recognition as sr
import pyautogui
import requests
import webbrowser
import threading
import yt_dlp
import time
import subprocess
import psutil
import os

import pandas as pd
import numpy as np
import yfinance as yf
import pandas_ta as ta
from finta import TA
import vectorbt as vbt
import plotly.graph_objects as go

try:
    import ollama
    OLLAMA_OK = True
except:
    OLLAMA_OK = False

# ==========================================================
# PAGE
# ==========================================================
st.set_page_config(layout="wide", page_title="God Mode Sage AI")
st.title("🔥 God Mode Sage / Jarvis AI")

# ==========================================================
# SESSION
# ==========================================================
if "voice_on" not in st.session_state:
    st.session_state.voice_on = False

if "memory" not in st.session_state:
    st.session_state.memory = []

if "last_voice" not in st.session_state:
    st.session_state.last_voice = ""

if "last_reply" not in st.session_state:
    st.session_state.last_reply = ""

# ==========================================================
# VOICE ENGINE
# ==========================================================
engine = pyttsx3.init()
engine.setProperty("rate", 180)

def speak(text):
    try:
        engine.say(str(text))
        engine.runAndWait()
    except:
        pass

# ==========================================================
# LISTEN
# ==========================================================
def listen():

    r = sr.Recognizer()

    try:
        with sr.Microphone() as source:
            audio = r.listen(source, timeout=5, phrase_time_limit=8)

        q = r.recognize_google(audio, language="en-in")
        return q.lower()

    except:
        return ""

# ==========================================================
# LIVE FACT SEARCH
# ==========================================================
def live_search(q):

    try:
        url = "https://api.duckduckgo.com/?q=" + q + "&format=json"
        r = requests.get(url, timeout=8).json()

        if r.get("AbstractText"):
            return r["AbstractText"]

        if r.get("Heading"):
            return r["Heading"]

        return "No live result found."

    except:
        return "Unable to fetch facts."

# ==========================================================
# OLLAMA MODEL CHAT
# ==========================================================
def ask_model(prompt):

    if not OLLAMA_OK:
        return "Install ollama python package."

    try:

        r = ollama.chat(
            model="llama3",
            messages=[
                {
                    "role":"system",
                    "content":
                    "You are Sage AI / Jarvis. "
                    "Helpful, intelligent, expert coder."
                },
                {
                    "role":"user",
                    "content":prompt
                }
            ]
        )

        return r["message"]["content"]

    except:
        return "Run: ollama run llama3"

# ==========================================================
# MUSIC
# ==========================================================
def play_music(song):

    url = (
        "https://www.youtube.com/results?search_query=" +
        song.replace(" ","+")
    )

    webbrowser.open(url)

# ==========================================================
# OPEN WEBSITE
# ==========================================================
def open_site(name):

    try:
        webbrowser.open(
            "https://www." + name.replace(" ","") + ".com"
        )
    except:
        webbrowser.open(
            "https://google.com/search?q=" +
            name.replace(" ","+")
        )

# ==========================================================
# APP CONTROL
# ==========================================================
def open_app(name):
    try:
        subprocess.Popen(f"start {name}", shell=True)
    except:
        pass

def close_app(name):

    for p in psutil.process_iter():
        try:
            if name.lower() in p.name().lower():
                p.kill()
        except:
            pass

# ==========================================================
# MARKET DATA
# ==========================================================
@st.cache_data(ttl=600)
def get_data(sym):

    try:

        df = yf.download(
            sym,
            period="60d",
            interval="1h",
            progress=False,
            threads=False,
            auto_adjust=False
        )

        df.dropna(inplace=True)
        return df

    except:
        return pd.DataFrame()

# ==========================================================
# MARKET SIGNAL
# ==========================================================
def market_signal(sym):

    try:

        df = get_data(sym)

        if df.empty:
            return "No market data."

        df["EMA20"] = ta.ema(df["Close"],20)
        df["EMA50"] = ta.ema(df["Close"],50)
        df["RSI"] = ta.rsi(df["Close"],14)

        macd = ta.macd(df["Close"])

        if macd is not None and not macd.empty:
            df["MACD"] = macd.iloc[:,0]
            df["MACDS"] = macd.iloc[:,1]
        else:
            df["MACD"] = 0
            df["MACDS"] = 0

        df["ATR"] = ta.atr(
            df["High"],
            df["Low"],
            df["Close"],
            14
        )

        # FINTA
        df2 = df.copy()
        df2.columns = [c.lower() for c in df2.columns]

        try:
            fmacd = TA.MACD(df2)
            df["F_MACD"] = fmacd["MACD"].values
            df["F_SIGNAL"] = fmacd["SIGNAL"].values
        except:
            df["F_MACD"] = 0
            df["F_SIGNAL"] = 0

        df.dropna(inplace=True)

        row = df.iloc[-1]

        # VECTORBT
        try:
            entries = df["EMA20"] > df["EMA50"]
            exits = df["EMA20"] < df["EMA50"]

            pf = vbt.Portfolio.from_signals(
                close=df["Close"],
                entries=entries,
                exits=exits
            )

            wr = round(float(pf.trades.win_rate())*100,2)

        except:
            wr = 50

        prob = 50

        if row["EMA20"] > row["EMA50"]:
            prob += 10
        else:
            prob -= 10

        if row["RSI"] > 55:
            prob += 10
        elif row["RSI"] < 45:
            prob -= 10

        if row["MACD"] > row["MACDS"]:
            prob += 10
        else:
            prob -= 10

        if row["F_MACD"] > row["F_SIGNAL"]:
            prob += 5

        if wr > 55:
            prob += 5

        prob = max(1,min(99,round(prob)))

        price = round(float(row["Close"]),2)
        atr = float(row["ATR"])

        if prob >= 70:
            sig = "BUY"
            target = round(price + atr,2)

        elif prob <= 30:
            sig = "SELL"
            target = round(price - atr,2)

        else:
            sig = "HOLD"
            target = price

        return f"{sym} {sig} | Price {price} | Target {target} | Probability {prob}%"

    except:
        return "Market engine error."

# ==========================================================
# MAIN AI ENGINE
# ==========================================================
def ask_ai(q):

    q = q.lower()

    # -----------------------------------
    # CODE GENERATOR
    # -----------------------------------
    if any(x in q for x in [
        "python code",
        "html code",
        "javascript code",
        "java code",
        "sql code",
        "create code",
        "make code"
    ]):
        return ask_model(q)

    # -----------------------------------
    # MUSIC
    # -----------------------------------
    if q.startswith("play "):
        song = q.replace("play ","")
        play_music(song)
        return "Playing " + song

    if "pause music" in q:
        pyautogui.press("playpause")
        return "Paused"

    if "next song" in q:
        pyautogui.press("nexttrack")
        return "Next song"

    if "previous song" in q:
        pyautogui.press("prevtrack")
        return "Previous song"

    # -----------------------------------
    # WEBSITE
    # -----------------------------------
    if q.startswith("open "):
        item = q.replace("open ","")
        open_site(item)
        return "Opening " + item

    # -----------------------------------
    # APPS
    # -----------------------------------
    if q.startswith("start app "):
        app = q.replace("start app ","")
        open_app(app)
        return "Opening app " + app

    if q.startswith("close app "):
        app = q.replace("close app ","")
        close_app(app)
        return "Closing " + app

    # -----------------------------------
    # DEVICE CONTROL
    # -----------------------------------
    if "volume up" in q:
        for _ in range(5):
            pyautogui.press("volumeup")
        return "Volume increased"

    if "volume down" in q:
        for _ in range(5):
            pyautogui.press("volumedown")
        return "Volume decreased"

    if "mute" in q:
        pyautogui.press("volumemute")
        return "Muted"

    if "click" in q:
        pyautogui.click()
        return "Clicked"

    # -----------------------------------
    # MARKET
    # -----------------------------------
    if "nifty" in q:
        return market_signal("^NSEI")

    if "banknifty" in q:
        return market_signal("^NSEBANK")

    if "bitcoin" in q or "btc" in q:
        return market_signal("BTC-USD")

    if "ethereum" in q or "eth" in q:
        return market_signal("ETH-USD")

    if "gold" in q:
        return market_signal("GC=F")

    # -----------------------------------
    # LIVE FACTS
    # -----------------------------------
    if any(x in q for x in [
        "who is",
        "what is",
        "latest",
        "news",
        "today",
        "when",
        "price"
    ]):
        return live_search(q)

    # -----------------------------------
    # NORMAL AI CHAT
    # -----------------------------------
    return ask_model(q)

# ==========================================================
# VOICE LOOP
# ==========================================================
def voice_loop():

    while st.session_state.get("voice_on", False):

        q = listen()

        if q:

            ans = ask_ai(q)

            st.session_state.last_voice = q
            st.session_state.last_reply = ans

            speak(ans)

        time.sleep(1)

# ==========================================================
# UI TOP
# ==========================================================
a,b,c,d = st.columns(4)

with a:
    if st.button("🎤 Start Voice"):
        if not st.session_state.voice_on:
            st.session_state.voice_on = True
            threading.Thread(
                target=voice_loop,
                daemon=True
            ).start()

with b:
    if st.button("⛔ Stop Voice"):
        st.session_state.voice_on = False

with c:
    user_q = st.text_input("Type Command / Ask AI")

with d:
    if st.button("▶ Run"):
        if user_q.strip():
            ans = ask_ai(user_q)
            st.success(ans)
            speak(ans)

# ==========================================================
# QUICK CONTROLS
# ==========================================================
st.subheader("⚡ Quick Controls")

x1,x2,x3,x4,x5 = st.columns(5)

with x1:
    if st.button("🔊 Up"):
        for _ in range(5):
            pyautogui.press("volumeup")

with x2:
    if st.button("🔉 Down"):
        for _ in range(5):
            pyautogui.press("volumedown")

with x3:
    if st.button("🔇 Mute"):
        pyautogui.press("volumemute")

with x4:
    if st.button("⏯ Music"):
        pyautogui.press("playpause")

with x5:
    if st.button("📷 Shot"):
        img = pyautogui.screenshot()
        img.save("shot.png")

# ==========================================================
# LAST VOICE
# ==========================================================
if st.session_state.last_voice:
    st.info("🎤 Heard: " + st.session_state.last_voice)

if st.session_state.last_reply:
    st.success("🤖 Reply: " + st.session_state.last_reply)

# ==========================================================
# MARKET PANEL
# ==========================================================
asset = st.selectbox(
    "Live Market Asset",
    ["BTC-USD","ETH-USD","GC=F","^NSEI","^NSEBANK"]
)

st.info(market_signal(asset))

# ==========================================================
# CHART
# ==========================================================
df = get_data(asset)

if not df.empty:

    fig = go.Figure()

    fig.add_trace(go.Candlestick(
        x=df.index,
        open=df["Open"],
        high=df["High"],
        low=df["Low"],
        close=df["Close"]
    ))

    fig.update_layout(
        height=650,
        xaxis_rangeslider_visible=False
    )

    st.plotly_chart(fig, use_container_width=True)

# ==========================================================
# HELP
# ==========================================================
st.info("""
Try Voice or Type:

python code factorial
html code login page
javascript code calculator
play arijit singh songs
pause music
open youtube
bitcoin
nifty
what is ai
latest india news
volume up
start app chrome
close app chrome
""")