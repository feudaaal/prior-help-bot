import hashlib
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = "8615532469:AAHoTS2bGFCBlU3_2tP1k0DrJP1VAa3BGuA"
SECRET = "TaxiBot2024!Secret"
SHEET_URL = "https://script.google.com/macros/s/AKfycbzqeQHCzm2EF2wAD4JoRWPjPixNSNMj7bE2lpjpzFEr9ro4fTnrHV8ezfUYlb57E4-i/exec"

def generate_password(device_code):
    raw = SECRET + device_code.upper().strip()
    sha256 = hashlib.sha256(raw.encode()).hexdigest()
    return sha256[:8].upper()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🔑 Отправьте код устройства (8 символов).\n\n"
        "/stats — статистика\n"
        "/list — список\n"
        "/block КОД — заблокировать\n"
        "/unblock КОД — разблокировать"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    code = update.message.text.strip().upper()
    if len(code) == 8:
        password = generate_password(code)
        await update.message.reply_text(f"✅ Пароль: {password}")
    else:
        await update.message.reply_text("❌ Код должен быть 8 символов!")

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        r = requests.get(f"{SHEET_URL}?action=count")
        await update.message.reply_text(f"📊 Активаций: {r.text}")
    except:
        await update.message.reply_text("❌ Ошибка")

async def list_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        r = requests.get(f"{SHEET_URL}?action=list")
        t = r.text
        await update.message.reply_text(f"📋 Активированные:\n\n{t}" if t != "empty" else "📭 Список пуст")
    except:
        await update.message.reply_text("❌ Ошибка")

async def block(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("❌ /block КОД")
        return
    code = context.args[0].upper().strip()
    if len(code) == 8:
        requests.get(f"{SHEET_URL}?id={code}&action=block")
        await update.message.reply_text(f"🚫 {code} заблокирован")

async def unblock(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("❌ /unblock КОД")
        return
    code = context.args[0].upper().strip()
    if len(code) == 8:
        requests.get(f"{SHEET_URL}?id={code}&action=unblock")
        await update.message.reply_text(f"✅ {code} разблокирован")

if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("list", list_users))
    app.add_handler(CommandHandler("block", block))
    app.add_handler(CommandHandler("unblock", unblock))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Бот запущен!")
    app.run_polling()