import os
import telebot
import datetime
import pytz
from countryinfo import CountryInfo
from flask import Flask
import threading

# ⚠️ توکن ربات کشورها (فارسی/انگلیسی)
TOKEN = '9018972906:AAHwzFVnX5iV0NEemBFotpFEWqF5t9p38iU'
bot = telebot.TeleBot(TOKEN)

app = Flask(__name__)

@app.route('/')
def home():
    return "Country Bot is running!"

def run_flask():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

PERSIAN_TO_ENGLISH = {
    "ایران": "Iran", "آلمان": "Germany", "فرانسه": "France", "ایتالیا": "Italy",
    "ژاپن": "Japan", "چین": "China", "روسیه": "Russia", "ترکیه": "Turkey",
    "انگلیس": "United Kingdom", "آمریکا": "United States", "برزیل": "Brazil",
    "کانادا": "Canada", "استرالیا": "Australia", "هند": "India",
    "عربستان": "Saudi Arabia", "امارات": "United Arab Emirates", "عراق": "Iraq",
    "افغانستان": "Afghanistan", "پاکستان": "Pakistan", "اسپانیا": "Spain",
    "هلند": "Netherlands", "سوئد": "Sweden", "نروژ": "Norway", "مکزیک": "Mexico",
    "آرژانتین": "Argentina", "کره جنوبی": "South Korea", "کره شمالی": "North Korea",
    "مصر": "Egypt", "سوئیس": "Switzerland", "اتریش": "Austria", "بلژیک": "Belgium",
    "پرتغال": "Portugal", "یونان": "Greece", "لهستان": "Poland", "اوکراین": "Ukraine",
    "سوریه": "Syria", "تونس": "Tunisia", "الجزایر": "Algeria", "مراکش": "Morocco",
    "لیبی": "Libya", "لبنان": "Lebanon", "اردن": "Jordan", "کویت": "Kuwait",
    "قطر": "Qatar", "عمان": "Oman", "بحرین": "Bahrain", "یمن": "Yemen",
    "سودان": "Sudan", "اتیوپی": "Ethiopia", "سنگاپور": "Singapore",
    "مالزی": "Malaysia", "اندونزی": "Indonesia", "تایلند": "Thailand",
    "ویتنام": "Vietnam", "فیلیپین": "Philippines", "نیوزیلند": "New Zealand",
    "فنلاند": "Finland", "دانمارک": "Denmark", "ایسلند": "Iceland",
    "ایرلند": "Ireland", "مجارستان": "Hungary", "چک": "Czech Republic",
    "رومانی": "Romania", "بلغارستان": "Bulgaria", "صربستان": "Serbia",
    "کرواسی": "Croatia", "نیجریه": "Nigeria", "کنیا": "Kenya",
    "آفریقای جنوبی": "South Africa", "غنا": "Ghana", "سنگال": "Senegal",
    "کلمبیا": "Colombia", "پرو": "Peru", "شیلی": "Chile", "ونزوئلا": "Venezuela",
    "اروگوئه": "Uruguay",
}

def get_country_info(country_name):
    name_clean = country_name.strip()

    if name_clean in PERSIAN_TO_ENGLISH:
        name_clean = PERSIAN_TO_ENGLISH[name_clean]

    try:
        c = CountryInfo(name_clean)
        data = c.info()
    except Exception:
        return (
            "❌ اطلاعاتی پیدا نشد. لطفاً نام کشور را به انگلیسی یا فارسی وارد کنید.\n"
            "مثال: Iran یا ایران\n\n"
            "❌ Country not found. Please enter a valid name.\n"
            "Example: Iran or ایران"
        )

    capital = data.get('capital', 'Unknown')
    population = data.get('population', 'Unknown')
    currencies = data.get('currencies', [])
    currency = currencies[0] if currencies else 'Unknown'

    timezones = data.get('timezoneNames', [])
    local_time = "Unknown"
    if timezones:
        try:
            tz = pytz.timezone(timezones[0])
            local_time = datetime.datetime.now(tz).strftime("%Y-%m-%d %H:%M")
        except:
            pass

    pop_str = f"{population:,}" if isinstance(population, int) else str(population)

    result = (
        f"🌍 کشور: {name_clean.capitalize()}\n"
        f"🏛 پایتخت: {capital}\n"
        f"👥 جمعیت: {pop_str}\n"
        f"💰 واحد پول: {currency}\n"
        f"🕒 ساعت محلی: {local_time}\n\n"
        f"🌍 Country: {name_clean.capitalize()}\n"
        f"🏛 Capital: {capital}\n"
        f"👥 Population: {pop_str}\n"
        f"💰 Currency: {currency}\n"
        f"🕒 Local Time: {local_time}"
    )
    return result

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(
        message,
        "سلام! 👋\n"
        "نام یک کشور را به انگلیسی یا فارسی بفرست (مثلاً Iran یا ایران).\n\n"
        "📋 برای دیدن لیست کشورها: /list\n\n"
        "Hello! 👋\n"
        "Send the name of a country in English or Persian (e.g., Iran).\n\n"
        "📋 To view the list of countries: /list"
    )

@bot.message_handler(commands=['list'])
def send_list(message):
    countries = list(PERSIAN_TO_ENGLISH.keys())
    half = (len(countries) + 1) // 2
    col1 = countries[:half]
    col2 = countries[half:]

    text = "📋 لیست کشورهای پشتیبانی‌شده (فارسی):\n\n"
    for i in range(half):
        left = col1[i]
        right = col2[i] if i < len(col2) else ""
        text += f"🔹 {left}"
        if right:
            text += f"   🔹 {right}"
        text += "\n"

    text += "\n💡 نام انگلیسی کشورها هم پشتیبانی می‌شه (مثلاً Iran)."
    text += "\n\n📋 Supported countries (English names work too):\n"
    text += "Example: Iran, Germany, Japan, Brazil, ..."
    bot.reply_to(message, text)

@bot.message_handler(func=lambda message: True)
def handle_country(message):
    msg = bot.reply_to(message, "🔍 در حال جستجو...\n🔍 Searching...")
    info = get_country_info(message.text.strip())
    bot.edit_message_text(chat_id=message.chat.id, message_id=msg.message_id, text=info)

if __name__ == "__main__":
    threading.Thread(target=run_flask).start()
    print("✅ ربات کشورها (فارسی/انگلیسی) روشن شد!")
    bot.infinity_polling()
