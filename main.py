import logging
import os
import threading
from flask import Flask
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

# إعداد الـ Logging
logging.basicConfig(format="%(asctime)s - %(levelname)s - %(message)s", level=logging.INFO)

# الإعدادات
BOT_TOKEN = os.environ["BOT_TOKEN"]
ADMIN_CHAT_ID = 8001711498

# المواد (قائمة التصويت)
VOTE_OPTIONS = [
    "1. مدخل القانون 📘", "2. دستور القانون 📜", "3. تاريخ القانون ⏳",
    "4. علم الاجرام والعقاب ⚖️", "5. حقوق 👥", "6. الغه العربيه ✍️",
    "7. كوردلوجي 🗺️", "8. المصطلحات القانونيه بالغه الانكليزيه 🔤",
    "9. General English 🇬🇧", "10. دەرچووم 🎓",
]

user_selections = {}
submitted = set()

# جزء تشغيل السيرفر (Keep-Alive)
flask_app = Flask(__name__)
@flask_app.route("/")
def index():
    return "Bot is Live", 200

def run_flask():
    # استخدام المنفذ المحدد من قبل النظام أو 10000 كخيار افتراضي لـ Render
    port = int(os.environ.get("PORT", 10000))
    flask_app.run(host="0.0.0.0", port=port)

# دوال البوت
def build_keyboard():
    rows = [[InlineKeyboardButton(opt, callback_data=f"t_{i}")] for i, opt in enumerate(VOTE_OPTIONS)]
    rows.append([InlineKeyboardButton("📥 تأكيد وإرسال التصويت", callback_data="confirm")])
    return InlineKeyboardMarkup(rows)

async def cmd_vote(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📊 نظام التصويت السري\nاختر المواد ثم اضغط تأكيد:", reply_markup=build_keyboard())

async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    uid = query.from_user.id
    data = query.data

    if data.startswith("t_"):
        if uid in submitted:
            await query.answer("لقد صوتّ مسبقاً!", show_alert=True)
            return
        idx = int(data[2:])
        user_selections.setdefault(uid, set())
        if idx in user_selections[uid]: user_selections[uid].remove(idx)
        else: user_selections[uid].add(idx)
        await query.answer(f"تم تحديث اختياراتك", show_alert=False)
    
    elif data == "confirm":
        if uid in submitted or not user_selections.get(uid):
            await query.answer("خطأ في التصويت!", show_alert=True)
            return
        
        chosen = [VOTE_OPTIONS[i] for i in sorted(user_selections[uid])]
        text = f"📥 تصويت جديد:\n{query.from_user.full_name}\n\n" + "\n".join(f"• {n}" for n in chosen)
        await context.bot.send_message(chat_id=ADMIN_CHAT_ID, text=text)
        submitted.add(uid)
        await query.answer("✅ تم التسجيل بنجاح!", show_alert=True)

def main():
    # تشغيل السيرفر في خلفية (Thread)
    threading.Thread(target=run_flask, daemon=True).start()
    
    # تشغيل البوت
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("vote", cmd_vote))
    app.add_handler(CallbackQueryHandler(on_button))
    app.run_polling()

if __name__ == "__main__":
    main()
