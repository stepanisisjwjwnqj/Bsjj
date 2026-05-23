import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Токен от @BotFather
TOKEN = "8861097955:AAFYZeNrBiTrDZJnh145HSvQ6pw7nKbJD5M"

# Папка для файлов (создастся рядом со скриптом)
FLOOD_DIR = "flood_files"

logging.basicConfig(level=logging.INFO)

def create_flood(base_path, count=1000):
    """Создаёт count файлов с текстом"""
    os.makedirs(base_path, exist_ok=True)
    for i in range(count):
        file_path = os.path.join(base_path, f"file_{i:05d}.txt")
        with open(file_path, "w") as f:
            f.write(f"Это файл номер {i}\n" + "X" * 500)  # ~500 байт
    return count

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🌀 Я создаю много файлов.\n"
        "Команды:\n"
        "/flood <количество> — создать N файлов (макс 10000)\n"
        "/status — показать, сколько файлов уже создано\n"
        "/clean — удалить все созданные файлы"
    )

async def flood(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        count = int(context.args[0]) if context.args else 1000
        count = min(count, 10000)  # ограничение безопасности
        
        await update.message.reply_text(f"📁 Создаю {count} файлов...")
        created = create_flood(FLOOD_DIR, count)
        
        await update.message.reply_text(
            f"✅ Создано {created} файлов в папке `{os.path.abspath(FLOOD_DIR)}`",
            parse_mode="Markdown"
        )
    except Exception as e:
        await update.message.reply_text(f"❌ Ошибка: {e}")

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not os.path.exists(FLOOD_DIR):
        await update.message.reply_text("Файлов пока нет.")
        return
    
    files = [f for f in os.listdir(FLOOD_DIR) if os.path.isfile(os.path.join(FLOOD_DIR, f))]
    total = len(files)
    await update.message.reply_text(f"📊 Создано файлов: {total}")

async def clean(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not os.path.exists(FLOOD_DIR):
        await update.message.reply_text("Нечего удалять.")
        return
    
    import shutil
    shutil.rmtree(FLOOD_DIR)
    await update.message.reply_text("🧹 Все файлы удалены.")

def main():
    app = Application.builder().token(TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("flood", flood))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("clean", clean))
    
    print("Бот запущен...")
    app.run_polling()

if __name__ == "__main__":
    main()