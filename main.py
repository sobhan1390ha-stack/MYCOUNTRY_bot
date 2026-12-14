import os
import telebot
import datetime
import pytz
from countryinfo import CountryInfo
from flask import Flask
import threading

# ⚠️ توکن ربات جدید (@itsmycountry_bot) را اینجا بگذارید
TOKEN = '9018972906:AAHwzFVnX5iV0NEemBFotpFEWqF5t9p38iU'
bot = telebot.TeleBot(TOKEN)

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

app = Flask(__name__)

@app.route('/')
def home():
    return "MyCountry Bot is running!"

def run_flask():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

def get_country_info(country_name):
    name_clean = country_name.strip()

    if name_clean in PERSIAN_TO_ENGLISH:
        name_clean = PERSIAN_TO_ENGLISH[name_clean]

    try:
        c = CountryInfo(name_clean)
        data = c.info()
    except Exception:
        return "❌ اطلاعاتی پیدا نشد.\nلطفاً نام کشور را به انگلیسی یا فارسی وارد کنید.\nمثال: Iran یا ایران"

    capital = data.get('capital', 'نامشخص')
    population = data.get('population', 'نامشخص')
    currencies = data.get('currencies', [])
    currency = currencies[0] if currencies else 'نامشخص'

    # کد دو حرفی کشور برای پرچم
    country_code = data.get('ISO', {}).get('alpha2', '').lower()
    flag_url = f"https://flagcdn.com/w320/{country_code}.png" if country_code else None

    timezones = data.get('timezoneNames', [])
    local_time = "نامشخص"
    if timezones:
        try:
            tz = pytz.timezone(timezones[0])
            local_time = datetime.datetime.now(tz).strftime("%Y-%m-%d ساعت %H:%M")
        except:
            pass

    result = f"🌍 کشور: {country_name.capitalize()}\n"
    result += f"🏛️ پایتخت: {capital}\n"
    result += f"👥 جمعیت: {population:,}\n" if isinstance(population, int) else f"👥 جمعیت: {population}\n"
    result += f"💰 واحد پول: {currency}\n"
    result += f"🕒 ساعت محلی: {local_time}"
    return result, flag_url

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(
        message,
        "سلام! 👋\n"
        "نام یک کشور را به انگلیسی یا فارسی بفرست (مثلاً Iran یا ایران).\n\n"
        "📋 برای دیدن لیست کشورها: /list"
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
    bot.reply_to(message, text)

@bot.message_handler(func=lambda message: True)
def handle_country(message):
    msg = bot.reply_to(message, "🔍 در حال جستجو...")
    info, flag_url = get_country_info(message.text.strip())
    
    if flag_url:
        try:
            bot.send_photo(
                chat_id=message.chat.id,
                photo=flag_url,
                caption=info,
                reply_to_message_id=message.message_id
            )
            bot.delete_message(chat_id=message.chat.id, message_id=msg.message_id)
        except Exception:
            bot.edit_message_text(chat_id=message.chat.id, message_id=msg.message_id, text=info)
    else:
        bot.edit_message_text(chat_id=message.chat.id, message_id=msg.message_id, text=info)

if __name__ == "__main__":
    threading.Thread(target=run_flask).start()
    print("✅ ربات کشورها (با پرچم) روشن شد!")
    bot.infinity_polling()
