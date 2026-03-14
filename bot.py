import os
import threading
from datetime import datetime
from flask import Flask
from telegram import Update, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler

# --- Pelayan Web untuk Render.com (Health Check) ---
app = Flask(__name__)

@app.route('/')
def health_check():
    return "Cikgu Bunga Bot sedang aktif! Jom hijaukan bumi!", 200

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)

# --- Kandungan Bot (Belajar Tentang Bunga & Alam Sekitar dalam Bahasa Melayu) ---

LEARNING_CONTENT = [
    # Hari 1: Tumbuhan Pembersih Udara (Indoor)
    "🪴 *Hari 1: Pokok Lidah Mertua (Snake Plant)*\n\n"
    "Tahukah anda? Ada bunga dan tumbuhan yang boleh 'makan' toksik di dalam rumah!\n\n"
    "*Kelebihan Snake Plant:*\n"
    "- *Oksigen Malam:* Ia mengeluarkan oksigen pada waktu malam (bagus letak dalam bilik tidur).\n"
    "- *Tapis Udara:* Menyerap bahan kimia seperti formaldehid dari perabot.\n\n"
    "*Tips Penjagaan:* Sangat mudah! Ia tak perlu banyak air. Cukup sekadar siram seminggu sekali. Sesuai untuk orang yang sibuk.",

    # Hari 2: Bunga Untuk Lebah & Alam Sekitar (Outdoor)
    "🌻 *Hari 2: Bunga Matahari & Keajaiban Alam*\n\n"
    "Menanam bunga di luar rumah membantu ekosistem kita, terutamanya untuk lebah dan rama-rama.\n\n"
    "*Kenapa Bunga Matahari?*\n"
    "- *Dekontaminasi Tanah:* Akar bunga matahari boleh menyerap logam berat dari tanah.\n"
    "- *Sumber Makanan:* Debunganya menjadi sumber makanan utama untuk agen pendebunga (lebah).\n\n"
    "*Tips Gaya:* Tanam di kawasan yang terkena cahaya matahari penuh selama 6-8 jam sehari.",

    # Hari 3: Bunga Raya - Kebanggaan & Kesihatan
    "🌺 *Hari 3: Bunga Raya (Hibiscus)*\n\n"
    "Bunga kebangsaan kita bukan sekadar hiasan, ia sangat mesra alam!\n\n"
    "*Kebaikan Bunga Raya:*\n"
    "- *Teh Herba:* Kelopak bunga raya tertentu boleh dikeringkan untuk dijadikan teh yang kaya dengan Vitamin C.\n"
    "- *Penyegar Semulajadi:* Ia menarik burung kelicap yang membantu mengawal serangga perosak di taman anda.\n\n"
    "*Tips:* Bunga Raya sangat tahan lasak dengan cuaca panas Malaysia. Gunakan baja organik untuk hasil bunga yang lebih besar.",
]

QUIZ_DATA = [
    {
        "question": "Antara berikut, tumbuhan manakah yang mengeluarkan oksigen pada waktu malam?",
        "options": ["Bunga Kertas", "Pokok Lidah Mertua (Snake Plant)", "Kaktus Kecil"],
        "correct": 1
    },
    {
        "question": "Mengapakah menanam bunga matahari bagus untuk tanah?",
        "options": ["Sebab warnanya kuning", "Ia menyerap logam berat dari tanah", "Ia membuat tanah jadi sejuk"],
        "correct": 1
    },
    {
        "question": "Apakah kelebihan utama Bunga Raya selain sebagai hiasan?",
        "options": ["Boleh dibuat teh herba", "Boleh dijadikan sabun mandi", "Boleh menghalau kucing"],
        "correct": 0
    }
]

# --- Logik Bot ---
user_progress = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in user_progress:
        user_progress[user_id] = {"day": 0, "quiz_day": 0, "last_learned_date": None}
    
    keyboard = [
        ["Ilmu Pokok & Bunga 🌸", "Uji Minda Hijau 🧠"],
        ["Rehat Di Taman ☕"]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    welcome_text = (
        f"Selamat Datang ke *Cikgu Bunga Bot*! 👨‍🌾🌿\n\n"
        "Jom belajar cara pilih bunga yang bukan saja cantik, tapi sihat untuk rumah dan bumi kita.\n"
        "Pilih menu di bawah untuk mula sesi hijau anda."
    )
    await update.message.reply_text(welcome_text, reply_markup=reply_markup, parse_mode='Markdown')

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text
    
    if user_id not in user_progress:
        user_progress[user_id] = {"day": 0, "quiz_day": 0, "last_learned_date": None}

    if text == "Ilmu Pokok & Bunga 🌸":
        current_day = user_progress[user_id]["day"]
        today = str(datetime.now().date())
        
        if user_progress[user_id]["last_learned_date"] == today:
            await update.message.reply_text("Bagus! Anda dah belajar ilmu hijau hari ini. Esok kita belajar tentang pokok lain pula! 🌱")
            return

        if current_day < len(LEARNING_CONTENT):
            await update.message.reply_text(LEARNING_CONTENT[current_day], parse_mode='Markdown')
            user_progress[user_id]["day"] += 1
            user_progress[user_id]["last_learned_date"] = today
        else:
            await update.message.reply_text("Tahniah! Anda kini 'Green Warrior'. Tunggu modul tumbuhan seterusnya!")

    elif text == "Uji Minda Hijau 🧠":
        current_quiz_idx = user_progress[user_id]["quiz_day"]
        
        if current_quiz_idx < len(QUIZ_DATA):
            q = QUIZ_DATA[current_quiz_idx]
            buttons = [[InlineKeyboardButton(opt, callback_data=f"quiz_{idx}")] for idx, opt in enumerate(q["options"])]
            reply_markup = InlineKeyboardMarkup(buttons)
            await update.message.reply_text(f"Soalan Kuiz Alam Sekitar:\n\n{q['question']}", reply_markup=reply_markup)
        else:
            await update.message.reply_text("Anda telah menjawab semua soalan! Anda memang pencinta alam sejati. 🌳")

    elif text == "Rehat Di Taman ☕":
        await update.message.reply_text("Sambil rehat, jangan lupa siram pokok ya! Jumpa lagi nanti. 👋")

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    await query.answer()
    
    current_quiz_idx = user_progress[user_id]["quiz_day"]
    if current_quiz_idx >= len(QUIZ_DATA):
        return

    selected_option = int(query.data.split("_")[1])
    if selected_option == QUIZ_DATA[current_quiz_idx]["correct"]:
        feedback = "Tepat sekali! Anda memang hebat. ✅\n\n"
    else:
        feedback = "Kurang tepat, tapi tak apa! Teruskan belajar. ❌\n\n"
    
    feedback += "Menanam satu pokok, menyelamatkan satu nyawa! 🌎"
    user_progress[user_id]["quiz_day"] += 1
    await query.edit_message_text(text=feedback)

if __name__ == '__main__':
    threading.Thread(target=run_flask, daemon=True).start()
    
    TOKEN = os.environ.get("TELEGRAM_TOKEN")
    if not TOKEN:
        print("RALAT: TELEGRAM_TOKEN tidak dijumpai.")
        exit(1)
    
    print("Memulakan Cikgu Bunga Bot...")
    application = ApplicationBuilder().token(TOKEN).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))
    application.add_handler(CallbackQueryHandler(handle_callback))
    
    application.run_polling()
