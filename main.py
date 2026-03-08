import telebot
from telebot import types
import requests
import time
from datetime import datetime, timedelta
import pytz
import threading
from flask import Flask

server = Flask('')
@server.route('/')
def home(): return "Online"
def run_flask(): server.run(host='0.0.0.0', port=8080)

API_KEY = 'QG9Y9R9G8G9G9G9G' 
TOKEN = '8277962417:AAG0ZCYm_fHA1CvKv9eCR7u2e5colToqE3o'
bot = telebot.TeleBot(TOKEN)
BD_TZ = pytz.timezone('Asia/Dhaka')
OWNER_NAME = "Milon Bos"

FOREX_PAIRS = {'EUR/USD': ('EUR', 'USD'), 'GBP/USD': ('GBP', 'USD'), 'USD/JPY': ('USD', 'JPY')}
selected_pair = {}

def get_analysis(f, t):
    try:
        data = requests.get(f"https://www.alphavantage.co/query?function=FX_INTRADAY&from_symbol={f}&to_symbol={t}&interval=1min&apikey={API_KEY}&outputsize=compact").json()
        series = data.get("Time Series FX (1min)")
        if not series: return None, None
        latest = list(series.keys())[0]
        o, c = float(series[latest]['1. open']), float(series[latest]['4. close'])
        return ("UP 🟢" if c > o else "DOWN 🔴"), c
    except: return None, None

def signal_checker():
    while True:
        now = datetime.now(BD_TZ)
        if now.second == 45:
            for chat_id, pair in list(selected_pair.items()):
                if pair:
                    f, t = FOREX_PAIRS[pair]
                    sig, prc = get_analysis(f, t)
                    if sig:
                        nt = (now + timedelta(seconds=15)).strftime('%I:%M %p')
                        bot.send_message(chat_id, f"🔔 **অ্যালার্ম: ১৫ সেকেন্ড বাকি!**\n🚀 **পরবর্তী ক্যান্ডেল:** {nt} মিনিটে **{sig}**\n👑 **মালিক:** {OWNER_NAME}")
            time.sleep(1)
        time.sleep(0.5)

@bot.message_handler(commands=['start'])
def welcome(message):
    markup = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    btns = [types.KeyboardButton(p) for p in FOREX_PAIRS.keys()]
    markup.add(*btns)
    bot.send_message(message.chat.id, f"👑 {OWNER_NAME} অটো বট!", reply_markup=markup)

@bot.message_handler(func=lambda m: m.text in FOREX_PAIRS)
def pair_set(message):
    selected_pair[message.chat.id] = message.text
    bot.send_message(message.chat.id, f"✅ {message.text} সেট হয়েছে।")

if __name__ == "__main__":
    threading.Thread(target=run_flask).start()
    threading.Thread(target=signal_checker, daemon=True).start()
    bot.infinity_polling()
