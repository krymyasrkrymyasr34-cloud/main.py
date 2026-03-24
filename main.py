import telebot
from telebot import types
from threading import Thread
from flask import Flask

# --- تشغيل السيرفر للبقاء أونلاين 24 ساعة ---
app = Flask('')
@app.route('/')
def home(): return "Joker Factory is Live!"
def run(): app.run(host='0.0.0.0', port=8080)

# --- بيانات المصنع (بياناتك الحقيقية) ---
TOKEN = '8377623323:AAHRc-i8COs-Y60bgjK7dlZbU3xYDBzIo1Q'
ADMIN_ID = 7767236174  # الأيدي بتاعك اللي لسه جايبه
factory_bot = telebot.TeleBot(TOKEN)

# --- دالة تشغيل البوتات الفرعية ---
def start_sub_bot(bot_token, owner_id, trigger_name):
    try:
        sub_bot = telebot.TeleBot(bot_token)
        
        @sub_bot.message_handler(commands=['start', 'setting'])
        def sub_start(message):
            if message.from_user.id == owner_id:
                markup = types.InlineKeyboardMarkup()
                markup.add(types.InlineKeyboardButton("🚫 طرد (بالرد)", callback_data="kick_info"))
                sub_bot.reply_to(message, f"👑 أهلاً بك يا مطور البوت.\nاسم الرد: {trigger_name}\n\nيمكنك طرد أي شخص بالرد عليه بكلمة 'طرد'.", reply_markup=markup)

        @sub_bot.message_handler(func=lambda m: True)
        def handle_all(message):
            if not message.text: return
            if trigger_name in message.text:
                sub_bot.reply_to(message, f"نعم يا غالي، أنا في الخدمة!")
            # أوامر الإدارة للمطور الفرعي
            if message.text == "طرد" and message.reply_to_message and message.from_user.id == owner_id:
                try:
                    sub_bot.kick_chat_member(message.chat.id, message.reply_to_message.from_user.id)
                    sub_bot.reply_to(message, "✅ تم الطرد بنجاح.")
                except: pass
            # حماية الروابط
            if ("t.me/" in message.text or "http" in message.text) and message.from_user.id != owner_id:
                try: sub_bot.delete_message(message.chat.id, message.message_id)
                except: pass

        sub_bot.polling(non_stop=True)
    except: pass

# --- لوحة تحكم الجوكر (أنت فقط) ---
@factory_bot.message_handler(commands=['admin'])
def admin_panel(message):
    if message.from_user.id == ADMIN_ID:
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("📢 إذاعة للمستخدمين", callback_data="bc"))
        factory_bot.send_message(message.chat.id, "🛠️ لوحة تحكم مدير المصنع (الجوكر):", reply_markup=markup)

@factory_bot.message_handler(commands=['start'])
def welcome(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("🏗️ صنع بوت حماية")
    factory_bot.reply_to(message, "🛡️ مرحباً بك في مصنع الجوكر المطور\n\nاضغط على الزر بالأسفل لصنع بوتك الخاص.", reply_markup=markup)

@factory_bot.message_handler(func=lambda m: m.text == "🏗️ صنع بوت حماية")
def ask_token(message):
    msg = factory_bot.send_message(message.chat.id, "📥 ابعت توكن بوتك الجديد من @BotFather:")
    factory_bot.register_next_step_handler(msg, ask_name)

def ask_name(message):
    new_token = message.text
    msg = factory_bot.send_message(message.chat.id, "🏷️ ابعت اسم الرد (مثلاً: الجوكر):")
    factory_bot.register_next_step_handler(msg, lambda m: finalize_bot(m, new_token))

def finalize_bot(message, new_token):
    name = message.text
    try:
        temp = telebot.TeleBot(new_token)
        user = temp.get_me().username
        Thread(target=start_sub_bot, args=(new_token, message.from_user.id, name)).start()
        factory_bot.send_message(message.chat.id, f"✅ تم التشغيل بنجاح!\n🔗 الرابط: t.me/{user}\n👑 مبروك يا مطور.. البوت يعمل الآن.")
    except:
        factory_bot.send_message(message.chat.id, "❌ التوكن غير صحيح، تأكد منه وأعد المحاولة.")

if __name__ == "__main__":
    Thread(target=run).start()
    factory_bot.polling(non_stop=True)
  
