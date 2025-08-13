import os
from flask import Flask
from threading import Thread
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters, CallbackQueryHandler

# ===== CONFIG =====
BOT_TOKEN = "8376447805:AAFRo3E8AZNqeBSEPPt3yhTfFO8Otx4txEQ"
ADMIN_ID = 7484402677
PRIVATE_CHANNEL_LINK = "https://t.me/+hAnEWOpYMNcwYjQ1"
AKUN_X = "https://x.com/_lxyuu"

# ===== Web server untuk UptimeRobot =====
app = Flask('')

@app.route('/')
def home():
    return "Bot is running!"

def run():
    app.run(host="0.0.0.0", port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# ===== Handler bot =====
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Selamat datang di bot angpauxei 🎉\n\n"
        f"Untuk mengklaim angpau gratis, maka kamu harus:\n\n"
        f"• Follow akun X: {AKUN_X}\n"
        "• Jika sudah follow, kirim screenshot ke bot ini\n"
        "• Jika sudah, admin akan verifikasi dan mengirim link channel private\n\n"
        "Terima kasih 🙏"
    )

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    photo = update.message.photo[-1].file_id
    caption = f"📥 Bukti follow dari: @{update.effective_user.username or update.effective_user.id}"

    keyboard = [
        [
            InlineKeyboardButton("✅ Approve", callback_data=f"approve:{update.effective_user.id}"),
            InlineKeyboardButton("❌ Reject", callback_data=f"reject:{update.effective_user.id}")
        ]
    ]

    await context.bot.send_photo(
        chat_id=ADMIN_ID,
        photo=photo,
        caption=caption,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

    await update.message.reply_text("📌 Bukti sudah dikirim ke admin untuk dicek.")

async def handle_non_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("⚠️ Silakan kirim screenshot bukti follow, bukan teks atau file lain.")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    action, user_id = query.data.split(":")
    user_id = int(user_id)

    if action == "approve":
        await context.bot.send_message(
            chat_id=user_id,
            text=f"✅ Selamat! Verifikasi berhasil.\n\nKlik link ini untuk masuk ke channel private:\n{PRIVATE_CHANNEL_LINK}"
        )
    elif action == "reject":
        await context.bot.send_message(
            chat_id=user_id,
            text="❌ Maaf, verifikasi ditolak. Silakan kirim ulang bukti."
        )

# ===== Main =====
if __name__ == "__main__":
    keep_alive()  # jalankan web server
    app_bot = ApplicationBuilder().token(BOT_TOKEN).build()

    app_bot.add_handler(CommandHandler("start", start))
    app_bot.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app_bot.add_handler(MessageHandler(~filters.PHOTO, handle_non_photo))
    app_bot.add_handler(CallbackQueryHandler(button_handler))

    print("🚀 Bot berjalan...")
    app_bot.run_polling()